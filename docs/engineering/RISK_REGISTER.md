# Risk Register

Updated in Stage 0. All remain Open.

| ID | Risk | Likelihood | Impact | Mitigation | Status |
|---|---|---|---|---|---|
| R-001 | Duży zakres | High | High | Vertical slices, MVP cut, stage gates | Open |
| R-002 | Koszty providerów AI | Medium | High | Consent, ledger, user-set monthly cap (blank until user) | Open |
| R-003 | Prompt injection | High | High | Content as data, ACL before retrieval, injection suite | Open |
| R-004 | Utrata danych | Low | Critical | Versions, trash, backup, restore drill | Open |
| R-005 | Wyciek między użytkownikami | Low | Critical | `user_id` everywhere, IDOR tests | Open |
| R-006 | Halucynacje w lekcjach i zadaniach | High | High | Validator or unverified status | Open |
| R-007 | Dryf agenta i utrata kontekstu | High | Medium | CURRENT_STATE, handoff, A0 proposed | Open |
| R-008 | Zielone testy bez dowodu | Medium | High | Evidence in ledger, no weakened tests | Open |
| R-009 | Słaba jakość OCR/parsowania | Medium | Medium | OCR deferred; corrupt fixtures; original kept | Open |
| R-010 | Lock-in edytora/providera | Medium | Medium | JSON/Markdown export, provider interface | Open |
| R-011 | Wyciek sekretów | Low | Critical | Server-side keys, secret scan | Open |
| R-012 | Nieaktualne wersje z pamięci modelu | High | Medium | ADR sources dated 2026-12-18; re-check at pin | Open |
| R-013 | Niska jakość tekstów po polsku | Medium | Medium | PL evals later; UI catalogs | Open |
| R-014 | Brak Postgres/Docker na VM Stage 0 | High | High | Stage 1 blocked until DB exists in the implementation environment | Open |
| R-015 | Brak `grok` CLI | High | Low | Read rules/skills explicitly; do not run `atlas_loop.sh` until `grok` exists | Open |
| R-016 | FSRS fuzzing breaks determinism | Medium | High | ADR-0008: `enable_fuzzing=False` | Open |
| R-017 | Tiptap Pro license creep | Low | Medium | MIT packages only | Open |
