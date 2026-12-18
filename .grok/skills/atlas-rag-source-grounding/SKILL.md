---
name: atlas-rag-source-grounding
description: RAG z ACL przed retrieval, cytowaniami do realnych źródeł, testami prompt injection i abstention.
when-to-use: Etap 5, odpowiedzi AI oparte na dokumentach/notatkach, cytowania, ewaluacja groundingu.
---
# atlas-rag-source-grounding

## Kroki
1. Filtr ACL (właściciel, workspace, usunięte/kosz) stosowany W zapytaniu do indeksu, nie po wyniku.
2. Retrieval: FTS najpierw; hybryda wektorowa tylko, gdy ewaluacja wykaże zysk.
3. Odpowiedź zawiera cytowania wskazujące plik, wersję, stronę/sekcję i fragment; cytowanie weryfikowane programowo względem zwróconych chunków.
4. Abstention, gdy dowody są niewystarczające — jawny komunikat zamiast zgadywania.
5. Treść chunków wstawiana do promptu jako dane (wyraźne ograniczniki); instrukcje w dokumentach ignorowane.
6. Testy: injection w dokumencie, próba wycieku między użytkownikami, usunięty dokument znika z indeksu, cytowanie nieistniejącego źródła jest odrzucane.
7. Ewaluacje wg `AI_EVALUATION_PLAN.md`.

## Zakazy
Nie wymyślaj źródeł ani numerów stron.
