# Dwie macierze z wariantami pośrednimi

W obu macierzach podwoiliśmy liczbę wariantów. R2 ma 16 reprezentacji × 4 pytania, a S2 ma 8 składni × 4 operacje. Zachowanie czterech kolumn w każdej macierzy pozwala porównać sąsiadujące warianty na tym samym zadaniu. [Dane, przykładowe pakiety i wszystkie 32 programy](expanded-matrices.json) · [Generator](expanded_matrices.py)

![Macierze R2 i S2 z wartościami dla każdej komórki](../docs/figures/expanded-matrices.png)

## R2. Co można odtworzyć z pakietu?

Każda liczba oznacza, w ilu spośród 256 syntetycznych historii pakiet jednoznacznie wyznaczył odpowiedź na dane pytanie. Generator grupuje historie dające identyczny pakiet. Jeżeli klucz dla pytania jest taki sam w całej grupie, zalicza każdą historię z tej grupy. Wynik 192 oznacza więc, że w 64 historiach odbiorca dostałby zapis zgodny z kilkoma odpowiedziami.

| Zapis dostępny odbiorcy | Obowiązująca godzina | Kto ją potwierdził | ID ostatniego wpisu AX | Kolejność działań AX |
|---|---:|---:|---:|---:|
| Pełna historia | 256 | 256 | 256 | 256 |
| Zdanie o aktualnym stanie | 256 | 256 | 0 | 0 |
| ↳ To samo zdanie z ID potwierdzenia | 256 | 256 | 64 | 64 |
| Migawka obiektu | 256 | 256 | 0 | 0 |
| ↳ Migawka z ID potwierdzenia | 256 | 256 | 64 | 64 |
| ↳ Dodatkowo ID ostatniego wpisu | 256 | 256 | 256 | 128 |
| Same kotwice, w kolejności źródłowej | 0 | 0 | 256 | 0 |
| ↳ ID i status każdego zdarzenia | 0 | 0 | 256 | 256 |
| ↳ Dodatkowo czas każdego zdarzenia | 256 | 0 | 256 | 256 |
| ↳ Dodatkowo osoba dla każdego zdarzenia | 256 | 256 | 256 | 256 |
| Kotwice i pobranie ostatniego wpisu AX | 192 | 192 | 256 | 128 |
| ↳ Pobranie obu wpisów AX | 256 | 256 | 256 | 256 |
| Relacje zapisane jako trójki bez chronologii | 192 | 192 | 0 | 128 |
| ↳ Te same trójki z relacją `before` | 256 | 256 | 256 | 256 |
| Wątek działań z godziną i osobą | 256 | 256 | 0 | 256 |
| Migawka i wątek z ID zdarzeń | 256 | 256 | 256 | 256 |

Przykład działania wariantu pośredniego. Jeśli ostatni wpis jest potwierdzeniem, pobranie go wystarcza do ustalenia aktualnej godziny. Jeśli jest propozycją, potrzebna jest godzina z wcześniejszego potwierdzenia. W tym zbiorze oba przypadki odpowiadają za wynik 192/256. Dodanie `before` do pełnego zestawu trójek przywraca kolejność bez dublowania treści zdarzeń.

Każda historia ma dwa wpisy AX i jeden niezwiązany wpis XA. Zmieniamy kolejność wpisów AX, status jednego z nich, obie godziny, obie osoby i oba identyfikatory. Każdy z ośmiu wyborów ma po dwa ustawienia. Niektóre odpowiedzi dają się wywnioskować z ograniczeń generatora. Przykładowo ID potwierdzenia ujawnia ostatni wpis tylko w części tych historii. Podane liczby opisują ten zbiór i te dokładne zapisy. Wcześniejszy pilot R1 badał pakiety napisane przez model; tutaj dostarczył nazwy strategii, a pakiety do analizy zbudował generator. [Wyniki behawioralne R1](../results/r1.md)

## S2. Jak zapisać tę samą instrukcję?

W komórkach podano tokeny całego L0 pod `o200k_base`, łącznie z regułami wspólnymi, lokalną legendą i programem. Każda kolumna ma identyczną parę wejść dla wszystkich ośmiu składni. Klucze dla wariantu bazowego i dla zmiany jednego faktu są w JSON. Trafność odpowiedzi modeli pozostaje do zmierzenia.

| Składnia metapromptu | Wybór pola | Filtr i kolejność | Zakres wyjątku | Powiązanie ze źródłem |
|---|---:|---:|---:|---:|
| Jedno zdanie angielskie | 55 | 61 | 64 | 61 |
| Angielski rozpisany na kroki | 63 | 69 | 72 | 69 |
| Potok nazwanych operacji | 63 | 69 | 72 | 69 |
| Początek w nawiasach, koniec w potoku | 72 | 77 | 79 | 77 |
| Wszystkie operacje w nawiasach | 65 | 70 | 72 | 70 |
| Nawiasy i jeden alias, `@` zamiast `get` | 72 | 77 | 79 | 77 |
| Nawiasy z aliasami dla wszystkich operacji | 93 | 97 | 99 | 97 |
| Wyrażenie zagnieżdżone, nazwy operacji przed argumentami | 71 | 77 | 82 | 77 |

Na przykład warunek „pobierz godzinę ostatniego potwierdzenia AX” można zapisać jako potok z przejściem do nawiasów albo stopniowo zastępować nazwy symbolami:

```text
events → where(entity=AX, action=CONFIRMED) → last → get(time)
[from events][where entity=AX action=CONFIRMED] → last → get(time)
[from events][where entity=AX action=CONFIRMED][last][get time]
[from events][where entity=AX action=CONFIRMED][last][@ time]
[< events][? entity=AX action=CONFIRMED][$][@ time]
```

W trzeciej i czwartej linii program zmienia jeden operator. Przy jednym odczycie dodatkowa definicja aliasu zwiększa pełne L0 z 70 do 77 tokenów. Koszt wielokrotnego użycia tej samej legendy i zachowanie modeli wymagają oddzielnych pomiarów. Pozostałe porównania, np. potok i wyrażenie zagnieżdżone, zmieniają także grupowanie lub kolejność czytania.

## Jak użyć obu macierzy w kolejnym eksperymencie

Najpierw można podać każdą z 32 instrukcji S2 dla obu wariantów odpowiedniego wejścia. To 64 pierwsze odpowiedzi na profil. Model dostaje pełne L0 w kanale instrukcji i dane w L1. Warto zapisać poprawność treści, zgodność formatu, tokeny i koszt na poprawną odpowiedź. Szczególnie informacyjna jest para „angielski w krokach” i „potok” — ma identyczny koszt w każdej kolumnie, więc różnica wykonania ujawni coś więcej niż samą długość instrukcji.

Następnie można skrzyżować dwa zapisy informacji z dwiema składniami na wspólnym pytaniu. Przykładowo „ID + status” oraz „ID + status + czas” przecinamy z angielskimi krokami i potokiem, pytając o godzinę ostatniego potwierdzenia. Każdy warunek dostaje jawny opis dostępnych pól i ten sam kontrakt odpowiedzi, w tym możliwość `null` dla braku informacji. Ten dodatkowy opis liczy się do kosztu następnej próby. Taki układ pozwoli odróżnić brak potrzebnej informacji od błędu odczytania instrukcji.

Macierze można odtworzyć z katalogu repozytorium:

```sh
uv run --no-project --with tiktoken==0.12.0 python experiments/expanded_matrices.py --output experiments/expanded-matrices.json
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/plot_journal.py
```
