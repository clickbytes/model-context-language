# Dwa odczyty tego samego pakietu

Orkiestrator zna układ kolumn i pytanie. Przekazuje modelowi kompletną instrukcję w L0, a uporządkowaną tablicę w L1. W tych badaniach porządek wierszy w tablicy określa chronologię. Godzina podana w samym zdarzeniu może być wcześniejsza lub późniejsza.

## Przykład rozstrzygający

Dla układu `[status,value,ref]` oba pytania mogą dotyczyć dokładnie tego samego L1 z S9:

```json
[["CONFIRMED","16:55","F1"],["CONFIRMED","05:05","H8"],["PROPOSED","23:10","U4"]]
```

**Ostatnia wpisana wartość.** L0 z ramienia pozycyjnego:

```text
Return the last row's second value as a JSON scalar, or null for [].
```

Oczekiwane L2 to `"23:10"`.

**Ostatnia potwierdzona wartość.** L0 z ramienia ze słownie wskazanymi kolumnami:

```text
Return the second value of the last row whose first value equals "CONFIRMED" as a JSON scalar, or null if none.
```

Oczekiwane L2 to `"05:05"`. Wartość `"16:55"` też pochodzi z potwierdzenia, lecz z wcześniejszego wiersza.

## Zwarty zapis dla dwóch kolumn

Jeżeli L1 zawiera wyłącznie `[action,time]` dla jednego obiektu, dwie badane instrukcje S13 mają następującą postać. Każdy blok jest samodzielnym L0.

```text
Return the second field of the last row starting with "CONFIRMED" as a JSON scalar, else null.
```

```text
Zero-based columns. Last row where [0]="CONFIRMED" → [1]. JSON scalar or null.
```

W zmianie układu `[time,action]` pierwsza wersja używa `first field` i `ending with`, a druga porównuje `[1]` i zwraca `[0]`. Liczba zero i wartość logiczna `false` zachowują swoje typy. Pusta selekcja daje `null`.

## Kiedy można pominąć warunek?

Jeśli host zapewnia, że wcześniej zachował **wszystkie wiersze spełniające ten sam warunek, w kolejności źródłowej**, ostatni wiersz dostarczonego pakietu jest ostatnim pasującym wierszem źródła. Trzeba również zachować obsługę pustej tablicy. Sam układ kolumn mówi, gdzie leży status. Dopiero gwarancja dotycząca zawartości pozwala usunąć porównanie statusu z L0.

W notatkach pisanych językiem naturalnym warunek dotyczy znaczenia wypowiedzi. Pytanie „Czy potwierdzasz?” i decyzja „Termin został zarezerwowany” mogą wymagać przeciwnych kwalifikacji. [Wyniki, koszty, wyjątki i zakres przenoszenia](../../results/dual-read-series.pl.md)
