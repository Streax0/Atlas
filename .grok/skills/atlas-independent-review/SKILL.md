---
name: atlas-independent-review
description: Niezależny przegląd read-only zmian i wymagań — findingi z severity, lokalizacją, dowodem, reprodukcją i rekomendacją.
when-to-use: Przed zamknięciem wymagania (krok 9 „Każda funkcja"), przed releasem, po większym refaktorze.
---
# atlas-independent-review

## Zasady
- Reviewer nie edytuje kodu. Użyj subagenta read-only; gdy niedostępny — osobna sesja w Plan Mode.
- Reviewer nie widzi uzasadnień autora, tylko wymagania, kryteria akceptacji, diff i dowody.

## Kroki
1. Porównaj implementację z kryteriami akceptacji i `QUALITY_GATES.md`.
2. Szukaj: braków ACL, brakujących stanów UI, osłabionych testów, atrap, sekretów, nieprawdziwych cytowań, niedeterministycznej logiki w metrykach.
3. Uruchom testy samodzielnie, jeśli to możliwe.

## Format findingu
`severity` (critical/high/medium/low) · `lokalizacja` (plik:linia) · `dowód` · `reprodukcja` · `rekomendacja`.

## Werdykt
PASS / PASS Z UWAGAMI / FAIL. Wymaganie zamykane dopiero po usunięciu findingów critical/high.
