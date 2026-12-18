---
name: atlas-security-threat-model
description: Modeluj aktywa i granice zaufania; audytuj OWASP, IDOR, SSRF, XSS, CSRF, SQLi, upload, sekrety i prompt injection.
when-to-use: Etap 0 (model zagrożeń), przed zamknięciem slice'a dotykającego auth/uploadu/AI, Etap 11.
---
# atlas-security-threat-model

## Kroki
1. Zinwentaryzuj aktywa (dane użytkownika, dokumenty, klucze API, sesje) i granice zaufania (przeglądarka, API, worker, storage, provider AI, internet).
2. STRIDE dla każdej granicy; zapisz zagrożenia i mitygacje w `SECURITY_PRIVACY.md`/`RISK_REGISTER.md`.
3. Dla slice'a: testy IDOR, SSRF (pobieranie URL), XSS (render Markdown/HTML), CSRF, SQLi, upload abuse, prompt injection, wyciek sekretów w logach.
4. Nagłówki bezpieczeństwa, ścisły CORS, rate limity, polityka sesji.
5. Skan zależności i sekretów w CI.

## Wyjście
Findingi: severity, lokalizacja, dowód, reprodukcja, rekomendacja.
