---
name: atlas-greenfield-bootstrap
description: Utwórz projekt ATLAS od zera — sprawdź katalog i środowisko, zaproponuj strukturę repo, toolchain, dev setup i CI.
when-to-use: Etap 0 (discovery środowiska) i Etap 1 (fundamenty), start repo, konfiguracja toolchaina, CI.
---
# atlas-greenfield-bootstrap

## Wejście
`MASTER_EXECUTION_PROMPT.md`, `SHA256SUMS.json`, decyzje z `OPEN_DECISIONS.md`.

## Kroki
1. Potwierdź greenfield: w katalogu są tylko pliki pakietu startowego (porównaj z `SHA256SUMS.json`). Nieznane pliki — nie nadpisuj, zgłoś.
2. Zbadaj środowisko: OS, runtime'y, package managery, Docker, przeglądarka do testów, `grok inspect`.
3. Zaproponuj strukturę repo (monorepo `apps/`, `packages/`, `infra/`, `docs/`), toolchain, formatowanie, lint, typecheck, test runner, lockfile'e.
4. Etap 1: `git init`, `.gitignore` (bez `.grok/` i `docs/`), `.env.example` bez wartości, config z walidacją, logging z request ID, `/health` i `/ready`, DB + migracje, CI.
5. Uzupełnij sekcję „Komendy" w `AGENTS.md` komendami, które realnie uruchomiłeś.

## Wyjście
Działający skeleton uruchamialny jedną komendą, CI zielone, `CURRENT_STATE.md` zaktualizowany.

## Zakazy
Nie twórz kont ani usług. Nie dodawaj zależności bez wpisu w ADR/`TECHNOLOGY_EVALUATION.md`.
