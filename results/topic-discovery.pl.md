# Czy model może nauczyć się, kiedy opłaca się zapamiętać rozmowę jako mapę tematów?

**Proponuję rozwijać język w dwóch krokach.** Najpierw mierzymy, co model potrafi odzyskać z reprezentacji rozmowy przy kolejnym zadaniu. Dopiero na podstawie tych wyników uczymy zewnętrzny mechanizm wybierać reprezentację i instrukcję dla danego czytelnika. Zapis `machinelearn(discover(thread_1, topics))` dobrze wyraża ambicję projektu. Po przeprowadzeniu dwóch badań doprecyzowałbym go jednak o drugi wątek, cel odczytu i informację zwrotną. Inaczej można zoptymalizować pięknie pogrupowaną mapę, z której następny agent nie potrafi skorzystać.

## 1. Co dzieje się z jedną wiadomością

W hotelowym wątku trzy wiadomości dotyczą dokumentu sprzedaży, a dwie zmiany dat pobytu. Wiadomość E87 brzmi „W potwierdzeniu pobytu brakuje faktury, proszę ją wystawić”. Model Qwen przypisał ją do faktur razem z E88 i E42. Następnie w osobnym epizodzie dostał identyczną historię z jedną zmianą. E87 brzmiała teraz „W potwierdzeniu pobytu są stare daty, proszę przesunąć rezerwację”. Model przeniósł ją do zmian rezerwacji i zachował pozostałe przypisania. W obu przypadkach dostał w metaprompcie `discover(thread_1, topics)` i tę samą definicję tematu.

Co stało się później? Następny czytelnik dostał pierwszą mapę i wiadomość „Księgowa prosi mnie o dokument sprzedaży za hotel”. Miał wskazać wszystkie wcześniejsze wpisy wyrażające ten sam cel. Zwrócił pustą listę. Ten przykład rozdziela trzy zdolności. Model potrafił wyodrębnić intencję, prawidłowo zareagować na zmianę i zarazem przeoczyć tę intencję przy kolejnym pytaniu. Dlatego proponuję rozliczać język z decyzji podjętej na podstawie przekazanego kontekstu. Sama zgodność mapy z kluczem opisuje tylko pierwszy etap. [Pierwsze odpowiedzi Qwena](s41-qwen35.jsonl) · [Wątki i pytania](../experiments/topic-cases.json)

## 2. Co objęły pomiary

S41 objęło osiem ręcznie napisanych polskich historii, po pięć wiadomości każda. W każdej historii jedna wiadomość miała wariant o zmienionym celu. Modele samodzielnie wybierały nazwy i liczbę tematów. Oceniałem przynależność identyfikatorów, więc „rachunek za nocleg” i „faktury hotelowe” mogły oznaczać równie dobrą odpowiedź. Dwie instrukcje po angielsku różniły się wyłącznie pierwszą linią. Pierwsza mówiła „Discover the topics in thread_1.”, druga używała wywołania funkcji. Obie zawierały tę samą definicję intencji i opis oczekiwanej tablicy JSON. Każdy epizod otrzymał L0 raz, a rekordy rozmowy osobno w L1.

Lokalne Qwen3.5-4B i Gemma-4-E2B-it, oba w kwantyzacji Q4_K_M, wykonały **64 próby odkrywania i 32 próby dalszego odczytu**. W odczycie model dostawał pełną historię albo własną mapę z wariantu funkcyjnego. Cztery pytania dotyczyły intencji już obecnej, cztery wprowadzały nową. Osobne badanie S42 dodało **64 próby** na poprawnych mapach. Razem mamy 160 pierwszych odpowiedzi oraz 21 powtórzeń diagnostycznych. To osiem rodzin sytuacji. Powtarzanie ich na dwóch modelach pomaga zlokalizować błąd, lecz daje małą podstawę do przewidywania wyniku w nowej dziedzinie. [Protokół S41](../experiments/topic-protocol.pl.md) · [Protokół S42](../experiments/topic-reader-protocol.pl.md)

