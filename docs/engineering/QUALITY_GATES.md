# Quality Gates

A gate may be BLOCKED; never weaken it.

## G1 Design
- [ ] Requirement IDs and acceptance criteria written
- [ ] UX states defined (`UX_STATE_MATRIX.md`), data and ACL designed, threats considered

## G2 Implementation
- [ ] Persistence real (migration + rollback), server-side ACL, validation, error handling
- [ ] No mocks/stubs/dead buttons/fake data in production paths

## G3 Verification
- [ ] Unit / integration / contract / E2E as risk requires
- [ ] lint, typecheck, build green (commands and results recorded)
- [ ] Browser check: no critical console errors, desktop and narrow viewport
- [ ] Accessibility (keyboard, focus, labels, contrast) and security tests relevant to the slice
- [ ] Independent review done, critical/high findings closed

## G4 Release
- [ ] Backup/restore evidence, migration and rollback plan
- [ ] Observability (logs with request IDs, health/readiness, metrics)
- [ ] Docs, ledger and traceability updated; evidence stored
