import io
import itertools
import zipfile
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import select, text

from atlas_api import documents_pipeline
from atlas_api.db import session_factory
from atlas_api.documents_pipeline import drain_jobs
from atlas_api.models import Document, DocumentChunk, DocumentEvent, Job
from tests.conftest import csrf_headers
from tests.test_documents import _register, _upload


def _drain() -> int:
    return drain_jobs()


def _document(db, document_id: str) -> Document:
    document = db.get(Document, document_id)
    assert document is not None
    return document


def _chunks(db, document_id: str) -> list[DocumentChunk]:
    return list(
        db.scalars(
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        ).all()
    )


def _events(db, document_id: str) -> list[DocumentEvent]:
    return list(
        db.scalars(
            select(DocumentEvent)
            .where(DocumentEvent.document_id == document_id)
            .order_by(DocumentEvent.created_at, DocumentEvent.id)
        ).all()
    )


def _job(db, document_id: str) -> Job:
    job = db.scalar(select(Job).where(Job.idempotency_key == f"parse-{document_id}"))
    assert job is not None
    return job


def _pdf_bytes(page_texts: list[str]) -> bytes:
    count = len(page_texts)
    font_obj = 3 + count * 2
    objects: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{' '.join(f'{3 + i * 2} 0 R' for i in range(count))}] /Count {count} >>".encode(),
    ]
    for index, page_text in enumerate(page_texts):
        page_obj = 3 + index * 2
        content_obj = page_obj + 1
        safe = page_text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        stream = f"BT /F1 18 Tf 72 720 Td ({safe}) Tj ET".encode("latin-1")
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_obj} 0 R >> >> "
            f"/Contents {content_obj} 0 R >>".encode()
        )
        objects.append(
            b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream"
        )
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref_pos = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        out += f"{offset:010d} 00000 n \n".encode()
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF"
    ).encode()
    return bytes(out)


def _docx_bytes() -> bytes:
    from docx import Document as DocxDocument

    document = DocxDocument()
    document.add_heading("Rozdzial pierwszy", level=1)
    document.add_paragraph("Tresc pierwszego rozdzialu o fotosyntezie.")
    document.add_heading("Rozdzial drugi", level=2)
    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Pojecie"
    table.rows[0].cells[1].text = "Definicja"
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def _blank_pdf_bytes() -> bytes:
    from pypdf import PdfWriter

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def _encrypted_pdf_bytes() -> bytes:
    from pypdf import PdfWriter

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.encrypt("sekretne-haslo")
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def test_text_document_is_parsed_and_indexed(client: TestClient) -> None:
    _register(client, "pipe-txt@example.com")
    response = _upload(client, "notatki.txt", b"Pierwszy akapit.\n\nDrugi akapit.")
    assert response.status_code == 201
    document_id = response.json()["id"]
    assert _drain() == 1
    factory = session_factory()
    with factory() as db:
        document = _document(db, document_id)
        assert document.status == "indexed"
        assert document.extracted_text is not None
        assert "Pierwszy akapit" in document.extracted_text
        assert document.parser_version is not None
        chunks = _chunks(db, document_id)
        assert chunks
        joined = "\n".join(chunk.text for chunk in chunks)
        assert "Pierwszy akapit" in joined
        assert "Drugi akapit" in joined
        assert all(chunk.search_vector is not None for chunk in chunks)
        statuses = [event.to_status for event in _events(db, document_id)]
        # created_at ma rozdzielczosc transakcji — kolejnosc sprawdzamy jako multiset.
        assert len(statuses) == 3
        assert set(statuses) == {"quarantined", "parsing", "indexed"}
        job = _job(db, document_id)
        assert job.status == "done"
        assert job.attempts == 1


def test_markdown_sections_are_recorded(client: TestClient) -> None:
    _register(client, "pipe-md@example.com")
    data = b"# Naglowek glowny\n\nPierwszy akapit.\n\n## Podsekcja\n\nDrugi akapit."
    response = _upload(client, "notatki.md", data)
    document_id = response.json()["id"]
    assert _drain() == 1
    with session_factory()() as db:
        chunks = _chunks(db, document_id)
        sections = {chunk.section for chunk in chunks}
        assert "Naglowek glowny" in sections
        assert "Podsekcja" in sections
        assert any(chunk.page_number is None for chunk in chunks)


def test_pdf_pages_become_provenance_chunks(client: TestClient) -> None:
    _register(client, "pipe-pdf@example.com")
    pdf = _pdf_bytes(["Pierwsza strona PDF", "Druga strona PDF"])
    response = _upload(client, "dokument.pdf", pdf)
    document_id = response.json()["id"]
    assert _drain() == 1
    with session_factory()() as db:
        document = _document(db, document_id)
        assert document.status == "indexed"
        assert document.page_count == 2
        chunks = _chunks(db, document_id)
        assert len(chunks) == 2
        assert {chunk.page_number for chunk in chunks} == {1, 2}
        with db.connection() as connection:
            hits = connection.execute(
                text(
                    "SELECT count(*) FROM document_chunks "
                    "WHERE document_id = :did AND search_vector @@ plainto_tsquery('simple', 'strona')"
                ),
                {"did": document_id},
            ).scalar_one()
        assert hits == 2


