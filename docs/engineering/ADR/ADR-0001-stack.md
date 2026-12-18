# ADR-0001: Application stack

- Status: ACCEPTED (user accepted the plan and proposed decisions on 2026-12-18)
- Date: 2026-12-18
- Context: Greenfield ATLAS. Master prompt names a modular monolith candidate: React + TypeScript, Python + FastAPI, PostgreSQL. This ADR checks that candidate against current official docs. It is not a user decision.
- Decision drivers: one-person maintenance, OpenAPI, typed UI, relational ownership, FTS in the same database, no microservices without a demonstrated reason, permissive licenses, exit path via export.

## Options (sources checked 2026-12-18)

1. **React + TypeScript + Vite / FastAPI / PostgreSQL / SQLAlchemy + Alembic** (proposed).
   - React 19.3 docs: https://react.dev/versions — latest documented 19.3; npm `react` 19.3.1. License MIT: https://github.com/facebook/react/blob/main/LICENSE
   - TypeScript docs: https://www.typescriptlang.org/docs/ — site states TypeScript 7.1 available. npm `typescript` 7.1.2, license Apache-2.0: https://www.npmjs.com/package/typescript. Announcement: https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/
   - Vite: https://vite.dev/ and https://vite.dev/releases — npm `vite` 8.4.4, MIT: https://github.com/vitejs/vite/blob/main/packages/vite/LICENSE.md
   - FastAPI: https://fastapi.tiangolo.com/ — OpenAPI-native. PyPI `fastapi` 0.168.3 (2026-12-17), MIT, Python >=3.11: https://pypi.org/project/fastapi/
   - SQLAlchemy 2.1.10 MIT: https://www.sqlalchemy.org/download.html and https://pypi.org/project/SQLAlchemy/
   - Alembic 1.20.1 MIT, supports downgrade: https://alembic.sqlalchemy.org/en/latest/ and https://pypi.org/project/alembic/
   - PostgreSQL 19.0 released 2026-11-19: https://www.postgresql.org/docs/release/19.0/ . License: https://www.postgresql.org/about/licence/ . FTS: https://www.postgresql.org/docs/current/textsearch.html
   - Node.js: production should use Active/Maintenance LTS. https://nodejs.org/en/about/previous-releases — v22 and v24 and v26 listed LTS on 2026-12-18. This VM has Node v22.24.0.
   - Python: https://www.python.org/downloads/ — 3.14 and 3.15 in bugfix; 3.12 in security. This VM has 3.12.3.

2. **Next.js full-stack TypeScript**. Rejected as the default: duplicates the Python document/OCR/FSRS worker story, and the pack candidate is FastAPI. Revisit only if the user rejects Python.

3. **Django + Django REST**. Viable Python alternative with built-in auth. Rejected as default because FastAPI matches the OpenAPI-first contract in `API_CONTRACTS.md` with less framework surface. Revisit if session/admin needs dominate.

## Decision (PROPOSED)

Modular monolith:

- `apps/web`: React 19.3 + TypeScript 7.1 + Vite 8.4
- `apps/api`: Python 3.12+ FastAPI, SQLAlchemy 2.1, Alembic
- PostgreSQL 19 for OLTP and FTS
- Pin exact versions in lockfiles at Stage 1 after install; re-check advisories then.

## Consequences

- Two languages. Shared contract is OpenAPI.
- Stage 1 needs a reachable PostgreSQL. The Stage 1 implementation VM installed PostgreSQL 19.0 on 2026-12-18 (PGDG). Docker remains optional.
- No microservices.

## Security/privacy impact

Server-side API owns authz. Browser never holds provider keys.

## Cost/operations impact

All proposed core pieces are free/open source for local dev. Hosting cost is DEC-001 and stays open for production.

## Revisit conditions

User rejects the candidate stack; a license or advisory blocks a pinned version; measured FTS or editor needs cannot be met.
