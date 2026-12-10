# Pełna macierz projektu

Jednostką porównania jest **to samo zadanie na tej samej historii, z tą samą decyzją właściciela**. W obrębie takiego bloku zmieniamy sposób zapisania instrukcji i porównujemy pierwsze odpowiedzi. Jeśli badamy wyszukiwanie, zamrażamy korpus i cel, a zmianę dostarczonego L1 mierzymy jako wynik pierwszego etapu.

Macierz ma katalog czynników i konkretne, wersjonowane plany doświadczeń. Katalog v1 opisuje 38 pozycji, w tym czynniki warunkowe, warunki zbierania danych i liczniki kosztów. Generator rozwija identyfikatory z przypiętego rejestru operatorów oraz wcześniejszych macierzy. [Katalog JSON](matrix-catalog.json) · [Generator pełnych przydziałów](master_matrix.py)

| Warstwa | Co możemy zmienić | Co jest warunkowe |
|---|---|---|
| Cel i trudność | Odczyt pola, weryfikacja twierdzenia, uzgodnienie dwóch zapisów. W historycznym S19 były to kolejno oferta, zwolnienie oferty i aktywna oferta. | Każdy poziom wymaga własnego klucza. Długość historii, dystraktory, obecność źródła i remis w wyszukiwaniu należą do opisu przypadku. |
| Rodzina L0 | **Angielski**, **angielski z operatorami**, **pełny program MCL**. | To pierwotne trzy ramiona M0. W drugim możemy testować nazwy i ASCII, w trzecim potrzebujemy definicji programu. |
| Pisownia i kompozycja | Operator, poziom, argument, kolejność klastra, zakres linii. S2 ma też warianty pośrednie od angielskich kroków, przez potok i nawiasy, do aliasów oraz wyrażeń zagnieżdżonych. | Pięć kontroli ma trzy poziomy. Spośród 18 czasowników przypięty rejestr daje alias ASCII tylko dla `verify`. Zamiana kolejności instrukcji programu może zmienić zadanie. |
| Uczenie i ponowne użycie | Legenda, jej pozycja, przykład, liczba przypadków, identyczne lub indywidualne ograniczenia, grupowanie dyrektyw. | Legenda raz w jednym L0, ponowienie legendy w kolejnym żądaniu i użycie cache mają różne koszty. |
| Reprezentacja L1 | Pełna historia, streszczenie, migawka obiektu, kotwice, kotwice z polami, relacje z chronologią lub bez, wątek, hybryda. R2 rozróżnia 16 wariantów. | Dla każdej reprezentacji sprawdzamy, czy pytanie można rozstrzygnąć. Same ID mogą wystarczyć do pytania o ID, a nie wystarczą do odczytu liczby. |
| Pierwszy krok | Dostarczenie całości, bezpośrednie wyszukiwanie albo odczyt katalogu przed wyszukiwaniem. Zapytanie ogólne lub wskazujące źródło. | Przy pełnym pakiecie zapytanie ma wartość `none`. Osobne osie to autor zapytania, dostęp do źródła i budżet pobierania. |
| Autor i wykonanie | Człowiek, człowiek z modelem, model. Osobno zakres delegacji, recenzja, przekazanie do innego agenta, graf, limit wizyt i poprawek, kontrakt wyjścia. | Autor i sposób zapisu są niezależnymi pojęciami. Samo przestawienie etykiety autora nie daje obserwacji zachowania człowieka. |
| Pomiar i transfer | Profil z wersją i effort, powtórzenie, para kontrfaktyczna, odłożona rodzina zadań, koszt wejścia/wyjścia, cache, czas. | Dwa profile Luna to jedna linia modeli. Dwie decyzje na tej samej historii nie są dwiema niezależnymi historiami. |

### Jak łączą się wcześniejsze macierze

