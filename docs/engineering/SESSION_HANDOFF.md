# Session Handoff

- **Data / sesja:** 2026-12-25 — bug user-facing: rejestracja "nie udało się wykonać operacji" + odporność launchera
- **Etap i slice:** Stage 3 CLOSED (review PASS, tag `stage-3-done`, PR #1 merged do `main` `5b9980c`). Stage 4 Dokumenty: plan zatwierdzony, S4.1 `fdae362` (fundamenty+upload+UI) review PASS, S4.2+S4.3 `b5ad626` (pipeline parsingu, worker, FTS, reindex, lifecycle) — review oczekiwany.
- **Root cause buga rejestracji:** NIE kod — `scripts/start-atlas.ps1` nie uruchamiał Postgresa (żył w `Temp\opencode`, ginął przy restarcie/cleanupie). API padało, UI pokazywało generyczny błąd. Zweryfikowano: rejestracja przez API i proxy 5173 → 201.
- **Wymagania:** AT-AI-008 zostaje UNVERIFIED. AT-DOC-001/002/005/006/007/008/009 = IMPLEMENTED (czeka na verified review). AT-DOC-003/004/010/011/012/013 odroczone (L).
- **Poprawki (2026-12-25):** `start-atlas.ps1` sam zarządza Postgresem — binarki i `pgdata` w `%LOCALAPPDATA%\ATLAS` (migracja jednorazowa z `Temp\opencode`: stop pg_ctl → kopia, zachowane konto `layout-check`), initdb fallback, `createdb atlas` fallback, `pg_ctl stop` w finally tylko jeśli sami startowaliśmy; reuse już działających API/web/worker zamiast duplikatów; obcy proces na 5432 = jasny błąd. `AuthForm` pokazuje konkretny komunikat serwera (`email_taken`, `validation_error`, `internal_error`) albo `error.requestFailed` przy braku połączenia — wcześniej wszystko było generyczne.
- **Komendy i wyniki:**
  - `pytest` (PostgreSQL) → 90 passed (64 istniejące + 8 upload + 18 pipeline)
  - ruff/mypy czyste (30 plików); web lint/typecheck/build/prettier zielone
  - alembic downgrade/upgrade 0007 OK; audit-forbidden i secret-scan clean
- **Błędy:** brak; znany flaky Windows deadlock w fixture TRUNCATE z Etapu 3 może się powtórzyć.
- **Commit / hash:** `fdae362` (S4.1), `b5ad626` (S4.2+S4.3), `55253e3` (Windows launcher), `c9f0103` + `3635ea0` (review fixes: retry budget, reaper, worker w launcherach), HEAD (fix launchera Postgres + komunikaty AuthForm) na `cursor/stage-4-documents`; docs commit `512ba89` + aktualizacje po review.
- **Samokrytyka:** worker to pojedynczy proces — job `running` po crashu jest odbierany przez reaper po 15 min (attempt już policzony, cap → failed_permanent); `needs_review` dla PDF bez tekstu czeka na OCR (poza MVP); testy wołają `drain_jobs` w procesie testowym; reindex race → możliwy 500 zamiast 409 (LOW backlog).

## NEXT_PROMPT

```
Cel: Etap 4 Dokumenty na cursor/stage-4-documents — czeka na review `b5ad626` (+docs commit).
Zakres MVP: AT-DOC-001, 002, 005, 006, 007, 008, 009 — wdrożone.
Odroczone (L): OCR AT-DOC-003/013, PPTX/XLSX AT-DOC-004/010/011/012 — zgodnie z ADR-0009.
Query API do FTS dokumentów → Stage 5. Worker: `python -m atlas_api.worker` (osobny proces).
```
