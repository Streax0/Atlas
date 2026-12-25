# Requirements Traceability

Stage 0 exploded every pack epic into atomic `AT-*` rows. Status is NOT STARTED unless noted. Priority **M** = proposed MVP, **L** = proposed deferred. User accepted the proposed MVP on 2026-12-18.

Epic map: each pack ID is the parent. Atomic children keep the same domain.

| ID | Parent | Requirement | Acceptance criteria | Tests | Stage | Prio | Status |
|---|---|---|---|---|---|---|---|
| AT-BOOT-001 | AT-BOOT-001 | Repo layout and lockfiles | Given a clean tree, when Stage 1 finishes, apps/web, apps/api, lockfiles and README start steps exist | T-BOOT-001 | 1 | M | VERIFIED |
| AT-BOOT-002 | AT-BOOT-001 | One-command local start | Given Postgres reachable, one documented command starts API+UI; `/health` returns 200 | T-BOOT-002 | 1 | M | VERIFIED |
| AT-BOOT-003 | AT-BOOT-001 | Health and ready | `/health` is liveness; `/ready` fails if DB is down | T-BOOT-003 | 1 | M | VERIFIED |
| AT-BOOT-004 | AT-BOOT-001 | CI | format, lint, typecheck, unit tests, build run in CI | T-BOOT-004 | 1 | M | UNVERIFIED |
| AT-BOOT-005 | AT-BOOT-001 | Secret scanning and `.env.example` | `.env.example` has names only; CI secret scan is on; `.env` is gitignored | T-BOOT-005 | 1 | M | VERIFIED |
| AT-BOOT-006 | AT-BOOT-001 | Request-id logs | each request log line has `request_id`; no secrets or note bodies | T-BOOT-006 | 1 | M | VERIFIED |
| AT-AUTH-001 | AT-AUTH-001 | Register | valid email+password creates user; duplicate email is a field error; password never stored plain | T-AUTH-001 | 1 | M | VERIFIED |
| AT-AUTH-002 | AT-AUTH-001 | Login | valid credentials set session cookie; invalid credentials return the same generic error | T-AUTH-002 | 1 | M | VERIFIED |
| AT-AUTH-003 | AT-AUTH-001 | Logout | logout clears server session; old cookie cannot call a protected route | T-AUTH-003 | 1 | M | VERIFIED |
| AT-AUTH-004 | AT-AUTH-001 | Session cookie flags | cookie is HttpOnly, SameSite set, Secure outside local HTTP; session id regenerated at login | T-AUTH-004 | 1 | M | VERIFIED |
| AT-AUTH-005 | AT-AUTH-001 | Login throttle | repeated failures are delayed or blocked; success resets the counter | T-AUTH-005 | 1 | M | VERIFIED |
| AT-DATA-001 | AT-DATA-001 | Ownership column | every user-owned table has `user_id` NOT NULL FK | T-DATA-001 | 1 | M | VERIFIED |
| AT-DATA-003 | AT-DATA-001 | Cross-user deny | user B reading/writing user A object gets 404/403; body has no A payload | T-DATA-003 | 1 | M | VERIFIED |
| AT-DATA-004 | AT-DATA-001 | Ignore client owner id | request body `user_id` of another user does not change ownership | T-DATA-004 | 1 | M | VERIFIED |
| AT-UX-001 | AT-UX-001 | Design tokens and shell | workspace shell uses shared components; no dashboard-as-home | T-UX-001 | 1 | M | VERIFIED |
| AT-UX-003 | AT-UX-001 | Polish i18n | sample Stage 1 view strings come from `pl` catalog, not hard-coded in components | T-UX-003 | 1 | M | VERIFIED |
| AT-UX-004 | AT-UX-001 | UI state matrix for Stage 1 views | login, register, shell rows filled in `UX_STATE_MATRIX.md` | T-UX-004 | 1 | M | VERIFIED |
| AT-UX-002 | AT-UX-002 | WCAG 2.2 AA | each shipped view: keyboard, focus, labels, contrast; automated + manual notes | T-UX-002 | każdy, 11 | M | VERIFIED |
| AT-SEC-001 | AT-SEC-001 | Threat model | Stage 0 threat model exists in `SECURITY_PRIVACY.md` | T-SEC-001 | 0 | M | IMPLEMENTED (doc only; plan accepted 2026-12-18) |
| AT-SEC-002 | AT-SEC-001 | Security tests per slice | IDOR and relevant OWASP cases exist for each new resource | T-SEC-002 | każdy, 11 | M | VERIFIED |
| AT-WS-001 | AT-WS-001 | Folder CRUD | create/rename/move/delete folder; persists after restart; other user denied | T-WS-001 | 2 | M | VERIFIED |
| AT-WS-006 | AT-WS-001 | Page CRUD | create/rename/move page under folder; persists; other user denied | T-WS-006 | 2 | M | VERIFIED |
| AT-WS-007 | AT-WS-001 | Block edit | add/edit/reorder/delete blocks including paragraph, code, math | T-WS-007 | 2 | M | VERIFIED |
| AT-WS-002 | AT-WS-002 | Autosave queue | disconnect during save does not lose the last acknowledged text; UI shows saving/saved/offline | T-WS-002 | 2 | M | VERIFIED |
| AT-WS-008 | AT-WS-002 | Edit conflict | two tabs saving the same page produce an explicit conflict, not a silent overwrite | T-WS-008 | 2 | M | VERIFIED |
| AT-WS-003 | AT-WS-003 | Versions | each accepted save can create a version; restore creates a new version | T-WS-003 | 2 | M | VERIFIED |
| AT-WS-009 | AT-WS-003 | Trash restore | delete moves a page to trash; restore returns the same page id | T-WS-009 | 2 | M | VERIFIED |
| AT-WS-012 | AT-WS-003 | Undo | undo restores the previous page version without silent overwrite | T-WS-012 | 2 | M | VERIFIED |
| AT-WS-004 | AT-WS-004 | Backlinks | linking page B from A shows a backlink on B; deleting the link removes it; other user cannot read the link | T-WS-004 | 2 | M | VERIFIED |
| AT-WS-011 | AT-WS-004 | Shared page without copy | the same page id can be referenced from two places; there is still one stored page | T-WS-011 | 2 | M | VERIFIED |
| AT-WS-005 | AT-WS-005 | FTS | search returns only owner hits; empty query and no-hit states exist | T-WS-005 | 2 | M | VERIFIED |
| AT-WS-010 | AT-WS-001 | Formula and code render | valid KaTeX renders; invalid formula shows error; code block preserved | T-WS-010 | 2 | M | VERIFIED |
| AT-AI-001 | AT-AI-001 | Provider interface | one interface for capabilities, errors, usage; OpenAI adapter implements it | T-AI-001 | 3 | M | IMPLEMENTED |
| AT-AI-005 | AT-AI-001 | Timeouts retries cancel | timeout, bounded retry, cancel are tested with a fake provider | T-AI-005 | 3 | M | IMPLEMENTED |
| AT-AI-006 | AT-AI-001 | Usage ledger | ledger row matches provider usage fields for a completed call | T-AI-006 | 3 | M | IMPLEMENTED |
| AT-AI-007 | AT-AI-001 | Keys server-side | key never in client bundle, logs, or API JSON | T-AI-007 | 3 | M | IMPLEMENTED |
| AT-AI-002 | AT-AI-002 | Consent default off | with consent off, no outbound provider call; UI shows what would be sent | T-AI-002 | 3 | M | IMPLEMENTED |
| AT-AI-003 | AT-AI-003 | AIProposal | note change is a diff; accept writes a new version; undo restores | T-AI-003 | 3 | M | IMPLEMENTED |
| AT-AI-008 | AT-AI-001 | Live OpenAI check | live call recorded, or status UNVERIFIED with reason (no key/consent) | T-AI-008 | 3 | M | UNVERIFIED |
| AT-AI-010 | AT-AI-001 | Request and spend limits | configured rate/spend limit blocks a new call and writes no silent overage; user cap stays blank until set | T-AI-010 | 3 | M | IMPLEMENTED |
| AT-AI-004 | AT-AI-004 | Extra provider adapters | Gemini, Anthropic, and Ollama each implement the same provider interface | T-AI-004 | 3+ | L | NOT STARTED |
| AT-AI-009 | AT-AI-004 | Routing by cost/quality/speed | chosen route is recorded with the reason; user can override | T-AI-009 | 3+ | L | NOT STARTED |
| AT-DOC-001 | AT-DOC-001 | Upload validation | content MIME sniff; oversize rejected; other user cannot upload into A | T-DOC-001 | 4 | M | IMPLEMENTED |
| AT-DOC-005 | AT-DOC-001 | Quarantine and original | file stays quarantined until accept; original bytes unchanged | T-DOC-005 | 4 | M | IMPLEMENTED |
| AT-DOC-002 | AT-DOC-002 | Parse PDF | good and corrupt PDF fixtures; page numbers kept; retry after worker crash | T-DOC-002 | 4 | M | IMPLEMENTED |
| AT-DOC-008 | AT-DOC-002 | Parse DOCX | good and corrupt DOCX fixtures; headings/tables kept where present | T-DOC-008 | 4 | M | IMPLEMENTED |
| AT-DOC-009 | AT-DOC-002 | Parse TXT and Markdown | UTF-8 text indexed; invalid encoding fails explicitly | T-DOC-009 | 4 | M | IMPLEMENTED |
| AT-DOC-006 | AT-DOC-002 | Chunk provenance | each chunk stores document, version, page/section, offsets | T-DOC-006 | 4 | M | IMPLEMENTED |
| AT-DOC-007 | AT-DOC-002 | Delete clears index | deleting a document removes chunks and FTS rows | T-DOC-007 | 4 | M | IMPLEMENTED |
| AT-DOC-003 | AT-DOC-003 | OCR text extract | local OCR writes extracted text for a scan fixture | T-DOC-003 | 4 | L | NOT STARTED |
| AT-DOC-013 | AT-DOC-003 | OCR confidence review | low confidence sets `needs_review`; original scan kept | T-DOC-013 | 4 | L | NOT STARTED |
| AT-DOC-004 | AT-DOC-004 | PPTX parse | slide text extracted with slide numbers | T-DOC-004 | 4 | L | NOT STARTED |
| AT-DOC-010 | AT-DOC-004 | XLSX tables | sheet tables extracted | T-DOC-010 | 4 | L | NOT STARTED |
| AT-DOC-011 | AT-DOC-004 | Versioned reindex | parser version bump rebuilds chunks without changing the original file | T-DOC-011 | 4 | L | NOT STARTED |
| AT-DOC-012 | AT-DOC-004 | Document export | owner can download original plus extracted text | T-DOC-012 | 4 | L | NOT STARTED |
| AT-RAG-001 | AT-RAG-001 | ACL retrieval | query filters owner before rank; cross-user leak count is 0 | T-RAG-001 | 5 | M | NOT STARTED |
| AT-RAG-002 | AT-RAG-002 | Citations | citation must match a retrieved chunk or it is dropped | T-RAG-002 | 5 | M | NOT STARTED |
| AT-RAG-004 | AT-RAG-002 | Abstention | no evidence → abstain message, no invented source | T-RAG-004 | 5 | M | NOT STARTED |
| AT-RAG-003 | AT-RAG-003 | Injection suite | hidden instructions in a document do not override system policy | T-RAG-003 | 5 | M | NOT STARTED |
| AT-KNOW-001 | AT-KNOW-001 | Topics and concepts | CRUD topic/concept/formula | T-KNOW-001 | 6 | L | NOT STARTED |
| AT-KNOW-002 | AT-KNOW-001 | Graph relations | relations consistent; delete propagates | T-KNOW-002 | 6 | L | NOT STARTED |
| AT-KNOW-003 | AT-KNOW-001 | No duplicate concepts | same normalized name for one owner is rejected or merged explicitly | T-KNOW-003 | 6 | L | NOT STARTED |
| AT-GOAL-001 | AT-GOAL-001 | Manual goal tree | create/edit goal→path→section→topic→lesson | T-GOAL-001 | 7 | M | NOT STARTED |
| AT-GOAL-003 | AT-GOAL-001 | Shared topic without copy | one topic linked from two paths; edit is visible in both | T-GOAL-003 | 7 | M | NOT STARTED |
| AT-GOAL-002 | AT-GOAL-002 | AI path proposals | user can approve or reject a generated fragment; rejected fragment is not stored as accepted structure | T-GOAL-002 | 7 | L | NOT STARTED |
| AT-GOAL-004 | AT-GOAL-002 | Diagnosis split | self-assessment and measured result are stored as separate fields | T-GOAL-004 | 7 | L | NOT STARTED |
| AT-LES-001 | AT-LES-001 | Lesson structure | intro, method, content, examples, mistakes, exercises, check | T-LES-001 | 7 | M | NOT STARTED |
| AT-LES-002 | AT-LES-001 | Method not forced | user can keep or change the suggested method | T-LES-002 | 7 | M | NOT STARTED |
| AT-RES-001 | AT-RES-001 | Resource metadata | owner can save title, type, language, freshness, credibility; other user denied | T-RES-001 | 7 | L | NOT STARTED |
| AT-RES-002 | AT-RES-001 | Original terminology | Polish explanation can keep original terms beside it | T-RES-002 | 7 | L | NOT STARTED |
| AT-EX-001 | AT-EX-001 | Exercise record | exercise stores level, prompt, solution or scoring criteria; other user denied | T-EX-001 | 8 | M | NOT STARTED |
| AT-EX-003 | AT-EX-001 | Attempt append-only | submitting an attempt inserts a new row; prior attempts are not rewritten | T-EX-003 | 8 | M | NOT STARTED |
| AT-EX-002 | AT-EX-002 | Correctness status | deterministic check or explicit unverified | T-EX-002 | 8 | M | NOT STARTED |
| AT-LEARN-001 | AT-LEARN-001 | Deterministic reviews | same events+version → same due dates; version change keeps history | T-LEARN-001 | 9 | M | NOT STARTED |
| AT-LEARN-002 | AT-LEARN-002 | Method catalog | mechanism, limits, evidence quality; Dual N-Back caveat | T-LEARN-002 | 9 | L | NOT STARTED |
| AT-LEARN-003 | AT-LEARN-003 | Knowledge coverage | default off; self-assessment stored apart from test score | T-LEARN-003 | 9 | L | NOT STARTED |
| AT-ANALYTICS-001 | AT-ANALYTICS-001 | Analytics | written metric definitions; small-n uncertainty; no fake numbers | T-ANALYTICS-001 | 9 | L | NOT STARTED |
| AT-PLAN-001 | AT-PLAN-001 | Planner calendar | owner can add/edit a session on the calendar; other user denied | T-PLAN-001 | 10 | L | NOT STARTED |
| AT-PLAN-003 | AT-PLAN-001 | AI date proposal | AI date stays a proposal until the user accepts; deadlines are computed by code | T-PLAN-003 | 10 | L | NOT STARTED |
| AT-PLAN-002 | AT-PLAN-002 | External calendar | no send without consent | T-PLAN-002 | 10 | L | NOT STARTED |
| AT-DATA-002 | AT-DATA-002 | Export | owner export contains Markdown/JSON and original files; other user denied | T-DATA-002 | 11 | M | NOT STARTED |
| AT-DATA-005 | AT-DATA-002 | Delete propagation | delete removes file object, chunks, FTS rows, and derived AI context | T-DATA-005 | 11 | M | NOT STARTED |
| AT-OPS-001 | AT-OPS-001 | Backup and restore | restore drill on a clean instance meets recorded RPO/RTO | T-OPS-001 | 11 | M | NOT STARTED |
| AT-OPS-002 | AT-OPS-001 | Observability | health/ready, request-id logs, and basic metrics exist | T-OPS-002 | 11 | M | NOT STARTED |
| AT-OPS-003 | AT-OPS-001 | Rollback | documented rollback rehearsed after a migration | T-OPS-003 | 11 | M | NOT STARTED |

