---
name: atlas-architecture-adr
description: Porównaj technologie według dokumentacji, kosztów, utrzymania, licencji, bezpieczeństwa i lock-in; zapisz ADR z opcjami i konsekwencjami.
when-to-use: Wybór stacku, auth, storage, edytora, jobs, search/vector, deploymentu, algorytmu powtórek; każda nowa zależność o dużym wpływie.
---
# atlas-architecture-adr

## Kroki
1. Zdefiniuj decision drivers (koszt, prostota, bezpieczeństwo, utrzymanie jednoosobowe, ścieżka wyjścia).
2. Dla min. 2 opcji zbierz dane z oficjalnej dokumentacji: wersja, licencja, tempo wydań, advisories, wymagania hostingu, dostępność (a11y), eksport/migracja. Zapisz datę i URL.
3. Wypełnij `ADR/ADR_TEMPLATE.md` jako `ADR-NNNN-<temat>.md`: kontekst, opcje, decyzja, konsekwencje, wpływ na bezpieczeństwo/koszt, warunki rewizji.
4. Status ADR: PROPOSED do czasu akceptacji użytkownika; dopiero wtedy ACCEPTED.
5. Zaktualizuj `OPEN_DECISIONS.md` i `TECHNOLOGY_EVALUATION.md`.

## Zakazy
Nie wybieraj po popularności. Nie twórz mikroserwisów bez wykazanego powodu. Nie opieraj się na pamięci o wersjach — sprawdzaj aktualne źródła.
