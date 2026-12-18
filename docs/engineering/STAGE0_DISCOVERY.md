# Stage 0 Discovery

Date: 2026-12-18. Evidence only. No application code.

## Pack integrity

Compared the extracted pack at `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/internal/atlas-pack/ATLAS_Grok_Build_Greenfield_v2.2/` with `SHA256SUMS.json`.

Command: Python SHA-256 of every path in the manifest.

Result: `ok=58 missing=0 mismatch=0 unknown=[]`. File count 59 (58 hashed files + `SHA256SUMS.json`).

Unknown files: none.

This Stage 0 tree is a copy of that pack. After Stage 0, Markdown under `docs/engineering/` is expected to differ from the start hashes. `SHA256SUMS.json` is kept as the start-state record, not as the post-plan hash.

## Environment (this cloud VM)

| Item | Value |
|---|---|
| Date (UTC) | 2026-12-18T12:15:17Z |
| OS | Linux cursor 6.12.120+ x86_64 |
| Node | v22.24.0 (official Node page, checked 2026-12-18: v22 is LTS) |
| npm / pnpm / yarn | 10.9.9 / 10.33.4 / 1.22.22 |
| Python | 3.12.3 (python.org, checked 2026-12-18: 3.12 is security-fix status, EOL 2028-10) |
| pip | 24.0 |
| uv / poetry / pipx / ruff | absent |
| git | 2.43.0 |
| Docker | **absent** |
| psql / PostgreSQL | **absent** |
| Browser | Google Chrome 157.0.8103.50 |
| `grok` | **absent** — not in PATH |
| `grok inspect` | **cannot run** — Grok CLI is not installed |
| App repo | does not exist; git init was forbidden for this Stage 0 run |

Grok rules and skills were read explicitly from `.grok/rules/*.md` and the Stage 0 skills. Auto-load was not assumed.

## Stage 0 constraints observed

- Markdown only.
- No application dependencies installed.
- No repository created, no `git init`.
- No accounts, no paid services, no data sent to external AI providers.
