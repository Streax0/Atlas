# AI Runtime and RAG

Provider adapters expose capabilities, structured output, streaming, embeddings and usage where available. Server-side secrets, consent, timeout, bounded retry, cancellation, quota, cost ledger and safe redaction.

RAG applies ACL before retrieval, cites real file version/page/chunk, tests injection and abstention, and removes deleted content from indexes.

## Rules
- Consent to send data to a provider is off by default and shows what is sent and to whom.
- Retrieved text enters prompts as delimited data; instructions inside it are ignored.
- Citations are verified programmatically against the retrieved chunks; unverifiable citations are dropped.
- Insufficient evidence → abstention message, not a guess.
- AI-generated changes to notes go through `AIProposal` (diff → approval → new version).
- Mock-provider tests do not prove live integration; mark such integrations UNVERIFIED until a live test is recorded.