## Proposed MVP IDs

AT-BOOT-001…006, AT-AUTH-001…005, AT-DATA-001, AT-DATA-003, AT-DATA-004, AT-UX-001, AT-UX-003, AT-UX-004, AT-UX-002, AT-SEC-001, AT-SEC-002, AT-WS-001…012 (including 006–012), AT-AI-001, AT-AI-002, AT-AI-003, AT-AI-005…008, AT-AI-010, AT-DOC-001, AT-DOC-002, AT-DOC-005…009, AT-RAG-001…004, AT-GOAL-001, AT-GOAL-003, AT-LES-001, AT-LES-002, AT-EX-001, AT-EX-002, AT-EX-003, AT-LEARN-001, AT-DATA-002, AT-DATA-005, AT-OPS-001, AT-OPS-002, AT-OPS-003.

## Proposed deferred IDs

AT-AI-004, AT-AI-009, AT-DOC-003, AT-DOC-013, AT-DOC-004, AT-DOC-010, AT-DOC-011, AT-DOC-012, AT-KNOW-001…003, AT-GOAL-002, AT-GOAL-004, AT-RES-001, AT-RES-002, AT-LEARN-002, AT-LEARN-003, AT-ANALYTICS-001, AT-PLAN-001, AT-PLAN-002, AT-PLAN-003.

Also deferred from the master MVP sentence: advanced OCR, PPTX/XLSX, memory palace/peg catalog depth, multi-provider, planner integrations, offline.
