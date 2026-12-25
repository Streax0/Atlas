# Implementation Ledger

Statusy: `NOT STARTED` · `IN PROGRESS` · `IMPLEMENTED` · `VERIFIED` (= DONE) · `BLOCKED` · `UNVERIFIED` · `DEFERRED`.
Dowód: komenda + data + wynik albo ścieżka do raportu/screenshotu.

| ID | Feature | Status | Dowód | Notatki |
|---|---|---|---|---|
| AT-BOOT-001 | Repo layout and lockfiles | VERIFIED | 2026-12-18 tree has `apps/web`, `apps/api`, `apps/web/package-lock.json`, `apps/api/requirements.txt`, README start steps | `.grok/` and `docs/` are tracked. |
| AT-BOOT-002 | One-command start | VERIFIED | 2026-12-18 clean clone of `6aff24b` into `/tmp/atlas-clean-stage1`, then `./scripts/start.sh` → UI 200, `/health` 200, `/ready` 200; Uvicorn cwd was the clone and used `--no-proxy-headers` | The follow-up commit only records this result. |
| AT-BOOT-003 | Health and ready | VERIFIED | 2026-12-18 `sudo pg_ctlcluster 19 main stop` → `/ready` 503 `not_ready`; `/health` 200; cluster start → `/ready` 200 | Unit test uses an unreachable `DATABASE_URL`, not a stopped cluster. |
| AT-BOOT-004 | CI script | UNVERIFIED | 2026-12-18 `origin pr checks 1` → `No checks reported.`, exit 1. `checks_read` rollup `empty`, `runs: []`. | Local `./scripts/ci.sh` → `ci.sh: green`, 25 passed. That is not remote CI. Depot CLI: `missing API token`. No marketplace CI app was connected. |
| AT-BOOT-005 | Secrets hygiene | VERIFIED | 2026-12-18 `scripts/secret-scan.sh` → `secret-scan: clean`; `.env.example` names only; `.env` gitignored and absent | |
| AT-BOOT-006 | Request-id logs | VERIFIED | 2026-12-18 live `/health` body and `x-request-id`; pytest `test_request_log_contains_request_id` | |
| AT-DATA-001 | Ownership columns | VERIFIED | 2026-12-18 `test_migration_upgrade_and_rollback_on_empty_database` inspects `sessions.user_id` and `workspaces.user_id` NOT NULL; downgrade then upgrade | `login_throttles` and `csrf_challenges` are pre-auth, documented in DATA_MODEL. |
| AT-AUTH-001 | Register | VERIFIED | 2026-12-18 pytest register 201, duplicate email, Argon2 `$argon2`; live register 201 in review 4 | |
| AT-AUTH-002 | Login | VERIFIED | 2026-12-18 pytest sets session cookie; unknown email and bad password share one message; live UI shows `Nieprawidłowy e-mail lub hasło.` | |
| AT-AUTH-003 | Logout | VERIFIED | 2026-12-18 pytest and review 4: logout then old cookie `/me` → 401 | |
| AT-AUTH-004 | Cookie flags | VERIFIED | 2026-12-18 live `HttpOnly; SameSite=lax`; production forces `Secure`; login replay of the previous cookie → 401 | Local HTTP cookie is not `Secure`. |
| AT-AUTH-005 | Login throttle | VERIFIED | 2026-12-18 review 4: 5 failures with rotating `X-Forwarded-For`, then correct password → 429; throttle row `ip=127.0.0.1` | Start command uses `uvicorn --no-proxy-headers`. |
| AT-UX-002 contrast | Contrast | VERIFIED | 2026-12-18 text pairs 7.44–15.26; focus ring `#0b57d0` on `#f3efe6` = 5.57 | |
| AT-BOOT-002 timing | Health timing | VERIFIED | 2026-12-18 20 local `/health` samples: p50 1.33 ms, p95 4.23 ms, max 22.98 ms | |
| AT-DATA-003 | Cross-user deny | VERIFIED | 2026-12-18 review 4: user B GET and PATCH user A workspace → 404; body has neither A id nor A name | |
| AT-DATA-004 | Ignore client owner | VERIFIED | 2026-12-18 `test_body_user_id_does_not_change_owner` | |
| AT-UX-001 | Shell | VERIFIED | 2026-12-18 browser workspace shows empty state and rename, not a metric dashboard | `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage1/workspace-desktop.png` |
| AT-UX-002 | Keyboard and labels | VERIFIED | 2026-12-18 keyboard tab order and visible focus; labels on login/register/shell; axe-core 4.14.1 → 0 violations on desktop and 390px | Screen-reader speech is UNVERIFIED. Stage 11 still requires a full WCAG pass. |
| Screen reader | Orca pass | UNVERIFIED | 2026-12-18 Orca 46.1 debug log spoke only `Screen reader on.` and `window.` during the keyboard pass | AT-SPI later exposed login labels. Orca did not announce the views. |
| License scan | Dependency licenses | VERIFIED | 2026-12-18 lockfile: 180 npm packages, all with `license`. Venv: 44 Python distributions, all with license metadata. | `psycopg` and `psycopg-binary` are LGPL-3.0-only. `lightningcss` packages and `certifi` are MPL-2.0. |
| AT-UX-003 | Polish catalog | VERIFIED | 2026-12-18 live views `lang=pl`; visible strings from `apps/web/src/locales/pl.ts` | Default workspace name `Obszar roboczy` is stored by the API. |
| AT-UX-004 | State matrix | VERIFIED | 2026-12-18 `UX_STATE_MATRIX.md` Stage 1 rows filled; screenshots desktop and narrow | |
| AT-SEC-002 | CSRF and IDOR | VERIFIED | 2026-12-18 mutation without CSRF → 403; caller-chosen CSRF → 403; isolation tests | Later stages must add cases for each new resource. |
| AT-SEC-001 | Threat model Stage 0 | IMPLEMENTED | 2026-12-18 `SECURITY_PRIVACY.md`; plan accepted | Stage 0 document. |
| AT-PLAN-STAGE0 | Stage 0 documents | VERIFIED | 2026-12-18 plan ACCEPTED | |

