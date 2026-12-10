# R3. Który fragment historii wystarczy do dwóch odczytów?

**Zachowanie ostatniego wiersza i ostatniego wiersza o statusie `OK` wystarczyło w 341/341 historiach.** Host przekazuje je w kolejności źródłowej. Jeśli obie role pełni ten sam wiersz, wystarczy wysłać go raz. Jeśli nie było potwierdzenia, host zachowuje ostatni wiersz ze statusem. Dla pustej historii wysyła `[]`.

Przeliczyliśmy wszystkie historie o długości od zera do czterech zdarzeń. Każde zdarzenie miało jeden z dwóch statusów (`OK`, `WAIT`) i jedną z dwóch wartości (`A`, `B`). Każda z 341 historii ma taką samą wagę. Klucz składa się z ostatniej wartości i wartości ostatniego wiersza o statusie `OK`. Brak odpowiedniej wartości daje JSON `null`.

| Zapis wysłany w L1 | Ostatnia wartość | Ostatnie potwierdzenie | Obie odpowiedzi | Średnie tokeny L1 |
|---|---:|---:|---:|---:|
| Sama ostatnia wartość | 341 | 1 | 1 | 2,00 |
| Ostatni pełny wiersz | 341 | 171 | 171 | 5,99 |
| Dwa ostatnie wiersze | 341 | 257 | 257 | 10,91 |
| Trzy ostatnie wiersze | 341 | 301 | 301 | 15,60 |
| Pełna historia | 341 | 341 | 341 | 19,36 |
| Wszystkie wiersze o statusie OK | 16 | 341 | 16 | 10,18 |
| Tylko ostatni wiersz o statusie OK | 0 | 341 | 0 | 5,55 |
| Pozycje ostatniego i ostatniego OK, bez dostępu do źródła | 1 | 1 | 1 | 3,82 |
| Same wartości z tych pozycji, w kolejności zdarzeń | 341 | 141 | 141 | 3,82 |
| Pełne wiersze z tych pozycji, w kolejności zdarzeń | 341 | 341 | 341 | 8,04 |
| Obie odpowiedzi wyliczone i uporządkowane przez host | 341 | 341 | 341 | 5,00 |

Każda liczba w trzech środkowych kolumnach to liczba historii, dla których wszystkie źródła zgodne z wysłanym pakietem dawały identyczny klucz. Przykładowo pakiet `[["WAIT","B"]]` jako „ostatni wiersz” pasuje zarówno do historii złożonej tylko z tego zdarzenia, jak i do historii poprzedzonej przez `["OK","A"]`. Ostatnia wartość wynosi w obu `"B"`, a odpowiedź o potwierdzenie może wynosić `null` albo `"A"`. Identyczny pakiet w wariancie zachowującym oba potrzebne wiersze oznacza brak potwierdzenia, bo gwarancja hosta jest inna.

W wariancie „wszystkie wiersze OK” ostatnia wartość jest jednoznaczna w 16 światach. Są to pełne historie czterech potwierdzeń, w których limit długości generatora wyklucza dodatkowy wpis. To przykład wyniku zależnego od modelu danych. Uzasadnienie dla dwóch celowo wybranych wierszy działa dla dowolnej skończonej historii uporządkowanej i tego samego, znanego predykatu.

![Macierz wariantów pośrednich. Liczba jednoznacznych źródeł i rozmiar wysłanego pakietu](../docs/figures/dual-read-retention.png)

Koszt oznacza tokeny skompaktowanego JSON w L1 pod `o200k_base`. Do oceny wdrożenia potrzebny jest jeszcze pełny koszt L0, wybrania wierszy i ewentualnego dostępu do źródła. W tym zestawieniu liczba wywołań modelu wynosi zero. [Macierz z parami źródeł dającymi nierozróżnialne pakiety](dual-read-retention.json) · [Generator](../experiments/dual_packet_frontier.py) · [Szersza macierz obiektów, kotwic, relacji i wątków](../experiments/expanded-matrices.pl.md)

## Gdy następne pytanie może się zmienić

W dodatkowym przeliczeniu odbiorca może po wysyłce zapytać również o ostatnią wartość ze statusem `WAIT`. Obowiązują te same 341 historii, wartości i reguły liczenia.

| Pakiet | Ostatni wpis | Ostatnie OK | Ostatnie WAIT | Wszystkie trzy | Średnie tokeny L1 |
|---|---:|---:|---:|---:|---:|
| Dwa ostatnie wiersze | 341 | 257 | 257 | 173 | 10,91 |
| Ostatni wpis i ostatnie OK | 341 | 341 | 171 | 171 | 8,04 |
| Ostatni wiersz każdego statusu, zachowana chronologia | 341 | 341 | 341 | 341 | 10,09 |
| Pełna historia | 341 | 341 | 341 | 341 | 19,36 |

Przy dwóch możliwych statusach koszt gotowości na dodatkowe pytanie wyniósł tu średnio 2,05 tokena L1 względem wariantu wyspecjalizowanego pod `OK`. W uporządkowanej historii po jednym ostatnim wierszu każdej klasy wystarcza do dowolnego pytania o ostatni wiersz tej klasy. Liczba potrzebnych wierszy zależy wówczas od liczby występujących statusów. Pytanie o przedostatni wpis lub o liczbę zmian wymagałoby dalszej informacji.

```sh
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/dual_packet_frontier.py --figure docs/figures/dual-read-retention.png
```
