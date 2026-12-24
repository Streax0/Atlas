# Session Handoff

- **Data / sesja:** 2026-12-24 Etap 4 — plan do zatwierdzenia
- **Etap i slice:** Stage 3 CLOSED: review PASS, tag `stage-3-done`, PR #1 merged do `main` (merge `5b9980c`). Stage 4 (Dokumenty) plan presented, awaiting approval. Stage 4 is not started.
- **Wymagania:** AT-AI-008 zostaje UNVERIFIED. AT-AI-004 i AT-AI-009 zostają odłożone.
- **Poprawki:** Edytor nie ma niebieskiej ramki. Powierzchnia pisania idzie za treścią, a fokus zostawia cienki pasek po lewej. Przyciski bloku są ikonami. Podgląd propozycji jest opisany jako tekst do wysłania i może pokazać źródło formuły oraz kodu. Akceptacja zostawia formułę, kod, odnośnik, listy, cytaty i separatory; zwykłe akapity i nagłówki bez zmian zachowują typ i formatowanie. Żądania AI domykają się na każdej ścieżce, anulowanie jest trwałe, a koszt leci do ledgera przy każdej odpowiedzi providera. Przy ustawionym limicie drugie równoległe żądanie dostaje 429, dopóki pierwsze trwa.
- **Komendy i wyniki:**
  - `./scripts/ci.sh` → `ci.sh: green`, 52 passed
  - `pytest` (PostgreSQL) → 64 passed; ruff/mypy zielone; web lint/typecheck/build zielone
  - Browser: desktop 1280 i 390px, zgoda wyłączona
  - Screenshots: `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stages-1-3-polish/`
- **Błędy:** live OpenAI was not called. No API key was requested or used. Testy AI na Windowsie potrafią mieć deadlocki przy TRUNCATE w fixture — przepadły raz, przy powtórce 64/64 zielone.
- **Commit / hash:** Stage 3 head `c062b09` + docs `53a7e6b`; merge `5b9980c` na `main`. Stage 4 branch `cursor/stage-4-documents` od `main`.
- **Samokrytyka:** bloki strukturalne pasujące do tekstu propozycji wracają na swoje miejsce, a niepasujące trafiają na koniec dokumentu — treść zostaje, ale kolejność może się zmienić.

## NEXT_PROMPT

```
Cel: Etap 4 Dokumenty na cursor/stage-4-documents — czeka na zatwierdzenie planu przez Orchestratora/użytkownika.
Zakres MVP: AT-DOC-001, 002, 005, 006, 007, 008, 009 (upload+walidacja, kwarantanna, parse PDF/DOCX/TXT/MD, chunki z proweniencją, FTS, delete czyści indeks).
Odroczone (L): OCR AT-DOC-003/013, PPTX/XLSX AT-DOC-004/010/011/012 — zgodnie z ADR-0009 i APPROVED_PLAN.
Pierwszy slice: S4.1 magazyn + upload + migracja 0007 (documents, chunks, jobs).
```
