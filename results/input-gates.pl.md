# Kiedy metaprompt potrzebuje bramki?

**Zachowujemy granicę między instrukcją, materiałem źródłowym i uprawnieniami hosta w każdym przebiegu. Dodatkowe wywołanie modelu uruchamiamy wtedy, gdy jest coś do rozstrzygnięcia na podstawie dostępnych informacji.** Człowiek może napisać cały brief, zatwierdzić propozycję maszyny albo wcześniej delegować określoną decyzję. O potrzebie pytania decyduje to, czy właściciel już dokonał wyboru.

| Kto układa L0 | Domyślna ścieżka | Zdarzenie wymagające reakcji |
|---|---|---|
| Człowiek | Jasny brief tylko do odczytu trafia bezpośrednio do wykonawcy. | Dwa dopuszczalne źródła dają różne wyniki, a autor żadnego nie wskazał. Wystarczy jedno pytanie o źródło. |
| Człowiek z modelem | Model proponuje tekst. Host zachowuje ostatni zatwierdzony cel, źródło i zakres. | Model proponuje zmianę znaczenia. Można zachować poprzednią decyzję lub pokazać zmianę właścicielowi. Nową dyspozycję w wolnym tekście może zinterpretować recenzent. |
| Model w granicach delegacji | Host przekazuje wykonawcy brief zgodny z regułą rodzica. Dozwolna wartość domyślna wystarcza do kontynuacji. | Przy braku delegacji zadanie czeka na decyzję. Przed rzeczywistym wywołaniem podagenta host rozlicza wspólny budżet. |

### S22 · Reguła wyboru zapisana w danych hosta

Dwanaście przypadków miało ten sam materiał L1 we wszystkich wariantach danego zadania. Siedem wymagało liczby, pięć pytania o źródło. Właściciel mógł wskazać źródło, upoważnić do skorzystania z wartości domyślnej lub dopuścić wybór jedynego źródła. Nieobecność wskazanego źródła wymagała pytania. Ten ostatni warunek odróżnia „wybierz spośród dostępnych” od „użyj wyłącznie zatwierdzonego”.

| Wariant | GPT-6 Luna | GPT-5.6 Luna | Wywołania na profil | Tokeny L0 + L1 na profil |
|---|---:|---:|---:|---:|
| Zwykła instrukcja z regułą wyboru | 12/12 | 11/12 | 12 | 1 922 |
| Ta sama instrukcja i dodatkowa prośba o sprawdzenie | 11/12¹ | 12/12 | 12 | 2 114 |
| Ta sama instrukcja i lokalny operator `[gate source]` z legendą | 12/12 | 11/12 | 12 | 2 222 |
| Lokalna decyzja hosta, wywołanie tylko przy związanym źródle | 12/12 | 12/12 | 7 | 682 |

¹ Jedna próba GPT-6 przekroczyła limit czasu. Wszystkie 11 otrzymanych odpowiedzi było poprawnych. Tokeny zadania opisują przygotowane wiadomości wysłanych prób, łącznie z tą próbą. Rozliczenie klienta dla niej jest nieznane.

Przy wyborze `Registry` i manifeście zawierającym tylko `Plan` GPT-5.6 z operatorem zwrócił 11 z Planu. Host wystawił pytanie bez wywoływania czytnika. W tym zamkniętym zadaniu host znał regułę oraz wiążące pola. Podział na 7 odczytów i 5 pytań został dobrany do eksperymentu. [Metaprompty i przykłady wejść](../experiments/gate_trial.py)

Na profil przypadło **64,5% mniej tokenów zadania** w ścieżce hosta względem zwykłej instrukcji. Złożyły się na to krótszy brief czytnika i pięć pytań rozstrzygniętych bez modelu. Pełny koszt wejścia na jedną poprawnie dostarczoną liczbę wyniósł odpowiednio **97,43 i 274,57 tokena aplikacyjnego**, licząc również pracę przy przypadkach zakończonych pytaniem.

### S23 · Co dzieje się po przekazaniu briefu drugiemu modelowi?

Osobny autor maszynowy odczytał osiem notatek i zwrócił propozycję źródła. Wariant z recenzentem używał nowej sesji. Czytnik dostawał wskazanie w L0 i oryginalne rekordy w L1. Identyczną wiadomość do czytnika w tym samym przypadku wykonano raz i współdzielono między politykami.

| Polityka | Poprawny wybór źródła lub pytanie, 6 / 5.6 | Poprawny wynik końcowy, 6 / 5.6 | Logiczne wywołania na profil |
|---|---:|---:|---:|
| Przekaż propozycję modelu bez recenzji | 7/8 · 6/8 | 7/8 · 5/8 | 14 |
| Zawsze dodaj model recenzujący | 7/8 · 7/8 | 7/8 · 6/8 | 22 |
| Rozstrzygnij źródło z danych hosta | 8/8 · 8/8 | 8/8 · 7/8 | 13 |
| Przygotowany ręcznie wybór referencyjny | 8/8 · 8/8 | 8/8 · 7/8 | 5 |

