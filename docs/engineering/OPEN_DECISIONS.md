# Open Decisions

User accepted the Stage 0 plan on 2026-12-18, including the proposed defaults. DEC-011 numeric monthly cap remains blank.

| ID | Decision | Options | Recommendation (accepted 2026-12-18) | Blocks | Status |
|---|---|---|---|---|---|
| DEC-001 | Hosting | self-host / VPS / managed | Dev: local Postgres + API + UI. Production hosting still open until budget is known | 11 (dev: 1) | ACCEPTED |
| DEC-002 | Auth | self-host / managed | Self-hosted email+password, Argon2id, server session cookie. See ADR-0002 | 1 | ACCEPTED |
| DEC-003 | Storage | local dev / S3-compatible | Local filesystem on dev; S3-compatible later. ADR-0003 | 4 | ACCEPTED |
| DEC-004 | Editor | Tiptap / Lexical / other | Tiptap MIT + KaTeX; Lexical fallback. ADR-0004 | 2 | ACCEPTED |
| DEC-005 | Jobs | worker/broker options | Postgres `SKIP LOCKED` worker. ADR-0005 | 4 | ACCEPTED |
| DEC-006 | Search/vector | Postgres FTS / pgvector / external | FTS first; pgvector only after eval. ADR-0006 | 2, 5 | ACCEPTED |
| DEC-007 | Offline | none / partial / full | None in MVP; autosave queue | 2 | ACCEPTED |
| DEC-008 | OCR | local / managed | Defer advanced OCR; later local Tesseract. ADR-0009 | 4 | ACCEPTED |
| DEC-009 | Użytkownicy | jeden / wielu | One user product; multi-user data model from day one | 1 | ACCEPTED |
| DEC-010 | Język UI i treści | PL / PL+EN / pełne i18n | Polish UI default; i18n catalogs from Stage 1 | 1 | ACCEPTED |
| DEC-011 | Budżet i limity AI | stały limit / brak / per-provider | Monthly cap with ledger warning. **Numeric cap left blank by the user on 2026-12-18** | 3 | ACCEPTED (cap blank) |
| DEC-012 | Algorytm powtórek | FSRS / SM-2 / własny | FSRS `fsrs` 6.3.4 MIT, fuzzing off. ADR-0008 | 9 | ACCEPTED |
| DEC-013 | Dane wrażliwe | czy dozwolone w notatkach | Assume they may appear; encrypt in transit and at rest; backups | 1 | ACCEPTED |

## Blocking questions for the user (one batch)

Answered by plan acceptance on 2026-12-18. Defaults accepted. DEC-011 number left blank.

1. DEC-001: confirm local dev, and leave production hosting open?
2. DEC-002: accept self-hosted session auth (ADR-0002)?
3. DEC-003: accept local files on dev?
4. DEC-009: one user, multi-user schema?
5. DEC-010: Polish UI default?
6. DEC-011: what monthly AI cap, if any? (number blank)
7. DEC-012: accept FSRS proposal for Stage 9?
8. DEC-013: assume sensitive notes and require encryption at rest?

Also required before Stage 1: accept or change MVP scope, autonomy level, and loop limits in `APPROVED_PLAN.md`.
