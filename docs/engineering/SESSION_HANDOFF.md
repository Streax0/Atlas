# Session Handoff

- **Data / sesja:** 2026-12-18 Stage 2 notes layout
- **Etap i slice:** Stage 2 layout on the Stage 2 branch. Stage 1 remains open. Stage 3 not started. PR 1 and PR 2 are not merged.
- **Wymagania:** AT-WS-001 through AT-WS-012 were VERIFIED on `29fdca6`. The current layout needs a fresh review before those rows are treated as current. Screen reader UNVERIFIED. Remote CI UNVERIFIED.
- **Pliki:** `apps/web/src/views/WorkspaceView.tsx`, `PageEditor.tsx`, `styles.css`, `apps/api/atlas_api/documents.py`
- **Komendy i wyniki:**
  - Browser: login, sidebar tree, slash Escape removes `/`, bold click, `E=mc^2` rendered, invalid formula showed `Nie udało się wyświetlić formuły.`, code block `print(1)`, page link opened the target page, search hit for `Drugi akapit` after bold, page menu under the actions, narrow 390px page list hides the editor until a page is chosen
  - Screenshots: `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/modern-*.png`
  - `./scripts/ci.sh` → `ci.sh: green`, 34 passed
- **Błędy:** none in the layout browser pass. Origin CI still unverified. Orca speech was not observed.
- **Commit / hash:** this handoff is written with the layout commit.
- **Samokrytyka:** search snippets still include formula source, because the plain-text projection stores LaTeX. The page itself shows an error for an invalid formula. Pages saved before the plain-text fix keep the old spaced text until the next save. `stage-2-done` still points at `6d28c1b`.

## NEXT_PROMPT

```
Cel: Niezależny przegląd aktualnego układu na cursor/stage-2-workspace-0a08.
Nie scalaj PR 1 ani PR 2 i nie zaczynaj Etapu 3, dopóki ten przegląd nie ma otwartego findingu critical albo high.
Potem scal PR 1, potem PR 2, bez force. Jeśli merge jest zablokowany, zatrzymaj się i podaj dokładny blocker.
Nie taguj stage-1-done. Remote CI zostaje UNVERIFIED.
```
