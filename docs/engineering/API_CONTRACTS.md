# API Contracts

REST `/api/v1` unless ADR says otherwise. OpenAPI is the source of truth; client types are generated from it.

- Consistent error envelope: `code`, `message`, `request_id`, field errors.
- Cursor pagination, stable sorting, filters.
- Idempotency keys for retryable effects; optimistic concurrency (ETag/version) for page edits.
- Server-side object authorization on every endpoint; never trust client-supplied ownership IDs.
- Rate limits, request size limits, documented deprecation.
- Long operations (upload processing, AI generation) are asynchronous with a status resource; streaming where useful.
- Contract tests plus IDOR tests for every resource type.
