# Session Handoff

- **Data / sesja:** 2026-12-18 polish przed Stage 4
- **Etap i slice:** Stage 3 on `cursor/stage-3-ai-0a08`. Review of `66f4053` passed with notes. Stage 3 is not closed.
- **Wymagania:** AT-AI-008 zostaje UNVERIFIED. AT-AI-004 i AT-AI-009 zostają odłożone.
- **Poprawki:** Edytor nie ma niebieskiej ramki. Powierzchnia pisania idzie za treścią, a fokus zostawia cienki pasek po lewej. Przyciski bloku są ikonami. Podgląd propozycji jest opisany jako tekst do wysłania i może pokazać źródło formuły oraz kodu. Akceptacja zostawia formułę, kod i odnośnik. Przy ustawionym limicie drugie równoległe żądanie dostaje 429, dopóki pierwsze trwa.
- **Komendy i wyniki:**
  - `./scripts/ci.sh` → `ci.sh: green`, 52 passed
  - Browser: desktop 1280 i 390px, zgoda wyłączona
  - Screenshots: `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stages-1-3-polish/`
- **Błędy:** live OpenAI was not called. No API key was requested or used.
- **Commit / hash:** polish commit jest HEAD gałęzi; sprawdź `git rev-parse HEAD`.
- **Samokrytyka:** akceptacja przebudowuje zwykłe akapity, więc pogrubienie w zwykłym akapicie może zniknąć. Bloki formuły, kodu i odnośnika zostają.

## NEXT_PROMPT

```
Cel: Świeży niezależny przegląd HEAD gałęzi cursor/stage-3-ai-0a08 w Streax0/Atlas po polishu wyglądu.
Nie taguj stage-3-done, nie scalaj PR 1 i nie zaczynaj Stage 4.
AT-AI-008 zostaje UNVERIFIED: nie proś o klucz i nie wysyłaj danych do OpenAI.
```
