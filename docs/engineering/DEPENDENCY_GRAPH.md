# Dependency graph and stage order

PROPOSED. Stages stay 0 → 11.

```
Stage 0 plan
  -> Stage 1 foundations (auth, ownership, i18n, CI, DB)
    -> Stage 2 workspace (needs auth, editor ADR, FTS)
      -> Stage 3 AI platform (needs auth, consent, keys)
        -> Stage 4 documents (needs storage, jobs, workspace optional attach)
          -> Stage 5 RAG (needs documents + AI + ACL)
            -> Stage 6 knowledge graph [proposed deferred]
              -> Stage 7 goals/paths/lessons (manual MVP; AI proposals deferred)
                -> Stage 8 exercises
                  -> Stage 9 deterministic reviews (FSRS ADR)
                    -> Stage 9 catalog/coverage/analytics [deferred]
                      -> Stage 10 planner [deferred]
                        -> Stage 11 release readiness
```

Hard dependencies:

- Stage 2 search depends on DEC-006 FTS.
- Stage 3 live verification depends on user consent and a provider key; build can proceed with UNVERIFIED.
- Stage 4 depends on DEC-003 storage and DEC-005 jobs.
- Stage 5 depends on Stage 3+4.
- Stage 7 manual tree can start after workspace; AI proposals wait.
- Stage 9 depends on DEC-012.
- Stage 11 depends on DEC-001 production hosting and user consent to deploy.
