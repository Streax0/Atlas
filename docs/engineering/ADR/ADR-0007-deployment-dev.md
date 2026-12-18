# ADR-0007: Development runtime and production hosting

- Status: ACCEPTED (user accepted the plan and proposed decisions on 2026-12-18)
- Date: 2026-12-18
- Context: DEC-001. Production hosting waits for budget. Stage 1 needs a local/dev runtime. This VM has no Docker and no `psql`.
- Decision drivers: one-command start after Stage 1, no production credentials on the build VM, no deploy without user consent.

## Options (sources checked 2026-12-18)

1. **Dev: local API + Vite + PostgreSQL. Prefer Docker Compose when Docker exists; otherwise a local Postgres install** (proposed).
   - Node LTS policy: https://nodejs.org/en/about/previous-releases
   - PostgreSQL 19: https://www.postgresql.org/docs/release/19.0/
   - Pack default: “na dev: lokalnie w Dockerze”.

2. **Dev on the user’s Windows machine `new-game`**. Rejected as the primary build host (personal desktop, Windows vs bash tooling). Optional later for the user to run the app.

3. **Managed PaaS from day one**. Rejected: account + cost + DEC-001 still open. Stage 11 only, with consent.

## Decision (PROPOSED)

- Implementation host: isolated cloud VM, new repository, after the user accepts this plan. Not this Stage 0 Markdown tree as the long-term app home unless the coordinator says so.
- Dev processes: Postgres, API, worker (from Stage 4), Vite.
- Production hosting: **undecided**. Options remain self-host / VPS / managed.
- One documented start command after Stage 1, recorded in `AGENTS.md` only after it has actually been run.
- Stage 1 prerequisite: install or provide PostgreSQL in the implementation environment. Docker is preferred, not present. Stage 1 installed local PostgreSQL 19.0 when Docker was absent.

## Consequences

Stage 1 cannot honestly claim “clean clone → one command” until Postgres is available.

## Security/privacy impact

Dev uses no production keys. `.env` never committed.

## Cost/operations impact

Local dev has no hosting bill. Production cost unknown until the user chooses.

## Revisit conditions

User names a host; Docker remains unavailable and local Postgres cannot be installed.
