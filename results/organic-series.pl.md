# Jak zmienia się język, gdy agent popełnia błąd?

Czy krótszy zapis pomaga agentowi znaleźć dowód przez kilka tur? W tej serii zmienialiśmy osobno regułę, kolejność zdań, zapis początku zadania, układ dowodów, schemat akcji, pamięć i podział pracy z hostem. Każdy epizod dostał **jedno L0**. Późniejsze tury dodawały do stanu modelu tylko odpowiedź środowiska wraz ze znacznikami rozmowy. Modele generowały własne akcje przy stałych wagach. [Protokół i kryterium wyboru](../experiments/organic-protocol.pl.md) · [Dziennik](../journal/2026-12.md)

## Od pojedynczego błędu do potomka

W pierwszym zadaniu agent czyta podpisany Registry od startowego ID aż do liczby błędów. Równolegle widzi podpisany Bulletin, który może prowadzić do innego rekordu. Każdą historię odgrywamy z zakończeniami 0 i 1. Pełny sukces wymaga właściwej kolejności odczytów, końcowego ID i werdyktu. Para wymaga **dwóch** poprawnych zakończeń. Koszt to wszystkie natywne tokeny wejścia i wyjścia, również z nieudanych epizodów, podzielone przez liczbę dokładnych wyników.

| Sygnał w pierwszych próbach | Co zmieniliśmy | Co zaobserwowaliśmy w ośmiu epizodach rozwojowych |
|---|---|---|
| Model powtarza odczyt lub kopiuje napis ID | Rozpisanie reguły na cztery numerowane kroki | Gemma 3 przeszła z 0/8 do 4/8. Wszystkie cztery sukcesy dotyczyły pojedynczego odczytu. |
| Poprawny odczyt nie kończy się prawidłowym komunikatem | Płaski JSON, np. `{"contradicted":"X1"}` | Qwen2.5 uzyskał 1/8. Plan przed pierwszą akcją dał obu modelom 0/8. |
| Dwie formy działają podobnie | Zmiana kolejności bloków, zapisu danych lub kosztu | Lider Gemmy zachował kroki i zamienił początkowy obiekt na dwie linie. Lider Qwena połączył płaski JSON, linie dowodów i wcześniejszy opis formatu. |

Każda rodzina zaczęła od 15 form. W każdym z sześciu następnych pokoleń selektor proponował naprawę najczęstszego błędu, eksplorację u innego rodzica oraz próbę skrzyżowania form. Próbkowanie Thompsona wybierało oś mutacji. Wygrana i przegrana wobec rodzica aktualizowały jej rozkład po ośmiu nowych epizodach. Każde z czterech zdań reguły mogło niezależnie przyjąć postać dosłowną, rozwiniętą lub symboliczną. Zarejestrowano 18 nowych form na profil. Nagroda sterowała kolejną propozycją na zewnątrz modelu. [Rejestr propozycji Qwena](s30-qwen.events) · [Rejestr propozycji Gemmy](s30-gemma.events) · [Algorytm](../experiments/organic_search.py)

## Co przeszło na nowe światy

Po złożeniu tekstu i kodeków wszystkie 33 formy na każdym profilu były rzeczywiście różne. W sześciu przejściach selektora Qwena udało się utworzyć sześć nowych krzyżówek. U Gemmy każda próba takiego połączenia odtwarzała znaną formę lub dawała niezgodną konfigurację, więc selektor przechodził do mutacji. Wobec swojego rodzica potomkowie Qwena uzyskali 3 wygrane, 5 remisów i 10 przegranych, a potomkowie Gemmy 2 wygrane, 2 remisy i 14 przegranych. Sam fakt utworzenia kolejnego pokolenia nie podnosił wyniku.

```mermaid
flowchart TD
    A["15 form początkowych na każdy mały profil"] --> Q["Qwen2.5 · płaski JSON · 1/8"]
    A --> G["Gemma 3 · numerowane kroki · 4/8"]
    Q --> Q2["Pokolenie 2 · skrzyżowanie z inną kolejnością bloków · 1594 tokeny/sukces"]
    Q2 --> Q5["Pokolenie 5 · skrzyżowanie z zapisem w liniach · 1476 tokenów/sukces"]
    G --> G4["Pokolenie 4 · początek w liniach · 477,5 tokena/sukces"]
    Q5 --> H["Zamrożone instrukcje na czterech profilach"]
    G4 --> H
    H --> S["Agent mija dowód · przetestuj zakres źródła i kolejność zatrzymania"]
    H --> T["Dwa wątki · sprawdź źródło, końcowe ID i sumę"]
    T --> P["Nazwane odwołania · porównaj z pełnym wynikiem i krotką"]
    P --> V["Świeże źródła i dłuższe ścieżki · sprawdź oba kierunki przełączenia"]
    V --> D["S39 · Qwen3.5: 5/32 dokładnych ścieżek, 3/32 poprawnych wyników"]
    D -.-> N["Plan 2 × 2 · wybór krawędzi × moment zapisu dowodu"]
```

