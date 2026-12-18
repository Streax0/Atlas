# Jakość inżynierska
- Vertical slice = migracja + domena + API + UI + testy + docs. Typowanie, walidacja na granicach systemu, jawne błędy.
- Migracje wersjonowane, z testem upgrade i rollback. Zmiany schematu bez migracji są zabronione.
- DONE = status VERIFIED z dowodem (komenda + wynik). Nie możesz uruchomić testu → UNVERIFIED/BLOCKED.
- Nie usuwaj, nie wyłączaj i nie osłabiaj testów. Czerwony test naprawiasz w kodzie albo świadomie zmieniasz z uzasadnieniem w ledgerze.
- Mocki i fixtures tylko w testach. Dane demo jawnie oznaczone, wyłączone w produkcji.
- Jeden commit = jedna logiczna zmiana (conventional commits). Nie commituj sekretów ani `.env`.
- Logi strukturalne z request ID; bez danych osobistych i sekretów w logach.
