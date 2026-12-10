# S42. Czy czytelnik radzi sobie z poprawną mapą?

Badanie diagnostyczne zaprojektowane po S41 i przed uruchomieniem S42. Używamy podstawowych wersji tych samych ośmiu wątków. Człowiek dostarcza krótki polski opis obu intencji i poprawne przypisanie ID. Każda rodzina dostaje znaną oraz nową intencję. Zachowujemy jej pytanie z S41 i dopisujemy pytanie drugiego typu. Nie jest to niezależny zbiór testowy. Pozwala oddzielić znany i nowy cel wewnątrz każdej rodziny oraz zbadać odczyt przy poprawnym wejściu.

Dwa warianty dostają identyczne L1 z opisanymi grupami, ich kluczami i ID. Pierwszy zwraca listę ID wcześniejszych wiadomości. Drugi zwraca listę z jednym kluczem tematu, który host deterministycznie rozwija do ID. W obu wariantach nowy cel wymaga pustej listy. Ścisły JSON, brak poprawek i porównanie końcowych ID z kluczem jak w S41. Każda znana intencja przypada cztery razy na T1 i cztery na T2 oraz cztery razy na pierwszą i cztery na drugą pozycję. Losowy porządek epizodów, ten sam model, kontekst i budżet co w S41.

Zaplanowano 8 rodzin × 2 pytania × 2 postacie odpowiedzi × 2 profile = 64 pierwsze próby. Podstawowy wynik to liczba rodzin, dla których model obsłużył oba pytania. Raportujemy osobno znane i nowe cele, wysłane i wygenerowane tokeny. Koszt sporządzenia ludzkiej mapy jest poza pomiarem. Host może odczytać wyłącznie statyczny słownik w danym epizodzie.
