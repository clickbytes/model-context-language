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

Na nowych nazwach Atlas i Cedar oraz po 2 lub 4 odczytach na wątek Qwen3.5 miał 3/32 z nazwanymi odwołaniami i 0/32 z pełną odpowiedzią. Pozostałe trzy profile miały po 0/32 w obu komórkach. **Żaden profil nie zaliczył obu stron żadnego z 16 przełączeń.** Przykładowo, po odczytach N5, F7, Y2 i L0 model wskazał początkowe N5 i Y2 jako dokumenty końcowe. Jedna hipoteza dotyczy nazw A i B. Ten sam napis określa wątek na wejściu i miejsce na jego wynik na wyjściu. Przyczynę testuje S40 na świeżych światach. [Pierwsze próby Qwen3.5](s39-qwen35.jsonl)

## Zakres wniosków

**Najważniejsza interakcja dotyczy głębokości i znaczenia kotwicy.** Spośród 16 sukcesów Qwena z nazwanymi odwołaniami w S38 aż 15 przypadło na 16 epizodów z pojedynczym odczytem na wątek. Wtedy początkowe ID jest zarazem poprawnym końcowym ID. Przy trzech odczytach na wątek wynik spadł do 1/16. W S39 były to 2/16 przy dwóch odczytach i 1/16 przy czterech. Na czterech osobnych ziarnach S38 nazwane odwołania dawały więcej trafień od pełnej odpowiedzi, ale tej zależności po głębokości nie ujawniał żaden pojedynczy wynik zbiorczy. Pierwsze badanie nowej kotwicy powinno od razu obejmować przypadek, w którym jej początek i koniec się różnią.

Zanim zmienimy składnię następny raz, można policzyć granicę tego, co sam zapis odpowiedzi może naprawić przy wykonanych już odczytach.

| S39, nazwane odwołania | Dotarł do obu właściwych końców | Wykonał dokładnie właściwe odczyty | Podał dokładny wynik |
|---|---:|---:|---:|
| Qwen2.5 0.5B | 0/32 | 0/32 | 0/32 |
| Gemma 3 1B | 0/32 | 0/32 | 0/32 |
| Qwen3.5 4B | 14/32 | 5/32 | 3/32 |
| Gemma 4 E2B | 0/32 | 0/32 | 0/32 |

W dwóch brakujących przypadkach Qwen3.5 przeszedł dokładnie właściwą ścieżkę, po czym wskazał oba początkowe ID. W przykładzie z ziarnem 229 właściwe odwołania to Cedar/F7 i Cedar/L0. Przy utrzymaniu zapisanych odczytów idealna korekta odpowiedzi podniosłaby 3/32 najwyżej do **5/32**. Pozostałe 27 epizodów wymaga zmiany wcześniejszej decyzji. To obliczona granica dla tych śladów. Dodatkowe akcje lub inny tekst L0 mogą zmienić samą ścieżkę.

W S40 na świeżych światach wydłużyliśmy nazwy pól do `A_terminal_id` i `B_terminal_id` oraz niezależnie dodaliśmy dosłowne objaśnienie końcowego rekordu. Każda z czterech kombinacji dała po **0/16 na obu większych profilach**. U Qwena samo dodatkowe zdanie zmniejszyło liczbę odpowiedzi wskazujących oba początki z 10 do 5, ale inne błędy nadal uniemożliwiały poprawny wynik. [Próby Qwen3.5](s40-qwen35.jsonl) · [Próby Gemmy 4](s40-gemma4.jsonl)

**Następna generacja powinna osobno zmieniać nawigację i zapis dowodu w chwili odczytu.** Jedna oś porówna jawne podanie następnego ID z akcją wskazującą źródło konkretnej krawędzi. Druga porówna odtwarzanie końcowych ID z pamięci z zapisaniem wybranego dowodu do wątku A lub B od razu przy obserwacji. Wszystkie źródła dostaną równoprawne odwołania, a decyzje o źródle i wątku podejmie model. Trzeba policzyć dodatkowe akcje hosta i sprawdzić, czy zmienił się pierwszy błędny odczyt. Na podzbiorze z prawidłową ścieżką można oddzielnie ocenić koszt samego wiązania.

| Proponowana macierz następnej generacji | Końcowe ID podawane przy zakończeniu | Dowód zapisywany w chwili odczytu |
|---|---|---|
| Aktor podaje następne ID | Kontrola S39 z nazwanymi polami | Sam efekt wcześniejszego zapisania kotwicy |
| Aktor wskazuje źródło krawędzi | Sam efekt przejścia po wskazanym źródle | Wspólny efekt obu zmian i ich interakcja |

Przykładowe zdarzenie dla wyżej wymienionego świata to `{"save":{"thread":"A","record":"F7","source":"Cedar"}}`. Host może zapisać tylko widoczny, już odczytany fakt. Inne źródło na tym samym rekordzie również da się wskazać i ocenić jako błąd. W tej propozycji akcja zapisu zużywa turę. Dla dwóch czteroodczytowych wątków budżet musi pomieścić osiem odczytów, dwa zapisy i zakończenie, czyli co najmniej 11 tur. Każda komórka powinna dostać ten sam budżet i własną nową kontrolę. Tych czterech warunków nie uruchamialiśmy w tej godzinie.

### Liczebność i transport

Wykonano wszystkie **3376 zaplanowanych pierwszych prób**, łącznie 11 832 tury, 1 097 400 nowych tokenów wejścia i 115 841 tokenów wyjścia. Każdy epizod zawiera jedno otwarcie. Poniższe liczby uwzględniają także próby zakończone przekroczeniem limitu lub odrzuconą akcją.

| S30 | S31 | S32 | S33 | S34 | S35 | S36 | S37 | S38 | S39 | S40 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 784 | 128 | 256 | 288 | 256 | 512 | 256 | 128 | 384 | 256 | 128 |

Każdy fragment wejścia ponownie przeliczono natywnym tokenizerem właściwego checkpointu. W próbie kontrolnej u każdego modelu powtórzenie wejścia po resecie dało identyczny wektor logitów dla następnego tokenu. Zmiana tekstu wejścia zmieniła ten wektor na wszystkich czterech profilach. [Audyt małych profili](organic-native-small.json) · [Audyt większych profili](organic-native-large.json)

Światy są syntetyczne. Cztery nowe ziarna w głównym transferze dają cztery niezależne historie bazowe. Głębokości, dwa werdykty i powtórne użycie tego samego świata nie tworzą niezależnych replikacji. Modele pracowały zachłannie. Porównanie różnych checkpointów obejmuje także trening, kwantyzację, tokenizer i backend. Rozliczenie obejmuje natywne tokeny nowych fragmentów i wygenerowanych odpowiedzi wraz ze znacznikami. Praca hosta ma osobne liczniki. Ceny API, czas użytkownika i energia nie były mierzone.

Qwen2.5 ma osobną rolę systemową, a szablon Gemmy 3 umieszcza L0 na początku pierwszej wypowiedzi użytkownika. Większe modele korzystały z natywnych szablonów przy wyłączonym trybie rozumowania. W S34–S39 archiwa przechowują publiczne akcje. Odrzucone swobodne wypowiedzi w próbach z ograniczonym zapisem zastępuje znacznik. Liczba ich tokenów pozostaje w kosztach. [Odtworzenie badań i kontroli](../experiments/organic-reproduction.md)
