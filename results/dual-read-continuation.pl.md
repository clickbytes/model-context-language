# S14–S18. Dwa wyniki w jednym metaprompcie

## Jedno wywołanie czy dwa osobne?

S14 objęło pięć napisanych niezależnie historii i wszystkie sześć układów ich trzech kolumn. Dla każdej komórki badacz wysłał dwa osobne pytania o pojedyncze wartości oraz dwa wspólne pytania różniące się kolejnością wyników. Oba osobne wywołania musiały być poprawne, aby zaliczyć zadanie. Każde wspólne wywołanie musiało zwrócić dokładnie dwie wartości we właściwej kolejności i typach. `[false,0]` oraz `[0,false]` to dwa różne wyniki.

| Styl L0 | Sposób odczytu | GPT-6 Luna | GPT-5.6 Luna | Średnie tokeny L0 + L1 na parę |
|---|---|---:|---:|---:|
| Słowny | Dwa osobne pytania | 30/30 | 30/30 | 86,8 |
| Słowny | Razem, ostatni wpis pierwszy | 27/30 | 29/30 | 59,6 |
| Słowny | Razem, potwierdzenie pierwsze | 30/30 | 27/30 | 59,6 |
| LAST/WHERE | Dwa osobne pytania | 30/30 | 30/30 | 109,8 |
| LAST/WHERE | Razem, ostatni wpis pierwszy | 30/30 | 30/30 | 67,6 |
| LAST/WHERE | Razem, potwierdzenie pierwsze | 30/30 | 30/30 | 66,6 |

W zapisie słownym pięć z siedmiu błędów polegało na zwróceniu `[]` zamiast `[null,null]` dla pustego pakietu. W pozostałych model zwrócił jeden element zamiast dwóch albo odczytał liczbę zamiast drugiej kopii identyfikatora. W 18 z 30 konfiguracji poprawne wartości były różne. Obie kolejności LAST/WHERE wykonały wszystkie takie rozróżnienia na obu profilach. Zgodnie z wcześniej zapisaną regułą, przy remisie jakości wybraliśmy kolejność o krótszym pełnym wejściu. [Protokół](../experiments/paired-read-programs-protocol.md) · [Dane S14 GPT-6](s14-luna6-first-attempts.jsonl) · [Dane S14 GPT-5.6](s14-luna56-first-attempts.jsonl)

Dla przykładowego układu `[status,value,ref]` dokładny wybrany L0 jest następujący.

```text
Columns are zero-based. LAST reads the selected column in the last matching row. Return one JSON array of results in query order. Use null for a query with no matching row.
LAST 1 WHERE 0 == "SET"
LAST 1
```

W historii z potwierdzeniem o 03:15 i późniejszą niezatwierdzoną propozycją o 23:05 oczekiwana odpowiedź to `["03:15","23:05"]`. Ta sama legenda i oba polecenia mieszczą się w jednej wiadomości systemowej. Średni koszt w tabeli obejmuje również odrębną wiadomość użytkownika z danymi.

## Sprawdzenie na 12 odłożonych historiach

W S15 dziesięć z 12 prawidłowych par zawierało dwie różne wartości. Pytania mogły dotyczyć różnych kolumn, np. ostatniego identyfikatora oraz ostatniej zatwierdzonej ilości. Każdy profil poprawnie rozwiązał 12/12 zadań w pojedynczym wywołaniu i 12/12 w dwóch osobnych. Na profil wspólny metaprompt zużył 798 tokenów aplikacji dla całego zbioru, a osobne zapytania 1318. **Średnia spadła ze 109,83 do 66,50 tokena na zadanie, o 39,5%.** Zmniejszył się również rzeczywisty ruch klienta.

| Profil | Wywołania na zbiór | Wejście poza cache | Wejście w cache | Wyjście |
|---|---:|---:|---:|---:|
| GPT-6 Luna, osobno | 24 | 103 927 | 181 760 | 1 740 |
| GPT-6 Luna, razem | 12 | 55 964 | 87 552 | 1 283 |
| GPT-5.6 Luna, osobno | 24 | 89 486 | 155 648 | 1 969 |
| GPT-5.6 Luna, razem | 12 | 52 062 | 70 656 | 1 315 |