Independent review 5 passed on `0ae0e2d`: `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/internal/stage1-independent-review-5.md`. No critical or high finding open. Stage 1 stays open while remote CI is UNVERIFIED.

## Self-critique Stage 1

What could fail in production: cookie `Secure` is off on local HTTP; HTTPS is required before a non-local deploy. Login throttle is a database row keyed by email and direct client IP, not a distributed limiter. `GET /api/v1/auth/csrf` stores challenges until expiry, with no sweeper. Client types are not generated from OpenAPI. The `/ready` unit test does not stop PostgreSQL; the live cluster stop/start did. The forwarded-header throttle test uses TestClient; the live Uvicorn check is the bypass evidence. Orca did not speak the Stage 1 views. `psycopg` is LGPL-3.0-only. Remote CI has no check run.

Checked: auth, CSRF, session revocation, throttle with spoofed forwarded IP, two-user isolation, migrations, secret scan, forbidden-marker audit, Polish UI, keyboard and axe on Stage 1 views, local license inventory.
Not checked: remote CI result, successful screen-reader speech.

Stage 1 decision 2026-12-18: no external CI account. Local `./scripts/ci.sh` and independent review 5 are the available evidence. Remote CI stays UNVERIFIED because Origin reported no checks. Tag `stage-1-done` is not applied. PR #1 is not merged.

## Stage 2

