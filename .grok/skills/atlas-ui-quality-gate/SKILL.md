---
name: atlas-ui-quality-gate
description: Audytuj UX — hierarchię, responsywność, klawiaturę, WCAG, stany UI i AI slop; wymagaj prawdziwych danych.
when-to-use: Po zbudowaniu widoku, przed zamknięciem slice'a z UI, przy przeglądzie wizualnym.
---
# atlas-ui-quality-gate

## Kroki
1. Otwórz widok w prawdziwej przeglądarce: desktop i wąski ekran. Zrób screenshoty jako dowód.
2. Sprawdź stany z `UX_STATE_MATRIX.md` — każdy zdefiniowany i osiągalny.
3. Klawiatura: pełna nawigacja, widoczny focus, brak pułapek, sensowna kolejność.
4. Etykiety, kontrast, komunikaty błędów, aria tam, gdzie natywny HTML nie wystarcza.
5. AI slop: generyczny dashboard, puste karty, przypadkowe gradienty, fałszywe metryki, lorem ipsum.
6. Konsola bez błędów krytycznych.

## Wyjście
Lista findingów (severity, miejsce, dowód, rekomendacja) i werdykt PASS/FAIL w ledgerze.

## Zakazy
Nie akceptuj widoku z danymi demo udającymi prawdziwe.
