# Session Handoff

- **Data / sesja:** 2026-12-18 poprawki po checku Stage 1–3
- **Etap i slice:** Stage 3 on `cursor/stage-3-ai-0a08`. Check of `99bd874` failed on H1. Stage 3 is not closed.
- **Wymagania:** AT-AI-008 zostaje UNVERIFIED. AT-AI-004 i AT-AI-009 zostają odłożone.
- **Poprawki:** `scripts/start.sh` używa `${ATLAS_AI_KEY_SECRET:-development-only-ai-key-secret}`. Przyciski bloku są schowane do najechania albo fokusu szyny. Propozycja otwiera się z jednego przycisku i przed wysłaniem pokazuje odbiorcę oraz dane. Snippet wyszukiwania nie pokazuje źródła formuły ani kodu. Otwarcie ustawień AI chowa wyniki wyszukiwania i kosz. Limit wydatków jest w dolarach, a zapis zostaje w mikro dolarach. Kliknięcie strony przy otwartych ustawieniach otwiera stronę. Przy 390px ustawienia chowają listę stron. Adres `?page=` przywraca otwartą stronę po przeładowaniu.
- **Komendy i wyniki:**
  - `./scripts/ci.sh` → `ci.sh: green`, 51 passed
  - `env -u ATLAS_AI_KEY_SECRET -u DATABASE_URL ./scripts/start.sh` → `/health` 200, UI 200
  - Browser: zgoda została wyłączona; propozycja bez zgody pokazała komunikat blokady
  - Limit `1.50` zapisał `monthly_cap_micros` 1500000 i pole pokazało `1.5`
  - Screenshots: `/cursor/stores/bc-0158c268-1b50-4391-bbaa-62255e2c4c01/media/stages-1-3-fixes/`
- **Błędy:** live OpenAI was not called. No API key was requested or used.
- **Commit / hash:** poprawki `dba33d51caea2edf5295ff6b83f97aaf0d70be79`. HEAD do przeglądu to commit dokumentacji, który zapisuje ten hash; sprawdź `git rev-parse HEAD`.
- **Samokrytyka:** podgląd wysyłki w otwartej propozycji nadal pokazuje `plain_text`, więc źródło formuły widać dopiero po otwarciu propozycji. Akceptacja strony ze wzorem nadal zwraca `structured_page`.

## NEXT_PROMPT

```
Cel: Świeży niezależny przegląd HEAD gałęzi cursor/stage-3-ai-0a08 w Streax0/Atlas po poprawkach z `dba33d5`.
Nie taguj stage-3-done, nie scalaj PR 1 i nie zaczynaj Stage 4.
AT-AI-008 zostaje UNVERIFIED: nie proś o klucz i nie wysyłaj danych do OpenAI.
```
