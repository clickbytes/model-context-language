# S8–S13. Ostatni wpis i ostatnie potwierdzenie

**Dla dwóch uporządkowanych kolumn najlepszy sprawdzony zapis miał 42,875 tokena pełnego wejścia.** Względem wcześniejszych 59,875 to oszczędność 17 tokenów, czyli 28,4%, na dokładnie tych samych 16 pakietach. Zapis indeksowy przeszedł wszystkie 16 przypadków historycznych i osiem nowych na każdym z obu profili Luna. Wersja słowna miała identyczny koszt i po jednym błędzie na profil. [Dokładne instrukcje i przykład](../candidates/dual-read/README.pl.md) · [Macierz z kosztami](dual-read-matrix.json)

## Powtórzenie dawnego błędu

W S6 model zwrócił `{"time":"05:10"}` zamiast `"05:10"`. Godzina była poprawna. S8 rozdzieliło wybór zdarzenia od zapisu wyniku, zmieniając wyłącznie `as JSON` na `as a JSON scalar` i zachowując dotychczasową pełną instrukcję jako kontrolę. Każde ramię dostało wszystkie 16 oryginalnych wejść oraz cztery z góry zaplanowane dodatkowe próby dla dawnego błędu.

Na 16 podstawowych wejściach pierwotna krótka instrukcja przeszła 16/16 na obu profilach. W pięciu próbach dawnego przypadku dla tej instrukcji oba profile miały cztery zaliczone odpowiedzi i po jednym wykluczeniu klienta. Łącznie 116/120 wywołań spełniło kryteria klienta i ścisłego wyniku. Cztery pozostałe zawierały zdarzenie błędu klienta podczas ponownego łączenia, po którym zwróciły poprawną wartość. W badaniu S8 zaraportowaliśmy 120/120 poprawnych końcowych wartości jako osobną analizę czułości. Powtórka nie wykazała trwałej przewagi jednej z dwóch krótkich wersji. [Protokół](../experiments/dual-read-protocol.md) · [GPT-6, pierwsze próby](s8-luna6-first-attempts.jsonl) · [GPT-5.6, pierwsze próby](s8-luna56-first-attempts.jsonl)

## Zmiana pytania przy identycznym L1

S9 skrzyżowało wszystkie sześć kolejności trzech zdarzeń ze wszystkimi sześcioma kolejnościami kolumn. W 12 z 36 zestawień ostatni rekord był propozycją i oba pytania miały różne poprawne odpowiedzi. Każda z trzech składni otrzymała tę samą tablicę L1 dla obu pytań. Liczby w tabeli oznaczają ścisłe pierwsze odpowiedzi, z wykluczeniami klienta w mianowniku.

| Instrukcja | Ostatni wpis, GPT-6 | Ostatni wpis, GPT-5.6 | Ostatnie potwierdzenie, GPT-6 | Ostatnie potwierdzenie, GPT-5.6 |
|---|---:|---:|---:|---:|
| Nazwane kolumny | 33/36 | 36/36 | 36/36 | 36/36 |
| Pozycje słownie | 36/36 | 34/36 | 35/36 | 36/36 |
| Wyrażenie indeksowe | 36/36 | 34/36 | 36/36 | 34/36 |

Przy pytaniu warunkowym nazwana składnia spełniła ustaloną bramkę na obu profilach. W nowym zbiorze S10 uzyskała 12/12 na każdym. Dla ostatniego wpisu żadna z trzech składni nie zdobyła 36/36 na obu profilach; reguła awaryjna wybrała nazwany wariant kontrolny. Uzyskał 11/12 i 12/12. W jedynym błędzie GPT-6 zwrócił status `POSTED` zamiast tekstowej wartości `"000"`. Próby S10 dla wybranej polityki i jej identycznej kontroli współdzielą fizyczne wywołania. [Źródłowe permutacje i klucze](../experiments/dual_permutations.py) · [S9 GPT-6](s9-luna6-first-attempts.jsonl) · [S9 GPT-5.6](s9-luna56-first-attempts.jsonl) · [S10 GPT-6](s10-luna6-first-attempts.jsonl) · [S10 GPT-5.6](s10-luna56-first-attempts.jsonl)

## Potwierdzenie zapisane w notatce

W S11 wiersz nie miał kodu statusu. Należało rozpoznać, czy autor notatki zatwierdził wartość **tego wiersza**. Każda z trzech historii wystąpiła we wszystkich sześciu kolejnościach. Sprawdzaliśmy zgodność z daną instrukcją i oddzielnie poprawność względem docelowego pytania o ostatnie nowe zobowiązanie.

