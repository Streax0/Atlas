# Session Handoff

- **Data / sesja:** 2026-12-18 Stage 1 close-out
- **Etap i slice:** Stage 1 slices 1.1–1.5 done. Stop at the Stage 1 boundary.
- **Wymagania:** AT-BOOT-001…006, AT-AUTH-001…005, AT-DATA-001, AT-DATA-003, AT-DATA-004, AT-UX-001…004, AT-SEC-002. Evidence is in `IMPLEMENTATION_LEDGER.md`.
- **Pliki:** `apps/api`, `apps/web`, `scripts/`, CI workflows, engineering docs
- **Komendy i wyniki:**
  - `./scripts/ci.sh` → exit 0, `ci.sh: green`, 25 passed, `secret-scan: clean`, `audit-forbidden: clean`
  - live `./scripts/start.sh`: `/health` 200, `/ready` 200, UI `:5173` 200
  - clean clone of `6aff24b` at `/tmp/atlas-clean-stage1`, `./scripts/start.sh` → UI 200, `/health` 200, `/ready` 200
  - `sudo pg_ctlcluster 19 main stop` → `/ready` 503 `not_ready`, `/health` 200; start cluster → `/ready` 200
  - migration test upgrades and downgrades `atlas_migrate`
  - browser: login, register, validation, workspace, logout; desktop 1280 and narrow 390; Polish `lang=pl`
  - axe-core 4.14.1 on those views: 0 violations
  - independent review 4 on `8007ed6`: PASS, no critical or high finding
- **Błędy:** typescript-eslint does not support the TS 7 API; `tsc` 7.1.2 runs beside `@typescript/typescript6` 6.0.2. Screen reader was not available. Origin checks on PR #1 were empty, so remote CI is UNVERIFIED and `stage-1-done` is not tagged.
- **Commit / hash:** evidence commit `6aff24b`; this handoff commit follows it
- **Samokrytyka:** `/ready` unit test uses an unreachable URL; the live stop/start drill is the DB-outage evidence. CSRF challenges are not swept. Default workspace name is a server literal. TestClient does not exercise Uvicorn proxy headers; the live `--no-proxy-headers` check does. Screen-reader pass and license scan were not done.

## NEXT_PROMPT

```
Cel: Stop. Stage 1 is closed only if tag stage-1-done exists and every Stage 1 exit criterion has evidence.
Nie zaczynaj Etapu 2. Nie implementuj folderów, stron, edytora ani wyszukiwania.
Autonomia A1: granica etapu. LOOP: STOP.
Jeśli tagu nie ma, dokończ wyłącznie brakujący dowód Etapu 1 i nie osłabiaj testów.
Czekaj na nową instrukcję użytkownika przed Etapem 2.
```
