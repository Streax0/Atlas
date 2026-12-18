# Approved Plan

Wypełnia agent na końcu Etapu 0, akceptuje użytkownik. Bez statusu ACCEPTED pętla autonomiczna nie startuje.

- **Status:** ACCEPTED
- **Data akceptacji:** 2026-12-18
- **Poziom autonomii:** A1 — continue slice to slice inside the current stage; stop at the stage boundary. See `AUTONOMY_PROTOCOL.md`.
- **Zakres MVP (ID wymagań):** accepted list in `REQUIREMENTS_TRACEABILITY.md` section “Proposed MVP IDs”. Master cut: auth + workspace (pages, editor, versions, search) + upload PDF/MD/TXT/DOCX with citable sources + OpenAI with citations and abstention + manually built goals/paths/lessons + exercises with solutions + deterministic reviews.
- **Zakres odroczony (ID + powód):** AT-AI-004, AT-AI-009 multi-provider/routing; AT-DOC-003, AT-DOC-013 OCR; AT-DOC-004, AT-DOC-010, AT-DOC-011, AT-DOC-012 PPTX/XLSX/reindex/export; AT-KNOW-* graph; AT-GOAL-002, AT-GOAL-004 AI path proposals and diagnosis; AT-RES-001, AT-RES-002 resources; AT-LEARN-002 method catalog; AT-LEARN-003 knowledge coverage; AT-ANALYTICS-001; AT-PLAN-001, AT-PLAN-002, AT-PLAN-003 planner. Reasons: master MVP defers advanced OCR, PPTX/XLSX, memory palace/peg, multi-provider, planner integrations, offline; draft traceability marks these L. Deferred items stay deferred.
- **Etapy i kolejność (z zależnościami):** 0→11 as in `DEPENDENCY_GRAPH.md`. Stages whose only remaining requirements are deferred can close with DEFERRED after this acceptance.
- **Zatwierdzone ADR:** ADR-0001, ADR-0002, ADR-0003, ADR-0004, ADR-0005, ADR-0006, ADR-0007, ADR-0008, ADR-0009 — ACCEPTED 2026-12-18 because the user accepted the plan and the proposed decisions.
- **Limity pętli:** max iteracji: 20 · budżet/kredyty: no paid calls · max czas: not set
- **Budżet AI (DEC-011 liczba):** blank (user left the monthly cap unset)
- **Zakazane bez pytania:** konta, płatności, publikacja, wdrożenie, dane do zewnętrznych AI, usuwanie danych
- **Środowisko pracy autonomicznej:** isolated cloud VM, no production credentials. `grok` CLI absent. Do not use `--always-approve` on the user’s desktop. Do not ask for or use an API key. Do not send data to external AI.
- **Uwagi użytkownika (2026-12-18):**
  - Plan accepted, including the proposed ADRs and defaults.
  - MVP is the proposed cut in this file. Deferred items stay deferred.
  - Autonomy A1: continue slice to slice inside Stage 1. Stop at the Stage 1 boundary. Do not start Stage 2.
  - Loop limits: 20 iterations. No paid external calls. Do not send data to external AI. Do not ask for or use an API key.
  - AI monthly budget stays blank.

Stage 0 plan source copied from the accepted Stage 0 tree. Implementation starts at Stage 1.