Wariant łączony spełnia zarejestrowane kryterium dla tych dwóch pytań. Nowe pytanie, trzecia pozycja w odpowiedzi lub obowiązek zwrócenia dowodu wymaga osobnego sprawdzenia. [Dane S15 GPT-6](s15-luna6-first-attempts.jsonl) · [Dane S15 GPT-5.6](s15-luna56-first-attempts.jsonl)

![Porównanie sześciu sposobów wysyłki i koszt na 12 nowych zadaniach](../docs/figures/dual-read-programs.png)

## Jak krótka może być jedna instrukcja warunkowa?

S16 porównało 72 kompletne brzmienia L0 za pomocą tokenizera. Wybór słownictwa poprzedzał wywołania. Sześć przestawień wybranych trzech klauzul i instrukcja kontrolna S13 dostały po osiem zadań na każdym profilu. Wszystkie siedem ramion dało 8/8 na każdym profilu. Dwa układy zaczynające się od bazy indeksu kosztowały po 123 tokeny L0 łącznie dla ośmiu wejść, a pozostałe cztery po 131. Remis pierwszych dwóch rozstrzygnęła uprzednio ustalona kolejność. Dane S16 pozwalają wybrać układ według kosztu, lecz nie wskazują różnicy w trafności między kolejnościami. [Protokół S16/S17](../experiments/selector-clauses-protocol.md) · [Dane S16 GPT-6](s16-luna6-first-attempts.jsonl) · [Dane S16 GPT-5.6](s16-luna56-first-attempts.jsonl)

Wybrany L0 dla układu `[status,value]` i statusu `CONFIRMED` ma postać:

```text
0-based. last([0]=="CONFIRMED")[1]. JSON scalar/null.
```

W S17 jedyna skrócona wersja dała **16/16 historycznych i 8/8 nowych odpowiedzi na każdym profilu**. Poprzedni wariant S13 również poprawnie przeszedł wszystkie osiem nowych przypadków na obu profilach. Pełne wejście skróconego wariantu na tych samych 16 historycznych pakietach miało średnio **36,875 tokena**, wcześniej 42,875 w S13 i 59,875 w najkrótszym wariancie S4. To 14,0% oszczędności względem S13 i 38,4% względem S4. Na ośmiu nowych wejściach średnie wynosiły 30,875 i 36,875 dla krótszej wersji i kontroli S13. Kryterium awansu ustalone przed próbą zostało spełnione w całości. [S17 GPT-6](s17-luna6-first-attempts.jsonl) · [S17 GPT-5.6](s17-luna56-first-attempts.jsonl) · [Wszystkie oceny i tokeny S14–S17](dual-read-followup.json)

## Skrzyżowanie macierzy reprezentacji i składni

W S18 host znał predykat i układ kolumn. Przy każdym stylu L0 pozostał identyczny. Zmieniał się L1 — pełna historia albo ostatni wiersz oraz ostatni wiersz spełniający predykat, zachowane w kolejności źródłowej. Do badania weszło osiem nowych historii, w tym jedna siedmiowierszowa. Pytanie o ostatni wpis było tym razem pierwsze.

| Styl | Wiersze L1 | GPT-6 Luna | GPT-5.6 Luna | Średnie tokeny L0 + L1 |
|---|---|---:|---:|---:|
| Angielski | Wszystkie | 8/8 | 7/8 | 70,625 |
| Angielski | Najwyżej dwa wybrane | 8/8 | 8/8 | 56,000 |
| LAST/WHERE | Wszystkie | 7/8 | 8/8 | 78,625 |
| LAST/WHERE | Najwyżej dwa wybrane | 8/8 | 8/8 | 64,000 |

