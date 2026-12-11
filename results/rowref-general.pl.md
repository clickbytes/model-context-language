# S45. Wybór ID na pięciu typach danych

Po przestawieniu tabeli wybór krótkiego identyfikatora zależał od modelu. Gemma rozwiązała 30/40 zadań, zachowując poprawną odpowiedź dla **14 z 20 par**, w których dwa wiersze zmieniły kolejność. Pełny JSON rozwiązał 4/40 i zachował 2 pary. Qwen rozwiązał 10/40 w obu wariantach, z pięcioma zachowanymi parami w obu. Jego wyniki nie pokazują transferu na wyjściu ID.

| Model | Odpowiedź | Poprawne / 40 | Pary poprawne po przestawieniu / 20 | Błędny format / 40 | Wejście | Wyjście | Łącznie | Zmiana łączna |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3.5-4B | Pełny JSON | 10 | 5 | 30 | 6 374 | 576 | 6 950 | — |
| Qwen3.5-4B | ID rekordu | 10 | 5 | 30 | 6 214 | 321 | 6 535 | **−6,0%** |
| Gemma-4-E2B | Pełny JSON | 4 | 2 | 36 | 6 258 | 1 124 | 7 382 | — |
| Gemma-4-E2B | ID rekordu | 30 | 14 | 1 | 6 098 | 177 | 6 275 | **−15,0%** |

![Trafne odpowiedzi i suma tokenów na 40 prób w każdej komórce.](../docs/figures/rowref-general.png)

Wszystkie pięć rodzin zadań wykazało poprawne, sparowane odpowiedzi Gemmy przy zapisie ID. W obsłudze zgłoszeń i płatnościach Gemma poprawnie rozwiązała wszystkie osiem przypadków każdej rodziny. W każdej z nich występowały cztery zestawy rekordów w dwóch kolejnościach. Zapis ID obniżył koszt na poprawną odpowiedź na tym zbiorze. Na Qwenie w każdej z pięciu rodzin oba formaty uzyskały identyczne dwa trafienia z ośmiu, a zapis ID oszczędził tokeny wyjściowe i część wejściowych.

**Rozdzielenie błędu treści od błędu formatu.** Qwen naruszył ścisły kontrakt w 30/40 odpowiedzi w obu wariantach. Krótszy format zmniejszył wyjście o 255 tokenów, a łączny koszt o 415. Gemma nie podała poprawnego formatu pełnej odpowiedzi w 36/40 prób. Przy ID otrzymała 39/40 odpowiedzi w poprawnym formacie i częściej odnalazła wymagany rekord. Skrócenie komunikatu ujawnia więc dwa osobne efekty: model może wybrać niewłaściwy rekord i może zwrócić treść w formacie, którego aplikacja nie zaakceptuje.

Kodek zamienia dokładny identyfikator na indeks przechowywanego wiersza. Indeks spakowany dla sesji do jednego bajtu jest bezpieczny tylko w kontekście właściwej migawki. Każde badane ID było unikalne w swoim zestawie. Wytwarzana odpowiedź z ID nie jest kodem bitowym. Przy zapisie aplikacja wymusza zakres, kontekst tabeli i walidację, a potem odtwarza projekcję pól ze znanej migawki.

## Zakres

S45 zrealizowało 160/160 zaplanowanych wywołań pierwszej próby. To dwadzieścia ręcznie skonstruowanych sytuacji, z czterema rekordami w każdej tylko na jednym punkcie kontrolnym każdego modelu. Warianty współdzieliły identyczne dane i regułę zadania. Każda para różniła się wyłącznie kolejnością wierszy. Mierzyliśmy modele lokalne zachłannie, bez ponowień, z limitem 64 tokenów wyjściowych. Odsetki dotyczą tych ustalonych przypadków, nie losowej próby z pięciu branż. Replikacja na niewidzianych zadaniach i modelach nadal jest potrzebna.

## Odtworzenie

Archiwa przechowują wszystkie pierwsze odpowiedzi. Pole `turn.delta_sha256` pozwala sprawdzić dokładnie wysłaną instrukcję, dane i chat template. Raport odtwarza wynik przez właściwy wiersz i kontroluje przypisania, fingerprint tabeli oraz koszt wejścia i wyjścia.

```sh
python experiments/rowref_general_trial.py --profile qwen35
python experiments/rowref_general_trial.py --profile gemma4
uv run --no-project --with matplotlib==3.10.8 python experiments/plot_rowref_general.py
```

[Przed pomiarem zamrożony protokół](../experiments/rowref-general-protocol.pl.md) · [Przypadki i wyniki klucza](../experiments/rowref-general-cases.json) · [Qwen](s45-qwen35.jsonl) · [Gemma](s45-gemma4.jsonl)
