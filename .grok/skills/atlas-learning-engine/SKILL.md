---
name: atlas-learning-engine
description: Zaimplementuj Advanced Learning Engine — metody nauki z dowodami, knowledge coverage, deterministyczne powtórki i analitykę z niepewnością.
when-to-use: Etap 9, algorytm powtórek, harmonogram sesji, metryki nauki, katalog metod, dobór metody do lekcji.
---
# atlas-learning-engine

## Kroki
1. Katalog metod (active recall, spaced repetition, interleaving, elaboration, Feynman, memory palace, peg, mnemotechniki, dual coding, PBL, concrete examples, generation effect, chunking, symulacje): mechanizm, zastosowanie, ograniczenia, czas, **jakość dowodów**. Dual N-Back tylko z zastrzeżeniem o niepewnym transferze.
2. Powtórki: algorytm deterministyczny, wersjonowany, powtarzalny (kandydat: FSRS — zweryfikuj licencję i dokumentację w ADR). Uwzględnij trudność, jakość przypomnienia, pewność, czas, lapsy, termin, historię. Nie sztywne 1-3-7-14.
3. Metryki z jawnymi definicjami: retention, accuracy, recall speed, transfer, independence, learning efficiency, regularność. Mała próba = pokaż niepewność, nie wniosek.
4. Samoocena oddzielona od wyniku testu. Knowledge coverage domyślnie wyłączone.
5. Testy: property-based/golden dla harmonogramu, powtarzalność przy tych samych danych, zmiana wersji algorytmu bez cichej zmiany historii.

## Zakazy
Żadnych twierdzeń przyczynowych z danych obserwacyjnych. Żadnego „jednego magicznego procentu". AI może wyjaśniać i proponować, ale nie zmienia stanu wiedzy po cichu.
