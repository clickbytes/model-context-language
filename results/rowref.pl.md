# S44. Pełna odpowiedź, numer wiersza czy identyfikator?

Dla czterech pociągów ten sam bajt może reprezentować odpowiedź `1` albo `E7`. Kodek w obu przypadkach odczyta `["E7",582]` z powiązanej tabeli. Sposób, w jaki prosimy model o wskazanie rekordu, zmienił zarówno koszt, jak i trafność. [Działający przykład CLI i opis ramki](../codec/README.pl.md)

Każda komórka zawiera dziesięć rzeczywistych, pojedynczych wywołań modelu. Pięć różnych minut przyjazdu zmienia właściwy wybór, od jednego z czterech pociągów po brak połączenia. Każdy przypadek występuje w dwóch ułożeniach tych samych czterech wierszy. „Pary” liczą poprawny wynik w obu ułożeniach. Cel i dane pozostają identyczne we wszystkich trzech wariantach. Model otrzymuje różne polecenia wyjścia.

| Model | Odpowiedź modelu | Dokładne / 10 | Pary / 5 | Błędny format lub indeks poza zakresem | Tokeny wejścia | Tokeny wyjścia | Łącznie |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen3.5-4B | Pełny JSON | 0 | 0 | 10 | 1 880 | 110 | 1 990 |
| Qwen3.5-4B | Numer wiersza | 1 | 0 | 8 | 1 880 | 20 | 1 900 |
| Qwen3.5-4B | ID pociągu | 4 | 1 | 0 | 1 830 | 30 | 1 860 |
| Gemma-4-E2B | Pełny JSON | 4 | 1 | 0 | 1 840 | 150 | 1 990 |
| Gemma-4-E2B | Numer wiersza | 2 | 0 | 0 | 1 850 | 20 | 1 870 |
| Gemma-4-E2B | ID pociągu | 2 | 0 | 0 | 1 790 | 28 | 1 818 |

![Trafne wybory na dziesięć prób i suma tokenów wejścia i wyjścia dla trzech sposobów odpowiedzi na obu modelach.](../docs/figures/rowref.png)

**Co się stało przy przestawieniu wierszy?** Przy przyjeździe w minucie 540 wygrywa E7. W pierwotnej tabeli zajmuje pozycję 1, a po przeniesieniu dwóch wierszy na koniec pozycję 3. Gemma wysłała `1` w obu przypadkach. Za pierwszym razem aplikacja poprawnie odtworzyła E7. Za drugim równie poprawnie odtworzyła B3, który był błędnym wyborem. Ten sam indeks Gemma wysłała we wszystkich dziesięciu zadaniach. Qwen osiem razy wysłał `4`, choć dopuszczalne indeksy wynosiły od 0 do 3. Jedynym sukcesem Qwena w tej komórce było prawidłowe `null`.

**Co zmieniło wysłanie ID?** Po 40/40 zaplanowanych wywołaniach dodaliśmy diagnostykę z samym ID na tych samych przypadkach (20/20 dodatkowych wywołań). Na Qwenie format każdej odpowiedzi z ID był prawidłowy. W pełnym JSON-ie model we wszystkich dziesięciu odpowiedziach opakował wynik w dodatkową tablicę. Ścisłe wyniki wzrosły z 0 do 4, a koszt wszystkich wywołań spadł o 6,5%. Na Gemmie ID obniżyło koszt o 8,6%, a dokładność spadła z 4/10 do 2/10. Pomiar obejmuje koszty błędnych prób, polecenia określającego format oraz tokenów zakończenia. Próby pochodzą z jednego rozkładu i dwóch lokalnych modeli. Oddzielny pomiar na świeżych danych jest potrzebny do wyboru sposobu zapisu dla konkretnego modelu.

**Transport.** W ustalonej sesji każdy prawidłowy indeks, identyfikator lub jawne `null` zajmuje jeden bajt po stronie kodeka. Wariant z samodzielną ramką zajmuje 18 bajtów. W żadnym z tych wariantów model nie emituje ciągu znaków z zapisem bitowym. Wyboru semantycznego dokonuje model, a aplikacja wyszukuje rekord, sprawdza jego zakres i odtwarza wynik. Czas procesora, transfer całej tabeli przy zakładaniu sesji i opóźnienie pozostają poza tym pomiarem.

## Odtworzenie

Program sprawdza klucze, komplet i porządek przypisań, skrót każdego promptu, powiązanie z tabelą, początkowy stan kontekstu i budżet. Odtwarza odpowiedzi przez ten sam kodek co CLI. Uruchom oba tryby dla `qwen35` i `gemma4`.

```sh
python experiments/rowref_trial.py --profile qwen35
python experiments/rowref_trial.py --profile qwen35 --id-followup
uv run --no-project --with matplotlib==3.10.8 python experiments/plot_rowref.py
```

[Protokół i kolejność badań](../experiments/rowref-protocol.pl.md) · [Qwen, pierwsze porównanie](s44-qwen35.jsonl) · [Gemma, pierwsze porównanie](s44-gemma4.jsonl) · [Qwen, identyfikatory](s44-id-qwen35.jsonl) · [Gemma, identyfikatory](s44-id-gemma4.jsonl)
