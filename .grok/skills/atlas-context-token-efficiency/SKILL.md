---
name: atlas-context-token-efficiency
description: Oszczędzaj kontekst bez utraty precyzji — podsumowania służą nawigacji, nie zastępują źródeł.
when-to-use: Długie sesje, duże repo, zbliżający się limit kontekstu, praca na wielu plikach.
---
# atlas-context-token-efficiency

## Kroki
1. Czytaj celowo: najpierw `CURRENT_STATE.md`, potem tylko pliki potrzebne do kroku.
2. Zachowuj dokładne ID, ścieżki, komendy, logi i błędy — nie parafrazuj ich.
3. Podsumowania traktuj jako mapę; przed decyzją wracaj do źródła.
4. Przed zapełnieniem kontekstu zapisz handoff (`atlas-recovery-handoff`).
5. Duże, niezależne badania zlecaj subagentom read-only i bierz tylko wnioski z dowodami.

## Uwaga
Narzędzia typu TokenSaver są opcjonalne i wymagają weryfikacji zgodnie z `docs/research/RESEARCH_AND_SKILL_REFERENCES.md`.
