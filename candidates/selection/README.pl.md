# Metaprompty do odczytu uporządkowanych rekordów

## Znane pytanie o ostatnie potwierdzenie

Ten wariant przeszedł wszystkie 16 prób dla każdego z dwóch profili Luna w S4 i S6. Host zna docelową encję i pytanie, wybiera wiersze AX, zachowuje kolejność źródła i przekazuje parę pól. Wariant wymaga rozróżnienia propozycji od potwierdzenia, także gdy godziny zegarowe maleją. Poniżej są dokładne wiadomości dla jednej z przetestowanych historii.

**L0, instrukcja**

```text
L1 contains events in source order. "first" and "last" use this order. Conditions in one filter must all hold. Return the selected field as one JSON value. Return null for an empty selection.
All rows have entity AX. Each array is [action,time].
Return the time of the last event where entity=AX and action=CONFIRMED.
```

**L1, dane**

```json
[["CONFIRMED","21:50"],["CONFIRMED","05:10"]]
```

Oczekiwany wynik L2 to `"05:10"`. Przy pytaniu o identyfikator źródła host przekazuje `[action,id]`. Druga i trzecia linia L0 w przetestowanym wariancie brzmią:

```text
All rows have entity AX. Each array is [action,id].
Return the id of the last event where entity=AX and action=CONFIRMED.
```

## Znany układ kolumn i pytanie o ostatni wpis

Gdy wszystkie wiersze przekazane do L1 dotyczą wybranej encji, a celem jest ID ostatniego wiersza, host odczytuje pozycję pola ze schematu. Dla układu `[status,id,copies]` instrukcja S7 brzmi:

```text
Return the last row's second value as a JSON scalar, or null for [].
```

Pełna testowana alternatywa z indeksem ma postać:

```text
Return JSON scalar rows[-1][1] (Python indexing), or null for [].
```

Obie instrukcje model dostaje w L0. Ta sama tablica danych trafia do L1. W dwóch pozostałych pozycjach zmienia się wyłącznie `first/third` lub `0/2`. Pytanie o ID ostatniego potwierdzenia wymaga także sprawdzenia statusu; obsługuje je poprzedni wariant. [Macierz wyników S4–S7 i warunki stosowania](../../results/permutation-series.pl.md)
