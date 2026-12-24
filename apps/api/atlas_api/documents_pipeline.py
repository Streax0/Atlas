from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, text
from sqlalchemy.orm import Session, sessionmaker

from atlas_api import parsers, storage
from atlas_api.db import session_factory
from atlas_api.models import Document, DocumentChunk, DocumentEvent, Job

logger = logging.getLogger("atlas.documents")

PARSE_JOB_TYPE = "document.parse"
MAX_ATTEMPTS = 3
BACKOFF_BASE_SECONDS = 30
MAX_CHUNK_CHARS = 1800
STALE_RUNNING_SECONDS = 900


@dataclass(frozen=True)
class _BlockSpan:
    block: parsers.ParsedBlock
    fragment: str
    start: int
    end: int


def claim_next_job(db: Session) -> Job | None:
    job = db.scalar(
        select(Job)
        .where(
            Job.job_type == PARSE_JOB_TYPE,
            Job.status == "queued",
            Job.run_after <= datetime.now(UTC),
        )
        .order_by(Job.created_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    if job is None:
        return None
    job.status = "running"
    job.attempts += 1
    return job


def reap_stale_jobs(db: Session, *, older_than: datetime | None = None) -> int:
    """Return `running` jobs whose worker died back to `queued`.

    Jobs at the attempt cap go to `failed_permanent` instead, and their
    document is marked `failed_permanent` so it does not stay `parsing`.
    """
    cutoff = older_than or datetime.now(UTC) - timedelta(seconds=STALE_RUNNING_SECONDS)
    jobs = db.scalars(
        select(Job)
        .where(
            Job.job_type == PARSE_JOB_TYPE,
            Job.status == "running",
            Job.updated_at < cutoff,
        )
        .with_for_update(skip_locked=True)
    ).all()
    for job in jobs:
        if job.attempts >= MAX_ATTEMPTS:
            document = _document_for_job(db, job)
            if document is not None:
                _set_status(db, document, "failed_permanent", "worker_lost")
            _finish_job(job, "failed_permanent", "worker_lost")
        else:
            job.status = "queued"
            job.run_after = datetime.now(UTC)
            job.last_error = "worker_lost_reaped"
    return len(jobs)


def _document_for_job(db: Session, job: Job) -> Document | None:
    try:
        document_id = uuid.UUID(str(job.payload.get("document_id")))
    except (ValueError, AttributeError):
        return None
    return db.get(Document, document_id)


def drain_jobs(limit: int = 50) -> int:
    """Claim and process queued parse jobs. Returns the number processed."""
    factory = session_factory()
    with factory() as db:
        reap_stale_jobs(db)
        db.commit()
    processed = 0
    while processed < limit:
        with factory() as db:
            job = claim_next_job(db)
            if job is None:
                return processed
            # Commit the claim separately: a crash or failure while processing
            # must not roll back the attempt counter.
            job_id = job.id
            db.commit()
        _run_claimed_job(factory, job_id)
        processed += 1
    return processed


def _run_claimed_job(factory: sessionmaker[Session], job_id: uuid.UUID) -> None:
    with factory() as db:
        job = db.get(Job, job_id)
        if job is None or job.status != "running":
            return
        try:
            _process_job(db, job)
        except Exception as exc:
            logger.exception("document_job_failed", extra={"job_id": str(job_id)})
            db.rollback()
            _record_job_failure(factory, job_id, exc)
            return
        db.commit()


def _record_job_failure(factory: sessionmaker[Session], job_id: uuid.UUID, exc: Exception) -> None:
    message = f"{type(exc).__name__}: {exc}"[:500]
    with factory() as db:
        job = db.get(Job, job_id)
        if job is None:
            return
        try:
            document_id = uuid.UUID(str(job.payload.get("document_id")))
        except (ValueError, AttributeError):
            document_id = None
        document = db.get(Document, document_id) if document_id is not None else None
        if document is None:
            _finish_job(job, "failed_permanent", message)
        else:
            _retry_or_fail(db, document, job, exc)
        db.commit()


def _process_job(db: Session, job: Job) -> None:
    try:
        document_id = uuid.UUID(str(job.payload.get("document_id")))
    except (ValueError, AttributeError):
        _finish_job(job, "failed_permanent", "invalid_payload")
        return
    document = db.get(Document, document_id)
    if document is None or document.status == "deleted":
        _finish_job(job, "done")
        return
    _set_status(db, document, "parsing")
    try:
        data = storage.get(document.storage_key)
    except storage.StorageError as exc:
        _fail_permanent(db, document, job, "missing_file", exc)
        return
    kind = parsers.kind_for_mime(document.mime_type)
    try:
        parsed = parsers.parse(data, kind, document.mime_type)
    except parsers.ParseError as exc:
        _fail_permanent(db, document, job, exc.detail, exc)
        return
    if not parsed.blocks:
        document.page_count = parsed.page_count
        document.parser_version = parsers.PARSER_VERSION
        _set_status(db, document, "needs_review", "no_text_extracted")
        _finish_job(job, "done")
        return
    text_content, spans = _build_extracted_text(parsed.blocks)
    _replace_chunks(db, document, spans)
    _refresh_search_vectors(db, document)
    document.extracted_text = text_content
    document.page_count = parsed.page_count
    document.parser_version = parsers.PARSER_VERSION
    document.status_detail = None
    _set_status(db, document, "indexed")
    _finish_job(job, "done")


def _build_extracted_text(blocks: list[parsers.ParsedBlock]) -> tuple[str, list[_BlockSpan]]:
    pieces: list[str] = []
    spans: list[_BlockSpan] = []
    position = 0
    for block in blocks:
        for fragment in _split_long(block.text):
            spans.append(
                _BlockSpan(
                    block=block, fragment=fragment, start=position, end=position + len(fragment)
                )
            )
            pieces.append(fragment)
            position += len(fragment) + 2
    return "\n\n".join(pieces), spans


def _split_long(text_value: str) -> list[str]:
    if len(text_value) <= MAX_CHUNK_CHARS:
        return [text_value]
    fragments: list[str] = []
    remaining = text_value
    while len(remaining) > MAX_CHUNK_CHARS:
        cut = remaining.rfind(" ", 0, MAX_CHUNK_CHARS)
        if cut <= 0:
            cut = MAX_CHUNK_CHARS
        fragments.append(remaining[:cut].strip())
        remaining = remaining[cut:].strip()
    if remaining:
        fragments.append(remaining)
    return [fragment for fragment in fragments if fragment]


def _chunk_key(span: _BlockSpan) -> tuple[int | None, str | None]:
    return (span.block.page_number, span.block.section)


def _replace_chunks(db: Session, document: Document, spans: list[_BlockSpan]) -> None:
    db.execute(
        text(
            "DELETE FROM document_chunks "
            "WHERE document_id = :document_id AND document_version = :version"
        ),
        {"document_id": document.id, "version": document.document_version},
    )
    groups: list[list[_BlockSpan]] = []
    current: list[_BlockSpan] = []
    current_key: tuple[int | None, str | None] | None = None
    current_size = 0
    for span in spans:
        key = _chunk_key(span)
        size = span.end - span.start
        would_exceed = current and (key != current_key or current_size + 2 + size > MAX_CHUNK_CHARS)
        if would_exceed:
            groups.append(current)
            current = []
            current_size = 0
        if not current:
            current_key = key
        current.append(span)
        current_size += size + (2 if len(current) > 1 else 0)
    if current:
        groups.append(current)
    for index, group in enumerate(groups):
        first, last = group[0], group[-1]
        chunk_text = "\n\n".join(span.fragment for span in group)
        db.add(
            DocumentChunk(
                user_id=document.user_id,
                document_id=document.id,
                document_version=document.document_version,
                chunk_index=index,
                page_number=first.block.page_number,
                section=first.block.section,
                start_offset=first.start,
                end_offset=last.end,
                text=chunk_text.strip(),
                parser_version=parsers.PARSER_VERSION,
            )
        )
    db.flush()


def _refresh_search_vectors(db: Session, document: Document) -> None:
    db.execute(
        text(
            """
            UPDATE document_chunks
            SET search_vector = to_tsvector(
                'simple',
                unaccent(coalesce(section, '') || ' ' || text)
            )
            WHERE document_id = :document_id AND document_version = :version
            """
        ),
        {"document_id": document.id, "version": document.document_version},
    )


def _set_status(db: Session, document: Document, status: str, detail: str | None = None) -> None:
    if document.status == status and document.status_detail == detail:
        return
    db.add(
        DocumentEvent(
            user_id=document.user_id,
            document_id=document.id,
            from_status=document.status,
            to_status=status,
            detail=detail,
            parser_version=parsers.PARSER_VERSION,
        )
    )
    document.status = status
    document.status_detail = detail
    document.status_changed_at = datetime.now(UTC)


def _finish_job(job: Job, status: str, detail: str | None = None) -> None:
    job.status = status
    job.last_error = detail


def _fail_permanent(db: Session, document: Document, job: Job, detail: str, exc: Exception) -> None:
    _set_status(db, document, "failed_permanent", detail)
    _finish_job(job, "failed_permanent", f"{detail}: {exc}"[:500])


def _retry_or_fail(db: Session, document: Document, job: Job, exc: Exception) -> None:
    message = f"{type(exc).__name__}: {exc}"[:500]
    if job.attempts < MAX_ATTEMPTS:
        delay = BACKOFF_BASE_SECONDS * (2 ** (job.attempts - 1))
        job.status = "queued"
        job.run_after = datetime.now(UTC) + timedelta(seconds=delay)
        job.last_error = message
        _set_status(db, document, "failed_retryable", message)
        return
    _set_status(db, document, "failed_permanent", message)
    _finish_job(job, "failed_permanent", message)
