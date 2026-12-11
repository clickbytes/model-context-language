# Kodek wskazań rekordów

Model wybiera jeden wiersz z uporządkowanej listy, zwracając jego numer liczony od zera. Pythonowa aplikacja zamienia wybór na bajt, a odbiorca odtwarza wskazane pola z tej samej tabeli. Do działania aplikacji wystarcza standardowa biblioteka Pythona. Model i serwer inferencyjny mogą działać w osobnym procesie.

## Przykład od początku do końca

W [tabeli rozkładu](rail.json) drugi pociąg ma identyfikator E7 i przyjeżdża w minucie 582. Pole `return` ustala, że klient dostaje identyfikator i czas przyjazdu właśnie w tej kolejności. Wywołaj poniższe polecenia w PowerShellu z katalogu głównego repozytorium. Liczba `1` reprezentuje tekst odpowiedzi modelu.

```powershell
$ctx = rtk proxy python codec/rowref.py context codec/rail.json
rtk proxy python codec/rowref.py encode codec/rail.json 1 choice.bin --context $ctx
rtk proxy python codec/rowref.py decode codec/rail.json choice.bin --context $ctx
```

Plik `choice.bin` zawiera jeden bajt `01`. Ostatnie polecenie wypisuje `["E7",582]`. Zamiast argumentu `1` można przekazać `-`, aby aplikacja przeczytała wyjście modelu ze standardowego wejścia. Polecenie `encode` tworzy nowy plik. W integracji procesowej można korzystać bezpośrednio z metod `Table.encode` i `Table.decode`.

Jeżeli model zwraca sam identyfikator pociągu, przekaż nazwę pola z identyfikatorami. Odbiorca używa tego samego dekodera. Wartości pola muszą być unikalnymi, niepustymi tekstami. Zmiana kolejności wierszy nie zmienia znaczenia `E7`, a nadawca wyznacza aktualny indeks z przypisanej do żądania migawki.

```powershell
rtk proxy python codec/rowref.py encode codec/rail.json E7 choice-id.bin --key id --context $ctx
rtk proxy python codec/rowref.py decode codec/rail.json choice-id.bin --context $ctx
```

## Podłączenie do modelu

1. Aplikacja zapisuje migawkę tabeli z polami do zwrócenia. Przypisuje jej identyfikator `Table.context` do żądania. Odbiorca musi mieć tę samą migawkę lub dostać ją przy otwieraniu sesji.
2. Model dostaje treść zadania oraz wiersze z migawki w oryginalnej kolejności. Instrukcja wyjścia w pilocie brzmi `Return only the zero-based row index of the chosen train, or null if no train is catchable.`
3. Aplikacja przekazuje odpowiedź do kodeka razem z kontekstem danego żądania. Błędny format i liczba spoza zakresu powodują jawny błąd. Odpowiedź `null` oznacza brak dopasowania.
4. Odbiorca dekoduje bajt w kontekście zapisanym dla tego żądania. Poprawny indeks identyfikuje wiersz. Ocenę, czy wybór rozwiązuje zadanie, przeprowadza oddzielny weryfikator.

## Format binarny v1

| Tryb | Zawartość | Rozmiar |
|---|---|---:|
| Sesja z ustaloną tabelą, `--context` | Jeden bajt wyboru | 1 bajt |
| Samodzielna ramka, domyślnie | Wersja `01` + 16 bajtów odcisku tabeli + bajt wyboru | 18 bajtów |

Wartości od 0 do 254 wskazują wiersze, a `FF` oznacza brak dopasowania. Indeks musi mieścić się w rozmiarze tabeli. Identyfikator stanowi pierwsze 16 bajtów SHA-256 z prefiksu wersji i kanonicznego JSON tabeli. Obejmuje wartości wierszy, ich kolejność i projekcję wyniku. Pełna ramka wykrywa niezgodną wersję lub tabelę. W trybie jednobajtowym powiązanie odpowiedzi z żądaniem i tabelą zapewnia aplikacja. Przemieszanie dwóch surowych bajtów między sesjami nie jest wykrywalne na podstawie samego bajtu. Odcisk identyfikuje tabelę i nie pełni funkcji uwierzytelnienia.

Rozmiary w tabeli dotyczą samego komunikatu. Przesłanie migawki lub identyfikatora przy ustanawianiu sesji wymaga dodatkowych bajtów. W rozkładzie odpowiedź `["E7",582]` ma 10 bajtów, więc pojedyncza pełna ramka jest od niej większa. Oszczędności tokenów modelu mierzymy oddzielnie od rozmiaru transportu. [Protokół porównania z pełną odpowiedzią](../experiments/rowref-protocol.pl.md)
