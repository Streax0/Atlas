#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

export DATABASE_URL="${DATABASE_URL:-postgresql+psycopg://atlas:atlas_dev_only@127.0.0.1:5432/atlas_test}"
export ATLAS_ENV="${ATLAS_ENV:-test}"

API="$ROOT/apps/api"
WEB="$ROOT/apps/web"

if [[ ! -x "$API/.venv/bin/python" ]]; then
  python3 -m venv "$API/.venv"
fi
"$API/.venv/bin/pip" install -q -r "$API/requirements.txt"

(cd "$API" && .venv/bin/ruff format --check atlas_api tests)
(cd "$API" && .venv/bin/ruff check atlas_api tests)
(cd "$API" && DATABASE_URL="$DATABASE_URL" .venv/bin/mypy atlas_api)
(cd "$API" && DATABASE_URL="$DATABASE_URL" .venv/bin/pytest -q)

if [[ ! -d "$WEB/node_modules" ]]; then
  (cd "$WEB" && npm ci)
fi
(cd "$WEB" && npm run format && npm run lint && npm run typecheck && npm run build)

bash "$ROOT/scripts/secret-scan.sh"
bash "$ROOT/scripts/audit-forbidden.sh"
echo "ci.sh: green"
