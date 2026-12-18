---
name: atlas-data-model-migrations
description: Projektuj ownership, FK, constraints, indeksy, transakcje, politykę usuwania i migracje; testuj upgrade i rollback.
when-to-use: Nowa lub zmieniana tabela/encja, zmiana schematu, polityka usuwania danych, wydajność zapytań.
---
# atlas-data-model-migrations

## Kroki
1. Dla każdej encji: właściciel (`user_id`), klucz główny, FK z regułami ON DELETE, unikalności, CHECK-i, znaczniki czasu, kolumna wersji tam, gdzie potrzebna optymistyczna współbieżność.
2. Polityka usuwania: soft delete/kosz vs twarde; propagacja do indeksów, embeddingów, plików i danych pochodnych (`DATA_RETENTION_EXPORT.md`).
3. Indeksy pod realne zapytania; granice transakcji dla operacji wieloetapowych.
4. Migracja wersjonowana + test: upgrade z pustej bazy, upgrade z danymi, rollback.
5. Zaktualizuj `DATA_MODEL.md`.

## Zakazy
Żadnych zmian schematu poza migracjami. Żadnych tabel bez właściciela, jeśli dane należą do użytkownika.
