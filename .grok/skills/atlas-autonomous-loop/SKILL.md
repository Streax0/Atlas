---
name: atlas-autonomous-loop
description: Prowadź pracę ciągłą — sprawdź warunki stopu, zamknij slice, napisz własny NEXT_PROMPT i ustaw LOOP zgodnie z poziomem autonomii.
when-to-use: Na początku i na końcu każdego slice'a lub iteracji, przy decyzji czy kontynuować, przy pisaniu NEXT_PROMPT, przy zamykaniu etapu.
---
# atlas-autonomous-loop

Pełny protokół: `docs/engineering/AUTONOMY_PROTOCOL.md`. Kryteria zamknięcia etapu: `docs/engineering/STAGE_EXIT_CRITERIA.md`.

## Start iteracji
1. Przeczytaj `CURRENT_STATE.md`, `SESSION_HANDOFF.md` (`NEXT_PROMPT`), `APPROVED_PLAN.md`.
2. Przejdź listę warunków stopu. Którykolwiek zachodzi → `LOOP: BLOCKED` lub `STOP`, powód i pytanie do użytkownika w `CURRENT_STATE.md`, koniec.

## Koniec iteracji
1. Slice domknięty tylko z dowodami; samokrytyka w handoffie.
2. Wszystkie wymagania etapu VERIFIED/DEFERRED → audyt kompletności + review w świeżym kontekście → tag `stage-N-done`.
3. Wybierz następny krok z traceability i zależności; napisz samowystarczalny `NEXT_PROMPT`.
4. Ustaw `LOOP:` — `CONTINUE` (A2, albo A1 w obrębie etapu), `STOP` (A0 lub granica etapu w A1), `BLOCKED` (decyzja użytkownika), `DONE`.
5. Zakończ turę. Nie kontynuuj „z rozpędu" poza `NEXT_PROMPT` i planem.

## Zakazy
Nie zmieniaj zakresu ani nie ustawiaj `APPROVED_PLAN.md` na ACCEPTED samodzielnie. Nie pomijaj kryteriów wyjścia, by przyspieszyć.
