from __future__ import annotations

import logging
import re
from contextlib import suppress
from dataclasses import dataclass, field
from io import BytesIO

logger = logging.getLogger("atlas.parsers")

PARSER_VERSION = "1"

_MAX_SECTION_CHARS = 500
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")


class ParseError(Exception):
    """Permanent parse failure. `detail` is a stable machine-readable code."""

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


@dataclass(frozen=True)
class ParsedBlock:
    text: str
    page_number: int | None = None
    section: str | None = None


@dataclass
class ParsedDocument:
    blocks: list[ParsedBlock] = field(default_factory=list)
    page_count: int | None = None


def kind_for_mime(mime_type: str) -> str:
    if mime_type == "application/pdf":
        return "pdf"
    if mime_type.endswith("wordprocessingml.document"):
        return "docx"
    return "text"


def parse(data: bytes, kind: str, mime_type: str) -> ParsedDocument:
    if kind == "pdf":
        return _parse_pdf(data)
    if kind == "docx":
        return _parse_docx(data)
    return _parse_text(data, markdown=mime_type == "text/markdown")


def _clean_text(text: str) -> str:
    return " ".join(text.split())


def _parse_pdf(data: bytes) -> ParsedDocument:
    from pypdf import PdfReader

    try:
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted:
            unlocked = 0
            with suppress(Exception):
                unlocked = reader.decrypt("")
            if not unlocked:
                raise ParseError("password_protected")
        page_count = len(reader.pages)
        blocks: list[ParsedBlock] = []
        for index, page in enumerate(reader.pages, start=1):
            raw = ""
            with suppress(Exception):
                raw = page.extract_text() or ""
            cleaned = _clean_text(raw)
            if cleaned:
                blocks.append(ParsedBlock(text=cleaned, page_number=index))
    except ParseError:
        raise
    except Exception as exc:
        logger.exception("pdf_parse_failed")
        raise ParseError("invalid_pdf") from exc
    return ParsedDocument(blocks=blocks, page_count=page_count)


def _parse_docx(data: bytes) -> ParsedDocument:
    from docx import Document as DocxDocument
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    try:
        document = DocxDocument(BytesIO(data))
    except Exception as exc:
        logger.exception("docx_parse_failed")
        raise ParseError("invalid_docx") from exc
    blocks: list[ParsedBlock] = []
    section: str | None = None
    for child in document.element.body.iterchildren():
        if child.tag == qn("w:p"):
            paragraph = Paragraph(child, document)
            text = _clean_text(paragraph.text)
            if not text:
                continue
            style_name = paragraph.style.name if paragraph.style is not None else ""
            if style_name.startswith("Heading") or style_name == "Title":
                section = text[:_MAX_SECTION_CHARS]
                blocks.append(ParsedBlock(text=text, section=section))
            else:
                blocks.append(ParsedBlock(text=text, section=section))
        elif child.tag == qn("w:tbl"):
            table = Table(child, document)
            for row in table.rows:
                cells = [_clean_text(cell.text) for cell in row.cells]
                line = " | ".join(cell for cell in cells if cell)
                if line:
                    blocks.append(ParsedBlock(text=line, section=section))
    return ParsedDocument(blocks=blocks)


def _parse_text(data: bytes, *, markdown: bool) -> ParsedDocument:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ParseError("invalid_text") from exc
    blocks: list[ParsedBlock] = []
    section: str | None = None
    for paragraph in re.split(r"\n\s*\n", text):
        cleaned = _clean_text(paragraph)
        if not cleaned:
            continue
        if markdown:
            heading = _HEADING_RE.match(cleaned)
            if heading is not None:
                section = heading.group(2)[:_MAX_SECTION_CHARS]
                blocks.append(ParsedBlock(text=cleaned, section=section))
                continue
        blocks.append(ParsedBlock(text=cleaned, section=section))
    return ParsedDocument(blocks=blocks)
