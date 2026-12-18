# Implementation Ledger

Statusy: `NOT STARTED` · `IN PROGRESS` · `IMPLEMENTED` · `VERIFIED` (= DONE) · `BLOCKED` · `UNVERIFIED` · `DEFERRED`.
Dowód: komenda + data + wynik albo ścieżka do raportu/screenshotu.

| ID | Feature | Status | Dowód | Notatki |
|---|---|---|---|---|
| AT-BOOT-001 | Repo layout and lockfiles | VERIFIED | 2026-12-18 tree has `apps/web`, `apps/api`, `apps/web/package-lock.json`, `apps/api/requirements.txt`, README start steps | `.grok/` and `docs/` are tracked. |
| AT-BOOT-002 | One-command start | VERIFIED | 2026-12-18 clean clone of `6aff24b` into `/tmp/atlas-clean-stage1`, then `./scripts/start.sh` → UI 200, `/health` 200, `/ready` 200; Uvicorn cwd was the clone and used `--no-proxy-headers` | The follow-up commit only records this result. |
| AT-BOOT-003 | Health and ready | VERIFIED | 2026-12-18 `sudo pg_ctlcluster 19 main stop` → `/ready` 503 `not_ready`; `/health` 200; cluster start → `/ready` 200 | Unit test uses an unreachable `DATABASE_URL`, not a stopped cluster. |
| AT-BOOT-004 | CI script | UNVERIFIED | 2026-12-18 `origin pr checks 1` → `No checks reported.`, exit 1. `checks_read` rollup `empty`, `runs: []`. | Local `./scripts/ci.sh` → `ci.sh: green`, 25 passed. That is not remote CI. Depot CLI: `missing API token`. No marketplace CI app was connected. |
| AT-BOOT-005 | Secrets hygiene | VERIFIED | 2026-12-18 `scripts/secret-scan.sh` → `secret-scan: clean`; `.env.example` names only; `.env` gitignored and absent | |
| AT-BOOT-006 | Request-id logs | VERIFIED | 2026-12-18 live `/health` body and `x-request-id`; pytest `test_request_log_contains_request_id` | |
| AT-DATA-001 | Ownership columns | VERIFIED | 2026-12-18 `test_migration_upgrade_and_rollback_on_empty_database` inspects `sessions.user_id` and `workspaces.user_id` NOT NULL; downgrade then upgrade | `login_throttles` and `csrf_challenges` are pre-auth, documented in DATA_MODEL. |
| AT-AUTH-001 | Register | VERIFIED | 2026-12-18 pytest register 201, duplicate email, Argon2 `$argon2`; live register 201 in review 4 | |
| AT-AUTH-002 | Login | VERIFIED | 2026-12-18 pytest sets session cookie; unknown email and bad password share one message; live UI shows `Nieprawidłowy e-mail lub hasło.` | |
| AT-AUTH-003 | Logout | VERIFIED | 2026-12-18 pytest and review 4: logout then old cookie `/me` → 401 | |
| AT-AUTH-004 | Cookie flags | VERIFIED | 2026-12-18 live `HttpOnly; SameSite=lax`; production forces `Secure`; login replay of the previous cookie → 401 | Local HTTP cookie is not `Secure`. |
| AT-AUTH-005 | Login throttle | VERIFIED | 2026-12-18 review 4: 5 failures with rotating `X-Forwarded-For`, then correct password → 429; throttle row `ip=127.0.0.1` | Start command uses `uvicorn --no-proxy-headers`. |
| AT-UX-002 contrast | Contrast | VERIFIED | 2026-12-18 text pairs 7.44–15.26; focus ring `#0b57d0` on `#f3efe6` = 5.57 | |
| AT-BOOT-002 timing | Health timing | VERIFIED | 2026-12-18 20 local `/health` samples: p50 1.33 ms, p95 4.23 ms, max 22.98 ms | |
| AT-DATA-003 | Cross-user deny | VERIFIED | 2026-12-18 review 4: user B GET and PATCH user A workspace → 404; body has neither A id nor A name | |
| AT-DATA-004 | Ignore client owner | VERIFIED | 2026-12-18 `test_body_user_id_does_not_change_owner` | |
| AT-UX-001 | Shell | VERIFIED | 2026-12-18 browser workspace shows empty state and rename, not a metric dashboard | `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/workspace-desktop.png` |
| AT-UX-002 | Keyboard and labels | VERIFIED | 2026-12-18 keyboard tab order and visible focus; labels on login/register/shell; axe-core 4.14.1 → 0 violations on desktop and 390px | Screen-reader speech is UNVERIFIED. Stage 11 still requires a full WCAG pass. |
| Screen reader | Orca pass | UNVERIFIED | 2026-12-18 Orca 46.1 debug log spoke only `Screen reader on.` and `window.` during the keyboard pass | AT-SPI later exposed login labels. Orca did not announce the views. |
| License scan | Dependency licenses | VERIFIED | 2026-12-18 lockfile: 180 npm packages, all with `license`. Venv: 44 Python distributions, all with license metadata. | `psycopg` and `psycopg-binary` are LGPL-3.0-only. `lightningcss` packages and `certifi` are MPL-2.0. |
| AT-UX-003 | Polish catalog | VERIFIED | 2026-12-18 live views `lang=pl`; visible strings from `apps/web/src/locales/pl.ts` | Default workspace name `Obszar roboczy` is stored by the API. |
| AT-UX-004 | State matrix | VERIFIED | 2026-12-18 `UX_STATE_MATRIX.md` Stage 1 rows filled; screenshots desktop and narrow | |
| AT-SEC-002 | CSRF and IDOR | VERIFIED | 2026-12-18 mutation without CSRF → 403; caller-chosen CSRF → 403; isolation tests | Later stages must add cases for each new resource. |
| AT-SEC-001 | Threat model Stage 0 | IMPLEMENTED | 2026-12-18 `SECURITY_PRIVACY.md`; plan accepted | Stage 0 document. |
| AT-PLAN-STAGE0 | Stage 0 documents | VERIFIED | 2026-12-18 plan ACCEPTED | |

Independent review 5 passed on `0ae0e2d`: `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/internal/stage1-independent-review-5.md`. No critical or high finding open. Stage 1 stays open while remote CI is UNVERIFIED.

## Self-critique Stage 1

What could fail in production: cookie `Secure` is off on local HTTP; HTTPS is required before a non-local deploy. Login throttle is a database row keyed by email and direct client IP, not a distributed limiter. `GET /api/v1/auth/csrf` stores challenges until expiry, with no sweeper. Client types are not generated from OpenAPI. The `/ready` unit test does not stop PostgreSQL; the live cluster stop/start did. The forwarded-header throttle test uses TestClient; the live Uvicorn check is the bypass evidence. Orca did not speak the Stage 1 views. `psycopg` is LGPL-3.0-only. Remote CI has no check run.

Checked: auth, CSRF, session revocation, throttle with spoofed forwarded IP, two-user isolation, migrations, secret scan, forbidden-marker audit, Polish UI, keyboard and axe on Stage 1 views, local license inventory.
Not checked: remote CI result, successful screen-reader speech, Stage 2 features.
