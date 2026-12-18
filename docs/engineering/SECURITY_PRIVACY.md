# Security and Privacy

Stage 0 threat model. Implementation evidence comes later. OWASP Top 10 current version checked 2026-12-18: 2025, https://owasp.org/www-project-top-ten/

## Assets

User notes, uploaded originals, extracted text, session cookies, password hashes, AI provider keys, usage ledger, backups.

## Trust boundaries

1. Browser ↔ API
2. API ↔ PostgreSQL
3. API/worker ↔ local file store
4. Worker ↔ parsers (untrusted files)
5. API ↔ external AI provider (only after consent)
6. Operator backup media

## STRIDE (summary)

| Boundary | Threat | Mitigation |
|---|---|---|
| Browser–API | Spoofed session, CSRF, XSS | HttpOnly cookie, CSRF token, sanitize render, CSP later |
| Browser–API | IDOR | server ACL, ignore client `user_id` |
| API–DB | SQLi | bound parameters / ORM |
| Upload | MIME spoof, zip bomb, oversized | sniff, limits, quarantine |
| API/worker outbound | SSRF via URL fetch or parser | no user-controlled fetch in MVP; allowlist and block link-local/metadata IPs if fetch is added |
| Parser | malicious file | no code execution from documents; timeouts |
| RAG | prompt injection | retrieved text as delimited data |
| RAG | cross-user retrieval | ACL in the query |
| AI egress | secret/PII leak | consent default off, preview, redaction, ledger |
| Logs | secret leak | redact keys, cookies, note bodies |
| Backup | stolen disk | encrypt at rest (DEC-013 proposed) |

## Baseline checklist

- [x] Threat model with assets and trust boundaries (this file, Stage 0)
- [x] Secrets only server-side; `.env.example` without values; secret scanning in CI (`scripts/secret-scan.sh`, 2026-12-18)
- [x] Sessions/cookies hardened; CSRF protection; strict CORS; security headers (Stage 1 tests and response headers)
- [ ] Markdown/HTML rendering sanitized
- [ ] AI keys encrypted at rest; never logged
- [ ] Data sent to AI providers: consent, preview, ledger
- [ ] Encryption in transit and at rest for user data and backups
- [x] Dependency and license scanning — 2026-12-18 local inventory, no paid scanner. npm lockfile: 180 packages, all with a license field. Python venv: 44 distributions, all with license metadata. Recorded non-permissive licenses: `psycopg` and `psycopg-binary` LGPL-3.0-only; `lightningcss` packages and `certifi` MPL-2.0. Local `npm audit` reported 0 vulnerabilities on 2026-12-18.

Stage 1 must start the unchecked items that belong to foundations (secrets, sessions, headers, CI scans). Upload/AI items land in their stages.
