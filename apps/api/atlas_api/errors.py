from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def error_body(
    *,
    code: str,
    message: str,
    request_id: str,
    fields: dict[str, str] | None = None,
) -> dict[str, Any]:
    body: dict[str, Any] = {"code": code, "message": message, "request_id": request_id}
    if fields:
        body["fields"] = fields
    return body


def conflict_current(detail: object) -> dict[str, Any] | None:
    if isinstance(detail, dict):
        current = detail.get("current")
        if isinstance(current, dict):
            return current
    return None


def request_id_of(request: Request) -> str:
    return getattr(request.state, "request_id", "missing")


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, StarletteHTTPException):
        raise exc
    detail = exc.detail
    code = "http_error"
    message = "Żądanie nie powiodło się."
    fields = None
    if isinstance(detail, dict):
        code = str(detail.get("code", code))
        message = str(detail.get("message", message))
        raw_fields = detail.get("fields")
        if isinstance(raw_fields, dict):
            fields = {str(k): str(v) for k, v in raw_fields.items()}
    elif isinstance(detail, str):
        message = detail
    payload = error_body(
        code=code, message=message, request_id=request_id_of(request), fields=fields
    )
    current = conflict_current(detail)
    if current is not None:
        payload["current"] = current
    return JSONResponse(
        status_code=exc.status_code,
        content=payload,
        headers={"X-Request-Id": request_id_of(request)},
    )


async def validation_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, RequestValidationError):
        raise exc
    fields: dict[str, str] = {}
    for err in exc.errors():
        loc = ".".join(str(part) for part in err.get("loc", []) if part != "body")
        fields[loc or "body"] = str(err.get("msg", "Nieprawidłowa wartość."))
    return JSONResponse(
        status_code=422,
        content=error_body(
            code="validation_error",
            message="Sprawdź poprawność pól formularza.",
            request_id=request_id_of(request),
            fields=fields,
        ),
        headers={"X-Request-Id": request_id_of(request)},
    )
