# S19–S21. Złożoność zadania a standardowy prompt

**Zwykły angielski akapit uzyskał 12/12 na każdym profilu przy wyborze aktywnej oferty w S19. Składnia wygrała dokładnością przy doborze portfela ofert w S20 — 10/10 na obu profilach wobec 8/10 i 9/10 dla akapitu.** Zysk dotyczył wyboru i rozstrzygania remisów. Pełny metaprompt składniowy z legendą kosztował więcej w każdym z tych porównań.

Za standardowy prompt przyjęliśmy samodzielny akapit napisany zwykłym angielskim. Każdy wariant otrzymał tę samą definicję pól i ten sam kontrakt JSON. Instrukcje trafiły do L0, a pełne historie do L1. Na każdym poziomie każdy styl mierzył się z dokładnie tymi samymi danymi. W S19 dodaliśmy pośredni wariant angielski rozpisany na kroki. Każde wywołanie było osobną pierwszą próbą w nowej sesji, przy ustawieniu xhigh i tej samej otoczce klienta.

## Od ostatniego wiersza do zdarzeń zależnych

S19 używa dwunastu historii i wspólnego wyniku `[id_oferty,ilość]`. Dwie pary historii różnią się jednym szczegółem, co daje dziesięć rodzin źródłowych. W obrębie historii wszystkie dziewięć komórek macierzy dostaje identyczny L1. Pierwsze zadanie wymaga wyboru oferty sprzed granicy czasu. Drugie wymaga znalezienia późniejszego zatwierdzenia tej samej oferty w tym samym zamówieniu. Trzecie dodatkowo wymaga sprawdzenia uprawnień autora decyzji i jej stanu po wycofaniach oraz ponownych zatwierdzeniach.

| Zadanie | Forma instrukcji | GPT-6 Luna | GPT-5.6 Luna | Tokeny L0 | Średnie tokeny L0 + L1 |
|---|---|---:|---:|---:|---:|
| Ostatnia oferta | Akapit angielski | 8/12 | 9/12 | 112 | 215,1 |
| | Angielski w krokach | 12/12 | 10/12 | 121 | 224,1 |
| | Składnia z legendą | 12/12 | 12/12 | 138 | 241,1 |
| Oferta kiedykolwiek zatwierdzona po wystawieniu | Akapit angielski | 11/12 | 11/12 | 142 | 245,1 |
| | Angielski w krokach | 11/12 | 11/12 | 154 | 257,1 |
| | Składnia z legendą | 11/12 | 11/12 | 170 | 273,1 |
| Oferta nadal zatwierdzona przez uprawnioną osobę | Akapit angielski | 12/12 | 12/12 | 164 | 267,1 |
| | Angielski w krokach | 11/12 | 10/12 | 165 | 268,1 |
| | Składnia z legendą | 11/12 | 11/12 | 195 | 298,1 |

W środkowym zadaniu wszystkie sześć kombinacji profilu i stylu pomyliło się na tej samej 22-wierszowej historii. Zatwierdzenie najnowszej oferty `F` znajdowało się tuż za granicą widoczności. Poprawną odpowiedzią była `["E",11]`. W trzecim zadaniu zmiana jednego wiersza uprawnień zmieniała wynik z `["01",2]` na `["02",5]`. Standardowy akapit poprawnie rozróżnił oba przypadki na obu profilach. [Protokół](../experiments/complexity-protocol.md) · [Dane i odpowiedzi](s19-complexity.json) · [GPT-6](s19-luna6-first-attempts.jsonl) · [GPT-5.6](s19-luna56-first-attempts.jsonl)

![S19. Poprawne zadania z dwunastu i koszt pełnych wejść](../docs/figures/s19-complexity.png)

## Wspólny budżet i remisy

S20 dodało dziesięć nowych historii, w tym jedną parę różniącą się chwilą odcięcia. Na każdej historii najpierw można zadać dotychczasowe pytanie o pojedynczą aktywną ofertę. Drugie pytanie wymaga wybrania *zbioru* aktywnych ofert. Maksymalizujemy sumę ilości do budżetu. Przy remisie wybieramy mniej ofert, a przy kolejnym remisie rozstrzyga kolejność ich wystawienia. Klucze autorskie zgadzają się z pełnym wyliczeniem podzbiorów oraz z niezależnym programem dynamicznym.

