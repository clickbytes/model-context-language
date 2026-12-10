# Jak wynik jednego przedstawienia wybiera następną próbę

Chcemy znaleźć konfigurację, która dla określonej klasy zadań dostarcza poprawną odpowiedź najniższym kosztem. Model językowy i jego wagi są stałe w obrębie porównania. Uczy się **zewnętrzny selektor**. Przed epizodem wybiera wariant instrukcji i sposób pracy agenta. Po epizodzie niezależny oceniający przekazuje mu wynik. L0 z legendą i kontraktem jest wysyłane raz, przy otwarciu. W trakcie sztuki aktor widzi już tylko dane środowiska. [Scenariusz i ograniczenia S29](../experiments/inspection-episode.pl.md)

## Graf jednej generacji

```mermaid
flowchart TD
    root["Zamroź zadanie, kontrolę angielską i kryterium sukcesu"] --> choose["Wybierz wariant dla tego profilu i rodzaju zadania"]
    choose --> play["Rozegraj te same historie kontrolą i wariantem · jedno L0 na epizod"]
    play --> judge{"Co pokazuje pierwszy błąd lub koszt?"}
    judge -->|Brak dowodu w pakiecie| data["Porównaj sposób wyszukania albo reprezentację L1"]
    judge -->|Dowód był, agent użył złego źródła| binding["Zmień jedno wiązanie źródła w L0"]
    judge -->|Właściwy dowód, błędna akcja lub kod| action["Doprecyzuj regułę działania lub format zakończenia"]
    judge -->|Poprawnie, drogo| cost["Sprawdź współdzielenie reguły lub koszt planowania"]
    data --> dev["Przetestuj zmianę obok rodzica na danych rozwojowych"]
    binding --> dev
    action --> dev
    cost --> dev
    dev --> update["Zaktualizuj wyniki i przydział kolejnych prób"]
    update -->|Pozostał budżet na eksplorację| choose
    update -->|Kandydat spełnia kryteria rozwojowe| lock["Zamroź wersję i sprawdź niezależne historie"]
    lock -->|Utrzymana jakość i akceptowalny koszt| keep["Zachowaj wariant dla tej klasy zadań"]
    lock -->|Regresja lub brak rozstrzygnięcia| parent["Zachowaj dotychczasową kontrolę"]
    keep --> transfer["Nowe porównanie · większe N, rozwidlenie lub inna rodzina modeli"]
```

Wynik wyznacza **hipotezę poprawki**. Na przykład gdy odczytano podpisany rekord, ale agent zatrzymał się na niewłaściwym kodzie, można zmienić przykład dozwolonych kodów i zachować pakiet, budżet oraz sposób planowania. Każdy wariant ma wersję rodzica, dokładną zmianę, kontekst i powód powstania. Gdy dwie poprawki wyglądają obiecująco, testujemy **rodzica, tylko A, tylko B oraz A+B** na wspólnych historiach. Dzięki temu widać, czy poprawki można połączyć i czy jedna zmienia działanie drugiej.

## Czym sterujemy

