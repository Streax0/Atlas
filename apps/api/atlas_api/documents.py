from __future__ import annotations

import uuid
from typing import Any

ALLOWED_NODES = {
    "doc",
    "paragraph",
    "heading",
    "bulletList",
    "orderedList",
    "listItem",
    "blockquote",
    "codeBlock",
    "blockMath",
    "inlineMath",
    "hardBreak",
    "text",
    "pageLink",
    "horizontalRule",
}
ALLOWED_MARKS = {"bold", "italic", "strike", "code"}
MAX_NODES = 4000
MAX_TEXT = 200_000
MAX_LATEX = 4000


class DocumentError(ValueError):
    pass


def empty_document() -> dict[str, Any]:
    return {"type": "doc", "content": [{"type": "paragraph"}]}


def validate_document(raw: object) -> dict[str, Any]:
    if not isinstance(raw, dict) or raw.get("type") != "doc":
        raise DocumentError("Treść strony musi być dokumentem.")
    counter = {"nodes": 0, "text": 0}
    _walk(raw, counter, depth=0)
    return raw


def _walk(node: object, counter: dict[str, int], depth: int) -> None:
    if depth > 12:
        raise DocumentError("Dokument jest zbyt głęboki.")
    if not isinstance(node, dict):
        raise DocumentError("Węzeł dokumentu jest nieprawidłowy.")
    node_type = node.get("type")
    if node_type not in ALLOWED_NODES:
        raise DocumentError("Dokument zawiera niedozwolony element.")
    counter["nodes"] += 1
    if counter["nodes"] > MAX_NODES:
        raise DocumentError("Dokument ma zbyt wiele bloków.")
    if node_type == "text":
        text = node.get("text")
        if not isinstance(text, str):
            raise DocumentError("Tekst bloku jest nieprawidłowy.")
        counter["text"] += len(text)
        if counter["text"] > MAX_TEXT:
            raise DocumentError("Dokument jest za długi.")
    if node_type in {"blockMath", "inlineMath"}:
        latex = (
            (node.get("attrs") or {}).get("latex") if isinstance(node.get("attrs"), dict) else None
        )
        if not isinstance(latex, str) or not latex.strip() or len(latex) > MAX_LATEX:
            raise DocumentError("Formuła jest nieprawidłowa.")
    if node_type == "pageLink":
        attrs = node.get("attrs")
        if not isinstance(attrs, dict):
            raise DocumentError("Odnośnik do strony jest nieprawidłowy.")
        page_id = attrs.get("pageId")
        label = attrs.get("label")
        try:
            uuid.UUID(str(page_id))
        except ValueError as exc:
            raise DocumentError("Odnośnik do strony jest nieprawidłowy.") from exc
        if not isinstance(label, str) or not label.strip() or len(label) > 200:
            raise DocumentError("Odnośnik do strony jest nieprawidłowy.")
    marks = node.get("marks")
    if marks is not None:
        if not isinstance(marks, list):
            raise DocumentError("Oznaczenie tekstu jest nieprawidłowe.")
        for mark in marks:
            if not isinstance(mark, dict) or mark.get("type") not in ALLOWED_MARKS:
                raise DocumentError("Dokument zawiera niedozwolone oznaczenie.")
    content = node.get("content")
    if content is None:
        return
    if not isinstance(content, list):
        raise DocumentError("Zawartość bloku jest nieprawidłowa.")
    for child in content:
        _walk(child, counter, depth + 1)


def plain_text(document: dict[str, Any]) -> str:
    return _plain_text(document).strip()


def _plain_text(node: dict[str, Any]) -> str:
    node_type = node.get("type")
    text_value = node.get("text")
    if node_type == "text" and isinstance(text_value, str):
        return text_value
    if node_type in {"blockMath", "inlineMath"}:
        attrs = node.get("attrs")
        latex = attrs.get("latex") if isinstance(attrs, dict) else None
        if isinstance(latex, str):
            return latex
        return ""
    if node_type == "pageLink":
        attrs = node.get("attrs")
        label = attrs.get("label") if isinstance(attrs, dict) else None
        if isinstance(label, str):
            return label
        return ""
    if node_type == "hardBreak":
        return " "
    content = node.get("content")
    if not isinstance(content, list):
        return ""
    pieces = [_plain_text(child) for child in content if isinstance(child, dict)]
    if node_type in {"paragraph", "heading", "codeBlock"}:
        return "".join(pieces)
    return " ".join(piece for piece in pieces if piece)


def top_level_blocks(document: dict[str, Any]) -> list[dict[str, Any]]:
    content = document.get("content")
    if not isinstance(content, list):
        return []
    blocks: list[dict[str, Any]] = []
    for item in content:
        if isinstance(item, dict) and isinstance(item.get("type"), str):
            blocks.append(item)
    return blocks


def linked_page_ids(document: dict[str, Any]) -> list[uuid.UUID]:
    found: list[uuid.UUID] = []
    _collect_links(document, found)
    unique: list[uuid.UUID] = []
    seen: set[uuid.UUID] = set()
    for page_id in found:
        if page_id not in seen:
            seen.add(page_id)
            unique.append(page_id)
    return unique


def _collect_links(node: dict[str, Any], found: list[uuid.UUID]) -> None:
    if node.get("type") == "pageLink":
        attrs = node.get("attrs")
        if isinstance(attrs, dict):
            found.append(uuid.UUID(str(attrs.get("pageId"))))
    content = node.get("content")
    if isinstance(content, list):
        for child in content:
            if isinstance(child, dict):
                _collect_links(child, found)