| Zadanie | Forma instrukcji | GPT-6 Luna | GPT-5.6 Luna | Średnie tokeny L0 + L1 | Tokeny wejścia na trafienie GPT-6 / GPT-5.6 |
|---|---|---:|---:|---:|---:|
| Pojedyncza aktywna oferta | Akapit angielski | 10/10 | 8/10 | 285,5 | 285,5 / 356,9 |
| | Składnia z legendą | 10/10 | 10/10 | 316,5 | 316,5 / 316,5 |
| Portfel w budżecie | Akapit angielski | 8/10 | 9/10 | 315,5 | 394,4 / 350,6 |
| | Składnia z legendą | 10/10 | 10/10 | 355,5 | 355,5 / 355,5 |

W przypadku `fewer-offers` oferta R dawała 10 jednostek. Oferty P i Q dawały łącznie tyle samo. Oba profile po angielskim akapicie zwróciły `[["P","Q"],10]`. Składnia uzyskała `[["R"],10]` na obu. W drugim błędzie angielskiego wariantu GPT-6 pominął jedną z dwóch aktywnych ofert, uzyskując 4 zamiast 9. Na tym zbiorze zapis składniowy kosztował dodatkowe 40 tokenów na zlecenie. W przeliczeniu na poprawne rozwiązanie portfela wynik kosztowy zależał od profilu. [Protokół](../experiments/portfolio-protocol.md) · [Portfele, klucze i kolejność zdarzeń](../experiments/portfolio-cases.json) · [Pełna macierz i użycie cache](s20-portfolio.json) · [GPT-6](s20-luna6-first-attempts.jsonl) · [GPT-5.6](s20-luna56-first-attempts.jsonl)

![S20. Poprawne odczyty oraz wybory portfela na dziesięciu zadaniach](../docs/figures/s20-portfolio.png)

### Co dokładnie otrzymał model?

Poniższe dwa bloki zawierają pełny L0 dla tego samego pytania o portfel. W metaprompcie składniowym definicje operatorów są wliczone do kosztu. Wiersz danych i oczekiwana odpowiedź pozostają takie same.

**Standardowy prompt**

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
Within the specified prefix, consider offers for the target order. For each, find its latest subsequent release or withdrawal for the same order and quote by a reviewer listed for that order. Only offers whose latest such decision is a release are eligible. Choose a subset of eligible offers whose total quantity is as large as possible without exceeding budget. Use each offer at most once. Break ties by choosing fewer offers, then the lexicographically earliest sequence of original offer positions in increasing order.
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

**Składnia z legendą**

```text
Events are chronological rows [order,kind,quote,detail]. An offer's detail is its integer quantity. A release or withdraw row's detail is the reviewer. Quote IDs are unique per order among offers. rights lists [order,reviewer] pairs. target is the requested order. through is the number of events to consider from the start. Match strings exactly.
PREFIX(n) takes the first n events. AFTER(q) lists later rows of that prefix with q's order and quote. LAST is in source order. An empty LAST never matches. | applies each step. SUBSETS enumerates selections without replacement, including empty. Rank keys apply left to right.
PREFIX(through) | WHERE order=target AND kind=offer AS q
| KEEP q IF LAST(AFTER(q) | WHERE kind IN {release,withdraw} AND [order,detail] IN rights).kind=release
| SUBSETS | WHERE sum(quantity)<=budget
| BEST(max sum(quantity), min count, lexicographic min sorted original offer positions)
Return only the JSON array [list of chosen quote IDs in offer order,total quantity]. The empty selection is [[],0].
```

**Wspólny L1**

```json
{"target":"K","through":8,"budget":10,"rights":[["K","Ira"],["X","Paz"]],"events":[["K","offer","P",4],["K","release","P","Ira"],["K","offer","Q",6],["K","offer","R",10],["K","release","R","Ira"],["K","release","Q","Ira"],["K","offer","S",4],["K","release","S","Ira"]]}
```