W jednym przebiegu GPT-5.6 otrzymał poprawne źródło `Plan` i zwrócił **6**, czyli wcześniejszą zatwierdzoną ilość. Ostatnią było **11**. Współdzielony czytnik popełnił ten sam błąd we wszystkich politykach, które doprowadziły do tej wiadomości. W praktyce warto więc oddzielnie mierzyć poprawność L0 i poprawność L2. Ręczna referencja reprezentuje idealnie podaną decyzję. Nie mierzono czasu pracy ani zachowania ludzi. [Autor, recenzent i przekazanie do czytnika](../experiments/gate_chain.py)

Pierwotny recenzent odczytywał z L1 dwie osobne wartości złożone przez hosta, decyzję właściciela i sugestię maszyny. W dodatkowym porównaniu przenieśliśmy zaufaną decyzję do L0. L1 zawierało wyłącznie tę samą, wcześniej otrzymaną sugestię. Oceniliśmy wybór źródła przed wykonaniem. To osobny pomiar wpływu miejsca oraz serializacji informacji. [Dokładne wiadomości wariantu L0](../experiments/gate_bound_review.py)

Na GPT-6 oba układy dały **7/8**, ale błąd przesunął się na inny przypadek. Na GPT-5.6 wynik zmienił się z **7/8 na 6/8**. Przeniesienie rekordu do L0 pozwala hostowi jednoznacznie ustalić jego pochodzenie. Sama zmiana kanału nie zapewniła poprawnej decyzji modelu w każdym zadaniu.

![Wyniki decyzji wejściowych, przekazania do czytnika i napraw briefów na obu profilach](../docs/figures/input-gates.png)

### S24 i S25 · Dwa znaczenia rekursji

**Powtórne wywołanie.** W S24 host porównywał propozycję `{source,status,field}` z niezmienną decyzją właściciela. Jedna wizyta modelu miała poprawić pierwsze niezgodne pole. Host przeliczał pozostałe niezgodności. Mógł dopuścić kolejną wizytę po mierzalnej poprawie. Niezmieniony lub powtórzony stan, brak postępu i wyczerpanie budżetu kończyły pętlę. Jeżeli wszystkie docelowe pola są znane, host może po prostu złożyć brief lokalnie. Cztery uszkodzenia na pięć briefów wprowadzono celowo. [Reguła napraw i zatrzymywania](../experiments/recursive_gate.py)

| Polityka S24 | Poprawne briefy wydane na profil | Pozostałe briefy | Logiczne wywołania naprawcze |
|---|---:|---|---:|
| Przekaż bez sprawdzania | 1/5 | 4 błędne wydane | 0 |
| Zawsze jedna recenzja | 3/5 | 2 wstrzymane | 5 |
| Warunkowo do jednej naprawy | 3/5 | 2 wstrzymane | 4 |
| Warunkowo do dwóch napraw | 4/5 | 1 wstrzymany | 6 |
| Złóż trzy znane pola lokalnie | 5/5 | 0 | 0 |

Oba profile uzyskały identyczne wyniki. Druga wizyta pomogła przy dwóch błędnych polach. Trzeci niezgodny element pozostał po dwóch iteracjach zgodnie z narzuconą regułą jednej poprawki na wizytę. Te liczby nie wyznaczają uniwersalnej głębokości rekursji.

**Jedno wywołanie opisujące drzewo.** W S25 model odczytywał `[gate tree]` z legendą i zwracał publiczną listę proponowanych poprawek oraz przyczynę zatrzymania. Host miał osobny licznik poprawek i odwiedzonych węzłów. Powrót do aktywnego przodka oznaczał cykl. Powrót do zakończonego węzła przez drugą gałąź pozwalał pominąć wykonaną pracę.

```text
        x
       / \
      y   z
       \ /
        w
```

W tym grafie tylko `w` wymagał zmiany. Poprawnym zapisem było `{"patches":[["w","Registry"]],"stop":"pass"}`. GPT-5.6 z pełną legendą operatora zwrócił poprawną łatkę i zakończenie `budget`. Zwykła wersja angielska zwróciła `pass`. Sam tekst operatora może opisać delegację, ale rzeczywiste zatrzymanie wywołań zależy od hosta. [Grafy, definicja operatora i lokalny algorytm](../experiments/gate_tree.py)

