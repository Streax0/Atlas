from __future__ import annotations

import hashlib
import re
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

from atlas_api import filetypes, storage
from atlas_api.config import get_settings
from atlas_api.deps import db_session, require_csrf, require_user
from atlas_api.models import Document, DocumentEvent, Job, User, Workspace
from atlas_api.schemas import DocumentDetail, DocumentOut

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

_MAX_FILENAME_SAFE = re.compile(r"[^A-Za-z0-9._-]+")


def _not_found(message: str) -> HTTPException:
    return HTTPException(status_code=404, detail={"code": "not_found", "message": message})


def _bad(message: str) -> HTTPException:
    return HTTPException(status_code=422, detail={"code": "validation_error", "message": message})


def _too_large(message: str) -> HTTPException:
    return HTTPException(status_code=413, detail={"code": "payload_too_large", "message": message})


def _workspace(db: Session, user: User) -> Workspace:
    workspace = db.scalar(
        select(Workspace).where(Workspace.user_id == user.id).order_by(Workspace.created_at)
    )
    if workspace is None:
        raise _not_found("Nie znaleziono obszaru roboczego.")
    return workspace


def _document(db: Session, user: User, document_id: uuid.UUID) -> Document:
    document = db.scalar(
        select(Document).where(Document.id == document_id, Document.user_id == user.id)
    )
    if document is None or document.status == "deleted":
        raise _not_found("Nie znaleziono dokumentu.")
    return document


def _document_out(document: Document) -> DocumentOut:
    return DocumentOut(
        id=document.id,
        filename=document.filename,
        mime_type=document.mime_type,
        size_bytes=document.size_bytes,
        sha256=document.sha256,
        status=document.status,
        document_version=document.document_version,
        page_count=document.page_count,
        status_detail=document.status_detail,
        created_at=document.created_at.isoformat(),
        updated_at=document.updated_at.isoformat(),
    )


def _document_detail(document: Document) -> DocumentDetail:
    base = _document_out(document)
    return DocumentDetail(
        **base.model_dump(),
        extracted_text=document.extracted_text,
    )


def _safe_name(filename: str) -> str:
    name = filename.replace("\\", "/").rsplit("/", 1)[-1]
    cleaned = _MAX_FILENAME_SAFE.sub("_", name).strip("._")
    return cleaned[:120] or "plik"


@router.post("", response_model=DocumentOut, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> DocumentOut:
    filename = (file.filename or "").strip()
    if not filename:
        raise _bad("Podaj nazwę pliku.")
    max_bytes = get_settings().max_upload_mb * 1024 * 1024
    data = await file.read(max_bytes + 1)
    if not data:
        raise _bad("Plik jest pusty.")
    if len(data) > max_bytes:
        raise _too_large("Plik przekracza dozwolony rozmiar.")
    try:
        _kind, mime = filetypes.validate(filename, data)
    except filetypes.FileTypeError as exc:
        raise _bad(str(exc)) from exc
    workspace = _workspace(db, user)
    digest = hashlib.sha256(data).hexdigest()
    document_id = uuid.uuid4()
    storage_key = f"{user.id}/{document_id}/{digest[:16]}-{_safe_name(filename)}"
    document = Document(
        id=document_id,
        user_id=user.id,
        workspace_id=workspace.id,
        filename=filename[:255],
        mime_type=mime,
        size_bytes=len(data),
        sha256=digest,
        storage_key=storage_key,
        status="quarantined",
        document_version=1,
    )
    db.add(document)
    db.flush()
    db.add(
        Job(
            user_id=user.id,
            job_type="document.parse",
            payload={"document_id": str(document.id)},
            idempotency_key=f"parse-{document.id}",
        )
    )
    db.add(
        DocumentEvent(
            user_id=user.id,
            document_id=document.id,
            from_status=None,
            to_status="quarantined",
        )
    )
    try:
        storage.put(storage_key, data)
    except storage.StorageError as exc:
        raise HTTPException(
            status_code=500,
            detail={"code": "storage_error", "message": "Nie udało się zapisać pliku."},
        ) from exc
    db.commit()
    db.refresh(document)
    return _document_out(document)


@router.get("", response_model=list[DocumentOut])
def list_documents(
    db: Session = Depends(db_session), user: User = Depends(require_user)
) -> list[DocumentOut]:
    rows = db.scalars(
        select(Document)
        .where(Document.user_id == user.id, Document.status != "deleted")
        .order_by(Document.created_at.desc())
        .limit(200)
    ).all()
    return [_document_out(row) for row in rows]


@router.get("/{document_id}", response_model=DocumentDetail)
def get_document(
    document_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> DocumentDetail:
    return _document_detail(_document(db, user, document_id))


@router.get("/{document_id}/download")
def download_document(
    document_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
) -> Response:
    document = _document(db, user, document_id)
    try:
        data = storage.get(document.storage_key)
    except storage.StorageError as exc:
        raise _not_found("Nie znaleziono pliku dokumentu.") from exc
    return Response(
        content=data,
        media_type=document.mime_type,
        headers={
            "Content-Disposition": f'attachment; filename="{_safe_name(document.filename)}"',
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.post("/{document_id}/reindex", response_model=DocumentOut)
def reindex_document(
    document_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> DocumentOut:
    document = _document(db, user, document_id)
    active = db.scalar(
        select(Job.id).where(
            Job.job_type == "document.parse",
            Job.payload["document_id"].astext == str(document.id),
            Job.status.in_(["queued", "running"]),
        )
    )
    if active is not None:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "document_busy",
                "message": "Dokument jest już przetwarzany.",
            },
        )
    from_status = document.status
    document.document_version += 1
    document.status = "quarantined"
    document.status_detail = None
    document.status_changed_at = datetime.now(UTC)
    db.execute(
        text("DELETE FROM document_chunks WHERE document_id = :document_id"),
        {"document_id": document.id},
    )
    db.add(
        Job(
            user_id=user.id,
            job_type="document.parse",
            payload={"document_id": str(document.id)},
            idempotency_key=f"parse-{document.id}-v{document.document_version}",
        )
    )
    db.add(
        DocumentEvent(
            user_id=user.id,
            document_id=document.id,
            from_status=from_status,
            to_status="quarantined",
            detail="reindex",
        )
    )
    db.commit()
    db.refresh(document)
    return _document_out(document)


@router.delete("/{document_id}", response_model=DocumentOut)
def delete_document(
    document_id: uuid.UUID,
    db: Session = Depends(db_session),
    user: User = Depends(require_user),
    _: None = Depends(require_csrf),
) -> DocumentOut:
    document = _document(db, user, document_id)
    out = _document_out(document)
    storage_key = document.storage_key
    db.execute(
        delete(Job).where(
            Job.job_type == "document.parse",
            Job.payload["document_id"].astext == str(document.id),
        )
    )
    db.delete(document)
    db.commit()
    try:
        storage.delete(storage_key)
    except storage.StorageError:
        pass
    return out
