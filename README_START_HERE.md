# ATLAS Greenfield Execution Pack v2.2 (dla Grok Build)

Pakiet zawiera specyfikację i instrukcje, nie gotową aplikację. Żaden kod aplikacji nie został wygenerowany ani uruchomiony.

## Uruchomienie
1. Utwórz katalog `ATLAS` i skopiuj do niego **całą** zawartość pakietu (razem z ukrytym `.grok/` i `AGENTS.md`).
2. `cd ATLAS && git init` (Grok ładuje reguły od korzenia repo; commity per slice będą potrzebne).
3. **Nie dodawaj do `.gitignore`** wpisów `.grok/` ani `docs/` — Grok pomija pliki ignorowane przez git.
4. W katalogu projektu uruchom `grok inspect` i sprawdź, że na liście są `AGENTS.md` oraz 5 plików z `.grok/rules/`. Potem uruchom `grok`.
5. Przełącz na Plan Mode (Shift+Tab) — w tym trybie Grok edytuje tylko Markdown, co pasuje do Etapu 0.
6. Wklej pierwszy prompt:

```
Przeczytaj AGENTS.md, MASTER_EXECUTION_PROMPT.md i docs/product/ATLAS_PRODUCT_SPEC_v1.1.md.
Wykonaj WYŁĄCZNIE Etap 0 według docs/engineering/STAGE0_CHECKLIST.md.
Najpierw zadaj mi pytania blokujące z OPEN_DECISIONS.md (jedną partią), potem przygotuj plan i poczekaj na moją akceptację.
```

7. Po akceptacji Etapu 0 przejdź etapami (1, 2, …). Nie zlecaj wygenerowania całej aplikacji jednym promptem.

## Co jest w środku
- `AGENTS.md` — krótkie zasady ładowane w każdej sesji.
- `MASTER_EXECUTION_PROMPT.md` — pełna instrukcja: etapy, zasady, Definition of Done.
- `.grok/rules/` — reguły (zwykłe `.md`, bo Grok ignoruje `.mdc`).
- `.grok/skills/` — 19 skilli z frontmatterem (`/nazwa-skilla` albo wyzwalane przez `when-to-use`).
- `scripts/atlas_loop.sh` — pętla zewnętrzna (tryb autonomiczny).
- `docs/` — specyfikacja, dokumenty inżynierskie, szablony, rejestry.
- `CHANGELOG_v2.2.md` — co zmieniono względem v2.1 i dlaczego.
- `SHA256SUMS.json` — sumy kontrolne stanu początkowego (do wykrycia nieznanych plików w Etapie 0).

## Tryb autonomiczny (agent sam się prowadzi)
Interaktywny Grok często kończy turę po części pracy. Dlatego agent zapisuje stan i własny `NEXT_PROMPT` w plikach, a pętla zewnętrzna odpala go w świeżym kontekście za każdym razem.
1. Skończ Etap 0 interaktywnie. W `docs/engineering/APPROVED_PLAN.md` wybierz poziom autonomii (A0/A1/A2), limity i ustaw `Status: ACCEPTED`.
2. W `docs/engineering/CURRENT_STATE.md` zmień `LOOP: STOP` na `LOOP: CONTINUE`.
3. Dopisz do `.gitignore`: `.atlas-logs/` i `.atlas-stop` (nie `.grok/` ani `docs/`).
4. Uruchom w izolowanym środowisku (kontener/VM/osobny worktree, bez produkcyjnych kluczy):
   `ATLAS_ALWAYS_APPROVE=1 ATLAS_MAX_ITER=10 ./scripts/atlas_loop.sh`
5. Zatrzymanie: `touch .atlas-stop`. Pętla sama staje przy `LOOP: STOP/BLOCKED/DONE`, braku postępu przez 2 iteracje, 2 błędach z rzędu i po limicie iteracji.

Uwagi: `--always-approve` zatwierdza wszystkie akcje narzędzi bez pytania — dlatego izolacja. Bez niego tryb headless może czekać na zatwierdzenia. Pętla sprawdzona na atrapie `grok`, nie na prawdziwym Groku; flagi (`-p`, `--always-approve`, `--no-alt-screen`, `--output-format`) wzięte z dokumentacji. Kontroluj zużycie kredytów (`/usage` w sesji interaktywnej).

## Przed produkcją
Zatwierdź hosting, auth, storage, koszty i przepływy danych do zewnętrznych AI (DEC-001…003, DEC-009…013).
