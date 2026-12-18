---
name: atlas-performance-accessibility
description: Mierz wydajność i testuj WCAG 2.2 AA — klawiaturę, focus, etykiety, kontrast i czytniki ekranu.
when-to-use: Po zbudowaniu widoku, przed releasem, przy podejrzeniu regresji wydajności.
---
# atlas-performance-accessibility

## Kroki
1. Ustal budżety (ładowanie, interakcje, p95 API) w Etapie 0; mierz, nie zgaduj.
2. Profil: wolne zapytania DB (EXPLAIN), rozmiar bundla, render dużych stron, autosave pod obciążeniem.
3. A11y: automatyczny skan (np. axe) + ręczny przegląd: klawiatura, focus, etykiety, kontrast, komunikaty statusu, zoom/reflow.
4. Test z czytnikiem ekranu dla głównych przepływów (workspace, upload, ćwiczenie).
5. Wyniki z liczbami zapisz w ledgerze.

## Zakazy
Automatyczny skan nie wystarcza do uznania WCAG za spełnione.
