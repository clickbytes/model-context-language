# S3–S7. Co skraca kontekst i zachowuje poprawność?

**Dla znanego pytania o ostatnie potwierdzenie wybierz dwa potrzebne pola i jawnie opisz wynik.** Na ośmiu historiach i dwóch pytaniach ta konfiguracja przeszła 16/16 prób na każdym z dwóch profili Luna. Średnie wejście aplikacji spadło ze 194,25 do 93,875 tokena. **Przy prostym odczycie ostatniego wiersza wystarczy pozycja kolumny.** W sześciu układach kolumn instrukcja z angielskim liczebnikiem porządkowym zużyła 16 tokenów L0 i dała 30/30 poprawnych odpowiedzi na GPT-6 Luna xhigh. [Dokładne prompty L0 i przykładowy payload L1](../candidates/selection/README.pl.md)

W sesji wykonano 530 z 530 zaplanowanych wywołań, w tym 12 wywołań nadawcy pakietu. Odpowiedzi uczestników pozostały w ośmiu archiwach. Klucz oceny wymaga poprawnej wartości oraz typu JSON już w pierwszej odpowiedzi. Każde powtórzenie w S7 miało własne miejsce w planie przed startem. [Łączna liczba wywołań, zużycie i wyniki profili](permutation-session.json) · [Dziennik](../journal/2026-12.md)

## S3. Kolejność rekordów i warunków

| Test | Zwięzły angielski | Angielski w krokach | Potok nazwanych operacji |
|---|---:|---:|---:|
| 4 zadania × 2 wersje × wszystkie 6 kolejności trzech rekordów | 48/48 | 48/48 | 47/48 |
| 2 nowe wejścia × wszystkie 6 kolejności trzech warunków filtra | 12/12 | 12/12 | 12/12 |

W pierwszym wierszu zmiana faktu zmieniała klucz w 12 z 24 par zadanie–kolejność. Pozostałe 12 par wymagało zachowania wyniku. Potok stracił jedną parę z niezmiennym kluczem. W kolejności V7, U4, K8 model wskazał V7, chociaż ostatnim potwierdzeniem AX był U4. Angielski w krokach i potok zużyły po 7 788 tokenów wejścia aplikacji w tym panelu. Zwięzły angielski zużył 7 404. Na dwóch wejściach panelu warunków zmiana kolejności koniunkcji zachowała wszystkie wyniki, także dla pustego wyboru.

W odrębnym panelu C osiem odczytów samych ID ze statusem dało osiem oczekiwanych `null`. Dodanie czasu dało osiem poprawnych godzin przy średnio 121 tokenach wejścia. Pełne rekordy dały te same godziny przy 146 tokenach. Niezależnie generator sprawdził semantykę 1 056 kombinacji wejścia, kolejności warunków i zapisu. Sprawdzał klucze z reguł referencyjnych, a długość ośmiu renderowanych zapisów mierzył tokenizer. [Protokół](../experiments/s3-permutations.md) · [Macierz](s3-permutations.json) · [Panel A](s3-a-first-attempts.jsonl) · [Panel B](s3-b-first-attempts.jsonl) · [Panel C](s3-c-first-attempts.jsonl)

![Średnie tokeny wejścia i ścisłe wyniki dla kolejności zdarzeń oraz zasobu informacji](../docs/figures/s3-permutations.png)

## S4 i S6. Jakie pola przekazać i jak opisać odczyt?

Spośród 65 uporządkowanych podzbiorów czterech pól wybraliśmy najtańszy wariant, który wyznaczał odpowiedź we wszystkich 256 historiach rozwojowych. Koszt obejmował także deklarację kolejności pól w metaprompcie. Przy remisie wybór rozstrzygała liczba pól, a potem kolejność leksykograficzna ich nazw. Każdy zwycięzca zachował odpowiedź także na wszystkich 24 576 odłożonych syntetycznych historiach. Ten test mierzy wystarczalność informacji w pakiecie. [Pełna przestrzeń kandydatów i wynik każdego wariantu](s4-field-search.json)

