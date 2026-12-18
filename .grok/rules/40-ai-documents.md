# AI, dokumenty i RAG
- Warstwa providerów niezależna od dostawcy; adapter OpenAI wymagany, reszta opcjonalna.
- Timeout, retry z backoff, anulowanie, limity, usage ledger, redakcja logów.
- RAG: ACL przed retrieval; cytowania wskazują realny plik, wersję i fragment. Brak dowodów = abstention, nie wymyślanie źródeł.
- AI zmienia notatki wyłącznie przez `AIProposal` (propozycja → akceptacja → wersja z możliwością undo).
- Wygenerowane zadania i rozwiązania podlegają walidacji poprawności; metryki i harmonogramy liczy kod deterministyczny.
- Test z mockiem providera nie dowodzi integracji — oznacz UNVERIFIED do testu na żywo.
