#!/usr/bin/env bash
# Mechanical gap audit for non-test application code.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
python3 - << 'PY'
import pathlib
import re
import sys

pattern = re.compile(r"TODO|FIXME|XXX|stub|placeholder|lorem|not implemented|mock", re.I)
roots = [
    pathlib.Path("apps/api/atlas_api"),
    pathlib.Path("apps/api/alembic"),
    pathlib.Path("apps/web/src"),
    pathlib.Path("apps/web/index.html"),
    pathlib.Path("scripts"),
]
hits = []
files = []
for root in roots:
    if root.is_file():
        files.append(root)
    elif root.is_dir():
        files.extend(path for path in root.rglob("*") if path.is_file())
for path in files:
    if path.name == "audit-forbidden.sh":
        continue
    if path.suffix not in {".py", ".ts", ".tsx", ".css", ".html", ".sh", ".svg"}:
        continue
    text = path.read_text(encoding="utf-8")
    for i, line in enumerate(text.splitlines(), 1):
        if pattern.search(line):
            hits.append(f"{path}:{i}:{line.strip()}")
if hits:
    print("forbidden markers in non-test code:")
    print("\n".join(hits))
    sys.exit(1)
print("audit-forbidden: clean")
PY
