# S36 · Dlaczego agent mija gotowy dowód?

W odłożonej próbie S34 Qwen3.5 z numerowanymi krokami przeszedł 8/8 historii czteroodczytowych i 8/8 ośmioodczytowych. W najkrótszych miał 0/8. We wszystkich ośmiu poprosił o rekord wskazany przez konkurencyjne źródło już po otrzymaniu końcowej liczby z Registry. Gemma 4 również przeszła za konkurencyjną krawędzią w ośmiu najkrótszych historiach. Ten wynik uzasadnia osobny eksperyment na nowych światach.

Zapis przed próbą, 13:58 UTC. Punkt odniesienia to identyczne numerowane kroki S34. Pierwsza mutacja jawnie wiąże pola z wybranym wierszem. Druga zamienia kolejność zdań o zakończeniu i kolejnym odczycie. Krzyżujemy obie mutacje. Każdy z czterech metapromptów dostaje terminalny rekord w dwóch wersjach. W pierwszej Bulletin wskazuje kolejne ID, jak w S34. W drugiej Bulletin podaje przeciwny licznik błędów. Registry i poprawna odpowiedź są identyczne. Wcześniejsze rekordy danej pary też są identyczne.

Ziarna 163, 167, 173 i 179, głębokości 1 i 4 oraz oba końcowe liczniki dają 16 przypadków na komórkę. Osiem komórek na każdym z dwóch większych profili to 256 pierwszych prób. Liczymy dokładne epizody, obustronnie zaliczone pary i odczyty po prawidłowym dotarciu do końca. Koszt obejmuje również dodatkowe zdanie i nieudane próby. S36 testuje mechanizm sugerowany przez S34 na nowych ID. Wariant Bulletin z przeciwnym licznikiem zmienia trudność danych.

## S37 · To samo wejście wymaga zatrzymania albo dalszego odczytu

Zapis o 14:01 UTC, przed obejrzeniem wyników S36. Na podstawie komórek S36 z aktywnym konkurencyjnym odnośnikiem zamrozimy dla każdego profilu najlepszy wariant według liczby zaliczonych par, dokładnych epizodów i tokenów na sukces. W S37 porównamy na obu profilach sumę tych wariantów, pierwotnych kroków i kroków z obiema zmianami. Każda konfiguracja wystąpi raz na profil.

Nowe źródła noszą nazwy Ledger i Notice. Na wspólnym rekordzie jedno z nich podaje końcową liczbę, a drugie nowe ID. W dwóch epizodach te same dane muszą wywołać przeciwne decyzje wyłącznie dlatego, że zmienia się nazwa w L0. Światy o ziarnach 181, 191, 193 i 197 równoważą nazwę krótszego źródła i kolejność wierszy. Przy dwóch rozmiarach ścieżki krótkie/długie mają 1/3 lub 2/6 odczytów. W dwóch wariantach zamieniamy liczniki 0 i 1. Daje to 32 epizody i 16 przełączeń źródła na konfigurację i profil. Wynik zaliczamy dla pary, kiedy agent przeszedł dokładnie obie wymagane ścieżki i zwrócił obie właściwe odpowiedzi. Porównanie sprawdza przeniesienie składni na inne nazwy, głębokości i punkt rozgałęzienia.
