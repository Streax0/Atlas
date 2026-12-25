#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -f "$ROOT/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
fi

export DATABASE_URL="${DATABASE_URL:-postgresql+psycopg://atlas:atlas_dev_only@127.0.0.1:5432/atlas}"
export ATLAS_ENV="${ATLAS_ENV:-development}"
export ATLAS_COOKIE_SECURE="${ATLAS_COOKIE_SECURE:-false}"
export ATLAS_AI_KEY_SECRET="${ATLAS_AI_KEY_SECRET:-development-only-ai-key-secret}"

API_DIR="$ROOT/apps/api"
WEB_DIR="$ROOT/apps/web"
VENV="$API_DIR/.venv"

if [[ ! -x "$VENV/bin/python" ]]; then
  python3 -m venv "$VENV"
fi
"$VENV/bin/pip" install -q -r "$API_DIR/requirements.txt"

if [[ ! -d "$WEB_DIR/node_modules" ]]; then
  (cd "$WEB_DIR" && npm ci)
fi

if [[ -f "$API_DIR/alembic.ini" ]]; then
  (cd "$API_DIR" && DATABASE_URL="$DATABASE_URL" "$VENV/bin/alembic" upgrade head)
fi

cleanup() {
  if [[ -n "${API_PID:-}" ]]; then kill "$API_PID" 2>/dev/null || true; fi
  if [[ -n "${WEB_PID:-}" ]]; then kill "$WEB_PID" 2>/dev/null || true; fi
  if [[ -n "${WORKER_PID:-}" ]]; then kill "$WORKER_PID" 2>/dev/null || true; fi
}
trap cleanup EXIT INT TERM

(
  cd "$API_DIR"
  DATABASE_URL="$DATABASE_URL" ATLAS_ENV="$ATLAS_ENV" ATLAS_COOKIE_SECURE="$ATLAS_COOKIE_SECURE" \
    "$VENV/bin/uvicorn" atlas_api.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers
) &
API_PID=$!

(
  cd "$WEB_DIR"
  npm run dev
) &
WEB_PID=$!

(
  cd "$API_DIR"
  DATABASE_URL="$DATABASE_URL" ATLAS_ENV="$ATLAS_ENV" ATLAS_COOKIE_SECURE="$ATLAS_COOKIE_SECURE" \
    "$VENV/bin/python" -m atlas_api.worker
) &
WORKER_PID=$!

echo "ATLAS worker started"

echo "ATLAS API  http://127.0.0.1:8000/health"
echo "ATLAS UI   http://127.0.0.1:5173"

wait
