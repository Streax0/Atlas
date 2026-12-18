# ADR-0004: Workspace editor

- Status: ACCEPTED (user accepted the plan and proposed decisions on 2026-12-18)
- Date: 2026-12-18
- Context: DEC-004 blocks Stage 2. Spec requires blocks, formulas (LaTeX/KaTeX), code blocks, keyboard use.
- Decision drivers: block document model, math, code, license, a11y, bundle size, React fit. Popularity is not a driver.

## Options (sources checked 2026-12-18)

1. **Tiptap (ProseMirror) + official Mathematics extension + KaTeX** (proposed).
   - Tiptap overview: https://tiptap.dev/docs/editor/getting-started/overview — headless, MIT for open-source editor. Pro extensions are paid; ATLAS must stay on MIT packages only.
   - npm `@tiptap/react` 3.35.2, MIT: https://www.npmjs.com/package/@tiptap/react
   - Mathematics / KaTeX: https://tiptap.dev/docs/editor/extensions/nodes/mathematics and https://tiptap.dev/docs/editor/extensions/code-and-math
   - npm `@tiptap/extension-mathematics` 3.35.2, MIT: https://www.npmjs.com/package/@tiptap/extension-mathematics
   - KaTeX license MIT: https://raw.githubusercontent.com/KaTeX/KaTeX/main/LICENSE
   - GitHub license note: https://github.com/ueberdosis/tiptap

2. **Lexical**.
   - Docs: https://lexical.dev/docs/intro — accessibility and reliability stated as goals. MIT: https://github.com/meta/lexical/blob/main/LICENSE
   - npm `lexical` 0.54.0: https://www.npmjs.com/package/lexical
   - No official first-party math extension equivalent was verified on 2026-12-18. Formulas would be a custom node. Keep as fallback if Tiptap a11y fails Stage 2 checks.

3. **Plain textarea + Markdown**. Rejected: spec asks for blocks, formulas, and code rendering in the editor.

## Decision (PROPOSED)

Tiptap open-source extensions only: document, paragraph, headings, lists, code block, mathematics (KaTeX). No Tiptap Pro, no collaboration/Hocuspocus (realtime is out of scope). Store canonical JSON plus a plain-text projection for FTS.

Stage 2 must verify keyboard, focus, and screen-reader behavior; axe alone is not enough (WCAG 2.2: https://www.w3.org/TR/WCAG22/).

## Consequences

Editor lock-in is mitigated by JSON export and Markdown export of page text.

## Security/privacy impact

Render path must sanitize. No raw HTML paste without sanitizer. Document content is untrusted.

## Cost/operations impact

MIT stack, no editor subscription, provided Pro packages are not added.

## Revisit conditions

Stage 2 a11y failure; license change; KaTeX/Tiptap incompatibility with React 19.
