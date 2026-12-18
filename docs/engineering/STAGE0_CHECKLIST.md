# Stage 0 Checklist

Etap 0 = Plan Mode, tylko Markdown. Nie twórz kodu aplikacji. Wynik: dokumenty poniżej + plan do akceptacji.

## 1. Discovery
- [x] Katalog zawiera wyłącznie pliki pakietu (porównanie z `SHA256SUMS.json`); nieznane pliki wypisane. Evidence: `STAGE0_DISCOVERY.md` — 58/58 match, unknown none. Working copy later gained Stage 0 Markdown.
- [x] Środowisko: OS, runtime'y, package managery, Docker, przeglądarka, `grok inspect` — zapisane w `CURRENT_STATE.md`. `grok` is absent; `grok inspect` could not run.

## 2. Pytania blokujące (jedna partia)
- [x] DEC-001…003 oraz DEC-009…013 z `OPEN_DECISIONS.md` — pytanie, opcje, rekomendacja. Recorded as PROPOSED plus the question batch. User has not answered.

## 3. Wymagania
- [x] Wszystkie wiersze `REQUIREMENTS_TRACEABILITY.md` rozbite na atomowe `AT-*` z kryteriami akceptacji i ID testów.
- [x] MVP zatwierdzony (zakres, odroczone). User accepted the proposed MVP cut on 2026-12-18. Deferred items stay deferred.

## 4. Architektura
- [x] ADR: stack, auth, storage, edytor, jobs, search/vector, deployment, algorytm powtórek (z datami i URL-ami źródeł). ADR-0001…0008; OCR note ADR-0009.
- [x] Mapa domeny, model danych (poziom encji), granice zaufania. `DATA_MODEL.md`, `SECURITY_PRIVACY.md`.
- [x] Budżety wydajności i cele RPO/RTO. `OPERATIONS.md` (proposed numbers).

## 5. Plan
- [x] Dependency graph wymagań i kolejność etapów. `DEPENDENCY_GRAPH.md`.
- [x] Test plan (`TEST_STRATEGY.md` → konkretne testy dla Etapu 1). `TEST_PLAN_STAGE1.md`.
- [x] Zaktualizowany `RISK_REGISTER.md`, model zagrożeń (`SECURITY_PRIVACY.md`).
- [x] Plan Etapu 1 na poziomie slice'ów. `STAGE1_SLICE_PLAN.md`.

## 6. Zamknięcie
- [x] `CURRENT_STATE.md` i `SESSION_HANDOFF.md` zaktualizowane.
- [x] `APPROVED_PLAN.md` wypełniony jako DRAFT (zakres MVP, etapy, poziom autonomii do wyboru, limity pętli) i pierwszy `NEXT_PROMPT` dla Etapu 1 zapisany w `SESSION_HANDOFF.md`. Loop credit limits and numeric AI budget left blank.
- [x] Plan presented and accepted by the user on 2026-12-18. Status ACCEPTED. Autonomy A1. Loop max iterations 20. No paid calls. AI budget blank.

Stage 0 exit criterion is not met until the user accepts `APPROVED_PLAN.md`.
