# S30 · Dobór formy w kolejnych pokoleniach

Zapis przed pierwszą obserwacją, 10 grudnia 2026, 13:31 UTC. Pytamy, które elementy języka warto skrócić, a które rozpisać, żeby mały model potrafił samodzielnie przejść od wejściowego ID do dowodu. Jedna osoba projektuje kolejne pokolenia, a zmiany wybiera na podstawie mierzalnych błędów poprzedników. Uczymy się polityki doboru instrukcji przy stałych wagach modeli.

## Jednostka eksperymentu

Jedna sesja otrzymuje reguły dokładnie raz. Kolejne przyrosty kontekstu zawierają wyłącznie rezultat odczytu i znaczniki ról. Na początku kolejnej sesji stan modelu jest resetowany. Budżet to osiem odczytów, dziesięć tur oraz 80 wygenerowanych tokenów na akcję. Niepoprawny komunikat kończy próbę. Każdy odczyt musi wskazywać ID ujawnione wcześniej. Oba źródła mają podpis. L0 mówi, któremu ufać. Każda para światów różni się wyłącznie końcową liczbą błędów, 0 lub 1. Warunek pełnego sukcesu to dokładna, uporządkowana lista wymaganych odczytów oraz końcowe ID i właściwy werdykt.

## Wybór i kontrola

- G0 zachowuje angielski scenariusz S29 jako punkt odniesienia. G1 osobno zmienia regułę, format komunikacji i widok obserwacji. Kolejne pokolenia mogą wydłużać, upraszczać, łączyć lub porzucać elementy. Linia pochodzenia i konkretny rodzic pozostają widoczni.
- Zestaw rozwojowy używa światów o ziarnach 11 i 23. Ziarna 47, 59, 71 i 83 odkładamy do jednorazowego porównania zamrożonych finalistów z angielskim punktem odniesienia. Głębokości rozwojowe to 1 i 4. Na odłożonych przypadkach dodajemy 2 i 8, żeby sprawdzić przeniesienie na inną długość. Obydwa końce pary są zawsze uwzględniane.
- Pierwszeństwo ma liczba par, w których **oba** zakończenia są poprawne. Dalej liczą się liczba dokładnych epizodów i łączny koszt natywnych tokenów wejścia i wyjścia podzielony przez liczbę dokładnych epizodów. Przy zerze sukcesów koszt na sukces jest nieokreślony. Do diagnozy zachowujemy pierwszy poprawny odczyt, długość poprawnego prefiksu i przyczynę zatrzymania. Słaby wynik może uzasadnić rozwinięcie tekstu.
- Sprawdzamy przynajmniej dwie lokalne rodziny z dostępnymi wagami. Profil obejmuje model, kwantyzację, bibliotekę, szablon i zachłanne dekodowanie. Wyniki porównujemy parami w obrębie profilu. Natywny szablon Gemmy dołącza instrukcję systemową do początku pierwszej wypowiedzi użytkownika. Qwen ma odrębną rolę systemową.
- Za próbą na żywo stoi uczestnik generujący własne akcje. Reguła wzorcowa służy wyłącznie do sprawdzenia reżysera i oceny. Nie dokończymy za uczestnika przerwanej ścieżki. Liczbę epizodów i ukończone komórki raportujemy jawnie.

## Polityka po wstępnym rozpoznaniu

Zapis o 13:39 UTC, przed automatycznym wyszukiwaniem. Dla każdej rodziny wykonamy sześć pokoleń po trzy nowe formy. Dziecko dostaje osiem epizodów rozwojowych. Pierwsze dziecko zmienia parametr związany z najczęstszym błędem lidera. Drugie eksploruje parametr innego rodzica z górnej połowy rankingu. Trzecie próbuje skrzyżować dwa zapisy. Gdy skrzyżowanie odtwarza istniejący zapis, szukamy nowej mutacji. Własności mogą się zmieniać w obu kierunkach, łącznie z mieszaniem prozy i symboli w poszczególnych zdaniach reguły.

Każda oś zaczyna z Beta(1,1). Próbkowanie Thompsona nadaje pierwszeństwo osi wśród aktualnie dostępnych. Po bloku aktualizujemy jej licznik wygranych lub przegranych wobec rodzica według kryterium par, epizodów i kosztu. Remis pozostawia liczniki bez zmiany. Poprawny prefiks rozstrzyga dodatkowo wybór rodzica przy identycznej ocenie. Rejestrujemy każdą propozycję przed wygenerowaniem odpowiedzi. Wynik jednej rodziny pozostaje niewidoczny dla selektora drugiej.

Do transferu trafią angielski punkt odniesienia, numerowane kroki oraz lider rozwojowy każdej rodziny. Powtarzające się konfiguracje scalamy. Wszystkie zamrożone teksty przejdą przez oba profile i te same nowe zadania. To umożliwi sprawdzenie, czy wyspecjalizowany zapis pomaga również drugiej rodzinie.

## S34 · Przeniesienie zamrożonych instrukcji na większe modele

Po zamrożeniu czterech wariantów S30 ustalamy dodatkowy test na lokalnych Qwen3.5-4B Q4_K_M i Gemma 4 E2B Q4_K_M. Każdy dostaje dokładnie te same cztery konfiguracje i 32 przypadki, bez nowego doboru tekstu. To 256 pierwszych prób. Uruchomimy modele kolejno z oficjalnym wydaniem llama-cpp-python 0.3.38 Vulkan oraz natywnymi szablonami z wyłączonym trybem rozumowania. W raporcie przechowujemy publiczne akcje i oznaczenia odrzuconych wypowiedzi. Różnice względem S30 obejmują rodzinę wydania, skalę, kwantyzację i silnik. Do przypisania różnicy konkretnie liczbie parametrów potrzebny byłby osobny kontrolowany pomiar.
