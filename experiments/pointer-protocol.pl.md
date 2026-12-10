# S38 · Dwa odwołania do dowodów jako wynik agenta

Zapis przed próbą, 14:05 UTC. W S35 oba większe modele uzyskały po 3/16 z prozą do przejścia, formułą zakończenia i publicznym wykazem. W odpowiedziach po dotarciu do obu końców występowała para liczb 2 i 1 z różnych źródeł. Na nowych światach porównujemy układ dowodów i miejsce wykonania sumy.

| Zmienna | Warianty |
|---|---|
| Organizacja L1 | Dotychczasowe wiersze z polem source albo obiekt grupujący te same pola po nazwie źródła. W obu wariantach wykaz pamięta oba źródła. |
| Odpowiedź L2 | Pełny wynik z dwiema liczbami i sumą, obiekt JSON ze źródłem i dwiema kotwicami A/B albo krotka JSON z tymi samymi trzema wartościami. |

Przy odwołaniach agent wskazuje źródło i oba końcowe ID. Host pobiera liczniki **wyłącznie z już przeczytanych podpisanych faktów** pod tymi kluczami i wykonuje jedno dodawanie. Może rozwiązać również błędne wskazanie. Dopiero niezależny klucz zadania ocenia, czy agent wybrał poprawne źródło i uporządkował A/B. Nieznane odwołanie kończy próbę. Rozliczamy liczbę wykonanych powiązań hosta osobno. Ta zmiana przenosi przypisanie wartości i arytmetykę z modelu do programu. Obiekt i krotka mają identyczne uprawnienia.

Ziarna 199, 211, 223 i 227, głębokości 1 i 3 na wątek, dwa warianty liczb i oba źródła dają 32 przypadki na komórkę. Sześć komórek na każdym z dwóch większych profili to 384 epizody. Kontrola „wiersze + pełny wynik” używa dokładnie tego samego L0 i sposobu zapisu danych co hybryda z wykazem w S35. Pierwszeństwo ma dokładny rezultat po obu kierunkach przełączenia źródła, następnie dokładne epizody i koszt wszystkich natywnych tokenów na poprawny wynik. Do transferu między modelami wag używamy raz podanego metapromptu.

## S39 · Ostatnie sprawdzenie na nowych nazwach

Zapis o 14:08 UTC, w trakcie zbierania S38, przed wyborem finalistów i odczytaniem S39. Zachowujemy kontrolę „wiersze + pełny wynik” i po jednym zwycięzcy S38 z każdego profilu według powyższej kolejności. Duplikaty scalamy. Przenosimy te formy na wszystkie cztery profile bez dostrajania. Źródła zmieniają nazwy na Atlas i Cedar, głębokości wynoszą 2 lub 4 na wątek, a ziarna to 229, 233, 239 i 241. Ta sama zawartość obu źródeł musi wystarczyć do obu kontrfaktycznych wykonań. Przy 32 przypadkach na komórkę jednostką oceny jest 16 przełączeń źródła. Wynik dodatkowo dzielimy według głębokości. Tę próbę traktujemy jako końcową walidację, do następnego doboru potrzebny będzie kolejny świeży zestaw.

## S40 · Następna generacja po walidacji

Zapis o 14:14 UTC. W przebiegach S39 widać wskazywanie początkowych kotwic po przeczytaniu końcowych dokumentów. Zamykamy walidację S39 i na osobnych ziarnach 251 oraz 257 rozpoczynamy nową próbę rozwojową. Krzyżujemy zmianę samych nazw pól A/B na A_terminal_id/B_terminal_id z jednym dodatkowym zdaniem definiującym końcowy dokument. Wszystkie cztery zapisy uruchamiają dokładnie ten sam resolver. Zachowujemy nazwy Atlas/Cedar, głębokości 2/4, oba warianty liczb i oba wybory źródła. To 16 epizodów × cztery zapisy × dwa większe profile. Dodatkowy miernik liczy komunikaty, które jako oba końce wskazały oba korzenie. Wynik z tej próby może wskazać następnego kandydata do niezależnego transferu.
