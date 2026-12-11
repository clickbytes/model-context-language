# S43. Ile promptów potrzeba do rozwiązania tego samego problemu?

Na Gemmie kolejność **wynik → decyzja → źródło** (RDS) rozwiązała trzy z sześciu przypadków w 13 wywołaniach. Na Qwenie ta sama kolejność zużyła 18 wywołań i nie rozwiązała żadnego. Angielska instrukcja rozwiązała po dwa przypadki w 14 wywołaniach na każdym modelu. Żadna kolejność MCL nie przewyższyła angielskiej kontroli na obu modelach w tym pilocie.

## Jedna minuta zmienia właściwy pociąg

Pociąg dowozowy przyjeżdża o 9:00. Pasażer potrzebuje sześciu minut na przesiadkę. Ekspres E7 odjeżdża o 9:06 i dociera o 9:42. Wcześniejszy pociąg X4 odjeżdża o 9:04. Prawidłowa odpowiedź to `["E7",582]`, z czasem podanym w minutach od północy. Gdy przyjazd przesuniemy na 9:01, E7 odpada i wygrywa L2 z przyjazdem o 9:56. W angielskiej kontroli oba modele rozwiązały drugi przypadek w pierwszym wywołaniu, a pierwszy pozostał nierozwiązany po trzech.

Druga para sprawdza aktualizację zapasów i rozstrzyganie remisu. Trzecia dotyczy wspólnej luki w kalendarzach. Każda instancja ma ręcznie zapisany klucz sprawdzony przez osobny algorytm. [Wszystkie dane i odpowiedzi](../experiments/known-answer-cases.json) · [Plan i reguły oceny](../experiments/known-answer-protocol.pl.md)

## Koszt każdej kolejności

S oznacza źródło, D regułę decyzji, a R format wyniku. Każdy wariant rozwiązywał te same sześć przypadków. Kolumna „1 / 2 / 3” podaje liczbę pierwszych sukcesów w kolejnym wywołaniu. „Brak” oznacza brak dokładnej odpowiedzi po trzech promptach. Łączny koszt obejmuje również te porażki.

| Kolejność | Qwen 1 / 2 / 3 | Brak | Prompty | Gemma 1 / 2 / 3 | Brak | Prompty |
|---|---:|---:|---:|---:|---:|---:|
| Angielski | 2 / 0 / 0 | 4 | 14 | 2 / 0 / 0 | 4 | 14 |
| SDR | 0 / 0 / 0 | 6 | 18 | 2 / 0 / 0 | 4 | 14 |
| SRD | 0 / 0 / 0 | 6 | 18 | 0 / 1 / 0 | 5 | 17 |
| DSR | 1 / 0 / 0 | 5 | 16 | 0 / 1 / 0 | 5 | 17 |
| DRS | 1 / 1 / 0 | 4 | 15 | 0 / 0 / 1 | 5 | 18 |
| RSD | 1 / 0 / 0 | 5 | 16 | 1 / 1 / 0 | 4 | 15 |
| RDS | 0 / 0 / 0 | 6 | 18 | 2 / 1 / 0 | 3 | 13 |

![Numer pierwszego poprawnego promptu dla każdego z sześciu przypadków, siedmiu instrukcji i dwóch modeli. Krzyżyk oznacza trzy nieskuteczne wywołania.](../docs/figures/known-answer-prompts.png)

Gemma z RDS zużyła 4,33 promptu na rozwiązanie po doliczeniu wszystkich porażek (13/3). W angielskiej kontroli wskaźnik wyniósł 7 na obu modelach (14/2). Qwen z DRS potrzebował dwóch prób w magazynie A. Najpierw podał `["K",1]`, a po samym komunikacie o odrzuceniu zmienił odpowiedź na poprawne `["M",1]`. W magazynie B nie znalazł remisu. Tylko Gemma z RSD i RDS rozwiązała oba przypadki jednej pary, w obu kolejnościach były to kalendarze. Żaden wariant nie rozwiązał obu rozkładów jazdy ani obu magazynów.

## Oszczędności tokenów względem angielskiego

Każda permutacja zużyła więcej tokenów na cały zestaw sześciu zadań niż angielska kontrola na tym samym modelu. W pierwszym wywołaniu dodanie trzech etykiet kosztowało dokładnie 10 tokenów wejścia w każdym przypadku. Opisy reguł pozostawały w całości w prompcie. Dalszy koszt zależał od wygenerowanych odpowiedzi i liczby powtórzeń. Poniżej sumujemy wejście i wyjście, licząc każdy token raz. Pomiary pochodzą z lokalnej inferencji.

