# UX State Matrix

Stage 1 views implemented 2026-12-18. Later views stay planned.

| View | initial | loading | empty | populated | validation | error | offline | denied | conflict | processing | success |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Login | Polish form, labels | session boot `Wczytywanie…` | N/A form | N/A | `Podaj adres e-mail.` / `Podaj hasło.` | generic `Nieprawidłowy e-mail lub hasło.`; throttle message | banner when `navigator.onLine` is false | N/A | N/A | `Trwa zapisywanie…` | navigates to workspace |
| Register | Polish form, password hint | session boot | N/A form | N/A | empty fields and short password messages | duplicate email field error from API | same offline banner | N/A | N/A | `Trwa zapisywanie…` | session cookie, workspace shell |
| Workspace shell | loads current workspace | `Wczytywanie…` | `Nie masz jeszcze stron…` | workspace name in h1 and field | empty name blocked | API error banner | offline banner, save disabled | expired session returns to login with `Sesja wygasła…` | N/A | `Trwa zapisywanie…` | `Nazwa zapisana.` |
| Workspace tree (Stage 2) | loads tree | `Wczytywanie…` | `Nie masz jeszcze stron…` | folders, pages, and nested subpages | empty folder or page name disables the button | API error banner | offline banner | expired session returns to login | N/A | N/A | folder, page, or subpage appears in the tree |
| Page editor (Stage 2) | large title and blocks; slash or plus menu | `Wczytywanie…` | empty paragraph | saved text, rendered formula, code block | invalid formula shows `Nie udało się wyświetlić formuły.`; invalid document rejected by API | save error banner | `Brak połączenia. Tekst zostaje w tej przeglądarce…` | other user gets not found | `Konflikt zapisu` with keep server or keep mine | `Zapisywanie…` | `Zapisano` |
| Search (Stage 2) | search field | N/A | N/A | hit list; snippet uses readable text and the formula error, not formula or code source | `Podaj frazę wyszukiwania.` | API error banner | offline banner on the workspace | other user gets no hits | N/A | N/A | `Brak stron pasujących do tej frazy.` when there is no hit |
| Upload (Stage 4) | planned | planned | planned | planned | planned | planned | planned | planned | N/A | planned | planned |
| AI settings (Stage 3) | consent off, key field empty, cap labeled in dollars | `Wczytywanie…` | usage `Nie ma jeszcze zapisanych wywołań.` | last4 and ledger rows | short key rejected by API; cap must be a dollar amount | API error banner | save disabled while offline | expired session returns to login | N/A | `Trwa zapisywanie…` | `Ustawienia AI zapisane.` |
| AI proposal (Stage 3) | one `Propozycja zmiany` control; opening it shows recipient and page text; consent off says nothing is sent | `Trwa przygotowanie propozycji…` | N/A | diff with accept and reject | empty instruction `Podaj polecenie.` | consent, key, timeout, or provider error | buttons disabled while offline | other user gets not found | page changed before accept → conflict | running request can be cancelled | accept changes the page; undo restores it |
| Ask with citations (Stage 5) | planned | planned | planned | planned | planned | planned | planned | planned | N/A | planned | planned |

Screenshots, 2026-12-18, desktop 1280 and narrow 390:

- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/login-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/register-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/register-validation-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/workspace-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/login-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/workspace-narrow.png`

Stage 2 screenshots, 2026-12-18, desktop 1280 and narrow 390:

- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/workspace-empty-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/editor-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/formula-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/conflict-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/editor-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/formula-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/workspace-narrow.png`

Stage 3 screenshots, 2026-12-18, desktop 1280 and narrow 390:

- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage3/proposal-consent-off-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage3/settings-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage3/settings-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage3-review-fixes/proposal-consent-off-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage3-review-fixes/proposal-consent-off-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage3-review-fixes/settings-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage3-review-fixes/settings-narrow.png`

Redesign screenshots, 2026-12-18, desktop 1280 and narrow 390:

- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-login-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-register-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-workspace-empty-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-editor-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-slash-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-formula-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-formula-error-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-code-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-search-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-trash-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-conflict-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-login-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-editor-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-workspace-narrow.png`

Dark default screenshots, 2026-12-18, desktop 1280 and narrow 390:

- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-login-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-register-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-workspace-empty-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-editor-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-formula-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-conflict-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-login-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-register-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-editor-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/dark-workspace-narrow.png`

