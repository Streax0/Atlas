import hashlib
import io
import zipfile

from fastapi.testclient import TestClient
from sqlalchemy import select

from atlas_api import storage
from atlas_api.db import session_factory
from atlas_api.models import Document, Job
from tests.conftest import csrf_headers

PASSWORD = "correct-horse-1"


def _register(client: TestClient, email: str) -> None:
    client.cookies.clear()
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": PASSWORD},
        headers=csrf_headers(client),
    )
    assert response.status_code == 201


def _upload(client: TestClient, filename: str, data: bytes, *, csrf: bool = True):
    headers = csrf_headers(client) if csrf else {}
    return client.post(
        "/api/v1/documents",
        files={"file": (filename, io.BytesIO(data))},
        headers=headers,
    )


def _docx_bytes() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("word/document.xml", "<document/>")
    return buffer.getvalue()


def test_upload_text_document_is_queued(client: TestClient) -> None:
    _register(client, "docs-text@example.com")
    data = b"Pierwszy akapit.\n\nDrugi akapit."
    response = _upload(client, "notatki.txt", data)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "quarantined"
    assert body["mime_type"] == "text/plain"
    assert body["size_bytes"] == len(data)
    assert body["sha256"] == hashlib.sha256(data).hexdigest()
    factory = session_factory()
    with factory() as db:
        document = db.get(Document, body["id"])
        assert document is not None
        key = document.storage_key
        job = db.scalar(select(Job).where(Job.idempotency_key == f"parse-{body['id']}"))
        assert job is not None
        assert job.job_type == "document.parse"
        assert job.status == "queued"
    assert storage.exists(key)
    detail = client.get(f"/api/v1/documents/{body['id']}")
    assert detail.status_code == 200
    assert detail.json()["extracted_text"] is None
    listed = client.get("/api/v1/documents")
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [body["id"]]
    download = client.get(f"/api/v1/documents/{body['id']}/download")
    assert download.status_code == 200
    assert download.content == data
    assert download.headers["content-type"].startswith("text/plain")


def test_upload_pdf_and_docx_accepted(client: TestClient) -> None:
    _register(client, "docs-binary@example.com")
    pdf = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
    response = _upload(client, "skan.pdf", pdf)
    assert response.status_code == 201, response.text
    assert response.json()["mime_type"] == "application/pdf"
    response = _upload(client, "dokument.docx", _docx_bytes())
    assert response.status_code == 201, response.text
    assert response.json()["mime_type"].endswith("wordprocessingml.document")
    markdown = _upload(client, "notatki.md", b"# Tytul\n\nTresc.")
    assert markdown.status_code == 201, markdown.text
    assert markdown.json()["mime_type"] == "text/markdown"


def test_mime_spoofing_is_rejected(client: TestClient) -> None:
    _register(client, "docs-spoof@example.com")
    response = _upload(client, "podrobiony.pdf", b"To jest zwykly tekst, nie PDF.")
    assert response.status_code == 422
    response = _upload(client, "plik.txt", b"%PDF-1.4\n%%EOF")
    assert response.status_code == 422
    response = _upload(client, "archiwum.zip", b"PK\x03\x04not-a-docx")
    assert response.status_code == 422


def test_empty_unsupported_and_binary_files_rejected(client: TestClient) -> None:
    _register(client, "docs-bad@example.com")
    assert _upload(client, "pusty.txt", b"").status_code == 422
    assert _upload(client, "program.exe", b"MZ\x90\x00").status_code == 422
    assert _upload(client, "dane.txt", b"tekst\x00binarny").status_code == 422
    assert _upload(client, "bez_extensji", b"tekst").status_code == 422


def test_oversize_upload_rejected(client: TestClient) -> None:
    _register(client, "docs-big@example.com")
    data = b"a" * (1024 * 1024 + 64)
    response = _upload(client, "duzy.txt", data)
    assert response.status_code == 413
    assert response.json()["code"] == "payload_too_large"


def test_other_user_cannot_read_or_delete(client: TestClient) -> None:
    _register(client, "docs-owner@example.com")
    response = _upload(client, "wlasny.txt", b"Tajny tekst.")
    assert response.status_code == 201
    document_id = response.json()["id"]
    _register(client, "docs-intruder@example.com")
    assert client.get(f"/api/v1/documents/{document_id}").status_code == 404
    assert client.get(f"/api/v1/documents/{document_id}/download").status_code == 404
    assert (
        client.delete(f"/api/v1/documents/{document_id}", headers=csrf_headers(client)).status_code
        == 404
    )
    listed = client.get("/api/v1/documents")
    assert listed.status_code == 200
    assert listed.json() == []


def test_delete_removes_row_and_stored_object(client: TestClient) -> None:
    _register(client, "docs-delete@example.com")
    response = _upload(client, "do-usuniecia.txt", b"Tresc do usuniecia.")
    assert response.status_code == 201
    document_id = response.json()["id"]
    factory = session_factory()
    with factory() as db:
        document = db.get(Document, document_id)
        assert document is not None
        key = document.storage_key
    assert storage.exists(key)
    deleted = client.delete(f"/api/v1/documents/{document_id}", headers=csrf_headers(client))
    assert deleted.status_code == 200
    assert client.get(f"/api/v1/documents/{document_id}").status_code == 404
    assert client.get("/api/v1/documents").json() == []
    assert not storage.exists(key)


def test_upload_requires_session_and_csrf(client: TestClient) -> None:
    client.cookies.clear()
    assert _upload(client, "x.txt", b"tekst", csrf=False).status_code == 401
    _register(client, "docs-auth@example.com")
    assert _upload(client, "x.txt", b"tekst", csrf=False).status_code == 403
    assert client.get("/api/v1/documents").status_code == 200
