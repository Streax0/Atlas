# Stage 1 slice plan

ACCEPTED with the Stage 0 plan on 2026-12-18.

Autonomy: A1 — continue slice to slice inside Stage 1; stop at the Stage 1 boundary. Do not start Stage 2.

## Slice 1.1 — Repo, toolchain, health

Requirements: AT-BOOT-001, AT-BOOT-002, AT-BOOT-003, AT-BOOT-006

- Create repo only after plan acceptance (this Stage 0 run did not git init).
- Layout: `apps/web`, `apps/api`, `docs/`, `.grok/` kept tracked.
- Postgres must exist first (R-014).
- `/health`, `/ready`, request-id logs.
- One start command, written to `AGENTS.md` only after it ran.

## Slice 1.2 — Config, secrets, CI

Requirements: AT-BOOT-004, AT-BOOT-005, AT-SEC-002 (CI scans)

- `.env.example` names only.
- CI: format, lint, typecheck, test, build, secret scan.

## Slice 1.3 — Migrations and user table

Requirements: AT-DATA-001, AT-BOOT migrations from Stage 1 exit

- Alembic upgrade and downgrade on empty DB.

## Slice 1.4 — Auth and shell

Requirements: AT-AUTH-001…005, AT-UX-001, AT-UX-003, AT-UX-004, AT-UX-002 for auth and shell views

- Register, login, logout, cookie flags, throttle.
- Polish strings from catalogs.
- Browser check desktop + narrow.

## Slice 1.5 — Isolation proof

Requirements: AT-DATA-003, AT-DATA-004

- Two users in tests.
- Protected stub resource is enough if workspace is Stage 2; still prove owner filter.

Stage 1 exit also needs: clean clone start, two-user isolation, CI green, secret scanning, PL i18n on a sample view.
