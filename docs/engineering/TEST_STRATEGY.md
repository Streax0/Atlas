# Test Strategy

- Unit: domain rules, scheduler, scoring, parsing helpers.
- Integration: DB, storage, jobs, migrations (upgrade and rollback).
- Contract: API against OpenAPI, adapters against the provider interface.
- Browser E2E: critical journeys (login, write and autosave, upload, ask with citations, practice).
- Security: IDOR/tenant isolation, upload abuse, SSRF, XSS, CSRF, SQLi, prompt injection.
- Accessibility: keyboard, focus, labels, contrast, screen reader for main flows.
- Performance: budgets from Stage 0, measured not guessed.
- AI evals: grounding, abstention, schema, injection (`AI_EVALUATION_PLAN.md`).
- Restore drills: regular, recorded.

Mocked provider tests do not prove live integration.
