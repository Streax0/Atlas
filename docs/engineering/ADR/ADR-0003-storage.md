# ADR-0003: File storage

- Status: ACCEPTED (user accepted the plan and proposed decisions on 2026-12-18)
- Date: 2026-12-18
- Context: DEC-003. Original uploads must be preserved. Dev should not require a cloud account.
- Decision drivers: local-first development, content-addressed originals, later S3-compatible production without rewriting the domain API.

## Options (sources checked 2026-12-18)

1. **Local filesystem behind a storage interface; S3-compatible later** (proposed). Pack recommendation in `OPEN_DECISIONS.md`. PostgreSQL stores metadata, checksum, owner, and object key — not the file bytes. PostgreSQL license/docs: https://www.postgresql.org/about/licence/ https://www.postgresql.org/docs/current/

2. **Store blobs in PostgreSQL large objects**. Official large-object docs, checked 2026-12-18: https://www.postgresql.org/docs/current/largeobjects.html . Streaming exists, but backup and size handling are heavier than files on disk. Fallback only if the filesystem is unavailable.

3. **S3 from day one**. Amazon S3 user guide, checked 2026-12-18: https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html . Rejected for Stage 1/dev: needs an account or a local emulator. Remains the production candidate with DEC-001.

## Decision (PROPOSED)

- Interface: put, get, delete, exists; keys unguessable; never trust client paths.
- Dev root: a directory outside the web root, configured by env, listed in `.env.example` without secrets.
- Production: S3-compatible, decided with DEC-001. Not chosen now.
- Original bytes immutable after quarantine accept. Checksum SHA-256.

## Consequences

Backup must include DB **and** the file root. Deletion must remove the object, not only the row.

## Security/privacy impact

Path traversal, IDOR on download URLs, leftover files after delete. Downloads go through authorized API, not a public static folder.

## Cost/operations impact

Local disk on dev. Production object storage cost deferred.

## Revisit conditions

User requires S3 on day one; backup of mixed DB+FS fails a restore drill.
