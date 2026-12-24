# Session Handoff

- **Data / sesja:** 2026-12-24 Etap 4 — slice'y zaimplementowane, czeka na review
- **Etap i slice:** Stage 3 CLOSED (review PASS, tag `stage-3-done`, PR #1 merged do `main` `5b9980c`). Stage 4 Dokumenty: plan zatwierdzony, S4.1 `fdae362` (fundamenty+upload+UI) review PASS, S4.2+S4.3 `b5ad626` (pipeline parsingu, worker, FTS, reindex, lifecycle) — review oczekiwany.
- **Wymagania:** AT-AI-008 zostaje UNVERIFIED. AT-DOC-001/002/005/006/007/008/009 = IMPLEMENTED (czeka na verified review). AT-DOC-003/004/010/011/012/013 odroczone (L).
- **Poprawki:** Stage 4 review-fixes z S4.1 wciągnięte: delete usuwa też job `document.parse` (wszystkie klucze idempotencji), upload czyta max+1 bajtów, `storage_dir` resolwowany absolutnie, UI ma confirm przed delete i przycisk "Przetwórz ponownie". Osierocone pliki storage przy błędach zapisu — do reconcile później.
- **Komendy i wyniki:**
  - `pytest` (PostgreSQL) → 90 passed (64 istniejące + 8 upload + 18 pipeline)
  - ruff/mypy czyste (30 plików); web lint/typecheck/build/prettier zielone
  - alembic downgrade/upgrade 0007 OK; audit-forbidden i secret-scan clean
- **Błędy:** brak; znany flaky Windows deadlock w fixture TRUNCATE z Etapu 3 może się powtórzyć.
- **Commit / hash:** `fdae362` (S4.1), `b5ad626` (S4.2+S4.3), `55253e3` (Windows launcher), `c9f0103` + HEAD (review fixes: retry budget, reaper, worker w launcherach) na `cursor/stage-4-documents`; docs commit `512ba89` + aktualizacje po review.
- **Samokrytyka:** worker to pojedynczy proces — job `running` po crashu jest odbierany przez reaper po 15 min (attempt już policzony, cap → failed_permanent); `needs_review` dla PDF bez tekstu czeka na OCR (poza MVP); testy wołają `drain_jobs` w procesie testowym; reindex race → możliwy 500 zamiast 409 (LOW backlog).

## NEXT_PROMPT

```
Cel: Etap 4 Dokumenty na cursor/stage-4-documents — czeka na review `b5ad626` (+docs commit).
Zakres MVP: AT-DOC-001, 002, 005, 006, 007, 008, 009 — wdrożone.
Odroczone (L): OCR AT-DOC-003/013, PPTX/XLSX AT-DOC-004/010/011/012 — zgodnie z ADR-0009.
Query API do FTS dokumentów → Stage 5. Worker: `python -m atlas_api.worker` (osobny proces).
```
