---
name: atlas-recovery-handoff
description: Zapisz stan pracy tak, by kolejna sesja wznowiła od checkpointu — CURRENT_STATE, SESSION_HANDOFF, ledger, traceability.
when-to-use: Koniec sesji lub etapu, przerwa, duży kontekst, po zakończeniu slice'a, po błędzie blokującym.
---
# atlas-recovery-handoff

## Kroki
1. `CURRENT_STATE.md`: etap, aktywny slice, środowisko, branch/commit, status.
2. `SESSION_HANDOFF.md`: co zrobiono (ID wymagań), pliki zmienione, komendy i wyniki, błędy, decyzje, **następny atomowy krok**.
3. `IMPLEMENTATION_LEDGER.md` i `REQUIREMENTS_TRACEABILITY.md`: statusy i dowody.
4. `OPEN_DECISIONS.md` / `RISK_REGISTER.md`: nowe pozycje.
5. Commit z opisem; hash w handoffie.

## Zakazy
Nie zapisuj ogólników („wszystko działa"). Tylko fakty z dowodem.
