# Stage Exit Criteria

Etap jest zamknięty dopiero, gdy KAŻDE kryterium poniżej ma dowód (komenda → wynik → data) w ledgerze. „Prawie gotowe" = etap otwarty. Kryteria wspólne obowiązują w każdym etapie, szczegółowe dopełniają je.

## Kryteria wspólne (każdy etap)
1. Każde wymaganie `AT-*` etapu ma status VERIFIED albo DEFERRED z uzasadnieniem zapisanym w `APPROVED_PLAN.md`. Brak wymagań „w połowie".
2. Pełny zestaw: lint, typecheck, testy, build — zielone, wyniki zapisane. Liczba testów nie spadła względem poprzedniego etapu.
3. Audyt braków (mechaniczny): w kodzie nie-testowym brak `TODO|FIXME|XXX|stub|placeholder|lorem|not implemented|mock`. Komendę dopasuj do struktury repo po Etapie 1 i zapisz w `AGENTS.md`.
4. Dla każdego widoku wypełniony wiersz `UX_STATE_MATRIX.md`; screenshoty desktop i wąski ekran.
5. Każdy zasób ma test ACL/IDOR (przypadek negatywny: inny użytkownik dostaje odmowę).
6. Niezależny review w ŚWIEŻYM kontekście (`atlas-independent-review`) bez findingów critical/high.
7. Dokumenty zaktualizowane: `DATA_MODEL`, API/OpenAPI, ADR, traceability, ledger, `CURRENT_STATE`, `SESSION_HANDOFF`.
8. Commit/tag etapu (`stage-N-done`) i wpis w handoffie z hashem.

## Kryteria szczegółowe
- **0 Plan:** wszystkie punkty `STAGE0_CHECKLIST.md`; `APPROVED_PLAN.md` wypełniony i zaakceptowany przez użytkownika.
- **1 Fundamenty:** czysty klon → uruchomienie jedną komendą; `/health` i `/ready` działają; migracje upgrade+rollback przetestowane; logowanie/wylogowanie/sesje, test izolacji dwóch użytkowników; CI zielone; secret scanning aktywny; i18n PL działa na przykładowym widoku.
- **2 Workspace:** CRUD folderów/stron/bloków z trwałością po restarcie; autosave przetrwał test zerwania połączenia bez utraty danych; test dwóch kart (konflikt jawny); wersje, kosz, undo; wyszukiwanie z filtrem własności; formuły i kod renderują się.
- **3 Platforma AI:** adapter OpenAI przetestowany NA ŻYWO (lub UNVERIFIED z powodem); zgoda domyślnie wyłączona i blokuje wysyłkę (test); usage ledger zgadza się z odpowiedziami providera; timeout/retry/anulowanie przetestowane; `AIProposal` od diffu po akceptację i undo.
- **4 Dokumenty:** każdy wspierany format ma pliki testowe poprawne i uszkodzone; MIME spoofing odrzucony; retry po awarii workera; oryginał nietknięty; chunki mają proweniencję; usunięcie czyści indeks.
- **5 RAG:** zestaw ewaluacyjny z progami zapisanymi w Etapie 0/3; zero wycieków cross-user w testach; cytowanie nieistniejącego źródła odrzucone; injection suite przechodzi; abstention działa.
- **6 Wiedza:** relacje i graf z testami spójności; brak duplikatów pojęć; edycja i usuwanie propagują.
- **7 Cele i ścieżki:** pełna struktura goal→lekcja edytowalna; propozycje AI zatwierdzane fragmentami; ścieżka z jednym tematem w wielu ścieżkach bez kopii.
- **8 Zadania:** każde zadanie ma rozwiązanie/kryteria i status weryfikacji; walidator poprawności z testami; próby zapisywane append-only.
- **9 Learning Engine:** scheduler deterministyczny — te same dane i wersja algorytmu dają ten sam wynik (test); zmiana wersji nie zmienia historii; definicje metryk w docs; niepewność widoczna w UI przy małej próbie.
- **10 Planner:** AI tylko proponuje; integracje zewnętrzne nie wysyłają nic bez zgody (test); terminy liczone deterministycznie.
- **11 Release readiness:** pełny przegląd bezpieczeństwa bez critical/high; WCAG 2.2 AA (automat + ręcznie); budżety wydajności spełnione z liczbami; restore drill z odtworzeniem na czystej instancji; rollback przećwiczony; SBOM i skan licencji.

## Zasady głębokości (anty-powierzchowność)
1. **Pierwsza działająca wersja ≠ gotowe.** Wymaganie ma: ścieżkę główną, co najmniej 3 przypadki brzegowe/błędne, przypadek braku uprawnień i wszystkie stany UI.
2. **Nie skracaj jakości dla czasu.** Gdy slice się nie mieści w sesji, podziel go na mniejsze; nie obcinaj testów, stanów ani obsługi błędów. Zapisz podział w ledgerze.
3. **Samokrytyka przed zamknięciem.** Odpowiedz na piśmie w ledgerze: co mogłoby tu zawieść w produkcji? Jak to sprawdziłem? Czego nie sprawdziłem?
4. **Raportuj uczciwie.** Niesprawdzone = UNVERIFIED. Nigdy „działa" bez dowodu.
5. **Audyt kompletności na końcu etapu.** Porównaj sekcje specyfikacji danego etapu z kodem i testami; każda luka → nowe wymaganie albo świadomy DEFERRED zatwierdzony przez użytkownika.