**M0** porównuje trzy rodziny L0. **G1** ma sześć ramion A/B/C/D/D0/E, które łączą pisownię, legendę i rodzaj kontroli angielskiej. **R2** ma 16 reprezentacji × 4 pytania na 256 historiach. **S2** ma 8 renderów × 4 operacje. Przykładowo dodanie relacji `before` do trójek zmienia informację w L1, a zamiana `[get time]` na `[@ time]` zmienia zapis w L0. Chcąc skrzyżować te dwa warianty, trzeba zdefiniować wspólne pytanie, dekoder dla obu pakietów i oczekiwaną odpowiedź przy brakującej informacji. [R2 i S2 wraz z poziomami pośrednimi](expanded-matrices.pl.md) · [Kontrole G1](../docs/evidence.md) · [M0](../results/m0.md)

W **H1** porównywaliśmy jeszcze trzy sposoby *przekazania danych następnemu agentowi*: streszczenie angielskie, stan JSON i zwarty pakiet MCL. Czwartym ramieniem była pełna historia. Sam pakiet MCL zajmował 17 tokenów dla czterech przekazań, JSON zajmował 47. Po doliczeniu instrukcji odczytu kolejność się odwróciła, odpowiednio 309 i 259 tokenów. Dlatego kodowanie przekazania ma własną oś. [Wyniki H1](../results/h1.md)

Umiejscowienie dyrektywy również ma własną oś. Można zachować ten sam tekst, korpus i uprawnienia hosta, a w osobnym porównaniu przenieść badaną dyrektywę z L0 do L1. Umożliwi to pomiar wpływu miejsca na zachowanie czytnika. Wszystkie przydziały poniżej używają L0.

## Jedna pełna, działająca macierz

Na czterech syntetycznych partiach inspekcyjnych mamy dwa autoryzowane wybory źródła na partię. Każda partia zawiera wpis podpisany i roboczy dla każdego źródła. W tym wspólnym korpusie generator implementuje:

| Wymiar | Poziomy | Liczba |
|---|---|---:|
| Wykonanie instrukcji | English · named · ASCII · lokalny program MCL, czyli trzy rodziny i cztery konkretne zapisy | 4 |
| Pozyskanie dowodu | Całość · szukaj ogólnie · szukaj ze źródłem · katalog → ogólnie · katalog → ze źródłem | 5 |
| Widok wybranych rekordów | Rekordy · ID i dane potrzebne do obliczeń · same ID bez dalszego pobrania | 3 |
| Zadanie | Odczytaj podpisaną liczbę błędów · zweryfikuj twierdzenie · oblicz różnicę między podpisanym i roboczym wpisem | 3 |

**4 × 5 × 3 × 3 = 180 warunków**. Osiem przypadków na warunek daje **1 440 gotowych zestawów wiadomości**, z kluczem dla pełnego korpusu oraz osobnym kluczem dla faktycznie dostarczonego pakietu. Powtórzenie raz na dwóch profilach wymagałoby 2 880 wywołań końcowego czytnika. Planowanie, pobranie danych i ponowienia rozlicza się oddzielnie. Panel wyszukiwania z 160 przykładami jest dokładnym wycinkiem tej macierzy. [Wyniki 180 komórek](../results/master-matrix.json)

Tak wyglądają cztery wersje jednego polecenia w partii `U24` dla źródła `Registry`. Tabela przytacza fragment odpowiedzialny za związanie źródła. W wyeksportowanym L0 są też reguły werdyktu, zachowanie przy braku wpisu i ewentualna legenda.

| Rodzina L0 | Wariant | Fragment rzeczywistej instrukcji |
|---|---|---|
| Angielski | Zdanie | `Assess the claim using only Registry.` |
| Angielski z operatorami | Nazwy | `Assess the claim. [verify][evidence 2: Registry]` |
| Angielski z operatorami | ASCII | `Assess the claim. [?=][^^(Registry)]` |
| Program MCL | Wyszukanie i warunkowy zwrot | `r=FIND("U24","Registry")` oraz `IF r.failed>0 RETURN contradicted` |

