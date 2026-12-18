---
name: atlas-requirement-expansion
description: Rozbij wymagania na atomowe ID AT-*, journeys, reguły domenowe, dane, API, stany UI, ACL, kryteria akceptacji i testy.
when-to-use: Etap 0 oraz przed każdą nową funkcją; gdy wymaganie jest ogólnikowe lub bez kryteriów akceptacji.
---
# atlas-requirement-expansion

## Wejście
Fragment specyfikacji + szkic z `REQUIREMENTS_TRACEABILITY.md`.

## Kroki
1. Podziel na wymagania atomowe (jedno zachowanie = jedno ID `AT-<DOMENA>-<NNN>`).
2. Dla każdego: user journey, reguły domenowe, dane i właściciel, API, uprawnienia (ACL), stany UI, błędy.
3. Kryteria akceptacji w formie testowalnej (Given/When/Then lub lista sprawdzalna).
4. Przypisz ID testów `T-<DOMENA>-<NNN>`, priorytet (MVP/później) i etap.
5. Wypełnij `FEATURE_SPEC_TEMPLATE.md` i dopisz wiersze do traceability.

## Checklista jakości
Czy kryterium da się sfalsyfikować? Czy jest przypadek błędu i brak uprawnień? Czy wymaganie nie miesza dwóch zachowań?

## Zakazy
Nie wymyślaj wymagań spoza specyfikacji — nowe pomysły trafiają do `OPEN_DECISIONS.md` jako propozycje.
