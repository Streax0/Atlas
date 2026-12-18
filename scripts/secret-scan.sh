#!/usr/bin/env bash
# Fail if tracked files look like committed secrets. No network and no paid service.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -f .env ]]; then
  if git ls-files --error-unmatch .env >/dev/null 2>&1; then
    echo "secret-scan: .env is tracked" >&2
    exit 1
  fi
fi

python3 - << 'PY'
import re
import subprocess
import sys

files = subprocess.check_output(["git", "ls-files"], text=True).splitlines()
patterns = [
    re.compile(r"BEGIN (RSA |OPENSSH |EC )?PRIVATE KEY"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"xox[baprs]-"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
]
skip_suffix = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".woff", ".woff2", ".ico"}
hits = []
for path in files:
    if any(path.endswith(suf) for suf in skip_suffix):
        continue
    if path.endswith("package-lock.json"):
        continue
    try:
        text = open(path, encoding="utf-8").read()
    except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
        continue
    for pat in patterns:
        if pat.search(text):
            hits.append(f"{path}: {pat.pattern}")

example = open(".env.example", encoding="utf-8").read().splitlines()
for line in example:
    if not line.strip() or line.strip().startswith("#"):
        continue
    if "=" not in line:
        hits.append(f".env.example malformed: {line}")
        continue
    key, value = line.split("=", 1)
    if value.strip():
        hits.append(f".env.example has a value for {key}")

if hits:
    print("secret-scan failed:")
    print("\n".join(hits))
    sys.exit(1)
print("secret-scan: clean")
PY