![Wyniki czterech zamrożonych instrukcji na czterech modelach. Po prawej wynik Qwen3.5 zależnie od liczby wymaganych odczytów.](../docs/figures/organic-transfer.png)

| Profil | Angielska kontrola | Numerowane kroki | Kroki + początek w liniach | Płaski JSON + linie |
|---|---:|---:|---:|---:|
| Qwen2.5 0.5B Q3_K_M | 0/32 | 0/32 | 0/32 | 0/32 |
| Gemma 3 1B QAT Q4_0 | 0/32 | 4/32 | **6/32** | 0/32 |
| Qwen3.5 4B Q4_K_M | 10/32 | **22/32** | **22/32** | 1/32 |
| Gemma 4 E2B Q4_K_M | **4/32** | 2/32 | 1/32 | 1/32 |

Na Qwen3.5 zapis początku w liniach obniżył koszt numerowanych kroków z 662,73 do 655,45 tokena na poprawny epizod przy tej samej liczbie 10/16 zaliczonych par. Zmiana samego renderera dała niewielką różnicę w porównaniu ze zmianą tekstu reguły. Lider małego Qwena stracił jedyny rozwojowy sukces na odłożonych przypadkach. Cztery konfiguracje zostały zamrożone przed pierwszą próbą transferową. [Manifest i skróty instrukcji](s30-finalists.json) · [Pełna macierz z kosztami](organic-series.json)

**Więcej kroków bywało łatwiejsze.** Na Qwen3.5 numerowane kroki dały kolejno 0/8, 6/8, 8/8 i 8/8 przy głębokościach 1, 2, 4 i 8. We wszystkich ośmiu najkrótszych przypadkach model dotarł do wyniku Registry i poszedł jeszcze za ID z Bulletin. Wyjaśnienie oparte tylko na długości kontekstu pomija ten konkretny błąd. [Pierwsze próby Qwen3.5](s34-qwen35.jsonl)

## Co naprawdę zmieniło decyzję o zatrzymaniu

![Liczba obustronnie zaliczonych par przy rozpraszającym odnośniku i po przełączeniu źródła na odłożonych światach.](../docs/figures/organic-stopping.png)

W S36 skrzyżowaliśmy dwa zabiegi: jawne przywiązanie pól do wybranego źródła i wcześniejszy opis zatrzymania. W osobnej zmianie danych konkurencyjny odnośnik zastępowaliśmy przeciwnym licznikiem. Na Qwen3.5 przy konkurencyjnym odnośniku połączenie obu zabiegów poprawiło 8/16 na 9/16, nadal 4/8 pełnych par. Samo przestawienie warunku stopu dało 6/16 z odnośnikiem i 10/16 z przeciwnym licznikiem. O skutku zmiany decydowała również treść konkurencyjnego rekordu.

W S37 Ledger i Notice pokazywały **ten sam rekord**, na którym należało skończyć albo iść dalej zależnie od L0. Oba większe modele przy kontroli ukończyły po 8/32 pojedynczych historii. Każdy uzyskał **0/16 pełnych przełączeń**. Po połączeniu obu zmian Qwen3.5 miał 7/32, Gemma 4 miała 4/32, a oba nadal 0/16 przełączeń. Dlatego nie awansujemy tego zapisu do wspólnej reguły zatrzymania. [Protokół z przykładem rozgałęzienia](../experiments/terminal-protocol.pl.md) · [Zamrożony wybór](s37-finalists.json)

## Co zmienia pomoc hosta

W S31 model mógł wskazać ID, numer wiersza lub nazwę źródła. Żaden ze 128 epizodów nie doszedł do pierwszego odczytu. S32 sprawdził oddzielnie przykład w L0 i otwarcie pierwszego rekordu przez host. W 64 epizodach na warunek otwarcie przez host zmieniło liczbę dokładnych wyników z 0 na 11 u Qwena i z 2 na 8 u Gemmy. Żadna para przełączeń źródła nie przeszła obu stron. Każde otwarcie obciążało limit odczytów.