| ID | Feature | Status | Dowód | Notatki |
|---|---|---|---|---|
| AT-WS-001 | Folder CRUD | VERIFIED | 2026-12-18 `test_folder_page_block_crud_and_other_user_denied`; browser created folder `Algebra` | Other user PATCH folder → 404 |
| AT-WS-006 | Page CRUD | VERIFIED | same test; restart kept page `fb991348-4a9f-453e-91f9-4abd65387e50` text `zostaje po restarcie` | |
| AT-WS-007 | Block edit | VERIFIED | save stored paragraph, codeBlock, blockMath; reorder changed block order | Browser move and delete controls exist |
| AT-WS-002 | Autosave | VERIFIED | `test_autosave_retry_keeps_acknowledged_text`; browser offline kept draft `po zerwaniu`, then reload still showed it | |
| AT-WS-008 | Edit conflict | VERIFIED | `test_two_writers_get_explicit_conflict`; browser second tab showed `Konflikt zapisu` and server text stayed `karta A` | |
| AT-WS-003 | Versions | VERIFIED | `test_version_restore_trash_and_undo` restore created a new version | |
| AT-WS-009 | Trash | VERIFIED | same test restore returned the same page id; browser restore returned `Wzory` | |
| AT-WS-012 | Undo | VERIFIED | undo restored `drugi zapis` as version 5 | |
| AT-WS-004 | Backlinks | VERIFIED | `test_backlinks_and_shared_placement`; other user GET page → 404 | |
| AT-WS-011 | Shared page | VERIFIED | placement in folder B; `pages` count for title `Cel` stayed 1 | |
| AT-WS-005 | FTS | VERIFIED | `test_search_owner_filter_empty_and_miss`; config `simple` + `unaccent` | 10000 blocks, search p95 4.9 ms |
| AT-WS-010 | Formula and code | VERIFIED | 2026-12-18 redesign browser: `E=mc^2` rendered with KaTeX; invalid `\notacommand{` showed `Nie udało się wyświetlić formuły.` and did not dump the source in the page; code `print(1)` stayed in a code block | `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stage2/redesign-formula-error-desktop.png`. Fresh review of this HEAD is still required. |
| Autosave timing | Budget | VERIFIED | 20 saves of a 100-block page: p95 22.52 ms, budget 300 ms | |
| Screen reader | Orca pass | UNVERIFIED | 2026-12-18 `timeout 8s orca --replace` stayed running until the process was stopped | No Stage 2 speech was observed |
| Remote CI | Origin checks | UNVERIFIED | 2026-12-18 `origin pr checks 2` → `No checks reported.`, exit 1 | No external CI account was created |

Independent review 2 passed with notes on `29fdca6`: `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/internal/stage2-independent-review-2.md`. H1 and H2 are closed. No critical or high finding is open. Local `./scripts/ci.sh` → `ci.sh: green`, 34 passed. Remote CI stays UNVERIFIED: `origin pr checks 2` → `No checks reported.`, exit 1. Screen-reader speech stays UNVERIFIED. The later notes layout is not covered by review 2.

Review 2 notes were still open on `29fdca6`. The redesign changed formula insert, conflict refs, page-link Enter, and folder rename. The fresh review has not confirmed those changes. Logged-out `/api/v1/auth/me` can still log 401.

2026-12-18 redesign: sidebar tree, page title, slash and plus menus, formula error text, and code block styling. Browser screenshots are listed in `UX_STATE_MATRIX.md`. Contrast on the new palette: body text 13.39, muted text 6.23 on the sidebar, focus ring 5.56. This redesign is not independently reviewed yet.

| AT-AI-001 | Provider interface | IMPLEMENTED | 2026-12-18 `tests/test_openai_adapter.py` reads usage from a local HTTP response; `OpenAIProvider` implements `complete` and `capabilities` | Live OpenAI remains UNVERIFIED. Independent review of `588c005` is FAIL. |
| AT-AI-002 | Consent default off | IMPLEMENTED | 2026-12-18 `test_consent_defaults_off_and_blocks_provider` → 403 and 0 provider calls; browser showed recipient OpenAI and the page text, and the blocked proposal returned the consent message | |
| AT-AI-003 | AIProposal | IMPLEMENTED | 2026-12-18 `test_proposal_diff_accept_and_undo`: pending diff, accept version 3, undo restored `Stary tekst`. `test_accept_keeps_formula_and_code_blocks` keeps formula, code, and link after accept | Browser accept was not run, to avoid sending page text to OpenAI. |
| AT-AI-005 | Timeout retry cancel | IMPLEMENTED | 2026-12-18 retry bound test made 3 calls and no ledger row; timeout wrote no proposal; scripted cancel left page text unchanged; local HTTP cancel closed the in-flight call | Live OpenAI cancel is UNVERIFIED. |
| AT-AI-006 | Usage ledger | IMPLEMENTED | 2026-12-18 completed call stored input 11, output 7, and `cost_micros` 5. Snapshot `gpt-4o-mini-2024-07-18` stored cost 5 | Cost is an estimate from price table `2026-12-18`. |
| AT-AI-007 | Keys server-side | IMPLEMENTED | 2026-12-18 settings JSON had last4 `9f3a` and not the raw key; browser cleared the key field after save | |
| AT-AI-008 | Live OpenAI | UNVERIFIED | 2026-12-18 no live call. The approved plan says not to ask for or use an API key and not to send data to external AI. | |
| AT-AI-010 | Rate and spend limits | IMPLEMENTED | 2026-12-18 11th request in a minute → 429 `rate_limited` and ledger stayed at 10; cap `1` blocked the next call after snapshot cost 5; an unpriced ledger row blocked a later call when the cap was set; blank cap stayed null. `test_overlapping_starts_do_not_exceed_a_set_cap` returns 202 and 429 and writes one ledger row | A set cap blocks a second start while one request is still running. |

