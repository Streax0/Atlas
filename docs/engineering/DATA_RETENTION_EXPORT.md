# Data Retention, Export and Deletion

Define retention per account, workspace, original files, extracted text, embeddings, AI logs, audit events and backups. Provide documented export (open formats: Markdown/JSON, original files). Deletion propagates to indexes and derived data. Disclose backup expiry; do not promise instant physical erasure from immutable backups unless supported.

Tests: delete a document → chunks, index entries, embeddings and cached AI context are gone; export → re-import round trip on sample data.