## 3. Co daje zapis funkcyjny

| Model i polecenie | Poprawna struktura z kompletem ID | Dokładne mapy | Rodziny z obiema mapami poprawnymi | Tokeny na dokładną parę |
|---|---:|---:|---:|---:|
| Qwen, angielski | 12/16 | 6/16 | 2/8 | 1 728 |
| Qwen, funkcja | 15/16 | 9/16 | 3/8 | 1 117 |
| Gemma, angielski | 16/16 | 9/16 | 3/8 | 1 475 |
| Gemma, funkcja | 0/16 | 0/16 | 0/8 | brak dokładnej pary |

Koszt obejmuje wejście i wyjście wszystkich przypisanych prób, także nieudanych. U Qwena zapis funkcyjny skrócił pełne wejście średnio o jeden token. U Gemmy obie wersje zużyły łącznie po 2 659 tokenów wejściowych. Największa różnica dotyczyła tego, co czytelnik uznał za właściwy sposób odpowiedzi. Wszystkie 16 funkcyjnych odpowiedzi Gemmy model opakował w blok Markdown. W diagnostyce odtworzyłem ich treść i potwierdziłem identyczność skrótem SHA-256. Po zdjęciu pojedynczego ogrodzenia 15 odpowiedzi spełniało kontrakt strukturalny, siedem miało właściwe grupy, a tylko w jednej rodzinie poprawne były obie wersje. Pozostałe pięć odtwarzanych odpowiedzi pochodziło od Qwena. Zdjęcie ogrodzenia nie pomogło w żadnej. [Audyt pierwszych odpowiedzi](s41-audit.json)

Stąd dwie osobne decyzje projektowe. Jeśli host oczekuje ścisłego JSON-u, obudowa potrafi unieruchomić cały łańcuch. Jeśli host dopuszcza prezentacyjny Markdown, odzyskuje część pracy modelu, ale nadal musi sprawdzić zawartość. W kolejnym teście zapisałbym obie reguły przed startem i rozliczał każdą jako oddzielną politykę odbioru. Wynik po naprawie jest ciekawy właśnie dlatego, że można wskazać, który błąd usunęliśmy i ile błędnych decyzji pozostało.

## 4. Co odczyta kolejny agent

W S42 każdy czytelnik dostał te same dwa trafnie nazwane po polsku tematy, przypisane wiadomości i klucze T1 oraz T2. Każda rodzina zawierała pytanie o znaną intencję i pytanie o nową. Pierwszy wariant wymagał przepisania wszystkich pasujących ID. W drugim model mógł wskazać jeden klucz, a host rozwijał go do listy zapisanej w mapie. Pusta lista oznaczała nową intencję w obu wariantach. Klucz oraz pozycję poprawnej grupy zrównoważyłem w zestawie.

![Liczba rodzin poprawnie obsłużonych na osiem, osobno dla znanej prośby, nowej prośby i obu naraz, dla dwóch modeli i dwóch odpowiedzi.](../docs/figures/topic-reader.png)

| Model i wynik czytelnika | Znana intencja | Nowa intencja | Obie w tej samej rodzinie |
|---|---:|---:|---:|
| Qwen, lista ID | 0/8 | 8/8 | 0/8 |
| Qwen, klucz | 4/8 | 8/8 | 4/8 |
| Gemma, lista ID | 5/8 | 4/8 | 3/8 |
| Gemma, klucz | 7/8 | 0/8 | 0/8 |

Gemma wskazała istniejący temat dla wszystkich ośmiu nowych próśb. Na przykład transport z lotniska przypisała do jednego z tematów mapy obejmującej faktury i terminy hotelowe. Gdyby mierzyć wyłącznie odszukanie znanego celu, to właśnie ten wariant wyglądałby najlepiej. Z kolei Qwen proszony o listę ID odpowiadał pustą listą nawet na wszystkie znane prośby. Średnia trafność 50% ukryłaby regułę, którą daje się odczytać z kompletu odpowiedzi. Następna generacja powinna mieć dwie jawne możliwości, „pasuje” i „nowy temat”, oraz osobny budżet błędów dla każdej. [Odpowiedzi Qwena](s42-qwen35.jsonl) · [Odpowiedzi Gemmy](s42-gemma4.jsonl)

