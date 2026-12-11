# S44. Czy model poprawnie wskazuje rekord, gdy odpowiedź odtwarza aplikacja?

Zamrażamy jeden rozkład z czterema pociągami, użyty w S43. Minimalna przesiadka trwa 6 minut. Dla minut przyjazdu 538, 540, 541, 553 i 554 oczekujemy odpowiednio X4, E7, L2, B3 i braku połączenia. Każdy przypadek badamy dwukrotnie. Drugie ułożenie przenosi pierwsze dwa wiersze na koniec, zachowując odpowiedź merytoryczną i zmieniając indeks każdego istniejącego pociągu.

Oba warianty dostają te same dane i regułę decyzji. Kontrola zwraca tablicę JSON z identyfikatorem i minutą dotarcia albo `null`. Wariant z kodekiem zwraca jeden indeks liczony od zera albo `null`. Aplikacja pakuje odpowiedź do jednego bajtu w sesji związanej z tabelą, następnie dekoduje go do tej samej postaci co kontrola. Typy i wartości obu odpowiedzi muszą dokładnie zgadzać się z kluczem. Nieprawidłowy format, nieznany indeks i błędny wybór są porażkami.

Plan obejmuje 5 przypadków × 2 ułożenia × 2 kontrakty odpowiedzi × 2 lokalne modele = 40 epizodów. Każdy ma dokładnie 1 wywołanie, pełny świeży kontekst, zachłanne dekodowanie i limit 64 tokenów wyjścia. Kolejność zadań mieszamy z ziarnem 44. Raportujemy dokładne odpowiedzi na 10, poprawne pary ułożeń na 5, błędy formatu oraz pełne tokeny wejścia i wyjścia (włącznie z błędnymi próbami). Rozmiar kodu binarnego rozliczamy oddzielnie. Pomiary nie obejmują opóźnień ani energii. Weryfikujemy pełną ramkę osobno, poza modelem.

## Dogrywka po pierwszych 40 odpowiedziach

Gemma zwróciła `1` we wszystkich dziesięciu zadaniach z indeksem, Qwen osiem razy zwrócił `4` poza zakresem. Przed kolejnymi wywołaniami ustalamy trzeci kontrakt. Model ma zwrócić sam identyfikator pociągu widoczny w danych albo `null`. Kodek mapuje dokładny identyfikator na indeks i używa tego samego formatu binarnego. Zachowujemy wcześniej zapisane odpowiedzi kontrolne i te same dziesięć wejść na model. Zaplanowano 20 dodatkowych pojedynczych wywołań. To porównanie diagnostyczne na znanych przypadkach.
