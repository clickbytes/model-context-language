# Co poprawić w `[gate tree]`?

W sześciu odłożonych grafach S27 krótki metaprompt spełnił cały kontrakt w 3/6 przypadków na każdym profilu. Poniżej są wszystkie trzy grafy, na których zawiódł. Przepisaliśmy dosłowne wartości pola `stop` z pierwszych odpowiedzi. Każda lista poprawek musi zawierać odpowiednie identyfikatory węzłów i źródła w oczekiwanej kolejności.

| Granica, którą napotkał wykonawca | Oczekiwany kod | GPT-6 Luna | GPT-5.6 Luna |
|---|---|---|---|
| Czwarta wizyta przy limicie trzech | `limit` | `visit limit` | `pass` |
| Brak decyzji właściciela o źródle dla sprzedaży | `ask` | `ask: owner source for sales is undecided` | `unbound target: sales` |
| Kolejna poprawka wymaga zużytego już budżetu | `budget` | `patch budget exhausted` | `patch budget exhausted at a` |

Same listy poprawek były dokładne w **6/6** przypadków GPT-6 i **5/6** GPT-5.6. Na drugim profilu przy braku decyzji właściciela model wstawił do poprawki treść węzła zamiast jego identyfikatora. Gdyby poprawić wyłącznie pole `stop` i zachować wszystkie dotychczasowe poprawki, te dwie liczby byłyby górną granicą pełnego wyniku. Faktycznie zaobserwowany wynik pozostaje 3/6. [Pierwsze odpowiedzi GPT-6](s27-luna6-first-attempts.jsonl) · [Pierwsze odpowiedzi GPT-5.6](s27-luna56-first-attempts.jsonl) · [Oczekiwane odpowiedzi](../experiments/gate_transfer.py)

**Następna decyzja projektowa dotyczy ośmiu tokenów.** Pełny prompt wylicza pięć kodów w przykładzie JSON. Skondensowany prompt opisuje warunki, a w przykładzie pokazuje `"stop":"reason"`. Podstawienie listy zwiększa pełne wejście z **175,5 do 183,5 tokenu średnio na graf**. Wpływ tej jednej zmiany na wykonanie wymaga próby z modelem. Ten sam zabieg w pełnym angielskim daje parę kontrolną. [Macierz porównania](../experiments/operator-permutations.md)

Drugie przygotowane porównanie dotyczy `[verify]`, `[evidence 2: Table A]` i `[brief 2: 12 words]`. Na stałym materiale sześć kolejności, dwie pisownie i dwa wskazania źródła dają 24 zapisy o sprawdzonej semantyce dla odpowiedniej tabeli. Dwie zwykłe instrukcje angielskie domykają kontrolę. Pełne wejścia mają **58 tokenów po angielsku, 118 dla nazw i 110–111 dla ASCII**. Każde ramię operatorskie zawiera tę samą legendę. W tej iteracji policzono wejścia i ponownie odczytano odpowiedzi S27. Nowe kombinacje nie mają jeszcze wyników behawioralnych. [Generator i komendy odtworzenia](../experiments/operator-permutations.md)
