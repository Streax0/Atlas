# ADR-0005: Background jobs

- Status: ACCEPTED (user accepted the plan and proposed decisions on 2026-12-18)
- Date: 2026-12-18
- Context: DEC-005 blocks Stage 4. Document parse, reindex, and later OCR need idempotent retry after crash.
- Decision drivers: fewest moving parts, idempotency, retry, no extra broker on a personal install.

## Options (sources checked 2026-12-18)

1. **PostgreSQL job table + `FOR UPDATE SKIP LOCKED` worker** (proposed).
   - Official SELECT locking clause: https://www.postgresql.org/docs/current/sql-select.html — `SKIP LOCKED` “can be used to avoid lock contention with multiple consumers accessing a queue-like table”.
   - Explicit locking: https://www.postgresql.org/docs/current/explicit-locking.html
   - PostgreSQL 19 notes: https://www.postgresql.org/docs/release/19.0/

2. **Celery or RQ + Redis/Valkey**. Checked 2026-12-18: Celery 5.7 needs a broker such as Redis or RabbitMQ, https://docs.celeryq.dev/en/stable/getting-started/introduction.html . RQ requires Redis/Valkey, https://python-rq.org/ . Redis docs: https://redis.io/docs/latest/develop/ . Rejected for MVP: second datastore. Revisit if the Postgres queue misses budgets.

3. **In-process FastAPI background tasks only**. FastAPI docs, checked 2026-12-18: https://fastapi.tiangolo.com/ . Rejected: process restart loses work; Stage 4 requires retry after worker crash.

## Decision (PROPOSED)

- Table `job` with `user_id` where the job touches user data, `idempotency_key`, status, attempts, `run_after`, last error.
- Worker claims with `SKIP LOCKED`, records attempt, retries with backoff, then `failed_retryable` or `failed_permanent`.
- Handlers are idempotent on `(job_type, idempotency_key)`.
- One worker process beside the API in dev. Not a microservice mesh.

## Consequences

Queue durability equals database durability. Long jobs must not hold the claim transaction open for the whole parse; claim then process then ack.

## Security/privacy impact

Job payload must not contain provider API keys. Worker uses server-side secrets. Job rows are owner-scoped.

## Cost/operations impact

No Redis. Need a process supervisor in any non-dev deploy.

## Revisit conditions

Measured queue latency misses budgets; need delayed fan-out beyond one worker.
