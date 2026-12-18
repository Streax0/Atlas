# ADR-0008: Spaced-repetition algorithm

- Status: ACCEPTED (user accepted the plan and proposed decisions on 2026-12-18)
- Date: 2026-12-18
- Context: DEC-012 blocks Stage 9. Spec forbids a fixed 1-3-7-14 ladder. Scheduler must be deterministic, versioned, and reproducible.
- Decision drivers: license, maintained implementation, deterministic replay from events, no silent history rewrite.

## Options (sources checked 2026-12-18)

1. **FSRS via `fsrs` (py-fsrs)** (proposed).
   - PyPI: https://pypi.org/project/fsrs/ — version 6.3.4 (uploaded 2026-11-29), **MIT License**, Python >=3.10.
   - Source: https://github.com/open-spaced-repetition/py-fsrs/
   - LICENSE file: https://github.com/open-spaced-repetition/py-fsrs/blob/main/LICENSE — MIT, Copyright (c) 2022 Open Spaced Repetition.
   - API docs: https://open-spaced-repetition.github.io/py-fsrs/fsrs.html
   - Ratings Again/Hard/Good/Easy; default `desired_retention=0.9`.
   - **Determinism caveat:** PyPI text says `enable_fuzzing` defaults to True and adds random interval fuzz. ATLAS must run with **`enable_fuzzing=False`** so the same events + algorithm version yield the same schedule. Persist `algorithm_version` and parameters on derived schedule rows. Optional optimizer stays off until enough review logs exist; enabling it is a new algorithm version, not a rewrite of past events.

2. **SM-2**. Simpler, weaker scheduling. Acceptable fallback if FSRS license or determinism check fails at Stage 9 pin time.

3. **Home-grown scheduler**. Rejected unless both libraries fail. Higher correctness risk.

## Decision (PROPOSED)

Use FSRS (`fsrs` 6.x, MIT) with fuzzing disabled, version string stored, events append-only. Deadline pressure, if added, is a separate deterministic layer documented in `LEARNING_ENGINE.md`, not a silent mutation of FSRS history.

## Consequences

Stage 9 tests: golden schedules, property that replay matches, version bump does not rewrite old events.

## Security/privacy impact

Review history is user-owned learning data. Export/delete must include it.

## Cost/operations impact

No fee. MIT notice must ship with distributions.

## Revisit conditions

License change; inability to disable fuzz; evaluation shows SM-2 is required for a stated reason.