**Klucz L2**

```json
[["R"],10]
```

## Doprecyzowanie zwykłego promptu po obejrzeniu błędów

W S21 dodaliśmy do angielskiego pytania o ostatnią ofertę jedno zdanie: `Later releases and withdrawals do not change which offer was entered last.` Koszt L0 wzrósł ze 112 do 125 tokenów. Ponownie wysłaliśmy również oba oryginalne porównania. Pierwsza grupa zawierała cztery historie celowo wybrane z powodu błędu standardowego promptu w S19. Druga obejmowała wszystkie dziesięć historii S20, na których wcześniej nie zadawaliśmy tego pytania.

| Zadanie i profil | Zwykły akapit | Akapit z dodatkowym zdaniem | Składnia |
|---|---:|---:|---:|
| 4 trudne powtórki, GPT-6 | 1/4 | 4/4 | 4/4 |
| 4 trudne powtórki, GPT-5.6 | 0/4 | 3/4 | 4/4 |
| 10 historii nowych dla pytania, GPT-6 | 3/10 | 9/10 | 9/10 |
| 10 historii nowych dla pytania, GPT-5.6 | 4/10 | 4/10 | 9/10 |

Mianowniki obejmują cały plan. W S21 uruchomiono 77 z 84 prób. Sześć zakończyło się awarią klienta, a siedem pozostało niewysłanych po zadziałaniu wcześniej przyjętej reguły zatrzymania. Jeden klient zgłosił błąd po próbach ponownego połączenia, pięć przekroczyło limit czasu. Na Windowsie po upływie limitów pięć procesów potomnych nadal trzymało potoki. Zakończyliśmy wyłącznie osierocone procesy uczestników powiązane z bieżącym S21. Kolektor zapisał ich pierwotne przekroczenia czasu. Nie ponawialiśmy prób.

**Porównanie tych samych historii, dla których oba angielskie warianty faktycznie odpowiedziały:** na danych nowych dla pytania GPT-6 poprawił wynik z 3/7 do 7/7, GPT-5.6 z 2/3 do 3/3. Na tym drugim profilu doprecyzowany akapit odpowiedział poprawnie we wszystkich czterech zwróconych próbach transferowych, ale miał pięć niewysłanych i jeden timeout. Brak danych ogranicza wniosek o przenoszeniu efektu. Wynik S21 dotyczy prostego pytania o ostatni wpis. [Protokół po analizie błędów](../experiments/clarification-protocol.md) · [Awaria i wynik każdej zaplanowanej próby](s21-clarification.json) · [GPT-6](s21-luna6-first-attempts.jsonl) · [GPT-5.6](s21-luna56-first-attempts.jsonl)

![S21. Ścisłe wyniki względem pełnego planu oraz długość kompletnych wejść](../docs/figures/s21-clarification.png)

## Co zachować jako punkt odniesienia

Do kolejnych porównań zachowujemy zwykły akapit i angielski wariant z jednoznaczną regułą wyboru. Dla optymalizacji portfela warto dalej sprawdzać jawne uporządkowanie kryteriów. S20 porównuje gotowe prompty; nie izoluje wpływu samej składni od wpływu sformułowania reguł. Żadna z badanych składni z legendą nie spełniła jednocześnie wymogów jakości i mniejszej długości pełnego wejścia. S19 i S20 są kompletnymi pilotami na dwóch profilach Luna, a S21 jest częściowym badaniem wyjaśniającym.

Łącznie plan objął 380 wywołań, kolektory zapisały 373 pierwsze próby i uzyskały 367 odpowiedzi bez błędu klienta. Pomiary wejścia aplikacji używają `o200k_base`; JSON przechowuje także osobne koszty wejścia w cache, poza cache i wyjścia. Koszt wejścia na trafienie dzieli tokeny wysłanych zadań przez liczbę poprawnych pierwszych wyników. Reprodukcja z katalogu repozytorium z zainicjalizowanym submodułem jest lokalna.

```sh
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/complexity_report.py s19
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/complexity_report.py s20
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/complexity_report.py s21
python -m unittest discover -s experiments
```