| Część doświadczenia | Co może się zmieniać | Jak zachować porównywalność |
|---|---|---|
| Scenariusz | Cel i czas ujawnienia pytania, dostępność dowodu, N zależnych odczytów, liczba gałęzi, głębokość i liczba wszystkich akcji, kolejne zadania w jednej sesji | Ten sam ukryty świat dla obu ramion. Jeden zmieniony fakt w parze bliźniaczej. N znane rejestratorowi pozostaje ukryte przed aktorem. |
| L0 | Trzy rodziny instrukcji, nazwy i ASCII, operatory, ich poziom, argument, kolejność i zakres, legenda, przykład, grupowanie, liczba ponownych użyć, format odpowiedzi | W obrębie wersji identyczne L0 na łatwych i trudnych historiach. Dla pary nazwy/ASCII wspólna legenda. Historyczne ramiona G1 i składnie S2 mają własne zadania i kontrole. |
| Pozyskanie i L1 | Treść i autor pierwszego zapytania, research przed wyszukaniem, liczba trafień, pełne rekordy, obiekty, relacje, kotwice, wątek, dane przekazywane wykonawcy | Zapisz zwrócone ID i to, czy widoczne fakty wystarczały. Przy zmianie pisowni podaj identyczny pakiet. Przy zmianie wyszukiwania trzymaj stały korpus i oceń również wynik całego przebiegu. |
| Agent i host | Autor briefu, decyzja właściciela, działanie bezpośrednie, plan, pamięć, bramka, delegacja i liczba wykonawców, sposób interpretacji | Jeden budżet zespołu. W wariancie jednego L0 regułę zna koordynator, wykonawcom można przekazać typowane zlecenia z danymi. Osobno oznacz powtórzenie instrukcji, tłumaczenie po stronie hosta i próby z nieznanym transportem. |
| Model i pomiar | Profil, effort, transport, cache, powtórzenie, zbiory rozwojowe i odłożone, liczniki wejścia, wyjścia, tur, wywołań narzędzi i czasu | Ten sam profil w porównaniu agentów. Osobne oszacowanie na każdym profilu. Koszt obejmuje także planowanie, pobranie danych, nieudane próby i pracę dzieci. |

Pełny katalog rozróżnia 38 pozycji. Część określa warunki i pomiary. W pierwszej generacji S29 aktywne są cztery zapisy, dwa sposoby pracy i dwa poziomy N na czterech przypadkach. Pozostałe rozszerzenia mają sens wtedy, gdy podejrzewany mechanizm błędu można na nich odróżnić od alternatywnego wyjaśnienia. Przykładowo krótszy łańcuch z dłuższymi dokumentami pozwala sprawdzić, czy trudność rośnie od liczby zależności czy od długości kontekstu. [Katalog i wcześniejsze macierze](../experiments/master-matrix.pl.md)

## Jak działa uczenie przez wzmocnienie na tym etapie

**Decyzja selektora** to wybór całej konfiguracji przed startem epizodu. **Nagroda** w S29 wynosi 1 za poprawny werdykt i dowód uzyskany właściwą ścieżką w budżecie. Przedwczesne zgadnięcie lub użycie błędnego źródła daje 0. Dla pary bliźniaczej aktualizujemy selektor jednym sukcesem, gdy zaliczone są oba epizody. Oceniający zachowuje też wynik każdego epizodu, typ błędu i koszty, więc można wyjaśnić przyczynę zera. Powtórzenie L0 łamie warunek doświadczenia. Rejestrujemy taki przypadek po stronie transportu, w kosztach i mianowniku przydziałów. Nie stanowi on obserwacji zachowania przy pojedynczym L0.

