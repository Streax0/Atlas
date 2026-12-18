---
name: atlas-workspace-editor
description: Zbuduj workspace i edytor — foldery, strony, bloki, backlinks, autosave z konfliktami, wersje, kosz, undo i wyszukiwanie.
when-to-use: Etap 2, edytor, autosave, historia wersji, konflikty edycji, wyszukiwanie w notatkach, propozycje AI do notatek.
---
# atlas-workspace-editor

## Kroki
1. Model: workspace → folder → strona → blok; relacje i backlinks bez kopiowania (jedno zagadnienie w wielu ścieżkach).
2. Edytor wybrany w ADR (DEC-004); wspiera formuły (KaTeX), kod, tabele, a11y klawiatury.
3. Autosave z kolejką i optymistyczną współbieżnością; jawny stan „zapisywanie/zapisano/konflikt/offline"; rozstrzyganie konfliktów bez cichej utraty danych.
4. Wersje stron, kosz, undo; przywracanie z historii.
5. Wyszukiwanie FTS z filtrem własności; puste i błędne stany.
6. Zmiany AI wyłącznie przez `AIProposal`: podgląd diffu → akceptacja → nowa wersja (z undo).
7. Testy: utrata połączenia w trakcie zapisu, dwie karty edytujące tę samą stronę, przywracanie wersji, IDOR na stronach.

## Zakazy
Nie nadpisuj treści użytkownika bez zapisania wersji.
