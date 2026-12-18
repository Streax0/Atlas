# UX State Matrix

Stage 1 views implemented 2026-12-18. Later views stay planned.

| View | initial | loading | empty | populated | validation | error | offline | denied | conflict | processing | success |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Login | Polish form, labels | session boot `Wczytywanie…` | N/A form | N/A | `Podaj adres e-mail.` / `Podaj hasło.` | generic `Nieprawidłowy e-mail lub hasło.`; throttle message | banner when `navigator.onLine` is false | N/A | N/A | `Trwa zapisywanie…` | navigates to workspace |
| Register | Polish form, password hint | session boot | N/A form | N/A | empty fields and short password messages | duplicate email field error from API | same offline banner | N/A | N/A | `Trwa zapisywanie…` | session cookie, workspace shell |
| Workspace shell | loads current workspace | `Wczytywanie…` | `Nie masz jeszcze stron…` | workspace name in h1 and field | empty name blocked | API error banner | offline banner, save disabled | expired session returns to login with `Sesja wygasła…` | N/A | `Trwa zapisywanie…` | `Nazwa zapisana.` |
| Page editor (Stage 2) | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned | planned |
| Search (Stage 2) | planned | planned | planned | planned | planned | planned | planned | planned | N/A | N/A | planned |
| Upload (Stage 4) | planned | planned | planned | planned | planned | planned | planned | planned | N/A | planned | planned |
| Ask with citations (Stage 5) | planned | planned | planned | planned | planned | planned | planned | planned | N/A | planned | planned |

Screenshots, 2026-12-18, desktop 1280 and narrow 390:

- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/login-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/register-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/register-validation-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/workspace-desktop.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/login-narrow.png`
- `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/workspace-narrow.png`

