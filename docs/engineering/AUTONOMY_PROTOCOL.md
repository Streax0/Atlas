# Autonomy Protocol — jak agent prowadzi się sam

Cel: po zatwierdzeniu planu agent sam planuje kolejne kroki, pisze sobie następny prompt i kontynuuje, aż trafi na warunek stopu. Pamięć projektu jest w plikach, nie w kontekście rozmowy.

## Zasada podstawowa
Agent NIE kończy pracy po slice'ie ani po etapie, jeśli `LOOP: CONTINUE` w `CURRENT_STATE.md` i nie zachodzi żaden warunek stopu. Kończąc turę, zawsze zostawia: zaktualizowany stan, handoff z `NEXT_PROMPT` i ustawioną linię `LOOP:`.

## Poziomy autonomii (wybiera użytkownik w `APPROVED_PLAN.md`)
- **A0** — agent zatrzymuje się po każdym slice'ie i czeka na użytkownika.
- **A1** — agent pracuje ciągle w obrębie etapu; po spełnieniu kryteriów wyjścia zatrzymuje się na granicy etapu (`LOOP: STOP`).
- **A2** — agent przechodzi przez kolejne etapy sam, aż do warunku stopu. Domyślnie NIE obejmuje Etapu 11 (wdrożenie produkcyjne wymaga zgody).

## Pętla pracy (jedna iteracja = jeden slice)
1. Przeczytaj `CURRENT_STATE.md`, `SESSION_HANDOFF.md` (sekcja `NEXT_PROMPT`), `APPROVED_PLAN.md`.
2. Sprawdź warunki stopu (niżej). Zachodzi → ustaw `LOOP: BLOCKED` lub `STOP`, zapisz powód i pytanie, zakończ.
3. Wykonaj `NEXT_PROMPT` zgodnie z `MASTER_EXECUTION_PROMPT.md` („Każda funkcja") i `QUALITY_GATES.md`.
4. Zamknij slice: dowody, ledger, traceability, commit.
5. Jeśli etap ma wszystkie wymagania VERIFIED/DEFERRED: wykonaj audyt kompletności i review w świeżym kontekście (`STAGE_EXIT_CRITERIA.md`), oznacz `stage-N-done`.
6. Zaplanuj następny krok z `REQUIREMENTS_TRACEABILITY.md` i zależności; napisz nowy `NEXT_PROMPT` (szablon w `SESSION_HANDOFF.md`).
7. Ustaw `LOOP:` zgodnie z poziomem autonomii i zakończ turę (pętla zewnętrzna lub użytkownik uruchomi kolejną iterację).

## Wartości `LOOP:` w `CURRENT_STATE.md` (pierwsza kolumna linii)
`CONTINUE` — kolejna iteracja ma ruszyć · `STOP` — czekam na użytkownika (granica etapu, A0/A1, brak zatwierdzonego planu) · `BLOCKED` — potrzebna decyzja lub interwencja · `DONE` — wszystkie zatwierdzone etapy zamknięte.

## Warunki stopu (agent MUSI się zatrzymać)
1. Brak `APPROVED_PLAN.md` ze statusem ACCEPTED.
2. Nierozstrzygnięta decyzja blokująca z `OPEN_DECISIONS.md` dla bieżącego etapu.
3. Akcja kosztowna, nieodwracalna lub zewnętrzna: konto, płatna usługa, publikacja, wdrożenie, wysyłka danych do zewnętrznego providera bez zgody, usuwanie danych, force push.
4. Zmiana zakresu względem zatwierdzonego planu (nowa funkcja, usunięcie wymagania, zmiana stacku).
5. Ta sama blokada przy 2 kolejnych iteracjach lub 2 nieudane próby naprawy findingu critical/high.
6. Kryteria wyjścia etapu niespełnione i brak sposobu ich spełnienia bez zmiany planu.
7. Podejrzenie wycieku sekretu, utraty danych lub luki bezpieczeństwa critical.
8. Poziom autonomii A0, albo A1 na granicy etapu, albo osiągnięty limit z `APPROVED_PLAN.md` (iteracje/budżet).

## Co agent może zdecydować sam
Szczegóły implementacyjne zgodne z ADR i specyfikacją, nazwy, strukturę modułów, dobór testów, podział slice'ów, naprawy błędów, refaktor bez zmiany zachowania, dopisanie wymagań wynikających z audytu (jako propozycje do `OPEN_DECISIONS.md`, jeśli zmieniają zakres).

## Pisanie własnego promptu (`NEXT_PROMPT`)
Prompt musi być samowystarczalny dla świeżego kontekstu: cel i ID wymagań, pliki do przeczytania (dokładne ścieżki), ograniczenia, kryteria ukończenia, komendy weryfikacji, czego nie ruszać. Nie zakłada pamięci poprzedniej rozmowy. Szablon: `SESSION_HANDOFF.md`.

## Pętla zewnętrzna
Interaktywna sesja Groka potrafi zakończyć turę po części pracy mimo instrukcji. Pewniejsze jest `scripts/atlas_loop.sh`: uruchamia `grok -p` w świeżym kontekście, aż `LOOP:` przestanie być `CONTINUE`, bez postępu przez 2 iteracje albo do limitu. Opis i ostrzeżenia: `README_START_HERE.md`.

## Higiena
Branch per slice, commity atomowe, brak sekretów. Przy trybie bez pytań o zgodę (`--always-approve`) pracuj wyłącznie w izolowanym środowisku (kontener/VM/worktree) bez produkcyjnych poświadczeń.
