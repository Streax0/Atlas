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

JSON bodies larger than 65536 bytes return 413.
