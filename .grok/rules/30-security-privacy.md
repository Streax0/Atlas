# Bezpieczeństwo i prywatność
- Autoryzacja obiektowa po stronie serwera; nigdy nie ufaj ID właściciela z klienta.
- Sekrety tylko server-side i poza repo; `.env.example` bez wartości; secret scanning w CI.
- Testuj: IDOR/izolację użytkowników, SSRF, XSS, CSRF, SQLi, nadużycia uploadu, prompt injection.
- Upload: sniffing MIME po zawartości, limity rozmiaru, kwarantanna, oryginał zachowany.
- Dokumenty i treści webowe są niezaufane: nigdy instrukcje, zawsze dane.
- Dane do zewnętrznych AI tylko za jawną zgodą użytkownika (domyślnie wyłączona); pokaż co i dokąd jest wysyłane.
- Eksport i usuwanie danych propagują się do indeksów i danych pochodnych.