| Instrukcja | Trafienia w cel badania GPT-6 / GPT-5.6 | Średnie L0 |
|---|---:|---:|
| Wybierz ostatni wpis | 6/18 i 6/18 | 16 |
| Szukaj podciągu `confirm` | 2/18 i 2/18 | 36,33 |
| Wybierz ostatnie potwierdzenie | 18/18 i 16/18 | 25,33 |
| Zdefiniuj potwierdzenie jako zobowiązanie dotyczące wartości danego wiersza | 18/18 i 18/18 | 54,33 |

Obie kontrole dosłowne wykonały własne polecenia w 18/18 prób na każdym profilu. Krótka semantyczna instrukcja na GPT-5.6 raz zaakceptowała wzmiankę o wcześniejszym terminie i raz pominęła rezerwację wyrażoną bez słowa „confirm”. Definicja rozwiązała oba przypadki w tym zbiorze. Klucze są autorskie; 18 permutacji obejmuje trzy niezależnie napisane historie. [Notatki, klucze i cztery instrukcje](../experiments/note_permutations.py) · [S11 GPT-6](s11-luna6-first-attempts.jsonl) · [S11 GPT-5.6](s11-luna56-first-attempts.jsonl)

![Wyniki S9 i użyteczność czterech instrukcji odczytu notatek w S11](../docs/figures/dual-reads.png)

## Kiedy wolno skrócić odczyt do samej pozycji?

Jeśli host dostarcza wszystkie pasujące rekordy w kolejności źródła, ostatni rekord po takim filtrowaniu jest ostatnim pasującym rekordem przed filtrowaniem. Przeliczyliśmy każdy wzór kwalifikacji i każdą kolejność od zera do czterech rekordów z różnymi identyfikatorami. Na danych mieszanych opuszczenie warunku zmieniło odpowiedź w 221/443 historiach. Po stabilnym filtrowaniu wynik zmienił się w 0/443. To wyliczenie dotyczy informacji w danych. Osobna próba S12 dotyczy wykonania przez modele. [Protokół i warunki zastosowania](../experiments/guarded-last-protocol.md) · [S12 GPT-6](s12-luna6-first-attempts.jsonl) · [S12 GPT-5.6](s12-luna56-first-attempts.jsonl)

Na każdym profilu wszystkie 48/48 odpowiedzi wykonało swoją instrukcję. Dla każdej z dwóch składni wiersz pobrany wyłącznie po ostatniej pozycji dawał jednak poprawne ostatnie potwierdzenie tylko w 2/6 surowych pakietów. Jawny warunek na surowym pakiecie oraz odczyt ostatniej pozycji po filtrowaniu źródła dały po 6/6. Przy angielskim odczycie pozycyjnym po filtrowaniu średnie pełne wejście miało 24 tokeny na zadanie. Jest to koszt po stronie czytelnika. Host musi wcześniej wykonać filtr.

![Wyniki S12 mierzone względem pytania o ostatnie potwierdzenie na oryginalnym źródle](../docs/figures/dual-read-guard.png)

## Bezpośrednie porównanie krótszych programów

S13 zachowało oryginalny payload dla każdego z 16 przypadków S4/S6. Na ośmiu nowych przypadkach wystąpiły również odwrócone kolumny, inne statusy, numery jako tekst, zero, fałsz i brak dopasowania.

| Zapis | Historyczne GPT-6 / GPT-5.6 | Nowe GPT-6 / GPT-5.6 | Średnie pełne wejście historyczne / nowe |
|---|---:|---:|---:|
| Słowny, `starting with` lub `ending with` | 15/16 i 16/16 | 8/8 i 7/8 | 42,875 / 32,375 |
| Indeksowy, `Last row where [0]="CONFIRMED" → [1]` z bazą indeksu i kontraktem scalar/null | 16/16 i 16/16 | 8/8 i 8/8 | 42,875 / 32,375 |

W wersji słownej GPT-6 raz zwrócił `null` zamiast `"A6"`. GPT-5.6 wybrał `"009"` z wiersza `ALREADY` zamiast `"004"` z wiersza `READY`. Zapis indeksowy spełnił wcześniej ustalone kryterium awansu. Pytanie jest znane przed wysyłką; host wybiera dwie kolumny i encję, a model nadal musi znaleźć wiersz spełniający warunek. [Programy i klucze S13](../experiments/compact_confirmation.py) · [S13 GPT-6](s13-luna6-first-attempts.jsonl) · [S13 GPT-5.6](s13-luna56-first-attempts.jsonl)

![Koszt kompletnego wejścia i ścisła poprawność na tych samych 16 pakietach](../docs/figures/dual-read-cost.png)

S8–S13 obejmują 952 fizyczne pierwsze wywołania. Klient zaraportował 4 680 682 tokeny wejścia poza cache, 5 862 144 w cache i 53 399 tokenów wyjścia. Te liczby obejmują narzut transportu. Miarą długości aplikacji jest `o200k_base`, z całą lokalną instrukcją i L1. Poniższe polecenie odtwarza oceny i wykresy z zapisanych odpowiedzi.

```sh
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/dual_report.py
```