| Kolejność | Qwen, tokeny łącznie | Zmiana | Gemma, tokeny łącznie | Zmiana |
|---|---:|---:|---:|---:|
| Angielski | 2 732 | — | 2 897 | — |
| SDR | 3 824 | +40,0% | 3 017 | +4,1% |
| SRD | 3 884 | +42,2% | 3 773 | +30,2% |
| DSR | 3 427 | +25,4% | 3 708 | +28,0% |
| DRS | 3 180 | +16,4% | 4 039 | +39,4% |
| RSD | 3 367 | +23,2% | 3 289 | +13,5% |
| RDS | 3 756 | +37,5% | 2 978 | +2,8% |

Na Gemmie RDS rozwiązał trzy zadania za 2 978 tokenów (2 704 wejścia i 274 wyjścia). Angielski rozwiązał dwa za 2 897 tokenów (2 669 wejścia i 228 wyjścia). Po uwzględnieniu porażek daje to **993 wobec 1 449 tokenów na rozwiązanie**, czyli o **31,5% mniej**. RDS znalazł dodatkowe rozwiązanie przy wzroście kosztu całego zestawu o 81 tokenów. Na Qwenie RDS wyczerpał limit w każdym zadaniu, więc koszt na rozwiązanie jest nieokreślony. Najoszczędniejsza kolejność MCL na Qwenie, DRS, rozwiązała tyle samo zadań co angielski za 448 tokenów więcej.

**Koszt trzeciej próby.** We wszystkich 14 kombinacjach modelu i instrukcji pierwsze wywołania zużyły 15 478 tokenów na 12 sukcesów, drugie 16 179 na pięć dodatkowych, a trzecie 16 214 na jeden dodatkowy. Ograniczenie do dwóch prób na tych samych zapisanych przebiegach dałoby **17 zamiast 18 rozwiązań przy oszczędności 33,9%** z 47 871 tokenów. Jedyny sukces w trzeciej próbie to krótsze spotkanie na Gemmie w kolejności DRS. Wynik dotyczy ponowień, w których weryfikator podawał wyłącznie informację o odrzuceniu.

Powyższe koszty można odtworzyć z dwóch archiwów JSONL, sumując `in_tokens + out_tokens` dla wszystkich elementów `turns` według modelu i kolejności klauzul. Dla kosztu kolejnych prób grupujemy te same elementy według pozycji w `turns`. Miarę na rozwiązanie obliczamy z całego kosztu danego wariantu i liczby rozwiązanych epizodów.

## Co dały ponowienia

Zrealizowano 84/84 epizody. Pierwsze 84 prompty dały 12 sukcesów. Druga próba rozwiązała 5 spośród pozostałych 72 epizodów, a trzecia 1 z 67. Łącznie 18 rozwiązanych epizodów, 66 nierozwiązanych i 223 wywołania. Qwen wykorzystał 22 898 tokenów wejścia i 1 272 wyjścia, Gemma 21 904 i 1 797. Każde ponowienie obejmowało cały oryginalny prompt oraz wcześniejsze odpowiedzi.

Wśród wszystkich wywołań 124 odpowiedzi naruszyły kontrakt formatu (Qwen 56, Gemma 68). W dodatkowej analizie po pomiarze usunięcie jednego ogrodzenia Markdown lub jednej nadmiarowej zewnętrznej tablicy odsłoniło dokładny klucz w 4 odpowiedziach Qwena i 2 Gemmy. Liczymy tu odpowiedzi, także powtórzone w jednym epizodzie. Pierwotne wyniki i reguła zakończenia pozostają oparte na ścisłym JSON-ie.

Pilotaż obejmuje trzy pary syntetycznych problemów, po jednym przebiegu dla każdej kombinacji, dwa lokalne modele i dekodowanie zachłanne. Kolejności są deklaratywne, a każde zadanie w całości widoczne od początku. Koszt dotyczy systemu z automatycznym weryfikatorem przekazującym informację o błędzie. Nowe, niewidziane pary są potrzebne do oceny, czy którakolwiek przewaga kolejności się powtarza.

## Odtworzenie

Z katalogu głównego repozytorium polecenia sprawdzają przypisanie każdego przypadku, skrót wysłanego promptu, punkt zatrzymania oraz koszt, po czym wypisują wyniki według kolejności i epizodu. Archiwa zawierają odpowiedzi i metadane modeli. [Qwen](s43-qwen35.jsonl) · [Gemma](s43-gemma4.jsonl)

```sh
python experiments/known_answer.py --profile qwen35
python experiments/known_answer.py --profile gemma4
uv run --no-project --with matplotlib==3.10.8 python experiments/plot_known_answer.py
```

Nowy pomiar można uruchomić za pomocą środowiska Vulkan z [instrukcji dla lokalnych modeli](../experiments/organic-reproduction.md). Wybierz pasujące `--profile`, podaj plik modelu przez `--collect` i nową ścieżkę JSONL przez `--archive`.
