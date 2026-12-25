# API Contracts

REST `/api/v1` unless ADR says otherwise. OpenAPI is the source of truth at `/api/openapi.json`. The Stage 1 web client calls these paths directly; generated client types are deferred until the surface grows in Stage 2.

- Consistent error envelope: `code`, `message`, `request_id`, field errors.
- Cursor pagination, stable sorting, filters.
- Idempotency keys for retryable effects; optimistic concurrency (ETag/version) for page edits.
- Server-side object authorization on every endpoint; never trust client-supplied ownership IDs.
- Rate limits, request size limits, documented deprecation.
- Long operations (upload processing, AI generation) are asynchronous with a status resource; streaming where useful.
- Contract tests plus IDOR tests for every resource type.

## Stage 1 endpoints

| Method | Path | Auth | Notes |
|---|---|---|---|
| GET | `/health` | no | liveness, includes `request_id` |
| GET | `/ready` | no | 200 if database answers, else 503 |
| GET | `/api/v1/auth/csrf` | optional | issues a server-side challenge, sets `atlas_csrf`, returns token |
| POST | `/api/v1/auth/register` | CSRF | creates user and default workspace, sets session |
| POST | `/api/v1/auth/login` | CSRF | generic error, throttle, revokes prior sessions, new session id |
| POST | `/api/v1/auth/logout` | CSRF | deletes server session |
| GET | `/api/v1/auth/me` | session | current user |
| GET | `/api/v1/workspaces/current` | session | caller workspace only |
| GET | `/api/v1/workspaces/{id}` | session | 404 if not owner |
| PATCH | `/api/v1/workspaces/{id}` | session + CSRF | ignores body `user_id` |

JSON bodies larger than 1048576 bytes return 413. The limit rose in Stage 2 so a page document can be saved.

## Stage 2 endpoints

| Method | Path | Auth | Notes |
|---|---|---|---|
| GET | `/api/v1/workspace/tree` | session | caller folders, pages, placements |
| POST | `/api/v1/folders` | session + CSRF | ignores body `user_id` |
| PATCH | `/api/v1/folders/{id}` | session + CSRF | rename or move; cycle rejected |
| DELETE | `/api/v1/folders/{id}` | session + CSRF | trash folder and its pages |
| POST | `/api/v1/folders/{id}/restore` | session + CSRF | restore trashed folder |
| POST | `/api/v1/pages` | session + CSRF | creates version 1 |
| GET | `/api/v1/pages/{id}` | session | 404 if not owner or trashed |
| PUT | `/api/v1/pages/{id}` | session + CSRF | `base_version` and `idempotency_key`; 409 on conflict |
| PATCH | `/api/v1/pages/{id}` | session + CSRF | move page |
| DELETE | `/api/v1/pages/{id}` | session + CSRF | trash, same id kept |
| POST | `/api/v1/pages/{id}/restore` | session + CSRF | restore same id |
| GET | `/api/v1/pages/{id}/versions` | session | version list |
| POST | `/api/v1/pages/{id}/versions/{version_id}/restore` | session + CSRF | restore creates a new version |
| POST | `/api/v1/pages/{id}/undo` | session + CSRF | previous version becomes a new version |
| POST | `/api/v1/pages/{id}/placements` | session + CSRF | second folder reference, same page id |
| GET | `/api/v1/trash` | session | caller trash only |
| GET | `/api/v1/search?q=` | session | owner filter in SQL; empty query 422; snippet is readable page text, with the formula error instead of invalid formula source, and without code-block source |

## Stage 3 endpoints

| Method | Path | Auth | Notes |
|---|---|---|---|
| GET | `/api/v1/ai/settings` | session | consent, key last4, blank spend cap, provider capabilities; never the key |
| PUT | `/api/v1/ai/settings` | session + CSRF | consent, key, optional monthly cap in micros |
| GET | `/api/v1/ai/usage` | session | caller ledger only; snapshot `gpt-4o-mini-*` is priced; unknown model stores null cost |
| POST | `/api/v1/ai/proposals` | session + CSRF | 202; 403 when consent is off; no provider call; 429 when a set cap sees spend, an unpriced row, or a request that is still running |
| GET | `/api/v1/ai/proposals?page_id=` | session | newest proposals for one owned page (max 20); 404 for a page the caller does not own |
| GET | `/api/v1/ai/requests/{id}` | session | status and proposal when complete; a `running` row without a live worker is reconciled to `failed`/`interrupted` |
| POST | `/api/v1/ai/requests/{id}/cancel` | session + CSRF | sets a persistent `cancel_requested` flag, signals the in-memory event, and closes an in-flight provider socket |
| GET | `/api/v1/ai/proposals/{id}` | session | diff for the owner |
| POST | `/api/v1/ai/proposals/{id}/accept` | session + CSRF | writes a new page version; formula, code, link, list, quote, and rule blocks stay on the page, and unchanged headings/paragraphs keep their type and marks |
| POST | `/api/v1/ai/proposals/{id}/reject` | session + CSRF | leaves the page unchanged |
| POST | `/api/v1/ai/proposals/{id}/undo` | session + CSRF | restores the base document as a new version |

The monthly spend cap is soft by at most one request: the start check reads recorded ledger cost, and a request already in flight can finish above the cap by its own cost. Costs are rounded up to whole microdollars, and a cap value above 1,000,000 USD (1e12 micros) is rejected with 422.

## Stage 4 endpoints

| Method | Path | Auth | Notes |
|---|---|---|---|
| POST | `/api/v1/documents` | session + CSRF | multipart upload; content sniff (PDF/DOCX/TXT/MD), extension must match, 25 MB cap (`ATLAS_MAX_UPLOAD_MB`), SHA-256 stored, status `quarantined`, enqueues `document.parse` job |
| GET | `/api/v1/documents` | session | caller documents, newest first, max 200; `deleted` rows hidden |
| GET | `/api/v1/documents/{id}` | session | detail incl. `extracted_text`; 404 for other users |
| GET | `/api/v1/documents/{id}/download` | session | original bytes with `nosniff`; 404 for other users |
| POST | `/api/v1/documents/{id}/reindex` | session + CSRF | bumps `document_version`, clears chunks, re-queues parse; 409 `document_busy` while a parse job is queued/running |
| DELETE | `/api/v1/documents/{id}` | session + CSRF | removes row (chunks cascade), queued parse jobs, and the stored object |

Document statuses: `quarantined → parsing → indexed`; side states `needs_review` (no text layer), `failed_retryable`, `failed_permanent` (corrupt, spoofed content already rejected at upload, password-protected PDF, worker lost), `deleted`. The parse worker is `python -m atlas_api.worker` (started by `scripts/start.sh` and `scripts/start-atlas.ps1`); jobs are claimed `FOR UPDATE SKIP LOCKED` with up to 3 attempts and exponential backoff, and `running` jobs older than 15 minutes are reaped back to `queued` (or `failed_permanent` at the attempt cap). Chunk FTS uses `to_tsvector('simple', unaccent(section || ' ' || text))`; the query API is deferred to Stage 5.
