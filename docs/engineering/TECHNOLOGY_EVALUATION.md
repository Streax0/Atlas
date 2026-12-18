# Technology Evaluation

Checked 2026-12-18 against official docs. User accepted the proposed stack on 2026-12-18. Verdicts for accepted items are ACCEPTED; pgvector and Tesseract stay DEFERRED.

| Candidate | Purpose | Docs URL | Checked on | License | Last release | Advisories | Verdict |
|---|---|---|---|---|---|---|---|
| React 19.3.1 | UI | https://react.dev/versions | 2026-12-18 | MIT | 19.3 / npm 19.3.1 | re-check at pin | ACCEPTED |
| TypeScript 7.1.2 | types | https://www.typescriptlang.org/docs/ | 2026-12-18 | Apache-2.0 | 7.1.2 (2026-12-17) | typescript-eslint 8.76 still needs the TS 6 API; Stage 1 runs `tsc` 7.1.2 side-by-side with `@typescript/typescript6` 6.0.2 per the TypeScript 7 announcement | ACCEPTED |
| Vite 8.4.4 | bundler | https://vite.dev/ | 2026-12-18 | MIT | 8.4.4 (2026-12-15) | re-check at pin | ACCEPTED |
| FastAPI 0.168.3 | API | https://fastapi.tiangolo.com/ | 2026-12-18 | MIT | 0.168.3 (2026-12-17) | re-check at pin | ACCEPTED |
| SQLAlchemy 2.1.10 | ORM | https://docs.sqlalchemy.org | 2026-12-18 | MIT | 2.1.10 (2026-12-04) | re-check at pin | ACCEPTED |
| Alembic 1.20.1 | migrations | https://alembic.sqlalchemy.org/en/latest/ | 2026-12-18 | MIT | 1.20.x | re-check at pin | ACCEPTED |
| PostgreSQL 19.0 | DB + FTS | https://www.postgresql.org/docs/current/ | 2026-12-18 | PostgreSQL | 19.0 (2026-11-19) | re-check at pin | ACCEPTED |
| pwdlib | password hash | https://frankie567.github.io/pwdlib/ | 2026-12-18 | MIT | 0.4.2 on PyPI | re-check at pin | ACCEPTED |
| Tiptap 3.35.2 | editor | https://tiptap.dev/docs/editor/getting-started/overview | 2026-12-18 | MIT (OSS) | 3.35.2 | avoid Pro packages | ACCEPTED |
| Lexical 0.54.0 | editor fallback | https://lexical.dev/docs/intro | 2026-12-18 | MIT | 0.54.0 | re-check if fallback used | FALLBACK |
| KaTeX | math render | https://raw.githubusercontent.com/KaTeX/KaTeX/main/LICENSE | 2026-12-18 | MIT | with Tiptap math ext | re-check at pin | ACCEPTED |
| py-fsrs 6.3.4 | repetition | https://pypi.org/project/fsrs/ | 2026-12-18 | MIT | 6.3.4 (2026-11-29) | disable fuzz | ACCEPTED |
| pgvector | vectors | https://github.com/pgvector/pgvector | 2026-12-18 | PostgreSQL | not pinned | only after eval | DEFERRED |
| pypdf 7.4.1 | PDF parse | https://pypdf.readthedocs.io/en/latest/ | 2026-12-18 | BSD-3-Clause | 7.4.1 (2026-12-17) | pin in Stage 4 | PROPOSED later |
| python-docx 1.2.0 | DOCX parse | https://python-docx.readthedocs.io/en/latest/ | 2026-12-18 | MIT | 1.2.0 | pin in Stage 4 | PROPOSED later |
| Tesseract 5.x | OCR | https://tesseract-ocr.github.io/tessdoc/ | 2026-12-18 | Apache-2.0 | 5.x | OCR deferred | DEFERRED |
| Node 22 LTS | JS runtime | https://nodejs.org/en/about/previous-releases | 2026-12-18 | Node license | v22 LTS; VM has v22.24.0 | stay on LTS | ACCEPTED |
| Python 3.12 | API runtime | https://www.python.org/downloads/ | 2026-12-18 | PSF | VM 3.12.3; 3.14/3.15 also current | 3.12 still supported | ACCEPTED |
