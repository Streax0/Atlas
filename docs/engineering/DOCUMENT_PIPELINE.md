# Document Pipeline

Upload/auth/limits/content sniffing/checksum → quarantine/storage → idempotent job → parse/OCR → normalized text with structure → chunks with page/offset provenance → full-text/vector indexing → review low-confidence extraction → versioned reprocessing/reindex. Preserve the original; explicit retryable failure states.

## Status model
`uploaded → quarantined → queued → parsing → ocr → indexed`; side states: `needs_review`, `failed_retryable`, `failed_permanent`, `deleted`. Every transition is recorded with timestamp and parser/OCR version.

## Provenance
Each chunk keeps: document id, document version, page/section, offsets, parser version, extraction confidence.

## Test cases
Corrupt file, oversized file, MIME spoofing, scan without text layer, password-protected file, duplicate upload, job retry after crash, reindex after parser upgrade, deletion removes chunks and index entries.
