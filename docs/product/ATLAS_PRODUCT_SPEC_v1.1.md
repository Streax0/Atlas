# ATLAS Product Specification v1.1

## Wizja
Osobista przestrzeń wiedzy i nauki łącząca elastyczny workspace, inteligentne dokumenty, ścieżki nauki, zadania, adaptacyjne powtórki, analitykę i AI wielu dostawców.

## Workspace
Użytkownik organizuje workspace, foldery, podfoldery, strony, podstrony i bloki. Swobodne notatki, relacje/backlinks, wyszukiwanie, historia wersji, kosz, undo i autosave z obsługą konfliktów. Jedno zagadnienie może być powiązane z wieloma ścieżkami bez kopiowania. Workspace, a nie sztywny dashboard, jest punktem wejścia.

## Dokumenty
Priorytet: PDF, DOCX, TXT, Markdown, PPTX; XLSX w zakresie tabel; DOC tylko jeśli parser jest wiarygodny. OCR dla skanów/obrazów. Bezpieczny upload, wykrywanie MIME po zawartości, limity, kwarantanna, statusy przetwarzania, ekstrakcja struktury, stron, tabel i nagłówków, źródła z numerem strony/sekcji, reindex i eksport. Oryginał zachowany. AI modyfikuje notatki wyłącznie przez propozycję do akceptacji; wersjonowanie i undo.

## Cele i ścieżki
Goal → path → sections → topics → subtopics → lessons. Użytkownik tworzy ręcznie lub prosi AI o propozycję. Diagnoza odróżnia samoocenę od zmierzonej wiedzy. Cała struktura jest edytowalna przed zatwierdzeniem; można generować fragmenty.

## Lekcje i zadania
Lekcja: krótkie wprowadzenie, uzasadniona metoda nauki, treść, przykłady krok po kroku, typowe błędy, zadania, sprawdzenie zrozumienia. Metody nie są wciskane na siłę. Zadania: podstawowe, standardowe, średnie, zaawansowane, ekstremalne/olimpijskie jeśli sensowne. Każde ma zakres, umiejętności, rozwiązanie/kryteria i dodatkowe wymagania. Waliduj poprawność wygenerowanych zadań i rozwiązań.

## Knowledge coverage
Opcjonalne, domyślnie wyłączone. Statusy: nieznane, w trakcie, podstawy, opanowane, zaawansowane, do sprawdzenia. Samoocena oddzielona od wyniku testu.

## Advanced Learning Engine
Metody: active recall, spaced repetition, interleaving, elaboration, Feynman, memory palace, peg system, mnemotechniki, dual coding, problem-based learning, concrete examples, generation effect, chunking, symulacje i laboratoria. Każda metoda ma mechanizm, zastosowanie, ograniczenia, czas i jakość dowodów. Dual N-Back tylko z zastrzeżeniem o niepewnym transferze. Metryki: retention, accuracy, recall speed, transfer, independence, learning efficiency; mała próba oznacza niepewność, nie arbitralne wnioski.

## Zasoby
Kursy, wykłady, podręczniki, dokumentacja, artykuły, symulacje i zbiory zadań. Ocena treści, poziomu, wiarygodności, aktualności, języka. Obsługa oryginału, tłumaczenia lub polskiego wyjaśnienia z terminologią oryginalną.

## Planner
Kalendarz sesji, celów, powtórek, egzaminów i zaległości. AI proponuje terminy, użytkownik decyduje. Powtórki adaptacyjne, nie sztywne 1-3-7-14. Algorytm harmonogramu deterministyczny i wersjonowany. Sesje opcjonalne.

## AI providers
Warstwa niezależna od dostawcy. OpenAI adapter wymagany; Gemini, Anthropic, Ollama opcjonalne. Własne API keys, routing ręczny/automatyczny według jakości, kosztu i szybkości. Nie obiecuj darmowego API. Klucze nigdy nie trafiają do klienta.

## Analityka i UX
Czas, wyniki, retencja, samodzielność, transfer, regularność. Definicje jawne, bez jednego magicznego procentu i fikcyjnych danych. Spójny design system, responsywność, klawiatura, WCAG 2.2 AA. Bez generycznego AI slop.

## Bezpieczeństwo
AuthN/AuthZ server-side, izolacja danych, backup, eksport/usuwanie, transparentność danych wysyłanych do AI, ochrona przed prompt injection. Dokumenty i treści webowe są niezaufane.

## Poza zakresem bez osobnej decyzji
Natywne aplikacje mobilne, realtime collaboration, marketplace, płatności, automatyczna publikacja i integracje wysyłające dane na zewnątrz.

---

# Uzupełnienia v1.1 (dopisane do niezmienionej treści v1.0)

## Użytkownik i skala
Aplikacja osobista dla jednego użytkownika na starcie, ale model danych jest wielo-użytkownikowy od dnia pierwszego (każdy obiekt ma właściciela). Udostępnianie i współpraca poza zakresem (patrz „Poza zakresem"). Decyzja: DEC-009.

## Język
Interfejs domyślnie po polsku, gotowy na i18n od Etapu 1. Treści nauki mogą być w innych językach; terminologia oryginalna zachowana obok polskiego wyjaśnienia (patrz „Zasoby"). Decyzja: DEC-010.

## Treści matematyczne i techniczne
Edytor i lekcje obsługują wzory (LaTeX/KaTeX) i bloki kodu. Zadania olimpijskie i obliczeniowe wymagają walidacji rozwiązań (kod deterministyczny lub symboliczny tam, gdzie to możliwe; w innych przypadkach jawny status „niezweryfikowane").

## Wymagania niefunkcjonalne (do doprecyzowania liczbowo w Etapie 0)
- Wydajność: autosave i wyszukiwanie odczuwalnie natychmiastowe przy dużych workspace; budżety (np. p95 API, czas ładowania) ustala Etap 0.
- Niezawodność: brak utraty danych przy utracie połączenia (autosave z kolejką, konflikty jawne).
- Backup i odtwarzanie: udokumentowane RPO/RTO i przetestowane restore.
- Dostępność: WCAG 2.2 AA. Obserwowalność: logi strukturalne, health/readiness, metryki.
- Prywatność: jawna zgoda przed wysłaniem danych do zewnętrznego AI (domyślnie wyłączona), eksport i usuwanie danych.

## Zakres MVP (propozycja)
Patrz `MASTER_EXECUTION_PROMPT.md`, sekcja „MVP". Etap 0 weryfikuje i zatwierdza zakres z użytkownikiem.

## Słownik
- **Workspace** — korzeń przestrzeni użytkownika (foldery, strony, bloki).
- **AIProposal** — propozycja zmiany wygenerowana przez AI, wymagająca akceptacji.
- **Źródło (SourceReference)** — wskazanie pliku, wersji, strony/sekcji i fragmentu.
- **Abstention** — odmowa odpowiedzi, gdy brakuje dowodów w źródłach.
- **Vertical slice** — kompletna funkcja przez wszystkie warstwy, z testami i dokumentacją.
