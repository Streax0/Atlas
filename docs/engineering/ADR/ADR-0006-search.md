# ADR-0006: Search and vectors

- Status: ACCEPTED (user accepted the plan and proposed decisions on 2026-12-18)
- Date: 2026-12-18
- Context: DEC-006 blocks Stages 2 and 5. Pack says FTS first; vectors only after evaluation.
- Decision drivers: ownership filter in the query, Polish and other languages, no extra search cluster, measurable RAG gain before adding vectors.

## Options (sources checked 2026-12-18)

1. **PostgreSQL full-text search** (proposed for MVP).
   - https://www.postgresql.org/docs/current/textsearch.html
   - `tsvector`/`tsquery`: https://www.postgresql.org/docs/current/datatype-textsearch.html
   - Tables and indexes: https://www.postgresql.org/docs/current/textsearch-tables.html
   - Ranking/controls: https://www.postgresql.org/docs/current/textsearch-controls.html
   - Query must include `user_id` (and not-deleted) in the same statement as the FTS predicate.

2. **pgvector hybrid**.
   - Project: https://github.com/pgvector/pgvector
   - License file (PostgreSQL license): https://raw.githubusercontent.com/pgvector/pgvector/master/LICENSE
   - Deferred until a Stage 5 evaluation shows a retrieval gain over FTS. Not enabled in MVP.

3. **External search (OpenSearch/Meilisearch)**. Rejected for MVP: extra service, ACL harder to keep in one query.

## Decision (PROPOSED)

- Stage 2: FTS on page text projection, owner filter, empty and error states.
- Stage 4/5: FTS on document chunks with provenance.
- Polish: start with `simple` plus unaccent if needed; do not assume an English stemmer is correct for Polish. Record the chosen config in Stage 2.
- Stage 2 choice, 2026-12-18: `to_tsvector('simple', unaccent(title || ' ' || plain_text))` and `plainto_tsquery('simple', unaccent(query))`. The same SQL statement filters `user_id` and `deleted_at IS NULL`.
- pgvector: off until evaluation.

## Consequences

Recall for paraphrase queries may be weaker than vectors. That is accepted until measured.

## Security/privacy impact

ACL in the SQL predicate. No post-filter-only design.

## Cost/operations impact

No extra service.

## Revisit conditions

Golden-set RAG eval misses thresholds with FTS alone.
