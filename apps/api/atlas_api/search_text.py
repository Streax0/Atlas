from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

FORMULA_ERROR = "Nie udało się wyświetlić formuły."
_KATEX = Path(__file__).resolve().parents[2] / "web" / "node_modules" / "katex"


def display_text(document: dict[str, Any]) -> str:
    formulas = _collect_formulas(document)
    rendered = _formula_results(formulas)
    return " ".join(part for part in _parts(document, rendered) if part).strip()


def snippet_for(document: dict[str, Any], query: str, title: str) -> str:
    text = display_text(document)
    if not text:
        return title
    needle = query.strip().lower()
    haystack = text.lower()
    index = haystack.find(needle) if needle else -1
    if index < 0:
        return text[:180]
    start = max(0, index - 40)
    end = min(len(text), index + len(query.strip()) + 80)
    snippet = text[start:end].strip()
    if start > 0:
        snippet = "… " + snippet
    if end < len(text):
        snippet = snippet + " …"
    return snippet


def _collect_formulas(node: dict[str, Any]) -> list[str]:
    found: list[str] = []
    node_type = node.get("type")
    if node_type in {"blockMath", "inlineMath"}:
        attrs = node.get("attrs")
        latex = attrs.get("latex") if isinstance(attrs, dict) else None
        if isinstance(latex, str):
            found.append(latex)
    content = node.get("content")
    if isinstance(content, list):
        for child in content:
            if isinstance(child, dict):
                found.extend(_collect_formulas(child))
    return found


def _formula_results(formulas: list[str]) -> dict[str, str]:
    unique = list(dict.fromkeys(formulas))
    if not unique:
        return {}
    if not _KATEX.exists():
        return {latex: FORMULA_ERROR for latex in unique}
    script = (
        "const katex = require(process.argv[1]);"
        "const items = JSON.parse(process.argv[2]);"
        "const out = {};"
        "for (const latex of items) {"
        "  try {"
        "    out[latex] = katex.renderToString(latex, {throwOnError: true, strict: 'ignore', output: 'html'});"
        "  } catch (err) { out[latex] = null; }"
        "}"
        "process.stdout.write(JSON.stringify(out));"
    )
    try:
        completed = subprocess.run(
            ["node", "-e", script, str(_KATEX), json.dumps(unique)],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
        raw = json.loads(completed.stdout)
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return {latex: FORMULA_ERROR for latex in unique}
    results: dict[str, str] = {}
    for latex in unique:
        html = raw.get(latex) if isinstance(raw, dict) else None
        if isinstance(html, str):
            results[latex] = _visible_math(html) or latex
        else:
            results[latex] = FORMULA_ERROR
    return results


def _visible_math(html: str) -> str:
    text: list[str] = []
    skip = False
    for char in html:
        if char == "<":
            skip = True
            continue
        if char == ">":
            skip = False
            continue
        if not skip:
            text.append(char)
    return "".join(text).replace("&nbsp;", " ").strip()


def _parts(node: dict[str, Any], rendered: dict[str, str]) -> list[str]:
    node_type = node.get("type")
    if node_type == "text" and isinstance(node.get("text"), str):
        return [str(node["text"])]
    if node_type in {"blockMath", "inlineMath"}:
        attrs = node.get("attrs")
        latex = attrs.get("latex") if isinstance(attrs, dict) else None
        if isinstance(latex, str):
            return [rendered.get(latex, FORMULA_ERROR)]
        return [FORMULA_ERROR]
    if node_type == "codeBlock":
        return []
    if node_type == "pageLink":
        attrs = node.get("attrs")
        label = attrs.get("label") if isinstance(attrs, dict) else None
        return [label] if isinstance(label, str) else []
    if node_type == "hardBreak":
        return [" "]
    content = node.get("content")
    if not isinstance(content, list):
        return []
    parts: list[str] = []
    for child in content:
        if isinstance(child, dict):
            parts.extend(_parts(child, rendered))
    return parts