Ograniczenie L1 dało ten sam zysk 14,625 tokena w obu stylach. Oba spełniły kryterium dla wybranych wierszy. Pełna historia z zapisem LAST/WHERE dała raz `[0,0]` zamiast `[0,false]`. W angielskim przypadku pustym pełna i skrócona wersja miały **identyczne obie wiadomości**, a model odpowiedział raz `[]`, raz `[null,null]`. Tej różnicy nie można przypisać skróceniu danych. Liczba dowolnie długich historii, z których wystarczą dwa wybrane wiersze, wynika z reguły selekcji. Trafność czytelnika sprawdziliśmy tutaj na ośmiu przypadkach na styl. [Protokół i osiem kluczy](../experiments/witness-transfer-protocol.md) · [Macierz i koszty](dual-read-witness.json) · [S18 GPT-6](s18-luna6-first-attempts.jsonl) · [S18 GPT-5.6](s18-luna56-first-attempts.jsonl)

![Wyniki wszystkich kolejności klauzul S16 oraz pełny koszt obu składni na obu reprezentacjach S18](../docs/figures/dual-read-transfer.png)

## Jak użyć wyników w kolejnej generacji

- Dla pojedynczego odczytu dwóch znanych kolumn punktem odniesienia jest 36,875 tokena pełnego wejścia na historycznym zestawie. Nowy zapis powinien ponownie przejść próbę na typach, literałach i odwróconych kolumnach.
- Dla pary pytań o tę samą historię liczymy koszt obu odpowiedzi razem. Pełna legenda LAST/WHERE zwróciła poprawne pary na wszystkich 12 odłożonych zadaniach S15. Przy znanym predykacie przekazanie maksymalnie dwóch wierszy otwiera też krótszą ścieżkę z angielskim L0 sprawdzoną w S18.
- Jeśli pytanie może się zmienić po przekazaniu pakietu, reprezentacja powinna zachować dane potrzebne do każdego dopuszczalnego odczytu. W przeliczeniu R3 wiersz ostatni dla każdego z dwóch statusów rozstrzygał wszystkie trzy pytania w 341/341 historiach. Zachowanie takiego pakietu przez model wymaga osobnego badania. [Macierz dla pytania znanego i odroczonego](dual-read-retention.pl.md)

## Zakres i odtworzenie

Sprawdziliśmy pokrywanie się danych po treści faktycznie wysyłanej do modeli. Między S14 i S15 jedynym wspólnym L1 był pusty pakiet. Jedna z 36 wiadomości z całym L0 i L1 w S15 powtarzała się w S14 — było to samodzielne pytanie o ostatni wpis. Wszystkie 12 wspólnych zapytań walidacyjnych miało nową parę wiadomości. W ośmiu nowych przypadkach S17 względem S16 i w S18 względem S14/S15 również wspólny był tylko pusty L1, a żadna pełna para wiadomości się nie powtórzyła. Szesnaście historycznych przypadków S17 celowo zachowuje L1 z wcześniejszego benchmarku.

W tej sesji zebraliśmy 1192 nowe wywołania S10–S18 oraz wykorzystaliśmy 552 wcześniejsze wywołania S8–S9. Każde z 1744 ma własny identyfikator i własny wątek klienta. Nowe próby zużyły 64 406 tokenów treści aplikacji. Klient zaraportował 5 841 682 tokeny wejścia poza cache, 7 346 816 w cache i 115 488 wyjścia. Różnica zakresów obejmuje stałą otoczkę klienta. Oba modele to profile Luna z ustawieniem xhigh. Transfer do innej rodziny modeli, długich otwartych dokumentów oraz danych o nieznanym schemacie pozostaje otwarty. [Audyt wszystkich wywołań według badania i okresu](dual-read-session.json) · [Dziennik](../journal/2026-12.md)

Z katalogu repozytorium z zainicjalizowanym submodułem poniższe polecenia odtwarzają pomiary lokalnie z pierwszych odpowiedzi.

```sh
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/dual_followup_report.py
uv run --no-project --with tiktoken==0.12.0 python experiments/witness_transfer.py report
uv run --no-project --with tiktoken==0.12.0 python experiments/verify_dual_evidence.py --output results/dual-read-session.json
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/plot_journal.py
```