| Pytanie | Wybrane pola w kolejności |
|---|---|
| Godzina ostatniego potwierdzenia | `[action,time]` |
| Osoba potwierdzająca | `[action,actor]` |
| ID ostatniego wpisu | `[id]` |
| ID wpisu potwierdzającego stan | `[action,id]` |
| Kolejność działań | `[action]` |

Następnie te same 64 wiadomości z nowymi historiami wysłaliśmy na każdy z dwóch profili przy wysiłku xhigh. Dwa zadania dotyczyły godziny i ID potwierdzenia. Były pary ze zmianą porządku, z propozycją, z pustym wyborem i z dwiema różnymi referencjami o tej samej godzinie.

| Dane i instrukcja | Średnie L0 | Średnie L0 + L1 | GPT-6 Luna | GPT-5.6 Luna |
|---|---:|---:|---:|---:|
| Pełne rekordy, angielski S3 | 61 | 194,25 | 16/16 | 16/16 |
| Pełne rekordy, krótka instrukcja pozycyjna | 27 | 160,25 | 14/16 | 16/16 |
| Dwa pola, angielski S3 z opisem układu | 74 | 93,875 | 16/16 | 16/16 |
| Dwa pola, krótka instrukcja pozycyjna | 40 | 59,875 | 16/16 | 15/16 |

Wariant 93,875 tokena zmniejszył wejście o 51,7% względem pełnych rekordów z angielskim S3. Wariant 59,875 tokena był najlepszy na GPT-6 Luna przy pełnej poprawności; na GPT-5.6 Luna jedna poprawna godzina została opakowana w obiekt JSON. Dwa błędy wariantu pozycyjnego na pełnych rekordach GPT-6 Luna miały ten sam charakter dla ID. Reguła wyboru dla dwóch profili wymagała 16/16 na każdym. Użyte narzędzie raportuje żądany profil oraz ustawienie wysiłku. Oba profile pochodzą z linii Luna jednego dostawcy. [Protokół S4](../experiments/s4-projection-protocol.md) · [S4 dane](s4-first-attempts.jsonl) · [Koszty S4](s4-positional.json) · [Protokół S6](../experiments/s6-transfer-protocol.md) · [S6 dane](s6-first-attempts.jsonl) · [Koszty S6](s6-transfer.json)

## S5. Gdy pytanie pojawi się po napisaniu pakietu

W zadaniu drukarni pytania dotyczyły liczby zatwierdzonych kopii, ID zatwierdzenia lub ID ostatniego wpisu. Przetestowaliśmy wszystkie sześć kolejności kolumn `id`, `status`, `copies`. Nadawca znał trzy rodzaje pytań. Każdy z 12 napisanych przez model pakietów odtworzył wszystkie wymagane wartości w źródłowej kolejności. Świeży odbiorca czytał ten sam pakiet osobno dla każdego pytania.

| Sposób obsługi dwóch historii i sześciu odczytów | Tokeny wejścia aplikacji | Wynik |
|---|---:|---|
| Za każdym razem pełne rekordy | 1 025 | 6/6 wspólnych odczytów kontrolnych |
| Host wybiera trzy pola | 467–479 zależnie od kolejności | 35/36 odczytów po sześciu układach |
| Model przygotowuje pakiet raz na historię | 856–870 łącznie z nadawcami | 35/36 odczytów po sześciu układach |

Wszystkie 36 par odbiorców model/host dostało identyczne bajtowo L0 i L1. Dwie pary dały różne wyniki. W obu przypadkach jeden odbiorca zwrócił `null` zamiast ID ostatniego wpisu. Przy takiej zmienności pojedynczy błąd nie rozstrzyga o jakości danej kolejności kolumn. Dwa układy zaczynające się od `copies` związały wynik kosztowy dla poprawnych odczytów. Przy zaobserwowanych rozmiarach wejścia i idealnych odczytach modelowy koszt zapisu zwracał się względem pełnych rekordów przy trzech odczytach na historię. Ten próg wynika z liniowego przeliczenia tokenów aplikacji.

