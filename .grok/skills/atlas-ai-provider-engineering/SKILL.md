---
name: atlas-ai-provider-engineering
description: Wspólny kontrakt providerów AI, adaptery, timeout, retry, streaming, structured outputs, capabilities, limity i koszty.
when-to-use: Etap 3, nowy adapter, routing modeli, usage ledger, zgoda na wysyłanie danych, błędy providera.
---
# atlas-ai-provider-engineering

## Kroki
1. Interfejs niezależny od dostawcy: capabilities (streaming, structured output, embeddings, kontekst), usage, błędy znormalizowane.
2. Adapter OpenAI jako pierwszy; Gemini/Anthropic/Ollama jako kolejne, bez zmiany kontraktu.
3. Klucze użytkownika zaszyfrowane server-side, nigdy w kliencie ani w logach.
4. Timeout, retry z backoff i jitterem, anulowanie, limity budżetu/rate, usage ledger (tokeny, koszt, model, żądanie).
5. Zgoda: przed pierwszym wysłaniem danych pokaż, co i do kogo jest wysyłane; domyślnie wyłączone.
6. Routing ręczny i automatyczny (jakość/koszt/szybkość) z jawnym wyjaśnieniem wyboru.
7. Testy: kontraktowe dla każdego adaptera, awarie, limity; test na żywo oznacz osobno (mock ≠ dowód).

## Zakazy
Nie obiecuj darmowego API. Nie zapisuj promptów z danymi osobistymi w logach bez redakcji.