**Przydział prób.** Najpierw zbieramy zrównoważony pilot i zachowujemy zwykły angielski jako sparowaną kontrolę. Później dla każdego porównywalnego kontekstu prowadzimy liczby sukcesów i porażek każdego wariantu. W demonstracji zaczynamy od rozkładu `Beta(1,1)`. Po sukcesie zwiększamy pierwszy parametr, po porażce drugi. Losujemy po jednej wartości z rozkładu każdego kandydata i wybieramy największą. Każdy nowy wariant dostaje próbę startową. Wariant z niewielką liczbą obserwacji wciąż może dostać kolejną szansę. Ten prosty bandyta kontekstowy przydziela budżet rozwojowy. Decyzję o przyjęciu wersji podejmujemy w osobnym porównaniu. [Russo i in., *A Tutorial on Thompson Sampling*](https://arxiv.org/abs/1707.02038)

**Wybór wersji.** Ustalamy wcześniej dopuszczalny spadek jakości, limit kosztu oraz warunki zatrzymania. Na nowych historiach liczymy poprawność całych epizodów i koszt wszystkich prób podzielony przez liczbę poprawnych rozstrzygnięć. Przy zerze sukcesów koszt na sukces jest nieokreślony. Przy nieznanych cenach podajemy osobno tokeny, wywołania i czas. Trudne pary oraz oba profile mają osobne wyniki. Próba o szerokiej niepewności pozostawia wybór otwarty. Jeżeli dwie konfiguracje mają uzasadniony kompromis między ceną a jakością, zachowujemy obie z opisem warunków użycia. Selekcja przed zadaniem może korzystać wyłącznie z cech widocznych w chwili wyboru. Ukryty klucz, przyszły błąd i tajne N służą ocenie i doborowi trudności przez badacza.

## Przykład na odpowiedziach, które już mamy

W archiwalnym S27 pełny angielski na każdym z dwóch profili dał **6/6** przy 251,5 tokenu wejścia na próbę. Krótszy `[gate tree]` dał **3/6** przy 175,5 tokenu. Po doliczeniu nieudanych prób koszt poprawnego wyniku to odpowiednio **251,5 oraz 351 tokenów wejścia aplikacji**. To uzasadnia zachowanie angielskiego jako kontroli. Błędne kody zakończenia wskazały osobną gałąź rozwojową: wyliczyć dozwolone kody w L0. Koszt tej zmiany jest znany, średnio osiem dodatkowych tokenów. Trafność zmienionego promptu jest otwarta. [Pierwsze odpowiedzi i typy błędów](operator-design.pl.md) · [Przygotowany eksperyment z kodami](../experiments/operator-permutations.md)

Lokalny selektor odtwarza wybory na archiwalnych pierwszych odpowiedziach. Zawsze odsłania kontrolę angielską i tylko jednego z dwóch kandydatów: krótszą instrukcję albo angielską instrukcję z doprecyzowaniem limitu. Dwa limity wizyt z tego samego grafu tworzą jeden blok, pozostałe cztery grafy są pojedynczymi blokami. Pierwsze dwa przydziały i kolejność bloków są stałe dla przejrzystości przykładu. Następne trzy przydziały pochodzą z losowania. Każdy profil zaczyna z osobnym stanem.

| Kolejny blok z archiwum, seed 29 | Co wybrał selektor | GPT-6 Luna | GPT-5.6 Luna |
|---|---|---|---|
| Wspólny graf, 3 i 4 wizyty | Krótka instrukcja, próba startowa | 0, rozkład (1,2) | 0, rozkład (1,2) |
| Cykl po wyczerpaniu budżetu | Doprecyzowanie, próba startowa | 1, (2,1) | 1, (2,1) |
| Potrzebna kolejna poprawka | Doprecyzowanie, losowanie | 1, (3,1) | 1, (3,1) |
| Ostatnia wizyta bez poprawki | Doprecyzowanie, losowanie | 1, (4,1) | 1, (4,1) |
| Brak decyzji właściciela | Doprecyzowanie, losowanie | 0, (4,2) | 1, (5,1) |

Po drugiej próbie rozkłady obu kandydatów odzwierciedlają już dwie różne obserwacje. Ostatni przypadek różnicuje stan selektora między profilami. Pełne wyniki archiwalne służą do objaśnienia przykładu. Decyzje w odtworzeniu zależą jedynie od dotychczas odsłoniętych odpowiedzi. Wyniki użyte do projektowania kolejnej wersji stają się materiałem rozwojowym. Z innym ziarnem lub kolejnością bloków przydziały mogą być inne. Pięć powiązanych prób obrazuje aktualizację algorytmu i nie daje miarodajnej estymacji przewagi strategii.

```sh
python experiments/iteration_replay.py --profile luna6 --seed 29
python experiments/iteration_replay.py --profile luna56 --seed 29
```

**Pierwszy ruch w S29** to potwierdzenie pojedynczego L0 na rzeczywistym połączeniu, następnie zrównoważony pilot 64 epizodów na profil. Adaptacyjny przydział zaczyna się na kolejnych blokach rozwojowych. Nowe ziarna historii do kwalifikacji pozostają zamknięte do zamrożenia kandydata. Odtworzenie S27 użyło wyłącznie istniejących danych. Liczba nowych wywołań modelu w tej iteracji wynosi zero.
