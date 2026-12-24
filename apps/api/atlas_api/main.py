import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from atlas_api.config import get_settings
from atlas_api.db import database_ready
from atlas_api.errors import http_exception_handler, validation_exception_handler
from atlas_api.logging_setup import configure_logging
from atlas_api.routers import ai, auth, documents, notebook, workspaces

configure_logging()
logger = logging.getLogger("atlas.api")


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):  # type: ignore[no-untyped-def]
        request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())
        request.state.request_id = request_id
        started = time.perf_counter()
        length = request.headers.get("content-length")
        upload_path = request.url.path.startswith("/api/v1/documents")
        limit = (get_settings().max_upload_mb + 1) * 1_048_576 if upload_path else 1_048_576
        if length and length.isdigit() and int(length) > limit:
            return JSONResponse(
                status_code=413,
                content={
                    "code": "payload_too_large",
                    "message": "Żądanie jest za duże.",
                    "request_id": request_id,
                },
                headers={"X-Request-Id": request_id},
            )
        try:
            response = await call_next(request)
        except Exception:
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            logger.exception(
                "request_failed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": 500,
                    "duration_ms": duration_ms,
                },
            )
            return JSONResponse(
                status_code=500,
                content={
                    "code": "internal_error",
                    "message": "Wystąpił błąd serwera.",
                    "request_id": request_id,
                },
                headers={"X-Request-Id": request_id},
            )
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        response.headers["X-Request-Id"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        logger.info(
            "request",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        return response


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="ATLAS API", version="0.1.0", docs_url="/api/docs", openapi_url="/api/openapi.json"
    )
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "X-CSRF-Token", "X-Request-Id"],
    )
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.include_router(auth.router)
    app.include_router(workspaces.router)
    app.include_router(notebook.router)
    app.include_router(ai.router)
    app.include_router(documents.router)

    @app.get("/health")
    def health(request: Request) -> dict[str, str]:
        return {"status": "ok", "request_id": request.state.request_id}

    @app.get("/ready")
    def ready(request: Request) -> JSONResponse:
        request_id = request.state.request_id
        if database_ready():
            return JSONResponse({"status": "ready", "request_id": request_id})
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "request_id": request_id},
        )

    return app


app = create_app()
