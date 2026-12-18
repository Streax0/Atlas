---
name: atlas-deep-implementation
description: Zaimplementuj kompletny vertical slice — migracja, domena, API, UI, błędy, testy i dokumentacja, bez atrap produkcyjnych.
when-to-use: Implementacja jakiegokolwiek wymagania AT-* po akceptacji planu; gdy zadanie dotyka więcej niż jednej warstwy.
---
# atlas-deep-implementation

## Wejście
Zatwierdzone wymaganie z kryteriami akceptacji, `FEATURE_SPEC_TEMPLATE.md`, `UX_STATE_MATRIX.md`.

## Kroki
1. Branch per slice. Zapisz plan slice'a (pliki, migracja, API, UI, testy) w ledgerze jako IN PROGRESS.
2. Migracja (z rollbackiem) → domena (reguły, deterministyczna logika) → API (walidacja, błędy, ACL) → UI (wszystkie stany).
3. Testy: unit domeny, integracyjne DB/ACL, kontraktowe API, E2E krytycznej ścieżki.
4. Uruchom lint, typecheck, testy, build; sprawdź w przeglądarce, w tym konsolę.
5. Zaktualizuj docs, ledger (dowody), traceability, handoff. Zleć review (`atlas-independent-review`).

## Definition of Done
Zgodne z `QUALITY_GATES.md`. Brak dowodu = UNVERIFIED.

## Zakazy
Żadnych TODO-stubów, martwych przycisków, fikcyjnych danych, mocków w kodzie produkcyjnym. Nie osłabiaj testów.