2026-12-24 review fixes on `bfb8253`, `0be555b`, `c062b09` (after `a2ca5e1`, `66f4053`): every AI request path now closes the row (`failed`/`cancelled`/`succeeded`), `cancel_requested` is a persistent column polled by the worker and a running request with no live thread is reconciled to `failed`/`interrupted`, the usage ledger records billed tokens on every provider result including bad JSON and cancel-after-result, `monthly_cap_micros`/`cost_micros` are BigInteger with cap validation to 1e12 micros (migration `0006`), costs round up, `price_key` matches only exact `gpt-4o-mini` or `gpt-4o-mini-YYYY-MM-DD`, `config_for` uses `ON CONFLICT DO NOTHING`, the web panel keeps in-flight state in `sessionStorage` and lists pending proposals via `GET /api/v1/ai/proposals?page_id=`, and accepting a proposal keeps bullet/ordered lists, blockquotes, horizontal rules, and reuses unchanged headings/paragraphs with inline atoms so marks and heading level survive. Windows cancel path in the OpenAI adapter now closes the socket via `ws2_32.closesocket`. Gates: `pytest` 64 passed on PostgreSQL, ruff/mypy clean, web lint/typecheck/build green. One flaky Windows deadlock in test fixtures observed once; rerun was 64/64. Fresh independent review of `c062b09` is pending; live OpenAI stays UNVERIFIED.

## Self-critique Stage 3

What could fail: cost is estimated. An unknown model stores a null cost and, when a monthly cap is set, blocks the next call. A proposal undo restores the stored base document. Accept reuses unchanged paragraphs/heading and keeps formula, code, link, list, quote, and rule blocks; structural blocks the proposal does not mention are appended at the end rather than dropped, so order can shift. A set cap blocks another start while a request is still running (soft by at most one in-flight request). Cancel state is persistent in the DB and signalled in-process; a request orphaned by a restart is reconciled on the next status read.
Checked: consent gate, key redaction, ledger fields, snapshot price, unpriced cap block, retry bound, timeout, scripted cancel, local HTTP cancel, rate limit, spend cap, overlapping cap starts, accept, undo, formula/code/link/list/quote/rule kept on accept, marks and heading level kept on atom blocks, owner denial including cancel/accept/reject/undo, local CI, settings UI, consent-off proposal UI, persisted cancel across status polls, reconcile of dead running requests, ledger rows on bad JSON and cancel-after-result.
Not checked: live OpenAI, fresh independent review of `c062b09`, GitHub Actions on the fix commits, browser timeout message.

## Self-critique Stage 2

What could fail: two tabs share `localStorage`, but each tab now saves its own editor content and ignores the other tab's draft unless that tab is dirty. Folder rename uses `window.prompt`. Request size limit is 1 MiB. Screen reader speech was not observed. Remote CI has no check run.

