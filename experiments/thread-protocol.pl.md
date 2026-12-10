# S35 · Dwa wątki i jedno rozliczenie

Zapis przed próbą, 13:55 UTC. S30 sprawdzał jeden łańcuch. Tutaj aktor dostaje dwie kotwice A i B i sam ustala kolejność pracy. Po odczycie widzi dwa podpisane wiersze z różnymi krawędziami. L0 wskazuje zaufane źródło. Aktor ma znaleźć oba końce, przypisać liczbę błędów do odpowiedniego ID i podać sumę. Dowolny poprawny przeplot wątków jest dopuszczalny.

Krzyżujemy zapis **przejścia** (zdanie lub pętla) z zapisem **zakończenia** (zdanie lub wyrażenie). To cztery metaprompty, w tym dwie formy pośrednie. Każdy może dostać dodatkową pamięć hosta: jawny wykaz wykonanych odczytów i dotychczas ujawnionych wartości końcowych ze wszystkich źródeł. Wykaz nie wskazuje zaufanego wiersza ani tego, czy wątek jest rozwiązany. Ostatni rekord i pełna historia sesji są dostępne w obu wariantach. Każdy token powtórzonego wykazu wlicza się do kosztu.

Dwa światy (ziarna 151 i 157), dwa warianty liczb końcowych, dwa wybory zaufanego źródła i głębokości 1 lub 4 **na wątek** dają 16 przypadków na konfigurację. To odpowiednio 2 lub 8 wymaganych odczytów łącznie. Osiem konfiguracji razy 16 przypadków na każdym z czterech lokalnych profili daje 512 pierwszych prób. Brak planisty wykonującego zadanie za aktora. Budżet to 8 odczytów, 10 tur, 80 tokenów na akcję. Metaprompt występuje wyłącznie w otwarciu.

Podstawowy sukces wymaga wszystkich właściwych odczytów bez nadmiarowych, poprawnych dwóch końcowych ID, obu liczb i sumy. Osobno oceniamy dotarcie do obu końców, treść wyniku i poprawność obu wariantów po przełączeniu źródła. Porównania wykonujemy w obrębie tego samego modelu, przypadków i trybu pamięci. Wyniki wyboru formy na tych światach mają status rozwojowy.
