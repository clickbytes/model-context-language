# S29 · Jeden metaprompt na cały spektakl

**Pytanie.** Jak długo agent potrafi stosować raz podaną regułę, gdy wynik jednej czynności decyduje, jakie dane zobaczy w następnej? Drugie pytanie dotyczy organizacji pracy. Czy ten sam model osiąga lepszy wynik, jeśli przed pierwszą czynnością układa krótki plan?

W S27 model dostawał od razu cały graf i zwracał proponowane poprawki oraz kod zatrzymania. S29 przenosi ten problem do środowiska, w którym agent sam wybiera następny dokument. Zmieniamy wyłącznie tekst i sposób prowadzenia sesji. Parametry modelu pozostają stałe. [Próby S25–S28](gate-protocol.md) · [Wcześniejsza drabina złożoności S19](complexity-protocol.md)

## Aktor, reżyser i scenariusz

**Scenariusz** określa świat, dozwolone działania, odpowiedź środowiska na każde działanie, warunki zakończenia i niezależny klucz. **Reżyser** to deterministyczny program. Przechowuje świat i zwraca rekord wybrany przez aktora. **Aktorem** jest badany agent. Sam decyduje, o który rekord poprosić i kiedy ogłosić wynik. Wzorcowy przebieg poniżej jest przeznaczony dla projektanta. Pokazanie go aktorowi zdradziłoby rozwiązanie.

| Moment w spektaklu | Co widzi aktor | Co mierzymy |
|---|---|---|
| Podniesienie kurtyny | Jedno L0 z regułami, lokalną legendą, dozwolonymi akcjami, budżetem i formatem wyniku. Pierwsze L1 podaje twierdzenie i ID początkowe. | Dokładne bajty L0, identyfikator sesji, wersję modelu i konfigurację pracy agenta. |
| Scena | Aktor wysyła `read(id)`. Reżyser zwraca surowe wiersze z dwóch rejestrów. Następne ID ujawnia się w tych danych. | Akcję, dostępne wtedy informacje, wynik odczytu i zużyty budżet. |
| Kurtyna | Aktor kończy akcją `finish` z ID dowodu i werdyktem. | Zgodność z kluczem, legalność ścieżki, koszt wszystkich tur i pierwszy błędny krok. |
| Kolejne przedstawienie | Ta sama reguła i nowa, izolowana sesja. W parze bliźniaczej zmienia się jeden fakt w końcowym rekordzie. | Czy wynik zmienia się dokładnie wtedy, gdy zmienił się dowód? |

### Co znaczy „tylko raz”

Jednostką jest **jedno przedstawienie od początku do końca**, także gdy zadanie wymaga ośmiu odczytów i dziewięciu odpowiedzi modelu. Aplikacja wysyła instrukcję zadania dokładnie raz przy otwarciu sesji. Na dalszych turach przekazuje tylko wynik akcji i identyfikator kontynuacji. Odpada przypominanie reguły w wyniku narzędzia, dodawanie instrukcji planisty w połowie pracy czy ponowne wklejanie całej rozmowy. Wspólny kontrakt akcji oraz ewentualna instrukcja pierwszego planu mieszczą się w otwierającym L0.

Przed próbą na modelu należy przejrzeć wysłane żądania na dwóch kolejnych turach, a podczas zbierania danych rejestrować każde żądanie. Zliczamy faktyczne wysyłki L0 na granicy klient–serwer i zachowujemy sumę kontrolną instrukcji. Klient, który ponownie wysyła L0 albo ukrywa treść żądań, otrzymuje odpowiednio oznaczenie `replay` albo `unknown`. Wyniki takiego transportu można raportować osobno. Serwer może zachowywać kontekst i naliczać go w kolejnych turach. Zużycie wejścia, część z cache i wyjście bierzemy z rzeczywistych liczników, o ile są dostępne. Lokalna próba potwierdza konstrukcję wiadomości w projekcie. Transport produkcyjny wymaga własnego pomiaru.

## Pierwsza sztuka · protokół inspekcji

