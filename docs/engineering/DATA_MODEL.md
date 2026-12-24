# Domain/Data Model

Stage 0 entity-level model. ACCEPTED with the plan on 2026-12-18. Stage 1 migrations cover identity and the default workspace. Migration `0005_ai_platform` stores consent, encrypted provider keys, AI requests, the usage ledger, and proposals. Migration `0006_ai_bigint_cancel` widens `monthly_cap_micros`/`cost_micros` to BigInteger (caps above ~$2147 no longer overflow) and adds a persistent `cancel_requested` flag on AI requests. Migration `0007_documents` adds `documents` (owner, workspace, filename, MIME, size, SHA-256, storage key, status, version, parser version, page count, extracted text, status detail), `document_chunks` (document id + version + chunk index unique, page/section, char offsets, text, TSVECTOR `search_vector` with GIN index), `document_events` (status transition audit), and `jobs` (typed, idempotent work queue used by `document.parse`).

## Domain map

- Identity: User, Session, AuditEvent
- Workspace: Workspace, Folder, Page, Block, PageVersion, PageLink
- Files: Attachment, Document, DocumentVersion, DocumentChunk, SourceReference
- Learning: Goal, LearningPath, PathNode, Lesson, Exercise, ExerciseAttempt, RevisionItem, RevisionEvent
- AI: AIProviderConfig, AIRequest, UsageLedger, AIProposal
- Ops: Job, UsageLedger

Deferred entities (not MVP): Topic, TopicRelation, LearningMethod, MethodEvidence, KnowledgeState, KnowledgeAssessment, StudySession, CalendarEvent, Resource, AIModel routing catalog beyond OpenAI.

## Principles

- Every user-owned row has `user_id`. Session is the only source of ownership.
- UUID primary keys, `created_at`/`updated_at`, `version` where optimistic concurrency is required (Page).
- Soft delete for user content; hard delete removes files, chunks, FTS rows, derived AI context.
- Learning events append-only. Schedules derived from events + `algorithm_version`.
- AI and derived rows store model/prompt/algorithm version.

## Stage 2 physical tables

Migration `0003_workspace_pages` adds `folders`, `pages`, `blocks`, `page_versions`, `page_links`, `page_placements`, and `page_save_receipts`. Every one of those tables has `user_id` NOT NULL. A page stores canonical Tiptap JSON in `pages.content` and a plain-text projection in `pages.plain_text`. `pages.search_vector` uses PostgreSQL `simple` plus `unaccent`. `page_placements` shows the same page id in a second folder without copying the page. Delete sets `deleted_at`; restore clears it and keeps the same id. An accepted save increments `pages.version` and inserts `page_versions` in the same transaction. A stale `base_version` returns 409 and does not overwrite. The same `idempotency_key` returns the already saved page only while that receipt is still the current page version. A replay after a later save returns 409. Migration `0004_trash_folder` adds `pages.trash_folder_id` so restoring a folder does not revive a page that was trashed earlier.

## Stage 1 physical tables

Migration `0001_identity` creates: `users`, `sessions`, `login_throttles`, `workspaces`, `audit_events`. Migration `0002_csrf_challenges` adds `csrf_challenges` for server-issued pre-session CSRF tokens.

- `users.email` unique, `password_hash` Argon2id. User is the owner of itself.
- `sessions.user_id` NOT NULL. Stores `token_hash` and `csrf_hash`, never the raw cookie.
- `workspaces.user_id` NOT NULL. Default row created at registration.
- `audit_events.user_id` nullable so a failed login for an unknown email can be recorded without a note body.
- `login_throttles` is keyed by email + IP before a session exists. It is not a user content table.
- `csrf_challenges` stores hashed, expiring tokens issued by `GET /api/v1/auth/csrf`. It has no `user_id` because the caller is not signed in yet.
- Login deletes every existing session for that user, then issues a new session id.

Upgrade and downgrade are tested on empty database `atlas_migrate`.

## Entities

| Entity | Owner | Key relations | Delete |
|---|---|---|---|
| User | self | email unique | hard after export window, Stage 11 |
| Session | user_id | hashed session id | logout / expiry |
| Workspace | user_id | one default workspace per user in MVP | cascade soft |
| Folder | user_id | parent folder nullable, workspace_id | trash then hard |
| Page | user_id | folder_id, version int | trash then hard |
| Block | user_id | page_id, position, type, json | with page |
| PageVersion | user_id | page_id, snapshot | retain until hard delete |
| PageLink | user_id | from_page, to_page | with either page |
| Attachment | user_id | page_id optional, storage key, checksum | hard removes object |
| Document | user_id | storage key, checksum, status | hard removes object |
| DocumentVersion | user_id | document_id, parser_version | with document |
| DocumentChunk | user_id | document_version_id, page, offsets, tsv | with document |
| SourceReference | user_id | chunk or page, version, offsets | with source |
| AIProviderConfig | user_id | provider name, encrypted key ref | with user |
| AIRequest | user_id | provider, status, token counts | retain ledger window |
| UsageLedger | user_id | request_id, cost fields | retain ledger window |
| Goal / LearningPath / PathNode | user_id | tree FKs | trash |
| Lesson | user_id | path node | trash |
| Exercise / ExerciseAttempt | user_id | lesson optional | attempts append-only |
| RevisionEvent | user_id | item id, rating, ts | append-only |
| RevisionItem | user_id | derived due, algorithm_version | recompute |
| AIProposal | user_id | target page, diff, status | with page |
| Job | user_id nullable | idempotency_key unique | retain for audit window |
| AuditEvent | user_id nullable | action, request_id | retain, no note bodies |

Indexes (planned): `(user_id, id)` on owned tables; FTS GIN on page text and chunk tsv; unique `(user_id, email)` not needed if email is global unique on User.

Transactions: page save + version insert in one transaction; job claim uses `SKIP LOCKED`.

Upgrade and rollback tests belong to Stage 1+.
