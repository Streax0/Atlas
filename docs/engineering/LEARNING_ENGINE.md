# Learning Engine

Scheduling and scoring are deterministic, versioned and reproducible. AI explains/proposes but does not silently mutate authoritative state.

- Spaced repetition considers difficulty, recall quality, confidence, elapsed time, lapses, deadline and history. Candidate algorithm: FSRS (verify license, docs and maturity in an ADR; DEC-012). Not a fixed 1-3-7-14 ladder.
- Events are append-only; schedules are recomputable from events + algorithm version. Changing the algorithm version never rewrites history.
- Metrics have written definitions and show uncertainty; small samples are labeled, not over-interpreted: retention, accuracy, recall speed, transfer, independence, learning efficiency, regularity.
- Self-assessment is stored separately from measured results.
- No unsupported causal claims from observational data.
- Method catalog entries: mechanism, use, limits, time cost, evidence quality. Dual N-Back only with a caveat about uncertain transfer.