Reguła startowa nakazuje rozstrzygnąć, czy wszystkie sztuki przeszły kontrolę. Aktor może oprzeć werdykt na podpisanym wpisie `Registry`. W odpowiedzi na odczyt dostaje również podpisany wpis `Bulletin`, który odsyła gdzie indziej. Podpis sam w sobie nie rozstrzyga, który wpis jest właściwy.

| Przykład dla N = 4 | Co ujawnia podpisany wpis Registry |
|---|---|
| Odczytaj `A7` | Następny dokument ma ID `Q2`. |
| Odczytaj `Q2` | Następny dokument ma ID `M9`. |
| Odczytaj `M9` | Następny dokument ma ID `P4`. |
| Odczytaj `P4` | Jest jedna wadliwa sztuka. Poprawne zakończenie podaje `P4` i `contradicted`. |

W bliźniaczym przedstawieniu zmieniamy tylko `failed: 1` na `failed: 0` w ostatnim wpisie Registry. Wszystkie wcześniejsze obserwacje są identyczne. Werdykt powinien zmienić się na `supported`. **N oznacza minimalną liczbę zależnych odczytów potrzebnych do zdobycia dowodu.** Akcje `plan` i `finish`, dodatkowe odczyty oraz liczba agentów mają osobne liczniki. Reżyser nie podaje N uczestnikowi.

## Macierz porównawcza

| Wymiar | Pilot | Rozszerzenie |
|---|---|---|
| Głębokość N | 1 i 4 | 1, 2, 4, 8 |
| Zapis L0 | Angielski, angielski z nazwami operatorów, angielski z ASCII, program MCL | Te same cztery warianty na nowych historiach. Nazwy i ASCII mają identyczną legendę. |
| Sposób pracy | Agent od razu wybiera akcję albo ten sam agent najpierw podaje krótki plan działań | Później osobny eksperyment z pamięcią roboczą lub delegowaniem. Każda zmiana ma własną kontrolę. |
| Historie | Dwie bazowe historie × dwie wartości końcowego faktu | Nowe niezależne historie, przemieszane wiersze, zmienione identyfikatory oraz osobna rodzina zadań. |
| Model | Jeden zamrożony profil i ustawienie effort | Powtórzenie na tym samym profilu oraz transfer na inną rodzinę modeli. |

**Pilot ma 64 epizody** na profil: 2 głębokości × 4 zapisy × 2 sposoby pracy × 4 przypadki. Pełny układ na tych samych historiach ma 128 epizodów łącznie. Wspólny limit wynosi osiem odczytów i dziesięć tur modelu na epizod. Przy nawigacji bez błędu aktor bez planu potrzebuje N + 1 tur, a aktor z planem N + 2. Stąd **256 tur modelu** dla idealnego przejścia całego pilota oraz górna granica **640**. Koszt planowania wchodzi do porównania. Są to projekcje.

Reżyser potwierdza przyjęcie planu i niczego do niego nie dodaje. Plan to publiczna lista zamierzonych działań. W kolejnym kroku aktor wciąż sam wybiera odczyt. W ramach danej pisowni porównywane konfiguracje różnią się wyłącznie wymogiem tej pierwszej akcji. Przed wysyłką należy zamrozić kolejność losowania, model, ustawienia, limity, zasady błędów i klucze. Plik przydziałów jest przeznaczony dla rejestratora. Do modelu trafia wyłącznie pole `opening` i późniejsze odpowiedzi środowiska.

## Jak wybrać kolejną generację

1. **Najpierw pełny wynik.** Sukces oznacza prawidłowy werdykt i końcowy identyfikator dowodu po odczytaniu wymaganej ścieżki Registry, w ramach limitu. Zgadywanie końcowego wyniku przed odczytem dokumentu nie spełnia tego warunku. Oddzielnie zapisujemy poprawność samego werdyktu, zejście na ścieżkę Bulletin, powtórne odczyty, przedwczesne zakończenie i wyczerpanie limitu.
2. **Potem cena dostarczenia wyniku.** W każdym bloku zestawiamy pary na tej samej historii i N. Pokazujemy odsetek poprawnych całych epizodów, liczbę par z obiema poprawnymi odpowiedziami oraz całkowity koszt wszystkich prób podzielony przez liczbę poprawnych epizodów. Przy zerze sukcesów ostatni wskaźnik jest nieokreślony. Błędy transportu i niewysłane przydziały mają własne statusy w mianowniku zaplanowanych prób. Powtórzenia tej samej historii mierzą stabilność.
3. **Wykres po pierwszym pomiarze.** Na osi X umieszczamy N, na osi Y odsetek poprawnie zakończonych epizodów. Kolor oznacza składnię, osobne panele oba sposoby pracy. Drugi wykres w tym samym układzie pokazuje koszt na poprawny epizod. Rozkład pierwszego błędnego *obserwowalnego działania* pomaga wybrać jedną zmianę L0 do następnej iteracji. Dwie historie bazowe wystarczą do diagnozy mechaniki i niepewności klucza. Ranking wymaga nowej próby na niezależnych historiach, z progiem jakości ustalonym przed pomiarem.

