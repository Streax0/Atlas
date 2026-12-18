---
name: atlas-test-verification
description: Dobierz i uruchom testy unit/integration/contract/E2E/security/accessibility/performance; zapisz rzeczywiste wyniki.
when-to-use: Przed oznaczeniem czegokolwiek jako DONE; gdy trzeba zaplanować lub uruchomić testy.
---
# atlas-test-verification

## Kroki
1. Dobierz poziomy testów do ryzyka (`TEST_STRATEGY.md`, `TEST_PLAN_TEMPLATE.md`).
2. Uruchom realnie: lint, typecheck, testy, build. Zapisz komendę, datę i wynik w ledgerze.
3. Nie możesz uruchomić → UNVERIFIED/BLOCKED z powodem, nigdy „zielone z założenia".
4. Testy z mockiem providera/usługi oznacz jako niedowodzące integracji.
5. Flaky test: znajdź przyczynę; nie wyłączaj.

## Zakazy
Nie usuwaj i nie osłabiaj testów, by uzyskać zielony wynik. Nie raportuj wyniku, którego nie widziałeś.
