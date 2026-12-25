from __future__ import annotations

import zipfile
from io import BytesIO

EXTENSION_MIME = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
    ".md": "text/markdown",
    ".markdown": "text/markdown",
}


class FileTypeError(ValueError):
    pass


def sniff(data: bytes) -> str:
    """Return the canonical kind: pdf, docx, or text."""
    if data.startswith(b"%PDF-"):
        return "pdf"
    if data.startswith(b"PK\x03\x04"):
        if _is_docx(data):
            return "docx"
        raise FileTypeError("Plik ZIP nie jest dokumentem DOCX.")
    if _looks_binary(data):
        raise FileTypeError("Plik nie jest obsługiwanym dokumentem.")
    return "text"


def mime_for(kind: str) -> str:
    return {
        "pdf": "application/pdf",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text": "text/plain",
    }[kind]


def validate(filename: str, data: bytes) -> tuple[str, str]:
    """Sniff content and check the extension agrees. Returns (kind, mime)."""
    kind = sniff(data)
    extension = _extension(filename)
    expected_mimes = {mime_for(kind)}
    if kind == "text":
        expected_mimes = {"text/plain", "text/markdown"}
    if extension not in EXTENSION_MIME:
        raise FileTypeError("Rozszerzenie pliku nie jest obsługiwane.")
    if EXTENSION_MIME[extension] not in expected_mimes:
        raise FileTypeError("Rozszerzenie nie zgadza się z zawartością pliku.")
    return kind, EXTENSION_MIME[extension]


def _extension(filename: str) -> str:
    lowered = filename.lower()
    dot = lowered.rfind(".")
    if dot < 0:
        return ""
    return lowered[dot:]


def _is_docx(data: bytes) -> bool:
    try:
        with zipfile.ZipFile(BytesIO(data)) as archive:
            names = set(archive.namelist())
    except zipfile.BadZipFile:
        return False
    return "word/document.xml" in names and "[Content_Types].xml" in names


def _looks_binary(data: bytes) -> bool:
    if not data:
        return True
    sample = data[:8192]
    if b"\x00" in sample:
        return True
    try:
        sample.decode("utf-8")
    except UnicodeDecodeError:
        return True
    return False