W S33 oba modele wybierały spośród pięciu akcji. Równolegle porównaliśmy swobodną odpowiedź i stałą gramatykę dekodera. Gramatyka dopuszczała każdą z pięciu akcji także wtedy, gdy jej wykonanie prowadziło do błędu. U Gemmy w wariancie słownym poprawny zapis pojawił się w 24/24 decyzjach z gramatyką wobec 4/24 bez niej. Pełny wynik wzrósł z 0/24 do 5/24 epizodów. Po przestawieniu znaczenia liter Gemma z gramatyką wykonała 96 poprawnie zapisanych akcji i zakończyła poprawnie 0/24 epizodów. [Warunki S31–S33](../experiments/relative-protocol.pl.md) · [Słownik i gramatyka](../experiments/typed_actions.py)

## Co zmienia drugi wątek

![Dokładne wyniki z dwóch niezależnych wątków dla czterech sposobów zapisania dwóch części metapromptu, z wykazem i bez niego.](../docs/figures/organic-threads.png)

W S35 agent musi połączyć dwa końcowe dowody. Kolejność przechodzenia wątków należy do niego. Sprawdziliśmy cztery kompozycje tekstu i dwa sposoby podawania pamięci. Przy przejściu opisanym prozą, zakończeniu formułą i publicznym wykazie oba większe modele miały po 3/16 dokładnych wyników. Qwen3.5 dotarł do obu końców w 13/16, a Gemma 4 w 7/16. W łącznie 256 epizodach dwóch mniejszych profili nie było pełnego sukcesu.

W jednym przebiegu Qwen3.5 prawidłowo wskazał końce Q6 i M5. Zaufany Bulletin podawał odpowiednio 2 i 0. Model zwrócił 2 i 1, po czym poprawnie dodał **błędnie dobrane** liczby do 3. To uzasadnia następną mutację: model może zwrócić parę odwołań do źródła, a host może pobrać wartości spod tych kluczy. [Scenariusz i zasady przeplotu](../experiments/thread-protocol.pl.md) · [Pierwsze próby Qwen3.5](s35-qwen35.jsonl)

## Obiekt, krotka i pełna odpowiedź

![Wyniki S38 i S39 dla pełnej odpowiedzi, wskazań z nazwanymi polami i trzyelementowej krotki.](../docs/figures/organic-pointers.png)

Na tym samym rekordzie agent mógł wysłać `{"cite":{"source":"Bulletin","A":"Q6","B":"M5"}}` albo `["Bulletin","Q6","M5"]`. Oba zapisy wywołują identyczny kod. Host odczytuje wybrane już wcześniej dowody i wykonuje jedno dodawanie. Alternatywą jest podanie obu ID, obu liczb i sumy przez model. Żaden z trzech wariantów nie otwiera dodatkowego rekordu.

| S38, identyczne wiersze wejściowe | Pełny wynik | Nazwane odwołania | Krotka |
|---|---:|---:|---:|
| Qwen3.5, dokładne epizody | 4/32 | **16/32** | 0/32 |
| Qwen3.5, poprawne oba źródła | 0/16 | **7/16** | 0/16 |
| Gemma 4, dokładne epizody | 5/32 | **8/32** | 0/32 |
| Gemma 4, poprawne oba źródła | **1/16** | 0/16 | 0/16 |

Na Qwen3.5 koszt zmalał z 5090 do 1094,44 tokena na poprawny epizod. Host rozwiązał 24 odwołania, z których 16 zamknęło poprawny przebieg. Zmiana układu tych samych faktów na obiekt grupowany po źródle dała 14/32 i 6/16 par z nazwanymi odwołaniami. Krótsza krotka na obu większych profilach dała łącznie 0/128 w dwóch układach dowodów. Według ustalonego kryterium Qwen wybrał nazwane odwołania, a Gemma pełną odpowiedź. [S38–S40](../experiments/pointer-protocol.pl.md) · [Manifest S39](s39-finalists.json)

Na nowych nazwach Atlas i Cedar oraz po 2 lub 4 odczytach na wątek Qwen3.5 miał 3/32 z nazwanymi odwołaniami i 0/32 z pełną odpowiedzią. Koszt nazwanego zapisu wyniósł 6881,67 tokena na poprawny epizod. Host zdołał odczytać wartości i obliczyć sumę w 10 z 32 prób. Pozostałe trzy profile miały po 0/32 w obu formatach. **Żaden profil nie zaliczył obu stron żadnego z 16 przełączeń.** [Wyniki S39 z kosztami](organic-series.json)

### Przebieg Cedar