W kontrolowanym porównaniu pełnych rekordów podstawienie `as a JSON scalar` w miejsce `as JSON` zwiększyło poprawność z 10/12 do 12/12 przy średnio dwóch dodatkowych tokenach L0. Obie odrzucone odpowiedzi zawierały prawidłową wartość w obiekcie. [Protokół](../experiments/s5-deferred-protocol.md) · [Pierwsze pakiety](s5-senders.jsonl) · [Odpowiedzi odbiorców](s5-readers.jsonl) · [Rachunek kosztów](s5-deferred.json)

![Koszt trzech odczytów na każdą z dwóch historii z uwzględnieniem przygotowania pakietu](../docs/figures/s5-deferred.png)

## S7. Najkrótszy sprawdzony metaprompt dla pojedynczej kolumny

Przy znanym schemacie host może wstawić pozycję pola do L0 bez odczytywania wartości z L1. Dla każdej z sześciu kolejności wykonaliśmy po dwa świeże odczyty każdej z dwóch niepustych historii i jeden pustej tablicy. Wartość `"007"` musiała zachować typ tekstowy i zera wiodące.

| Zapis L0 | Średnie tokeny L0 | Średnie L0 + L1 | Ścisła poprawność | Oba odczyty poprawne w niepustej parze |
|---|---:|---:|---:|---:|
| Nazwane pole i pełny opis układu | 39,67 | 62,80 | 30/30 | 12/12 |
| Pozycja słownie, np. `second` | 16 | 39,13 | 30/30 | 12/12 |
| Wyrażenie indeksowe, np. `rows[-1][1]` | 17 | 40,13 | 30/30 | 12/12 |

Wszystkie trzy metody zwróciły `null` na sześciu pustych odczytach. Zatwierdzony przed próbą wybór dla tej operacji to 16-tokenowa wersja słowna. Zakres obejmuje ostatni wiersz, znany układ i uprzednio wybraną encję. Pytanie o ostatnie **potwierdzenie** wymaga dodatkowego sprawdzenia statusu. Transfer S7 na drugi profil pozostaje otwarty. [Protokół](../experiments/s7-index-protocol.md) · [Dane](s7-first-attempts.jsonl) · [Macierz](s7-index.json) · [Gotowy tekst do skopiowania](../candidates/selection/README.pl.md)

![Wyniki dwóch profili i długość kompletnych instrukcji odczytu ostatniego ID](../docs/figures/s6-s7.png)

## Koszt, zakres i odtworzenie

Wszystkie pomiary tekstu używają `o200k_base`. Transport raportował łącznie 2 612 665 tokenów wejścia poza cache, 3 612 416 z cache oraz 29 237 wyjścia. Te liczby obejmują narzut klienta. Łączny czas obsługi wywołań wyniósł 2 793,767 sekundy; wywołania wykonywały się współbieżnie. W raportach koszt oznacza liczbę tokenów. Obliczenia projekcji hosta nie mają przypisanej ceny. Do pełnych profili rozliczeniowych pozostałyby ceny dostawcy, warunki cache i koszt czasu. Permutacje i powtórzenia tej samej historii pozostają obserwacjami zależnymi. Badanie daje reguły wyboru dla opisanych zadań, bez aktualizowania wag modeli.

Z katalogu repozytorium z zainicjowanym submodułem poniższe polecenia sprawdzają archiwa i odtwarzają siedem plików JSON oraz cztery wykresy. Opcje `--results` i `--figures` pozwalają porównać wyniki w osobnym katalogu.

```sh
python -m unittest discover -s experiments
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/replay_permutations.py
```