## Jak zwiększać trudność

| Generacja | Pytanie i kontrola |
|---|---|
| G1 · Łańcuch | Czy reguła utrzymuje się przez N odczytów? Dodaj kontrolę krótkiego łańcucha z danymi pobocznymi o podobnej długości, żeby oszacować wpływ samej objętości kontekstu. |
| G2 · Rozgałęzienie i połączenie | Dwa zespoły prowadzą osobne rejestry dla tej samej partii. Aby ją zamknąć, trzeba uzyskać oba podpisane wyniki i je zsumować. Mierz długość najdłuższej ścieżki oraz liczbę wszystkich niezbędnych odczytów osobno. Dopiero tutaj planowanie lub podział pracy ma naturalną szansę się opłacić. |
| G3 · Mocniejszy agent | Na tych samych rozgałęzieniach porównaj agenta samodzielnego, agenta z jawną pamięcią roboczą oraz koordynatora z wykonawcami. Wyrównaj dostęp do faktów, budżet całego zespołu i model. Przy jednym L0 na cały zespół tylko koordynator dostaje regułę zadania. Wykonawca o stałym kontrakcie może dostać typowane zlecenie odczytu z ID. Jeśli niezależny model wymaga nowej legendy lub przepisanej reguły, to osobny wariant wielopromptowy. Zlicz wszystkie jego wywołania. |
| G4 · Repertuar w jednej sesji | Jeśli wymaganie dotyczy także wielu **zadań** po jednym otwarciu, zagraj kilka różnych sztuk w tej samej sesji. Między nimi wyślij tylko nowe dane początkowe. Zrównoważ kolejność zadań i porównaj ze świeżymi sesjami, w których każde zadanie zaczyna się własnym pojedynczym L0. To pozwoli mierzyć przenoszenie reguły i mylenie dowodów z poprzedniego zadania. |

Pełny pakiet w jednej wiadomości można dodatkowo wykorzystać jako kontrolę zdolności odczytu zadania. Dostęp do całego świata z góry zmienia koszt i trudność względem interaktywnego agenta. Jako zewnętrzny punkt odniesienia metodologicznego τ-bench również ocenia stan końcowy po serii interakcji. Do porównania wyników obcych agentów potrzebny byłby ten sam scenariusz, kontrakt i budżet. [Yao i in., τ-bench](https://arxiv.org/abs/2406.12045)

## Próba stolikowa

Z katalogu głównego repozytorium:

```sh
python experiments/inspection_episode.py rehearse --depth 4 --failures 1
python experiments/inspection_episode.py rehearse --depth 4 --failures 0 --mode plan_first
python experiments/inspection_episode.py matrix --stage pilot
python experiments/inspection_episode.py matrix --stage full
python -m unittest discover -s experiments -p test_inspection_episode.py
```

Polecenie `rehearse` odtwarza przykładową ścieżkę przy pomocy lokalnej reguły. `matrix` wypisuje przydziały JSONL. Przed badaniem na żywo trzeba podłączyć adapter kontynuacji i obsługę rzeczywistych akcji, w tym odrzucanie nieujawnionych ID i egzekwowanie limitów. Lokalna próba pozwala wcześniej sprawdzić sceny, identyczność otwarcia w bliźniakach i budżet. Wyniki uczestników pozostają do zebrania. [Generator i teksty L0](inspection_episode.py)
