---
name: atlas-api-contracts
description: Definiuj OpenAPI, schematy, koperty błędów, paginację, filtry, idempotency, współbieżność i autoryzację server-side.
when-to-use: Nowy lub zmieniany endpoint, kontrakt frontend–backend, wersjonowanie API.
---
# atlas-api-contracts

## Kroki
1. Kontrakt najpierw (OpenAPI jako źródło prawdy), potem implementacja; typy klienta generowane z kontraktu.
2. Jednolita koperta błędu: `code`, `message`, `request_id`, błędy pól.
3. Paginacja kursorowa, stabilne sortowanie, filtry; idempotency key dla efektów ponawialnych; optymistyczna współbieżność (ETag/wersja) dla edycji stron.
4. Autoryzacja obiektowa na każdym endpoincie; właściciel z sesji, nie z payloadu.
5. Rate limity, limity rozmiaru, deprecacja udokumentowana.
6. Testy kontraktowe + testy IDOR dla każdego zasobu.

## Zakazy
Nie ufaj ID właściciela z klienta. Nie zwracaj surowych wyjątków.
