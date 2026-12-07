# Krótka prezentacja — Projekt 2

**Czas orientacyjny:** 3–5 minut. Wskazówki do omówienia podczas demonstracji.

1. **Problem i cel** — „Aplikacja pokazuje nie tylko wyczyszczony CSV, ale również profil danych i ślad zmian.”
2. **Architektura** — `analysis.py` zawiera logikę w `DataSession`; `gui.py` obsługuje interfejs. `raw` jest kopią niezmienionych danych, `current` jest modyfikowane, `audit_log` zapisuje działania.
3. **Wczytywanie i profil** — pokaż `data/demo_housing.csv`, rozmiar, braki, duplikaty oraz statystyki. Zademonstruj wczytanie pliku z separatorem średnik.
4. **Czyszczenie i decyzje** — usuń duplikaty, uzupełnij braki wybraną strategią, pokaż reset; dla zakresu pokaż, że to użytkownik wybiera granice i reakcję. IQR jedynie oznacza punkty; odstające obserwacje nie muszą być błędem.
5. **Wykresy i korelacja** — wybierz histogram, scatter, box i bar; dla scatter wybierz kolumny `MedInc` i `MedHouseVal` i omów, że słaba dodatnia korelacja w danych demonstracyjnych nie dowodzi przyczynowości.
6. **Eksport i testy** — pokaż osadzony wykres, eksport do PNG/PDF/SVG, CSV i JSON; uruchom `python -m unittest discover -s tests -v`.

## Pytania prowadzącej — odpowiedzi

- **Dlaczego oddzielasz dane surowe i aktualne?** Aby reset działał i aby można było porównać stan przed i po bez ponownego odczytu.
- **Na czym polega IQR?** Oblicza kwartyle Q1 i Q3 oraz IQR=Q3−Q1; wartości poza `Q1−1.5·IQR` i `Q3+1.5·IQR` są oznaczane jako odstające.
- **Dlaczego nie usuwasz automatycznie outlierów?** Mogą być prawidłowymi, ważnymi obserwacjami; decyzję musi uzasadnić analityk.
- **Jak walidujesz wykresy?** Sprawdzam typy numeryczne, istnienie kolumn, zmienność i ograniczenie liczby kategorii.
- **Skąd bierze się r Pearsona?** Ze współzmienności kompletnych par liczbowych; nie dowodzi związku przyczynowego.
- **Jak osadzasz wykres w Tkinter?** `make_figure` zwraca `Figure`, a `FigureCanvasTkAgg` pokazuje ją w zakładce GUI. Przed następnym rysunkiem usuwany jest poprzedni canvas.

**Przed obroną:** wpisz dane autora w README. Zaznacz, że dostarczony CSV jest syntetyczny, a nie oficjalnym zbiorem prowadzącej. Bądź gotów zmienić jedną regułę, np. granice zakresu lub strategię braków.