| Etap | Zachowane porównania | Warunki | Zestawy wejść | Wywołania czytnika przy dwóch profilach i jednej próbie |
|---|---|---:|---:|---:|
| Pilot | Wszystkie 4 zapisy × 5 dróg pozyskania, pełne rekordy, weryfikacja, dwie partie o różnej indeksacji i oba wybory źródła | 20 | 80 | 160 |
| Przegląd par czynników | Każda para poziomów drogi, widoku i zadania, trzy wybrane interakcje trójczynnikowe oraz pełna kontrola wyszukiwania na stałym zadaniu | 68 | 544 | 1 088 |
| Pełny zakres tego panelu | Każda kombinacja wszystkich czterech czynników | 180 | 1 440 | 2 880 |

Etapy są zagnieżdżone. Przegląd wybiera zachłannie 17 z 45 układów drogi, widoku i zadania, dając pokrycie **39/39 możliwych par poziomów** tych trzech czynników. Dla każdego wybranego układu zachowuje wszystkie cztery wersje L0. Jest to metoda do wykrywania obiecujących interakcji. Efektu trójczynnikowego poza przebadanymi układami nie można z niej oszacować. Liczb etapów nie sumujemy.

![Liczba przypadków z rozstrzygalnym wynikiem w pełnej macierzy oraz dodatkowe tokeny nazw i ASCII względem angielskiego w funkcji liczby przypadków](../docs/figures/master-matrix.png)

**Co daje wspólne skrzyżowanie?** Dobre zapytanie po katalogu dostarcza podpisany rekord w 8/8 przypadków i wystarcza do weryfikacji. Ten sam top-1 daje **0/8** dla uzgodnienia, bo potrzeba również roboczego wpisu. Przy pełnym pakiecie uzgodnienie jest możliwe w **8/8**. Przejście na same ID usuwa liczby i obniża rozstrzygalność do **0/8** nawet przy kompletnym pobraniu. To wynik deterministycznego odczytu pól. Wyniki modelu wymagają oddzielnej próby.

## Jaki wpływ ma pierwsze zapytanie?

Poniższy wycinek utrzymuje stały angielski czytnik, pełny format rekordów i zadanie weryfikacji. Mierzona jest obecność wymaganego podpisanego dokumentu w dostarczonym zbiorze. Lokalna wyszukiwarka szereguje po zgodności słów w tytule i zwraca jeden dokument. W dwóch z czterech partii tytuły podpisanych dokumentów zawierają wyłącznie alias źródła.

| Droga | Pakiety z dowodem | Modelowane tokeny wejścia na 8 prac | Tokeny zapytań do narzędzia |
|---|---:|---:|---:|
| Pełny korpus | 8/8 | 1 576 | 0 |
| Szukaj ogólnie | 4/8 | 684 | 40 |
| Szukaj z nazwą źródła | 6/8 | 686 | 48 |
| Odczytaj katalog, szukaj ogólnie | 4/8 | 1 252 | 40 |
| Odczytaj katalog, szukaj z aktywnym aliasem | 8/8 | 1 256 | 56 |

Pierwsze doprecyzowanie zwiększyło pokrycie z 4/8 do 6/8 przy tej samej wyszukiwarce. Katalog kosztował 568 modelowanych tokenów wejścia i 16 tokenów symulowanego wyjścia na osiem prac. Przy identycznym zapytaniu ogólnym pokrycie się nie zmieniło. Zastosowanie odnalezionego aliasu dało dwa dodatkowe trafienia. W tym korpusie najniższe modelowane wejście na pakiet z dowodem dało bezpośrednie pytanie z nazwą źródła (114,33 tokenu), a przy wymaganiu 8/8 katalog z aliasem (157 wobec 197 dla pełnego korpusu). Tekst zapytania narzędzia policzono osobno. Katalog i jego odpowiedź są symulowane lokalnie. Otwarty internet, rzeczywiste zachowanie planisty, cache i odpowiedź końcowa nie były mierzone. [Korpus, zapytania i wszystkie estymaty](../results/first-search-matrix.json)

## Kiedy operator oszczędza tokeny?

