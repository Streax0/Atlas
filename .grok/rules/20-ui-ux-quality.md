# UI/UX
- Projektuj pod zadania użytkownika; workspace jest punktem wejścia, nie sztywny dashboard.
- Każdy widok definiuje stany z `UX_STATE_MATRIX.md`: loading, empty, populated, validation, error, offline, permission, conflict, processing, success.
- Responsywność, pełna obsługa klawiatury, widoczny focus, etykiety, kontrast — WCAG 2.2 AA.
- Bez AI slop: generycznych kart, przypadkowych gradientów, pustych sekcji i fałszywych metryk. Pokazuj tylko prawdziwe dane; mała próba = jawna niepewność.
- Interfejs po polsku jako domyślny; teksty w plikach tłumaczeń, nie w kodzie komponentów.
- Weryfikuj w prawdziwej przeglądarce (desktop + wąski ekran), sprawdź konsolę.
