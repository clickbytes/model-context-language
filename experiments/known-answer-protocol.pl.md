# S43. Ile promptów potrzeba do pierwszej poprawnej odpowiedzi?

Pilot porównuje kolejność trzech deklaratywnych klauzul metapromptu. Model widzi komplet danych od pierwszego wywołania. W każdym zadaniu dostaje tyle samo informacji. Kolejność klauzul zmienia się niezależnie od kolejności danych. Badamy model otrzymujący informację o odrzuceniu odpowiedzi od zewnętrznego weryfikatora.

| Problem | Pierwszy przypadek | Jedna zmiana | Klucz przed zmianą → po zmianie |
|---|---|---|---|
| Przesiadka | Pociąg dowozowy przyjeżdża w minucie 540. Na przesiadkę potrzeba 6 minut. Minimalizujemy czas dotarcia do celu. | Przyjazd w minucie 541 | `["E7",582]` → `["L2",596]` |
| Magazyn | Liczą się zaksięgowane zmiany zapasów. Podaj zwycięski magazyn i jego przewagę. Remis rozstrzyga identyfikator. | Początkowy stan K wzrasta z 18 do 19. | `["M",1]` → `["K",0]` |
| Wspólny termin | Znajdź pierwsze 25 wolnych minut w dwóch kalendarzach. Spotkania mogą się stykać końcami. | Wystarczą 22 minuty. | `[663,688]` → `[563,585]` |

Ręczne klucze i dane są w [zestawie przypadków](known-answer-cases.json). [Program pilota](known_answer.py) przed pomiarem rozwiązuje wszystkie przypadki algorytmicznie i porównuje wyniki z kluczami. Do wejścia modelu trafiają tylko instrukcja i dane.

**Warianty.** Angielska kontrola podaje trzy zdania w porządku źródło, decyzja, wynik. Lokalne klauzule MCL dodają etykiety `[SOURCE]` (S), `[DECIDE]` (D) i `[RETURN]` (R) do dokładnie tych samych opisów. Sprawdzamy wszystkie sześć kolejności. Porównanie sześciu permutacji izoluje kolejność, a angielski kontra SDR izoluje dodanie etykiet. Operacje są deklaratywne. Permutacja nie zmienia definicji zadania.

**Jednostka pomiaru.** Jeden prompt to jedno wywołanie modelu. Po pierwszej dokładnej odpowiedzi kończymy epizod. Po błędzie wysyłamy od nowa pełne dane, tę samą instrukcję, poprzednie odpowiedzi i stały komunikat o odrzuceniu. Weryfikator nie podpowiada pola, kierunku błędu ani rozwiązania. Akceptuje jedną tablicę JSON o poprawnych typach i dokładnych wartościach. Zewnętrzny Markdown narusza kontrakt. Każde wywołanie ma świeży kontekst i ten sam budżet 64 tokenów wyjściowych. Wszystkie ponownie wysłane tokeny wchodzą do kosztu.

**Plan.** Sześć przypadków × siedem wariantów × dwa lokalne modele daje 84 epizody i od 84 do 252 wywołań. Uruchomimy Qwen3.5-4B i Gemma-4-E2B-it, te same punkty kontrolne i zachłanne dekodowanie co w S42. Porządek epizodów jest przemieszany ze stałym ziarnem 43. W każdej komórce raportujemy liczbę rozwiązań po raz pierwszy w próbie 1, 2 i 3, liczbę nierozwiązanych oraz sumę wszystkich wywołań. Trzy nietrafione odpowiedzi to koszt trzech promptów i brak rozwiązania. Wskaźnik „prompty na rozwiązanie” dzieli wszystkie wywołania przez liczbę sukcesów. Dla zera sukcesów jest nieokreślony. To mały pilot na jawnych przypadkach.
