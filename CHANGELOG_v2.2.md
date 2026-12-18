# Zmiany v2.1 → v2.2

## Błędy krytyczne (naprawione)
1. **Literalne `\n` w 44 plikach** (wszystkie reguły, skille i dokumenty inżynierskie): pliki były jedną linią tekstu. Przepisane jako poprawny Markdown.
2. **Reguły `.mdc` w `.cursor/rules/` — Grok Build ich nie ładuje** (czyta tylko zwykłe `*.md`, a `.mdc` ignoruje). Przeniesione do `.grok/rules/*.md`.
3. **Skille w `.cursor/skills/` — brak w dokumentacji Grok Build jako ścieżki wykrywania.** Przeniesione do `.grok/skills/` i dostały frontmatter (`name`, `description`, `when-to-use`), którego wcześniej nie miały.
4. **Sprzeczność „pusty katalog" vs pakiet skopiowany do katalogu**: Etap 0 kazał sprawdzić, że katalog jest pusty, a README kazał wcześniej wkleić tam pliki. Teraz: katalog ma zawierać wyłącznie pliki pakietu (porównanie z `SHA256SUMS.json`).
5. **Kolejność etapów**: Etapy 5–6 (cele, zadania generowane przez AI) wymagały AI/RAG z Etapu 7. Dodano Etap 3 „Platforma AI" przed dokumentami, RAG przed celami. Hardening nie jest już dopiero na końcu — bramki obowiązują w każdym slice, Etap 11 weryfikuje całość.

## Treść
- Skille: z 15 identycznych szablonów „Workflow 1–5" na 19 konkretnych instrukcji (wejście, kroki, wyjście, zakazy). Nowe: `atlas-independent-review`, `atlas-learning-engine`, `atlas-workspace-editor` (były wzmiankowane w masterze lub w specyfikacji bez skilla).
- `MASTER_EXECUTION_PROMPT.md`: konwencje ID i statusów, propozycja MVP, doprecyzowane „bez atrap" (mocki dozwolone w testach), pytania jedną partią, commity per slice, fallback dla reviewera, wzmianka o Plan Mode i `grok inspect`.
- `AGENTS.md`: protokół startu sesji, mapa dokumentów, miejsce na komendy po Etapie 1.
- Specyfikacja v1.1: **treść v1.0 bez zmian** + dopisane uzupełnienia (użytkownik i skala, język, wzory/kod, wymagania niefunkcjonalne, słownik).
- Nowe dokumenty: `STAGE0_CHECKLIST.md`, `CHANGELOG_v2.2.md`.
- `REQUIREMENTS_TRACEABILITY.md`: z 6 do 37 wierszy szkicu wymagań (z etapem i priorytetem MVP/później).
- `OPEN_DECISIONS.md`: dodane DEC-009…013 (liczba użytkowników, język, budżet AI, algorytm powtórek, dane wrażliwe) oraz kolumny rekomendacji i blokowanego etapu.
- `RISK_REGISTER.md`: z 5 do 13 ryzyk (halucynacje w lekcjach, dryf agenta, osłabione testy, sekrety i inne).
- Pozostałe dokumenty: zachowana treść, dodane checklisty, statusy, przypadki testowe i szablony tabel.

## Świadomie niezmienione
Wizja, zakres funkcjonalny, zasady bezwzględne 1–15 (16 dodana), kandydat technologiczny (nadal „do weryfikacji"), poza zakresem.

## Uwaga
Ścieżki i zachowanie Grok Build zweryfikowano w publicznej dokumentacji na 2026-12-18 (`docs/research/RESEARCH_AND_SKILL_REFERENCES.md`). Dokumentacja nie opisuje, jak Grok traktuje frontmatter w `.grok/rules/`, dlatego reguły są zwykłym Markdownem bez frontmattera.

## Aktualizacja: głębokość i tryb autonomiczny
- Nowe: `STAGE_EXIT_CRITERIA.md` (mierzalne kryteria zamknięcia każdego etapu 0–11 + zasady anty-powierzchowności), `AUTONOMY_PROTOCOL.md` (pętla pracy, poziomy A0/A1/A2, warunki stopu, samodzielne pisanie `NEXT_PROMPT`), `APPROVED_PLAN.md` (zatwierdzenie planu i limity), skill `atlas-autonomous-loop`, `scripts/atlas_loop.sh` (pętla zewnętrzna na `grok -p`).
- `CURRENT_STATE.md` ma maszynową linię `LOOP:`; `SESSION_HANDOFF.md` ma sekcję `NEXT_PROMPT` z szablonem.
- Master prompt i `AGENTS.md`: sekcje „Głębokość wykonania" i „Praca ciągła".
