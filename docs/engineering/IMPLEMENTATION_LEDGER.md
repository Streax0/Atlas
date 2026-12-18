# Implementation Ledger

Statusy: `NOT STARTED` · `IN PROGRESS` · `IMPLEMENTED` · `VERIFIED` (= DONE) · `BLOCKED` · `UNVERIFIED` · `DEFERRED`.
Dowód: komenda + data + wynik albo ścieżka do raportu/screenshotu.

| ID | Feature | Status | Dowód | Notatki |
|---|---|---|---|---|
| AT-BOOT-001 | Repo layout and lockfiles | IMPLEMENTED | 2026-12-18 `apps/web`, `apps/api`, `package-lock.json`, `requirements.txt`, README start steps | |
| AT-BOOT-002 | One-command start | IMPLEMENTED | 2026-12-18 `./scripts/start.sh`; `curl /health` 200; UI `:5173` 200 | Clean clone repeated at stage exit. |
| AT-BOOT-003 | Health and ready | IMPLEMENTED | 2026-12-18 stop PostgreSQL 19 → `/ready` 503; `/health` 200; restart → `/ready` 200 | |
| AT-BOOT-004 | CI script | IMPLEMENTED | 2026-12-18 `./scripts/ci.sh` → `ci.sh: green` | Remote Origin CI depends on a connected runner; local script is the recorded gate. |
| AT-BOOT-005 | Secrets hygiene | IMPLEMENTED | 2026-12-18 `scripts/secret-scan.sh` clean; `.env.example` names only; `.env` gitignored | |
| AT-BOOT-006 | Request-id logs | IMPLEMENTED | 2026-12-18 header `x-request-id` and JSON log `request_id` | |
| AT-DATA-001 | Ownership columns | IMPLEMENTED | 2026-12-18 migration test inspects `sessions.user_id` and `workspaces.user_id` NOT NULL | `login_throttles` is pre-auth, documented in DATA_MODEL. |
| AT-AUTH-001 | Register | IMPLEMENTED | 2026-12-18 pytest register success, duplicate email, Argon2 hash | |
| AT-AUTH-002 | Login | IMPLEMENTED | 2026-12-18 pytest cookie set; unknown email and bad password share the same message | |
| AT-AUTH-003 | Logout | IMPLEMENTED | 2026-12-18 old cookie after logout → `/me` 401 | |
| AT-AUTH-004 | Cookie flags | IMPLEMENTED | 2026-12-18 HttpOnly + SameSite=lax; Secure when `ATLAS_COOKIE_SECURE=true`; login issues a new session cookie | |
| AT-AUTH-005 | Login throttle | IMPLEMENTED | 2026-12-18 5 failures then correct password → 429; success resets; spoofed `X-Forwarded-For` does not bypass | |
| AT-UX-002 contrast | Contrast | IMPLEMENTED | 2026-12-18 text pairs 7.44–15.26; focus ring `#0b57d0` on `#f3efe6` = 5.57 | |
| AT-BOOT-002 timing | Health timing | IMPLEMENTED | 2026-12-18 20 local `/health` samples: p50 1.33 ms, p95 4.23 ms, max 22.98 ms | |
| AT-DATA-003 | Cross-user deny | IMPLEMENTED | 2026-12-18 user B GET user A workspace → 404, body has no A name | |
| AT-DATA-004 | Ignore client owner | IMPLEMENTED | 2026-12-18 PATCH with another `user_id` does not move ownership | |
| AT-UX-001 | Shell | IMPLEMENTED | 2026-12-18 browser workspace is not a metric dashboard | screenshots in media/stage1 |
| AT-UX-002 | Keyboard and labels | IMPLEMENTED | 2026-12-18 browser: labels, tab order, visible focus, desktop and 390px | axe automated scan not run |
| AT-UX-003 | Polish catalog | IMPLEMENTED | 2026-12-18 visible strings from `apps/web/src/locales/pl.ts` | |
| AT-UX-004 | State matrix | IMPLEMENTED | 2026-12-18 `UX_STATE_MATRIX.md` Stage 1 rows filled | |
| AT-SEC-002 | CSRF and IDOR | IMPLEMENTED | 2026-12-18 mutation without CSRF → 403; isolation tests | |
| AT-SEC-001 | Threat model Stage 0 | IMPLEMENTED | 2026-12-18 `SECURITY_PRIVACY.md` | |
| AT-PLAN-STAGE0 | Stage 0 documents | IMPLEMENTED | 2026-12-18 plan ACCEPTED | |

## Self-critique Stage 1

What could fail in production: cookie `Secure` is off on local HTTP; HTTPS is required before a non-local deploy. Login throttle is per process database row, not a distributed limiter. Client types are not generated from OpenAPI yet. Remote CI may stay idle if no Origin CI app is connected. Screen-reader pass was not done. Dependency license scan was not run.
