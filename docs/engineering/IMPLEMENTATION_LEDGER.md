# Implementation Ledger

Statusy: `NOT STARTED` · `IN PROGRESS` · `IMPLEMENTED` · `VERIFIED` (= DONE) · `BLOCKED` · `UNVERIFIED` · `DEFERRED`.
Dowód: komenda + data + wynik albo ścieżka do raportu/screenshotu.

| ID | Feature | Status | Dowód | Notatki |
|---|---|---|---|---|
| AT-BOOT-001 | Repo layout and lockfiles | IMPLEMENTED | 2026-12-18 tree has `apps/web`, `apps/api`, `apps/web/package-lock.json`, `apps/api/requirements.txt` | Commit follows this slice. |
| AT-BOOT-002 | One-command start | IMPLEMENTED | 2026-12-18 `./scripts/start.sh` then `curl /health` → 200 and UI `:5173` → 200 | Clean clone still to repeat at stage exit. |
| AT-BOOT-003 | Health and ready | IMPLEMENTED | 2026-12-18 stop PG19 → `GET /ready` 503 `not_ready`; `GET /health` 200; restart → `/ready` 200 | |
| AT-BOOT-006 | Request-id logs | IMPLEMENTED | 2026-12-18 response header `x-request-id` and JSON log line with `request_id` | pytest `test_request_log_contains_request_id` passed. |
| AT-SEC-001 | Threat model Stage 0 | IMPLEMENTED | 2026-12-18 `SECURITY_PRIVACY.md` written | Not VERIFIED: independent review pending; no runtime tests. |
| AT-PLAN-STAGE0 | Stage 0 documents | IMPLEMENTED | 2026-12-18 files listed in STAGE0_CHECKLIST | Stage 0 exit still open: user has not accepted APPROVED_PLAN. |