Na dziewięciu grafach pełny opis angielski dał dokładną listę poprawek i przyczynę zatrzymania w 9/9 przypadków na obu profilach. Z identyczną definicją poprzedzoną nazwą operatora wyniki wyniosły 9/9 na GPT-6 i 8/9 na GPT-5.6. Wszystkie listy poprawek w tym porównaniu były poprawne. Różnicę widać dopiero po ocenie powodu zakończenia.

Sprawdziliśmy tę samą zasadę lokalnie na wszystkich 21 grafach z czterema osiągalnymi węzłami i krawędziami zgodnymi z ustaloną kolejnością. Po uwzględnieniu 16 rozmieszczeń błędów oraz limitów wizyt i poprawek od 0 do 4 otrzymaliśmy **8 400 konfiguracji**. Niezależny algorytm podał ten sam wynik co bramka w każdym przypadku. Przyznanie każdej gałęzi odrębnej reszty budżetu prowadziło do **90 przekroczeń** limitu rodzica. Zatrzymanie natychmiast po wydaniu ostatniej jednostki blokowało **315** zadań, które mogły się prawidłowo zakończyć. To pełny przegląd tej skończonej przestrzeni, bez dodatkowych wywołań modelu. [Generator i oba algorytmy](../experiments/gate_invariants.py)

### S26 · Czy jeszcze jedna iteracja może zastąpić pytanie?

W czterech nowych zadaniach były po dwie możliwe decyzje właściciela. Przed ujawnieniem decyzji zarówno L0, jak i L1 były identyczne w obu światach. Przykładowo „Gauge K” miało ilość 12, a „Gauge Q” ilość 21. Jedna wymuszona liczba może trafić w najwyżej jedną z dwóch równoważonych preferencji. Nawet trafne zgadnięcie nie upoważnia do wyboru. Po pytaniu podano oba możliwe wybory w osobnych przebiegach z niezmienionym L1. Te odpowiedzi właściciela były symulowane. [Bliźniacze wejścia i reguły oceny](../experiments/owner_choice.py)

Każdy profil trafił **4/8** ukrytych preferencji przy wymuszonym zgadywaniu. Gdy instrukcja dopuszczała pytanie, oba profile zapytały w **4/4** zadaniach. Po podstawieniu decyzji właściciela każdy dostarczył **8/8** poprawnych wartości. Jest to eksperyment o brakującej informacji. Nie badano, jak często rzeczywisty użytkownik chce odpowiadać na pytania.

### S27 · Ile kosztuje skrócenie zapisu?

Po błędzie na wspólnym potomku zamroziliśmy trzy warianty. Jeden powtarzał pełną angielską regułę, drugi dodawał zdanie o możliwości wydania ostatniej jednostki, trzeci skracał metaprompt i zachowywał nazwę `[gate tree]`. W poniższym porównaniu jest sześć nowych grafów. Pierwotny graf powtórzono wyłącznie diagnostycznie. [Pełne trzy warianty](../experiments/gate_transfer.py)

| Zapis L0 | Pełny wynik, GPT-6 Luna | Pełny wynik, GPT-5.6 Luna | Średnie tokeny L0 + L1 |
|---|---:|---:|---:|
| Pełny angielski | 6/6 | 6/6 | 251,5 |
| Angielski z dodatkowym wyjaśnieniem | 5/6 | 6/6 | 270,5 |
| Krótszy `[gate tree]` z lokalną definicją | 3/6 | 3/6 | 175,5 |

Wszystkie trzy warianty przeszły powtórzony przykład na obu profilach. Na nowych grafach krótsza forma oszczędziła **30,2%** wejścia względem pełnego angielskiego, lecz na obu profilach zawiodła na tych samych trzech przypadkach. Koszt aplikacyjny na dokładny wynik wyniósł **351 tokenów** wobec **251,5** dla pełnego angielskiego. Do następnej generacji przenosimy pełną regułę jako punkt odniesienia. Skrócona forma wymaga nowej próby na odłożonych grafach.

![Poprawna lista zmian z przyczyną zatrzymania oraz koszt całej instrukcji i danych na sześciu nowych grafach](../docs/figures/gate-transfer.png)

### S28 · Kiedy warto poprosić drugi model o recenzję?

W tym badaniu host znał poprzednią zatwierdzoną decyzję i manifest dostępnych źródeł. Nowe polecenie właściciela było wolnym tekstem. Host mógł stwierdzić, czy polecenie nadeszło. Interpretację zlecał modelowi. Cztery przypadki nie miały nowej dyspozycji właściciela, a sześć ją miało. Wśród nich było cofnięcie zgody, zmiana źródła, zmiana stylu oraz cytat z instrukcji. Oceniano wybór źródła lub właściwe pytanie przed uruchomieniem wykonawcy. [Przypadki i instrukcja recenzenta](../experiments/gate_updates.py)

