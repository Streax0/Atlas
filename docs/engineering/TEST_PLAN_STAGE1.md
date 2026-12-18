# Test Plan — Stage 1

- Requirement IDs: AT-BOOT-001…006, AT-AUTH-001…005, AT-DATA-001, AT-DATA-003, AT-DATA-004, AT-UX-001, AT-UX-002, AT-UX-003, AT-UX-004, AT-SEC-002
- Risks: R-005, R-011, R-014

## Concrete tests

| Test ID | Requirement | Check |
|---|---|---|
| T-BOOT-001 | AT-BOOT-001 | tree has `apps/web`, `apps/api`, lockfiles |
| T-BOOT-002 | AT-BOOT-002 | one start command; `GET /health` → 200 |
| T-BOOT-003 | AT-BOOT-003 | stop DB; `GET /ready` fails |
| T-BOOT-004 | AT-BOOT-004 | CI config runs format, lint, typecheck, tests, build |
| T-BOOT-005 | AT-BOOT-005 | `.env.example` has no secret values; secret scan job exists |
| T-BOOT-006 | AT-BOOT-006 | response/log contains `request_id` |
| T-AUTH-001 | AT-AUTH-001 | register success and duplicate email error |
| T-AUTH-002 | AT-AUTH-002 | login sets cookie; bad password generic error |
| T-AUTH-003 | AT-AUTH-003 | after logout, protected route rejects old cookie |
| T-AUTH-004 | AT-AUTH-004 | Set-Cookie has HttpOnly and SameSite |
| T-AUTH-005 | AT-AUTH-005 | repeated bad logins throttle |
| T-DATA-001 | AT-DATA-001 | migration inspection: owned tables have `user_id` |
| T-DATA-003 | AT-DATA-003 | user B cannot read user A resource |
| T-DATA-004 | AT-DATA-004 | body `user_id` ignored |
| T-UX-001 | AT-UX-001 | shell uses shared components; home is workspace stub, not a metric dashboard |
| T-UX-002 | AT-UX-002 | keyboard and labels on login/register/shell |
| T-UX-003 | AT-UX-003 | visible strings from `pl` catalog |
| T-UX-004 | AT-UX-004 | Stage 1 matrix rows filled |
| T-SEC-002 | AT-SEC-002 | CSRF mutation without token fails |

## Accessibility / security / performance

Keyboard login, visible focus, labels. `/health` local timing recorded.

## Test data and cleanup

Create `user_a` and `user_b` in the test DB. Truncate after the suite.

## Commands and evidence

Recorded 2026-12-18 on the Stage 1 VM.

- `./scripts/start.sh` then `curl /health` → 200 with `request_id`; `curl /ready` → 200
- stop PostgreSQL → `/ready` 503; `/health` 200
- `cd apps/api && pytest -q` → 21 passed
- migration test upgrades and downgrades `atlas_migrate`
- `./scripts/ci.sh` → `ci.sh: green`
- browser: login, register, validation, workspace, logout, desktop and 390px