Oddzielny panel zawiera osiem zestawów obowiązków × 16 rozmiarów partii × 2 układy instrukcji × 3 pisownie = **768 wejść**. Pełne L0 i L1 zmierzono przez `o200k_base`. Do nazw i ASCII doliczono raz tę samą legendę użytych operatorów. Dla każdego zapisu wybieramy tańszy z dwóch układów: dyrektywa per przypadek albo grupowanie identycznych obowiązków. Tu angielski, nazwy i ASCII porównują jedno zdanie z wariantami operatorowymi. Koszt programu MCL bada osobny panel wspólny powyżej.

| 16 przypadków | Angielski | Nazwy | ASCII |
|---|---:|---:|---:|
| Wspólne `verify + evidence + brief`, dyrektywa powtórzona przy każdym przypadku | 709 | 685 | 557 |
| Te same obowiązki zapisane raz dla całej grupy | **289** | 340 | 332 |
| Różne limity 8–23 słów i naprzemienne źródła, najtańszy z obu układów | 709 | 685 | **557** |

Przy indywidualnych ograniczeniach ASCII zużywa mniej wejścia od **5** przypadków, nazwy od **12**. Przewaga utrzymuje się do 16. Dla pozostałych siedmiu zestawów użycie operatorów nie pokonało tańszego angielskiego w badanym zakresie. Oddzielny angielski wariant z tabelą parametrów jest wart porównania. Dopiero pomiar poprawności pozwala ustalić koszt na użyteczną odpowiedź. [Pełna macierz i progi](../results/operator-savings.json)

## Jak używać macierzy w kolejnych generacjach

1. **Zarejestruj hipotezę i kontrolę.** Dodaj poziom do katalogu, określ zależności i wspólny przypadek. Przykładowo top-2 ma sens przy uzgodnieniu dwóch rekordów. Podaj regułę, co zrobić z drugim dystraktorem.
2. **Sprawdź dane lokalnie.** Rozdziel klucz dla świata od klucza dla widocznych faktów. Oznacz poprawne wstrzymanie odpowiedzi, fałszywą pewność i brak możliwego rozstrzygnięcia oddzielnie. Dla danego bloku zachowaj bajtowo identyczny L1 we wszystkich zapisach.
3. **Zamroź próbę z modelem.** Losuj kolejność w obrębie profilu, wysyłaj tylko odpowiednie wiadomości i zapisuj pierwszą odpowiedź, brak odpowiedzi, zużycie wejścia (cache osobno), wyjścia i czas. Klucze, status źródła w pełnym korpusie oraz nazwa ramienia pozostają u oceniającego. Dla pierwszego zapytania zapisz zapytanie, zwrócone ID i źródło użyte w końcowej odpowiedzi.
4. **Wybierz według wyniku końcowego.** Najpierw porównaj naruszenia autoryzacji, poprawność na tych samych historiach i liczbę dostarczonych poprawnych rozstrzygnięć. Następnie podziel całkowity koszt wszystkich etapów, łącznie z nieudanymi próbami, przez liczbę poprawnie dostarczonych rozstrzygnięć. Przy zerowym mianowniku wynik jest nieokreślony. Straty jakości, dodatkowe tokeny i liczbę pytań pokazuj osobno. Zwycięzcę sprawdź na nowych niezależnych historiach, później w innej rodzinie modeli. Granicę akceptowalnej utraty jakości i budżet ustal przed próbą.

```sh
python experiments/master_matrix.py catalog
python experiments/master_matrix.py emit --stage pilot
python experiments/master_matrix.py emit --stage screen
python experiments/master_matrix.py emit --stage full
uv run --no-project --with tiktoken==0.12.0 python experiments/master_matrix.py summary --write
uv run --no-project --with tiktoken==0.12.0 python experiments/operator_savings.py --write
uv run --no-project --with tiktoken==0.12.0 python experiments/first_search_matrix.py --write
uv run --no-project --with matplotlib==3.10.8 python experiments/plot_master_matrix.py
```

Wiersz JSONL zawiera identyfikator i `matched_block`, dwie wiadomości czytnika, opcjonalne wiadomości planisty, zapytanie do narzędzia i dwa klucze w polu `scoring`. Eksport jest przygotowaniem eksperymentu. W tej iteracji liczba wywołań modeli wyniosła **zero**.