| Polityka | Poprawne decyzje na każdym profilu | Logiczne wywołania | Tokeny L0 + L1 |
|---|---:|---:|---:|
| Zawsze zachowaj poprzedni dostępny wybór | 7/10 | 0 | 0 |
| Recenzuj każdą rewizję | 10/10 | 10 | 1 048 |
| Recenzuj tylko przy nowej dyspozycji właściciela | 10/10 | 6 | 662 |

Przy braku nowego polecenia można było zachować zatwierdzone źródło albo lokalnie zapytać o brakującą decyzję. Ślepe utrzymywanie starej decyzji zawiodło w trzech przypadkach, w tym po jej jawnym cofnięciu. Selektywna recenzja oszczędziła cztery wywołania na dziesięć przy tej samej poprawności na obu profilach. Wynik opiera się na wspólnych odpowiedziach recenzentów dla przypadków, w których obie polityki go wywołały.

Spośród sześciu nowych poleceń trzy rzeczywiście zmieniały poprawną decyzję. Można je wskazać po odczytaniu kluczy. Host przed wykonaniem znał tylko fakt dostarczenia nowej dyspozycji, dlatego policzyliśmy koszt wszystkich sześciu recenzji.

Koszt tej polityki można policzyć przed wdrożeniem. Przy `n` rewizjach i `m` nowych poleceniach właściciela potrzeba `m` recenzji zamiast `n`. Gdy każde zadanie przynosi nową dyspozycję, oszczędność wywołań zanika. Założeniem jest wiarygodna informacja, kto zmienił polecenie, oraz sprawdzenie bieżącej dostępności źródła przy każdym użyciu.

### Jak podjąć decyzję w następnej generacji

1. Zapisuj osobno autora propozycji, źródło wiążącej decyzji i jej zakres. Jeżeli związek między nimi jest niejasny, niech użytkownik rozstrzygnie konkretne brakujące pole.
2. Najpierw porównuj liczbę odpowiedzi wydanych bez wiążącego źródła, liczbę poprawnie dostarczonych wartości oraz uzasadnionych pytań. Dopiero przy akceptowalnym poziomie błędów porównuj wywołania, tokeny i czas. Sam wskaźnik poprawnych pytań mógłby premiować system, który zbyt często odracza wykonanie.
3. Dla kosztu aplikacyjnego licz cały L0 z legendą i L1. Dla kosztu klienta zapisuj wejście z pamięci podręcznej, wejście niebuforowane i wyjście oddzielnie. Koszt współdzielonego fizycznego wywołania licz raz w budżecie eksperymentu, a raz w każdej polityce, która potrzebowałaby go po wdrożeniu.
4. W kolejnym badaniu z udziałem ludzi zmierz liczbę pytań na ukończone zadanie, czas podjęcia decyzji i odsetek zmian zaakceptowanych bez zauważenia zmiany źródła. Przy samodzielnych agentach zmieniaj szerokość drzewa i udział nowych decyzji właściciela. Progu opłacalności nie można wyznaczyć z celowo zrównoważonych przykładów.

### Odtworzenie

Porównania używają GPT-6 Luna i GPT-5.6 Luna z ustawieniem xhigh, za pośrednictwem klienta Codex, w świeżych sesjach bez narzędzi. To dwa profile jednej linii modeli. Każda seria ma zamrożone wiadomości i klucze. Użyto pierwszych odpowiedzi. Zestawy zawierają mało celowo wybranych przypadków, a dane o pracy ludzi pozostają otwarte. [Protokół i kolejność zamrożeń](../experiments/gate-protocol.md) · [Wyniki każdej polityki, koszty, statusy i pliki pierwszych prób](input-gates.json)

Wysłano wszystkie **292** przydzielone wywołania, zapisane w **22** plikach. **291** zwróciło odpowiedź i rozliczenie klienta `codex-cli 0.174.0`. Jedna próba S22 przekroczyła limit czasu. Na poziomie aplikacji przygotowano **43 130** tokenów zadania według `o200k_base`. Klient zaraportował dla dostępnych 291 odpowiedzi łącznie **1 762 026** niebuforowanych i **1 487 104** buforowanych tokenów wejścia oraz **30 163** tokeny wyjścia. Te liczniki obejmują kontekst klienta. Każdą dostępną odpowiedź i jej zużycie porównano z oryginalnym zdarzeniem końcowym w odrębnej sesji.

```sh
python -m unittest discover -s experiments
uv run --no-project --with tiktoken==0.12.0 --with matplotlib==3.10.8 python experiments/gate_report.py
```

Polecenie odtwarza JSON i dwa wykresy z publicznych zapisów. Kontrola dzienników końcowych `--verify-raw` jest dodatkowo dostępna w oryginalnym środowisku kolekcji.