def test_docx_headings_tables_and_paragraphs(client: TestClient) -> None:
    _register(client, "pipe-docx@example.com")
    response = _upload(client, "dokument.docx", _docx_bytes())
    document_id = response.json()["id"]
    assert _drain() == 1
    with session_factory()() as db:
        document = _document(db, document_id)
        assert document.status == "indexed"
        assert document.extracted_text is not None
        assert "fotosyntezie" in document.extracted_text
        assert "Pojecie" in document.extracted_text
        chunks = _chunks(db, document_id)
        sections = {chunk.section for chunk in chunks if chunk.section}
        assert "Rozdzial pierwszy" in sections
        assert "Rozdzial drugi" in sections


def test_corrupt_pdf_fails_permanently(client: TestClient) -> None:
    _register(client, "pipe-badpdf@example.com")
    response = _upload(client, "zepsuty.pdf", b"%PDF-1.4\n%%EOF to nie jest pdf")
    document_id = response.json()["id"]
    assert _drain() == 1
    with session_factory()() as db:
        document = _document(db, document_id)
        assert document.status == "failed_permanent"
        assert document.status_detail == "invalid_pdf"
        assert _job(db, document_id).status == "failed_permanent"
        assert _chunks(db, document_id) == []


def test_password_protected_pdf_fails_permanently(client: TestClient) -> None:
    _register(client, "pipe-enc@example.com")
    response = _upload(client, "chroniony.pdf", _encrypted_pdf_bytes())
    document_id = response.json()["id"]
    assert _drain() == 1
    with session_factory()() as db:
        document = _document(db, document_id)
        assert document.status == "failed_permanent"
        assert document.status_detail == "password_protected"
        assert _job(db, document_id).status == "failed_permanent"


def test_pdf_without_text_layer_needs_review(client: TestClient) -> None:
    _register(client, "pipe-scan@example.com")
    response = _upload(client, "skan.pdf", _blank_pdf_bytes())
    document_id = response.json()["id"]
    assert _drain() == 1
    with session_factory()() as db:
        document = _document(db, document_id)
        assert document.status == "needs_review"
        assert document.page_count == 1
        assert _job(db, document_id).status == "done"
        assert _chunks(db, document_id) == []


def test_corrupt_docx_fails_permanently(client: TestClient) -> None:
    _register(client, "pipe-baddocx@example.com")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("word/document.xml", "<document><broken")
    data = buffer.getvalue()
    response = _upload(client, "zepsuty.docx", data)
    document_id = response.json()["id"]
    assert _drain() == 1
    with session_factory()() as db:
        document = _document(db, document_id)
        assert document.status == "failed_permanent"
        assert document.status_detail == "invalid_docx"


def test_long_text_is_split_into_chunks(client: TestClient) -> None:
    _register(client, "pipe-long@example.com")
    paragraph = "A" * 900 + " slowo"
    data = ("\n\n".join([paragraph] * 6)).encode()
    response = _upload(client, "dlugi.txt", data)
    document_id = response.json()["id"]
    assert _drain() == 1
    with session_factory()() as db:
        chunks = _chunks(db, document_id)
        assert len(chunks) > 1
        assert all(len(chunk.text) <= 2000 for chunk in chunks)
        offsets = [(chunk.start_offset, chunk.end_offset) for chunk in chunks]
        assert offsets[0][0] == 0
        for (_, prev_end), (next_start, _) in itertools.pairwise(offsets):
            assert next_start >= prev_end


def test_reprocessing_replaces_chunks(client: TestClient) -> None:
    _register(client, "pipe-retry@example.com")
    response = _upload(client, "notatki.txt", b"Tresc dokumentu.")
    document_id = response.json()["id"]
    assert _drain() == 1
    factory = session_factory()
    with factory() as db:
        document = _document(db, document_id)
        document.status = "quarantined"
        db.add(
            Job(
                user_id=document.user_id,
                job_type="document.parse",
                payload={"document_id": str(document.id)},
                idempotency_key=f"parse-{document.id}-again",
            )
        )
        db.commit()
    assert _drain() == 1
    with factory() as db:
        assert len(_chunks(db, document_id)) == 1
        assert _document(db, document_id).status == "indexed"


def test_reindex_bumps_version_and_replaces_chunks(client: TestClient) -> None:
    _register(client, "pipe-reindex@example.com")
    response = _upload(client, "notatki.txt", b"Pierwsza wersja tekstu.")
    document_id = response.json()["id"]
    assert _drain() == 1
    reindexed = client.post(
        f"/api/v1/documents/{document_id}/reindex", headers=csrf_headers(client)
    )
    assert reindexed.status_code == 200, reindexed.text
    assert reindexed.json()["document_version"] == 2
    assert reindexed.json()["status"] == "quarantined"
    with session_factory()() as db:
        assert _chunks(db, document_id) == []
        job = db.scalar(select(Job).where(Job.idempotency_key == f"parse-{document_id}-v2"))
        assert job is not None
        assert job.status == "queued"
    assert _drain() == 1
    with session_factory()() as db:
        document = _document(db, document_id)
        assert document.status == "indexed"
        assert document.document_version == 2
        assert len(_chunks(db, document_id)) == 1


