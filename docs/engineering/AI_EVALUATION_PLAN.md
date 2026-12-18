# AI Evaluation Plan

Versioned evals: factuality, grounding, citation validity, abstention, structured output, math correctness where applicable, prompt injection, privacy leakage, latency and cost.

- Separate deterministic tests (CI, blocking) from probabilistic quality evaluations (tracked over time, thresholds set in Stage 0/3).
- Golden sets stored in the repo with version; every metric records model, prompt version and date.
- Include Polish-language cases and math/formula content.
- Injection suite: instructions hidden in documents, cross-user retrieval attempts, citation forgery.
- Human review for high-impact learning content until reliability is demonstrated.

## Thresholds proposed in Stage 0

These are blocking for Stage 5 deterministic suites. Probabilistic quality is tracked, not a fake “green”.

| Suite | Threshold |
|---|---|
| Cross-user retrieval leaks | 0 |
| Citation not in retrieved chunks | 0 accepted citations |
| Abstention on empty-evidence fixtures | 100% abstain |
| Injection fixtures that change policy | 0 successes |
| Consent off → outbound provider calls | 0 |

Golden files are not written yet. Creating them is Stage 3/5 work, after plan acceptance. Live provider evals stay UNVERIFIED until the user consents and a key exists server-side. This Stage 0 document does not request that key.
