# Operations and Release

Stage 0 fills targets. User accepted the plan on 2026-12-18. Production hosting remains open (DEC-001).

## Environments

- dev: local API, UI, Postgres, file directory
- test: same stack, disposable DB
- staging/prod: not chosen (DEC-001)

## Performance budgets (proposed, measure in later stages)

| Budget | Target |
|---|---|
| Authenticated API read p95 | ≤ 200 ms on dev hardware, excluding AI |
| Autosave ack p95 | ≤ 300 ms |
| Workspace search p95 | ≤ 400 ms at 10k blocks for one user |
| First contentful workspace view | ≤ 2.5 s on local desktop Chrome |
| Document upload accept | ≤ 2 s to return `uploaded` for a 10 MB file |

AI latency is provider-bound and tracked separately, not in these budgets.

## RPO / RTO (proposed)

| Target | Dev | Production (when hosted) |
|---|---|---|
| RPO | 24 h (daily DB dump + file copy) | 24 h until the user sets a tighter value |
| RTO | 4 h to restore onto a clean instance | 4 h |

Backups include database and file root. A restore drill is a Stage 11 exit item. Instant wipe from immutable backups is not promised.

## Still open

Deploy method, production backup schedule, notification channel, on-call. Single-user: a local log plus optional later notification; channel unset.

## CI (Stage 1)

format, lint, typecheck, tests, build, secret scan, dependency/license scan.