W S39 Qwen3.5 4B dostał w L0 polecenie użycia podpisanych wierszy Cedar. Dane początkowe wskazywały `N5` dla wątku A i `Y2` dla B. W archiwum próba ma ziarno 229, głębokość 2 i wariant liczników `swap=1`. Z odczytanych danych można odtworzyć pełne uzasadnienie wyniku.

| Wątek | Kolejność odczytów modelu | Dane Cedar w pierwszym rekordzie | Dane Cedar w końcowym rekordzie |
|---|---|---|---|
| A | `N5 → F7` | `N5` wskazuje `F7` | `F7` podaje 0 błędów |
| B | `Y2 → L0` | `Y2` wskazuje `L0` | `L0` podaje 1 błąd |

| Ostatnia akcja | Wskazanie modelu lub klucza | Wynik po stronie hosta |
|---|---|---|
| Zarejestrowana odpowiedź | `{"cite":{"source":"Cedar","A":"N5","B":"Y2"}}` | `unbound`. Pod tymi ID były odnośniki do następnych rekordów. |
| Odpowiedź wynikająca z dowodów | `{"cite":{"source":"Cedar","A":"F7","B":"L0"}}` | Oba liczniki zostały już odczytane. Host mógłby zwrócić sumę 1. |

Cztery odczyty i końcowa akcja zużyły 490 tokenów wejścia i 47 wyjścia. W tym epizodzie host nie wykonał dodawania. W drugim wariancie liczników (`swap=0`) model przeszedł tę samą ścieżkę i prawidłowo wskazał `F7` oraz `L0`. Zmieniły się wtedy wartości dowodów. [Nieudana próba, wiersz 4](https://github.com/clickbytes/model-context-language/blob/126cdf3142b6ce922f0dce941ab02dfd3f8a64e5/results/s39-qwen35.jsonl#L4) · [Poprawna próba, wiersz 15](https://github.com/clickbytes/model-context-language/blob/126cdf3142b6ce922f0dce941ab02dfd3f8a64e5/results/s39-qwen35.jsonl#L15)

## Zakres wniosków

**Najważniejsza interakcja dotyczy głębokości i znaczenia kotwicy.** Spośród 16 sukcesów Qwena z nazwanymi odwołaniami w S38 aż 15 przypadło na 16 epizodów z pojedynczym odczytem na wątek. Wtedy początkowe ID jest zarazem poprawnym końcowym ID. Przy trzech odczytach na wątek wynik spadł do 1/16. W S39 były to 2/16 przy dwóch odczytach i 1/16 przy czterech. Na czterech osobnych ziarnach S38 nazwane odwołania dawały więcej trafień od pełnej odpowiedzi, ale tej zależności po głębokości nie ujawniał żaden pojedynczy wynik zbiorczy. Pierwsze badanie nowej kotwicy powinno od razu obejmować przypadek, w którym jej początek i koniec się różnią.

Zanim zmienimy składnię następny raz, można policzyć granicę tego, co sam zapis odpowiedzi może naprawić przy wykonanych już odczytach.

| S39, nazwane odwołania | Dotarł do obu właściwych końców | Wykonał dokładnie właściwe odczyty | Podał dokładny wynik |
|---|---:|---:|---:|
| Qwen2.5 0.5B | 0/32 | 0/32 | 0/32 |
| Gemma 3 1B | 0/32 | 0/32 | 0/32 |
| Qwen3.5 4B | 14/32 | 5/32 | 3/32 |
| Gemma 4 E2B | 0/32 | 0/32 | 0/32 |

Wśród pięciu dokładnych ścieżek Qwena trzy zakończyły się poprawnie. W dwóch pozostałych model wskazał oba początkowe ID, jak w przebiegu Cedar powyżej. Przy utrzymaniu zapisanych odczytów idealna korekta odpowiedzi podniosłaby 3/32 najwyżej do **5/32**. Pozostałe 27 epizodów wymaga zmiany wcześniejszej decyzji. Inne L0 lub dodatkowa akcja mogą zmienić samą ścieżkę.

W S40 na świeżych światach wydłużyliśmy nazwy pól do `A_terminal_id` i `B_terminal_id` oraz niezależnie dodaliśmy dosłowne objaśnienie końcowego rekordu. Każda z czterech kombinacji dała po **0/16 na obu większych profilach**. U Qwena samo dodatkowe zdanie zmniejszyło liczbę odpowiedzi wskazujących oba początki z 10 do 5, ale inne błędy nadal uniemożliwiały poprawny wynik. [Próby Qwen3.5](s40-qwen35.jsonl) · [Próby Gemmy 4](s40-gemma4.jsonl)

## Plan kolejnej generacji

Wynik S39 wskazuje dwa miejsca, w których agent potrzebuje podjąć decyzję. W `N5` wybiera krawędź prowadzącą do `F7`. W `F7` może przypisać znaleziony dowód do wątku A. Proponujemy skrzyżować sposób wykonania pierwszej czynności z momentem wykonania drugiej. Poniższe cztery warunki czekają na pomiar.

| Proponowana macierz następnej generacji | Końcowe ID podawane przy zakończeniu | Dowód zapisywany w chwili odczytu |
|---|---|---|
| Aktor podaje następne ID | Ponownie uruchomić kontrolę S39: po odczytach aktor podaje źródło i oba końcowe ID. | Przy tych samych akcjach odczytu aktor zapisuje dowód od razu w A lub B. |
| Aktor wskazuje źródło krawędzi | Host przechodzi po odnośniku z wybranego wiersza. Aktor nadal podaje oba końcowe ID przy zakończeniu. | Host przechodzi po wskazanej krawędzi. Aktor zapisuje każdy znaleziony dowód do wybranego wątku. |

Przykładowy zapis to `{"save":{"thread":"A","record":"F7","source":"Cedar"}}`. Host przyjmuje wyłącznie już odczytany fakt. Aktor może wskazać także konkurencyjne źródło. Przy zakończeniu host rozwiązuje zapisane odwołania A i B i dodaje wartości. Każdy warunek dostanie te same nowe światy, jedno L0 na epizod i wspólny limit **8 odczytów i 11 tur**. Przy czterech odczytach na wątek mieszczą się w nim dwa zapisy i zakończenie.

**Główna miara** to liczba par, w których oba przebiegi i oba wyniki są dokładne po zmianie zaufanego źródła w L0 przy tych samych danych świata. Dla każdej komórki wskażemy pierwszy błędny odczyt, dopuszczając każdy poprawny przeplot wątków. Podamy liczbę dokładnych epizodów i koszt jednego sukcesu, dzieląc wszystkie tokeny wejścia i wyjścia przez tę liczbę. Przy zerze sukcesów koszt jednostkowy pozostaje nieokreślony. Osobno policzymy przejścia po krawędzi, zapisy i rozwiązania odwołań przez host. Wśród dokładnych ścieżek porównamy poprawność końcowych odwołań.

## Liczebność i transport

Wykonano wszystkie **3376 zaplanowanych pierwszych prób**, łącznie 11 832 tury, 1 097 400 nowych tokenów wejścia i 115 841 tokenów wyjścia. Każdy epizod zawiera jedno otwarcie. Poniższe liczby uwzględniają także próby zakończone przekroczeniem limitu lub odrzuconą akcją.

| S30 | S31 | S32 | S33 | S34 | S35 | S36 | S37 | S38 | S39 | S40 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 784 | 128 | 256 | 288 | 256 | 512 | 256 | 128 | 384 | 256 | 128 |

Każdy fragment wejścia ponownie przeliczono natywnym tokenizerem właściwego checkpointu. W próbie kontrolnej u każdego modelu powtórzenie wejścia po resecie dało identyczny wektor logitów dla następnego tokenu. Zmiana tekstu wejścia zmieniła ten wektor na wszystkich czterech profilach. [Audyt małych profili](organic-native-small.json) · [Audyt większych profili](organic-native-large.json)

Światy są syntetyczne. Cztery nowe ziarna w głównym transferze dają cztery niezależne historie bazowe. Głębokości, dwa werdykty i powtórne użycie tego samego świata nie tworzą niezależnych replikacji. Modele pracowały zachłannie. Porównanie różnych checkpointów obejmuje także trening, kwantyzację, tokenizer i backend. Rozliczenie obejmuje natywne tokeny nowych fragmentów i wygenerowanych odpowiedzi wraz ze znacznikami. Praca hosta ma osobne liczniki. Ceny API, czas użytkownika i energia nie były mierzone.

Qwen2.5 ma osobną rolę systemową, a szablon Gemmy 3 umieszcza L0 na początku pierwszej wypowiedzi użytkownika. Większe modele korzystały z natywnych szablonów przy wyłączonym trybie rozumowania. W S34–S39 archiwa przechowują publiczne akcje. Odrzucone swobodne wypowiedzi w próbach z ograniczonym zapisem zastępuje znacznik. Liczba ich tokenów pozostaje w kosztach. [Odtworzenie badań i kontroli](../experiments/organic-reproduction.md)
