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
roots = [pathlib.Path("apps/api/atlas_api"), pathlib.Path("apps/web/src")]
hits = []
for root in roots:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix not in {".py", ".ts", ".tsx", ".css", ".html"}:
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
