# S31 · Czy odwołanie względne pomaga agentowi znaleźć dowód?

Zapis przed próbą, 10 grudnia o 13:42 UTC. W S30 jedne odpowiedzi kopiowały napis ID, inne poprawnie prosiły o rekord i później wybierały złą ścieżkę. Sprawdzamy nową rodzinę zmian. Część odniesień może związać deterministyczny host. Model nadal sam wybiera źródło, akcję i werdykt.

| Interfejs | Co może wypisać model | Jakie wiązanie dodaje host |
|---|---|---|
| Adres bezwzględny | `READ X1`, `PASS X1`, `FAIL X1` | Model podaje ID przy każdym działaniu. |
| Bieżący rekord | Jak wyżej, a także `PASS` lub `FAIL` | Pominięte końcowe ID oznacza ostatni faktycznie odczytany rekord. |
| Numer wiersza | Jak w poprzednim, a także `OPEN`, `ROW 1`, `ROW 2` | OPEN podaje początek. Numer wybiera następną krawędź z jawnie wskazanego wiersza. |
| Nazwa źródła | Jak w wariancie bieżącego rekordu, a także `OPEN`, `FOLLOW Registry`, `FOLLOW Bulletin` | Nazwa wybiera krawędź tego źródła z ostatnio pokazanych danych. |

Wszystkie interfejsy przyjmują również kompletną składnię bezwzględną. Host nie wybiera za model zaufanego wiersza. Błędne źródło daje pełnoprawną alternatywną ścieżkę. Oba źródła są podpisane. Dwa metaprompty wybierają odpowiednio Registry i Bulletin. Na tym samym rekordzie zawsze dostępne są fakty obu źródeł. Na końcu podają przeciwne liczby błędów. Zmiana zaufania w L0 ma odwrócić werdykt.

Wspólna macierz ma dwa ziarna (101, 103), dwie głębokości (1, 4), dwie wartości liczby błędów w Registry i dwa zaufane źródła. Daje to 16 przypadków na interfejs i profil, 128 pierwszych prób łącznie. Główny miernik to dokładna znormalizowana ścieżka, końcowe ID i werdykt. Dodatkowo oceniamy obustronnie poprawne przełączenie źródła, koszty, użycie skrótów i pierwszy błąd. Każda sesja ma jedno L0, 8 odczytów, 10 tur, najwyżej 80 tokenów na akcję. Nie ma podpowiedzi ani naprawiania akcji. Przebiegów S31 nie używamy do wyboru finalistów S30.

## S32 · Po nieudanym otwarciu

Zapis o 13:45 UTC. W S31 wszystkie 128 sesji zakończyło się przed pierwszym odczytem. Na tych samych przypadkach porównamy bezwzględne adresy i odwołania przez nazwę źródła. Krzyżujemy dwa dodatkowe czynniki: krótki przykład sytuacji początkowej w L0 (tak/nie) oraz pierwszy rekord już otwarty przez host (tak/nie). Daje to 256 nowych epizodów. Wszystkie cztery komórki dostają tę samą warunkową regułę otwarcia w obrębie wybranego przykładu i interfejsu. Otwarcie przez host zużywa jeden rzeczywisty odczyt z limitu ośmiu, a obserwacja obciąża budżet wejścia. Ścieżka po normalizacji obejmuje również ten odczyt. Wnioski o samodzielności agenta wymagają osobnego odczytania komórek bez pomocy hosta.

## S33 · Rozdzielenie formatu i znaczenia

Pierwsze odczyty S32 potwierdziły, że po otwarciu przez host oba modele potrafią czasami podać poprawny werdykt. W S33 we wszystkich komórkach host czyta pierwszy rekord. Model ma pięć akcji: otwórz początek ponownie, wybierz pierwszy lub drugi wiersz, zakończ pozytywnie lub negatywnie. Porównujemy słowa, litery A–E i cyklicznie przestawioną legendę tych samych liter. Przy każdym zapisie porównujemy swobodne generowanie z dekodowaniem przez stałą gramatykę GBNF. We wszystkich stanach gramatyka dopuszcza wszystkie pięć kodów, także wybory prowadzące do błędu. Ma wyłącznie zapewnić składnię. Używa tego samego samplera zachłannego, bez zmian wag i bez ponownego przesyłania L0.

Zapis przed próbą. Dwa nowe ziarna (107, 109), głębokości 1, 4 i 8, dwa liczniki i oba źródła dają 24 przypadki na komórkę. Sześć komórek i dwa profile to 288 pierwszych prób. Ocenimy poprawność formatu, dokładny przebieg, oba kierunki przełączenia źródła, koszty, głębokość i wrażliwość na przestawienie legendy. Zestaw S33 ma inny słownik akcji i inne historie niż S32. Przyczynowe porównania dekodera dotyczą odpowiadających sobie komórek S33.