Checked: folder/page/block API, owner denial, idempotent save, conflict, versions, trash, undo, backlinks, one stored page in two folders, search owner filter, formula and code in Chrome, disconnect draft, restart persistence, local CI.
Not checked: screen-reader speech, remote CI.

## Stage 4 — Dokumenty (w toku)

| ID | Feature | Status | Dowód | Notatki |
|---|---|---|---|---|
| AT-DOC-001 | Upload validation | IMPLEMENTED | 2026-12-24 `tests/test_documents.py` + `test_documents_pipeline.py`: sniff MIME, spoofing 422, oversize 413, binarka/brak rozszerzenia 422, limit czytany jako max+1 bajtów | |
| AT-DOC-005 | Quarantine and original | IMPLEMENTED | 2026-12-24 upload → `quarantined` + job `document.parse`; SHA-256 i storage key w `documents`; download zwraca oryginalne bajty | |
| AT-DOC-002 | Parse PDF | IMPLEMENTED | 2026-12-24 `test_pdf_pages_become_provenance_chunks`: 2-stronicowy PDF fixture generowany w teście, `page_count=2`, chunki z `page_number`; uszkodzony PDF → `failed_permanent`/`invalid_pdf`; PDF bez warstwy tekstu → `needs_review`; zaszyfrowany → `failed_permanent`/`password_protected` | Retry po crashu workera: job wraca do `queued` z backoffem, max 3 próby |
| AT-DOC-008 | Parse DOCX | IMPLEMENTED | 2026-12-24 `test_docx_headings_tables_and_paragraphs`: nagłówki, akapity i tabele z python-docx; uszkodzony DOCX → `failed_permanent`/`invalid_docx` | |
| AT-DOC-009 | Parse TXT and Markdown | IMPLEMENTED | 2026-12-24 TXT i MD parsowane po akapitach; nagłówki MD (`#`…`######`) dają `section`; UTF-8 ścisłe — błędny ciąg → `invalid_text` | |
| AT-DOC-006 | Chunk provenance | IMPLEMENTED | 2026-12-24 chunki trzymają `document_version`, `page_number`, `section`, `start_offset`/`end_offset`, `parser_version`; FTS `to_tsvector('simple', unaccent(section || ' ' || text))` z GIN | |
| AT-DOC-007 | Delete clears index | IMPLEMENTED | 2026-12-24 `test_deleted_document_removes_parse_job`: DELETE usuwa wiersz, chunki (CASCADE), job `document.parse` i obiekt w storage | |
| Reindex | Wersjonowany reparse | IMPLEMENTED | 2026-12-24 `POST /documents/{id}/reindex`: `document_version` +1, kasuje chunki, nowy job `parse-{id}-v{n}`; 409 `document_busy` przy aktywnym jobie; 404 dla obcego użytkownika | |

2026-12-24 review `c9f0103`: PASS z 2 fixami przed merge — (1) job `running` po zabitym workerze zostawał na zawsze (brak reaquera, claim brał tylko `queued`): dodany `reap_stale_jobs` w `drain_jobs` — `running` starsze niż 15 min wraca do `queued`, a przy wyczerpanym budżcie prób do `failed_permanent` + dokument `failed_permanent`/`worker_lost`; testy `test_stale_running_job_is_reaped_and_reprocessed` i `test_stale_running_job_at_cap_fails_permanently`. (2) Launchery nie odpalzały workera — `start.sh` i `start-atlas.ps1` startują teraz `python -m atlas_api.worker` jako trzeci proces ze wspólnym cleanup; `python -m atlas_api.worker` zweryfikowany na żywo (wystartował, log `Atlas worker started`).

2026-12-24 review `b5ad626`+`512ba89`: PASS z 1 MEDIUM — wyjątki po `parsers.parse` (chunking/FTS/status update) omijały budżet prób, bo rollback cofał `attempts` i job kręcił się w nieskończoność. Naprawa: claim commitowany w osobnej transakcji przed processingiem, a nieoczekiwany wyjątek idzie przez `_record_job_failure` (świeża sesja po rollbacku) i debituję `attempts` — po 3 próbach `failed_permanent`/`failed_retryable` wg status machine, z `logger.exception`. Test regresji `test_post_parse_failure_uses_retry_budget` (monkeypatch `_replace_chunks`). Przy okazji naprawia też LOW „crash workera cofa attempts" — attempt jest teraz trwały. BACKLOG LOW (nieblokujące): reindex race bez locka (`uq_jobs_type_key` → 500), job utknięty w `running` po crashu workera (brak reconciliacji stale running), martwa gałąź `status=="deleted"`, nieścisłość self-critique.