## 5. Kiedy mapa oszczędza tokeny

W S41 osiem odczytów pełnej historii kosztowało Qwena 1 295 tokenów wejścia i wyjścia. Te same pytania zadane z mapą kosztowały 890. Zbudowanie ośmiu użytych map kosztowało wcześniej 1 671 tokenów. Przy jednym odczycie rachunek wynosi więc **2 561 wobec 1 295**. Gdyby każdej mapy używano wielokrotnie, a koszt odczytu utrzymał się na zmierzonej średniej, łączny koszt tokenowy zrównałby się po około 4,13 odczytu na mapę. Pierwsza oszczędność przypadłaby na piąty odczyt. Wykonaliśmy po jednym. Trafność wyniosła 5/8 z mapą i 4/8 z historią, w tym odpowiednio 1/4 oraz 0/4 dla znanej intencji.

W zastosowaniu praktycznym policzyłbym budowę, aktualizacje, każde pobranie materiału źródłowego i naprawy. Oddzieliłbym tokeny wejściowe od wyjściowych, czas do użytecznej odpowiedzi od czasu budowy oraz odczyty z potwierdzonym trafieniem w cache od kosztu zimnego startu. Po zmianie faktury albo cofnięciu decyzji trzeba doliczyć unieważnienie starej mapy. Logika opłacalności może wtedy zależeć bardziej od częstotliwości aktualizacji niż od samej długości historii. LLMLingua-2 dostarcza odrębnego punktu porównania dla kompresji treści. Taki kompresor i nasza mapa powinny odpowiadać na identyczne pytania przy wspólnym budżecie. [LLMLingua-2](https://aclanthology.org/2024.findings-acl.57/)

## 6. Co może ewoluować w języku

Zacząłbym od znaczenia słowa „temat”. Ten sam e-mail można grupować według przedmiotu, intencji, decyzji lub zobowiązania. Recepcja połączy dwie prośby dotyczące pokoju, księgowość wyodrębni fakturę, a koordynator będzie śledził e-mail oczekujący na odpowiedź. Każdy z tych podziałów może być właściwy przy innym dalszym zadaniu. Dlatego kandydat `discover(thread, by=outcome)` powinien konkurować z `by=entity` i `by=decision`. Następna wiadomość rozstrzygnie, jaka szczegółowość zachowała potrzebną informację. TopicGPT daje precedens dla oddzielnego generowania tematów i przypisywania do nich dokumentów. U nas dodatkowym sprawdzianem jest zmiana pojedynczego faktu przy zachowaniu reszty rozmowy. [TopicGPT](https://aclanthology.org/2024.naacl-long.164/)

Drugim wymiarem jest zawartość pamięci. Przetestowałbym kolejno samą nazwę, nazwę z kotwicami, obiekt zawierający rezultat i stan, relację między obiektami, wreszcie uporządkowany wątek z historią zmian. Warianty pośrednie mają konkretne zastosowania. „Faktura” może wystarczyć do kierowania poczty. „Faktura → dotyczy → pobyt marcowy” umożliwia wybór dokumentu. Dopiero wpis „skorygowana 12 maja, zastępuje poprzednią” odpowiada na pytanie o obowiązującą wersję. W każdym teście sprawdzamy, czy potrzebny fakt przetrwał zapis, czy został odnaleziony i czy model użył go właściwie. Taki podział odpowiada rozróżnieniu indeksowania, wyszukiwania i odczytu w LongMemEval. [LongMemEval](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html)

Trzeci wymiar to zapis identycznej treści. Zachowałbym zwykłe zdanie, nazwany operator i zapis kompaktowy, a między nimi wariant nazwany z jednym przykładem oraz skrót ze słownikiem. Każdy musi kodować ten sam zakres, źródło, regułę wyniku i prawo do wstrzymania decyzji. Następnie zamieniamy tylko jedną rzecz, na przykład odpowiedź „nowy temat” z pustej tablicy na jawny wariant wyniku. Jeśli zmiana poprawi Gemmę, powtarzamy próbę na nowym zestawie, sprawdzając równocześnie, czy nadal rozpoznaje znane prośby. Badania nad intencjami spoza katalogu uzasadniają osobne mierzenie obu przypadków. [CLINC150](https://aclanthology.org/D19-1131/)

## 7. Jak zwiększać złożoność i rozdzielać pracę

Scenariusz może powtarzać ten sam przebieg. Użytkownik wprowadza dwa cele, dopowiada fakt, koryguje wcześniejszą decyzję, po przerwie wraca do jednego tematu i zleca działanie zależne od aktualnego stanu. Na pierwszym poziomie wystarczy odnaleźć jedną wiadomość. Na drugim trzeba połączyć dwie kotwice. Na trzecim wybrać aktualną wersję mimo starszego, bardziej podobnego sformułowania. Na czwartym czytelnik dostaje dwie sprzeczne relacje i ma wskazać brakujący dowód. Osobno zmieniamy długość tekstu, odległość kotwic, ich pozycję i liczbę zależnych kroków. Pozycja istotnego fragmentu jest znanym źródłem różnic w zadaniach długiego kontekstu. [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)

Przy wyszukiwaniu potrzebne są trzy porównania. Pierwszy czytelnik ma cały tekst. Drugi czyta mapę i może otworzyć wskazany fragment. Trzeci przed decyzją wyszukuje fragmenty bez mapy. W każdym zapisujemy, czy właściwy fragment rzeczywiście dotarł do czytelnika i ile kosztowało jego znalezienie. Przy delegowaniu zamieniamy producenta i odbiorcę mapy między rodzinami modeli. Dopiero potem warto dodać niezależnego weryfikatora albo równoległych badaczy. Można dopuścić do sześciu agentów i zakończyć wcześniej, jeśli każdy kolejny dostaje te same dane i powtarza ten sam błąd. Host przechowuje źródła i rozwiązuje jawne odsyłacze. Nową interpretację metapromptu otrzymuje dopiero nowy epizod.

## 8. Jak działałoby zewnętrzne uczenie

Najbliższy znaczeniowo zapis to `learn(policy, feedback=downstream_result)`. Polityka wybiera instrukcję, reprezentację, sposób odczytu i ewentualne pobranie dowodu. Przed decyzją zna model, język, rozmiar historii i oczekiwany typ zadania. Po decyzji poznaje wynik, koszt oraz miejsce pierwszego błędu. Wagi uczestniczących modeli pozostają zamrożone. Przy pojedynczym wyborze polityki wystarczy porównywanie wariantów lub bandyta kontekstowy. Sekwencyjne uczenie ze wzmocnieniem nabiera sensu wtedy, gdy decyzja o pobraniu źródła zmienia kolejne dostępne obserwacje, a nagroda przychodzi po kilku krokach. MIPRO jest dobrym porównaniem dla optymalizacji instrukcji i przykładów w programach wieloetapowych. [MIPRO](https://aclanthology.org/2024.emnlp-main.525/)

Generację oceniałbym najpierw przez poprawność całej pary, osobno przez fałszywe przypisania nowych próśb i przeoczenia już znanych. Dopiero wśród kandydatów spełniających wcześniej ustalone minima wybierałbym niższy koszt na poprawną parę. W zbiorze rozwojowym można zmieniać zakres operatora, przykład, reprezentację lub kolejność pobrania. Po każdej zmianie zapisujemy rodzica, dokładny prompt, dostępną informację oraz wynik. Osobne rodziny historii służą do potwierdzenia zamrożonego wyboru. Przy rzeczywistych wieloznacznych wątkach dwóch niezależnych recenzentów powinno najpierw ustalić dopuszczalne interpretacje. Badania nad miarami spójności tematów pokazują, dlaczego zastępowanie takiej oceny jednym automatycznym wskaźnikiem wymaga walidacji. [Hoyle i współautorzy](https://papers.neurips.cc/paper_files/paper/2021/hash/0f83556a305d789b1d71815e8ea4f4b0-Abstract.html)

## 9. Którą gałąź otworzyć teraz

Na S43 proponuję 24 nowe rodziny, dla każdej para znana–nowa, dwa modele i dwie postacie odpowiedzi. To **192 pierwsze próby**. Obie wersje mają tę samą poprawną mapę i zwracają klucz przy dopasowaniu. Zmieniamy wyłącznie sposób sygnalizowania nowości, porównując pustą listę z jawnym kodem `NEW`. Rodziny dobieramy tak, żeby nowe tematy dzieliły słownictwo ze starymi, a znane dawały się wyrazić odmienną parafrazą. Przed startem zapisujemy ekonomicznie uzasadniony limit obu rodzajów pomyłek. Jeśli jawna nowość pomoże, powtarzamy wynik na odłożonych rodzinach, potem podmieniamy mapę ręczną na wygenerowaną i mierzymy cały łańcuch.

Jeśli wynik zatrzyma się już na poprawnej mapie, kolejną generację kierujemy na odczyt i przykłady graniczne. Jeśli poprawna mapa działa, ale wygenerowana zawodzi, wracamy do odkrywania i kotwic. Jeśli obie działają, a pełna rozmowa wciąż jest tańsza, mierzymy ponowne użycie przy rzeczywistej liczbie pytań. Dopiero potwierdzenie wszystkich trzech warunków uzasadniłoby dodanie pośrednika w produkcie. Najbardziej obiecująca postać tego języka to dziś taka, w której potrafimy ustalić, **jaka informacja przetrwała skrót, kto umie ją odczytać i przy którym użyciu zwraca się koszt jej zapisania**.

Przy rozbudowie macierzy zachowałbym identyfikator semantycznego przypadku we wszystkich tłumaczeniach i wariantach zapisu. Najpierw porównujemy polskie pytanie z polską mapą, później zmianę języka samej mapy, następnie zmianę języka pytania. Dzięki temu błąd tłumaczenia przestaje udawać błąd składni. Osobną gałąź otwierają wypowiedzi wielointencyjne. „Przesuń pobyt i wystaw fakturę” uzasadnia dwie kotwice dla jednej wiadomości. Wymaga zbioru dopuszczalnych przypisań i nowego klucza oceny. Dzisiejsza reguła dokładnie jednego przydziału karałaby poprawną interpretację.

Przy rosnącej liczbie parametrów pełną macierz traktowałbym jako rejestr możliwych porównań. Do wykonania wybieramy z niej pary odpowiadające na jedno pytanie przyczynowe oraz małe skrzyżowania tam, gdzie oczekujemy interakcji, na przykład model × forma odpowiedzi. Każdy punkt na wykresie dostaje liczebność, typ zadania, koszt i wersję czytelnika. Przedział niepewności wyznaczamy na poziomie rodzin. Połączenie punktów oznacza wówczas porównanie dwóch wariantów na tych samych historiach. Dzięki temu różnica trudności zbioru nie wygląda jak postęp między generacjami.

### Odtworzenie

Z katalogu głównego repozytorium polecenia `python experiments/topic_trial.py` i `python experiments/topic_reader.py` przeliczają wyniki bez modelu. Wykres odtwarza `uv run --no-project --with matplotlib==3.10.8 python experiments/plot_topics.py`. Nowe przebiegi obu skryptów przyjmują `--collect KATALOG_GGUF --directory PUSTY_KATALOG` w środowisku [dużych modeli lokalnych](../experiments/organic-reproduction.md). Oryginały zachowują pierwszą odpowiedź strukturalną lub null, skrót tekstu i liczniki. [Odkrywanie i odczyt](../experiments/topic_trial.py) · [Poprawne mapy i drugi czytelnik](../experiments/topic_reader.py) · [Diagnostyka](../experiments/topic_audit.py)
