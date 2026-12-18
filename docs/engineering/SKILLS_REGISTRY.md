# Skills Registry

Skille leżą w `.grok/skills/<nazwa>/SKILL.md` (frontmatter: `name`, `description`, `when-to-use`). Wywołanie: `/<nazwa>` lub automatycznie po dopasowaniu `when-to-use`.

| Skill | Cel | Etapy |
|---|---|---|
| `atlas-greenfield-bootstrap` | Środowisko, struktura repo, toolchain, CI | 0, 1 |
| `atlas-requirement-expansion` | Atomowe ID, kryteria akceptacji, testy | 0, każdy slice |
| `atlas-architecture-adr` | Porównanie technologii, ADR | 0, przy nowych zależnościach |
| `atlas-deep-implementation` | Kompletny vertical slice | 1–10 |
| `atlas-workspace-editor` | Workspace, edytor, autosave, wersje | 2 |
| `atlas-ai-provider-engineering` | Abstrakcja providerów, zgoda, koszty | 3 |
| `atlas-document-pipeline` | Upload → parse/OCR → chunk → index | 4 |
| `atlas-rag-source-grounding` | ACL, cytowania, abstention, injection | 5 |
| `atlas-learning-engine` | Metody nauki, powtórki, metryki | 9 |
| `atlas-data-model-migrations` | Model danych, migracje, usuwanie | każdy slice z DB |
| `atlas-api-contracts` | OpenAPI, błędy, paginacja, współbieżność | każdy slice z API |
| `atlas-ui-quality-gate` | UX, stany, a11y, AI slop | każdy slice z UI |
| `atlas-security-threat-model` | Model zagrożeń, testy bezpieczeństwa | 0, każdy slice, 11 |
| `atlas-test-verification` | Dobór i uruchamianie testów, dowody | każdy slice |
| `atlas-performance-accessibility` | Budżety wydajności, WCAG 2.2 AA | każdy slice, 11 |
| `atlas-independent-review` | Review read-only z findingami | koniec slice'a, 11 |
| `atlas-autonomous-loop` | Praca ciągła, NEXT_PROMPT, warunki stopu | każda iteracja |
| `atlas-recovery-handoff` | Checkpoint i handoff | koniec sesji |
| `atlas-context-token-efficiency` | Praca w długim kontekście | zawsze |