2026-12-24 Stage 4 slices: S4.1 `fdae362` (upload API + storage FS + migracja 0007 + panel Dokumenty) — review PASS z 6 LOW do backlogu; S4.2/S4.3 `b5ad626` (parsery pypdf 6.1.3 / python-docx 1.2.0, worker `python -m atlas_api.worker` z `FOR UPDATE SKIP LOCKED`, chunki ~1800 znaków z provenance, FTS, reindex, delete sprząta joby, upload limit w pamięci, `storage_dir` absolutny, confirm przy delete w UI). Review-fixes z S4.1 wciągnięte: osierocony job po delete, odczyt pliku do RAM, brak workera, brak confirmu w UI, `storage_dir` względny; osierocone pliki przy błędach storage zostają do reconcile w przyszłym slice. Bramki: `pytest` 86 passed na PostgreSQL (64+22 dokumentów), ruff/mypy czyste, web lint/typecheck/build zielone, alembic downgrade/upgrade 0007 OK. Niezależny review `b5ad626` oczekiwany; query API do FTS odłożone do Stage 5.

## Self-critique Stage 4

What could fail: worker to pojedynczy proces — job `running` po crashu workera jest odbierany przez reaper dopiero przy następnym `drain_jobs` i dopiero gdy `updated_at` jest starsze niż 15 min (dokument zostaje `quarantined` w tym czasie). `needs_review` dla PDF bez tekstu czeka na OCR (zakres MVP). Extract tekstu DOCX pomija tekst w polach i obrazkach. `unaccent` zakłada rozszerzenie z migracji 0003. Limit 25 MB jest na bajtach żądania, nie na rozpakowanym ZIP DOCX (zip bomb możliwy w teorii). Reindex może wyścignąć aktywny job — `uq_jobs_type_key` zwróci 500 zamiast 409.

Checked: upload/sniff/spoof/oversize, ACL właściciel, delete z plikiem i jobem, TXT/MD/CSV-ish tekst, PDF strony i provenance, DOCX nagłówki/tabele, uszkodzony PDF/DOCX, chroniony PDF, PDF bez tekstu, chunki >1800 znaków, reindex wersji, FTS `@@ plainto_tsquery`, eventy statusów.

Not checked: przetwarzanie przez żywy `python -m atlas_api.worker` (moduł zweryfikowany, że startuje; testy wołają `drain_jobs` w procesie testowym), równoległy dostęp wielu workerów (SKIP LOCKED zaimplementowane, nie obciążone), OCR, PDF ze złożonym layoutem, refresh UI po stronie przeglądarki.

2026-12-25 bug user-facing (rejestracja „nie udało się wykonać operacji"): root cause = infrastruktura, nie kod — `start-atlas.ps1` nie uruchamiał Postgresa, a klaster żył w `Temp\opencode` i ginął przy restarcie/cleanupie, więc API padało i UI zwracało generyczny błąd. Fix: launcher sam zarządza Postgresem (binarki + `pgdata` w `%LOCALAPPDATA%\ATLAS`, jednorazowa migracja z temp po `pg_ctl stop`, initdb/`createdb atlas` fallbacki, `pg_ctl stop` w finally tylko dla własnej instancji, reuse działających API/web/worker, jasny błąd przy cudzym procesie na 5432). `AuthForm` mapuje teraz konkretne kody błędów (`email_taken`, `validation_error`, `internal_error`) i `error.requestFailed` przy braku połączenia. Dowód: pełny przebieg launchera (migracja + start), rejestracja przez proxy 5173 → 201, `SHOW data_directory` = `%LOCALAPPDATA%\ATLAS\pgdata`, konto `layout-check` zachowane.
