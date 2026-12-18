# ATLAS

Personal learning workspace. Stage 1 is the foundation: local start, health checks, sessions, and Polish UI.

## Requirements

- Node.js 22
- Python 3.12
- PostgreSQL 19 reachable at `DATABASE_URL`

## Start

From the repository root, with PostgreSQL running:

```bash
./scripts/start.sh
```

- UI: http://127.0.0.1:5173
- Liveness: http://127.0.0.1:8000/health
- Readiness: http://127.0.0.1:8000/ready

Copy `.env.example` to `.env` and fill names only when the local defaults in `scripts/start.sh` do not match the machine. Do not commit `.env`.

## Checks

```bash
./scripts/ci.sh
```
