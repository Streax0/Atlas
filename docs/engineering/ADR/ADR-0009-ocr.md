# ADR-0009: OCR (deferred from MVP)

- Status: ACCEPTED (user accepted the plan and proposed decisions on 2026-12-18)
- Date: 2026-12-18
- Context: DEC-008. Spec includes OCR for scans. Draft traceability and master MVP defer advanced OCR (`AT-DOC-003`, priority L).
- Decision drivers: keep scans from leaving the machine; no managed OCR without consent; do not block MVP parse of text PDFs.

## Options (sources checked 2026-12-18)

1. **Local Tesseract when OCR is later approved** (proposed for the deferred slice).
   - Docs: https://tesseract-ocr.github.io/tessdoc/ — “available under the Apache 2.0 license”, current major version 5.x.
   - License: https://github.com/tesseract-ocr/tesseract/blob/main/LICENSE

2. **Managed OCR API**. Rejected as default: sends document images to a third party; needs explicit consent.

3. **No OCR ever**. Acceptable if the user keeps OCR deferred permanently. Scans without a text layer stay `needs_review` / unsupported in MVP.

## Decision (PROPOSED)

MVP does not implement OCR. A PDF/image without extractable text is stored, marked, and not silently indexed as empty success. If the user later accepts OCR, use local Tesseract first.

## Consequences

Stage 4 MVP parsers: PDF/DOCX/TXT/MD only. Password-protected and scan-only files have explicit failure or review states.

## Security/privacy impact

Managed OCR would be an external data flow. Not in MVP.

## Cost/operations impact

Tesseract is local compute when enabled later.

## Revisit conditions

User promotes OCR into MVP.