def test_reindex_rejected_while_job_active(client: TestClient) -> None:
    _register(client, "pipe-busy@example.com")
    response = _upload(client, "notatki.txt", b"Tresc.")
    document_id = response.json()["id"]
    busy = client.post(f"/api/v1/documents/{document_id}/reindex", headers=csrf_headers(client))
    assert busy.status_code == 409
    assert busy.json()["code"] == "document_busy"
    assert _drain() == 1
    again = client.post(f"/api/v1/documents/{document_id}/reindex", headers=csrf_headers(client))
    assert again.status_code == 200


def test_reindex_requires_ownership(client: TestClient) -> None:
    _register(client, "pipe-owner2@example.com")
    response = _upload(client, "wlasny.txt", b"Tresc.")
    document_id = response.json()["id"]
    _register(client, "pipe-intruder2@example.com")
    blocked = client.post(f"/api/v1/documents/{document_id}/reindex", headers=csrf_headers(client))
    assert blocked.status_code == 404


def _make_job_due(document_id: str) -> None:
    with session_factory()() as db:
        job = _job(db, document_id)
        job.run_after = datetime.now(UTC) - timedelta(seconds=1)
        db.commit()


def _simulate_dead_worker(document_id: str, attempts: int) -> None:
    """Job w `running` po zabitym workerze: stary updated_at, obciazone proby."""
    with session_factory()() as db:
        db.execute(
            text(
                "UPDATE jobs SET status = 'running', attempts = :attempts, "
                "run_after = now(), updated_at = now() - interval '2 hours' "
                "WHERE idempotency_key = :key"
            ),
            {"attempts": attempts, "key": f"parse-{document_id}"},
        )
        db.commit()


def test_stale_running_job_is_reaped_and_reprocessed(client: TestClient) -> None:
    _register(client, "pipe-reaper@example.com")
    response = _upload(client, "notatki.txt", b"Tresc po reap.")
    document_id = response.json()["id"]
    _simulate_dead_worker(document_id, attempts=1)
    assert _drain() == 1
    with session_factory()() as db:
        job = _job(db, document_id)
        assert job.status == "done"
        assert job.attempts == 2
        assert _document(db, document_id).status == "indexed"


def test_stale_running_job_at_cap_fails_permanently(client: TestClient) -> None:
    _register(client, "pipe-reapercap@example.com")
    response = _upload(client, "notatki.txt", b"Tresc.")
    document_id = response.json()["id"]
    _simulate_dead_worker(document_id, attempts=3)
    assert _drain() == 0
    with session_factory()() as db:
        job = _job(db, document_id)
        assert job.status == "failed_permanent"
        assert job.last_error == "worker_lost"
        document = _document(db, document_id)
        assert document.status == "failed_permanent"
        assert document.status_detail == "worker_lost"
        assert _chunks(db, document_id) == []


def test_worker_module_is_runnable_entrypoint() -> None:
    from atlas_api import worker

    assert callable(worker.main)


def test_post_parse_failure_uses_retry_budget(client: TestClient, monkeypatch) -> None:
    _register(client, "pipe-budget@example.com")
    response = _upload(client, "notatki.txt", b"Tresc do indeksu.")
    document_id = response.json()["id"]

    def boom(db, document, spans) -> None:
        raise RuntimeError("fts blew up")

    monkeypatch.setattr(documents_pipeline, "_replace_chunks", boom)

    assert _drain() == 1
    with session_factory()() as db:
        job = _job(db, document_id)
        assert job.status == "queued"
        assert job.attempts == 1
        assert "RuntimeError" in (job.last_error or "")
        assert _document(db, document_id).status == "failed_retryable"

    _make_job_due(document_id)
    assert _drain() == 1
    with session_factory()() as db:
        job = _job(db, document_id)
        assert job.status == "queued"
        assert job.attempts == 2

    _make_job_due(document_id)
    assert _drain() == 1
    with session_factory()() as db:
        job = _job(db, document_id)
        assert job.status == "failed_permanent"
        assert job.attempts == 3
        document = _document(db, document_id)
        assert document.status == "failed_permanent"
        assert _chunks(db, document_id) == []


def test_deleted_document_removes_parse_job(client: TestClient) -> None:
    _register(client, "pipe-del@example.com")
    response = _upload(client, "do-usuniecia.txt", b"Tresc.")
    document_id = response.json()["id"]
    assert (
        client.delete(f"/api/v1/documents/{document_id}", headers=csrf_headers(client)).status_code
        == 200
    )
    factory = session_factory()
    with factory() as db:
        job = db.scalar(select(Job).where(Job.idempotency_key == f"parse-{document_id}"))
        assert job is None
        assert _chunks(db, document_id) == []
    assert _drain() == 0
