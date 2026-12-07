# Projekt 2 — Studio jakości i wizualizacji danych

Programowanie V · Laboratoria 6–9 · wersja końcowa

## Cel

Aplikacja Python 3 + Tkinter/ttk prowadzi od wczytania dowolnego poprawnego CSV przez ocenę jakości i świadome czyszczenie aż do wykresu w oknie oraz eksportu. Dane surowe i bieżące są przechowywane oddzielnie. Dostarczona próbka `data/demo_housing.csv` jest **syntetyczna** i nie jest oficjalnym California Housing od prowadzącej.

## Uruchomienie

Wymagany Python 3.10+ z Tkinter oraz zainstalowanymi pakietami z `requirements.txt`.

```powershell
python -m pip install -r requirements.txt
python gui.py
```

Aplikacja automatycznie otwiera do demonstracji `data/demo_housing.csv`, jeśli plik istnieje. Kliknij **Wczytaj CSV**, aby przeanalizować inny plik. Działanie nie wymaga wcześniejszego uruchomienia `analysis.py`.

Przykładowa analiza wsadowa, generująca wykresy i pliki wynikowe:

```powershell
python analysis.py --csv data/demo_housing.csv --range-column HouseAge --min 1 --max 52
```

## Obsługa GUI — krok po kroku

1. **Wczytaj CSV** — obsługiwane są separatory przecinek i średnik. Niepoprawny plik wywołuje komunikat, a obecna sesja jest zachowywana.
2. **Podgląd CSV** — pierwsze 300 wierszy w przewijanej tabeli; poniżej podsumowanie liczby rekordów, kolumn, braków i duplikatów.
3. **Profil przed / po** — typ, liczba i procent braków, unikalność oraz średnia, mediana, odchylenie standardowe, minimum i maksimum dla kolumn liczbowych.
4. **Czyszczenie** — usuń pełne duplikaty albo wybierz kolumnę i strategię braków: `median`, `mean`, `mode`, `drop` (usunięcie tylko wierszy z brakiem w wybranej kolumnie).
5. **Reguła zakresu** — wybierz kolumnę liczbową, dolną i górną granicę oraz `nan` (oznacz niepoprawne jako braki) lub `clip` (przytnij do granicy). Przed modyfikacją należy podjąć decyzję w GUI.
6. **Outliery IQR** — wybierz kolumnę i dodatni mnożnik (domyślnie 1,5), najpierw policz odstające; przycisk „Oznacz odstające” dopisuje kolumnę logiczną. Odstające **nie są automatycznie usuwane**.
7. **Reset danych** — wraca do surowego pliku bez ponownego uruchamiania programu. Dziennik dokumentuje operację.
8. **Wizualizacja** — wybierz histogram / scatter / box / bar, kolumnę X, a dla scatter także Y, oraz dane surowe lub aktualne. Kliknij **Pokaż wykres**. Poprzedni wykres jest usuwany z canvas.
9. **Korelacja** — dla dwóch różnych kolumn liczbowych po wybraniu `scatter` przycisk **Korelacja** liczy r Pearsona z kompletnych par. Korelacja nie oznacza przyczynowości.
10. **Eksport** — zapisz oczyszczony CSV, dziennik i profil w JSON, a widoczny wykres do PNG, PDF lub SVG. Eksportuj wykres po jego wygenerowaniu.

**Przyjęte świadome decyzje:** brakujące wartości liczbowe można imputować średnią/medianą, tekstowe modą lub usuwać wiersze z brakami w wskazanej kolumnie; wartości poza zakresem są obsługiwane tylko na polecenie użytkownika; IQR domyślnie oznacza, nie usuwa. Przy przycinaniu danych należy umieć wyjaśnić przyjęte granice. Zmiany dotyczą wybranej kolumny (poza jawnym usuwaniem całych wierszy i dołączaniem flagi IQR).

## Struktura

- `gui.py` — kompletna aplikacja Tkinter/ttk, osadzony `FigureCanvasTkAgg` i eksport.
- `analysis.py` — `DataSession`, profil, log, walidacja, czyszczenie, `make_figure`, korelacja i CLI.
- `data/` — demonstracyjny CSV i 3 małe pliki testowe.
- `outputs/` — gotowe przykładowe wyniki i wykresy z analizy wsadowej.
- `tests/` — testy automatyczne.
- `RAPORT_LAB7.md` — analiza danych z etapu 2.
- `RAPORT_TESTOW_KONCOWY.md` — matryca testów i wyniki.
- `PREZENTACJA_OBRONA.md` — plan prezentacji i pytania obronne.

## Testowanie

```powershell
python -m unittest discover -s tests -v
```

Dodatkowo sprawdź ręcznie GUI według `RAPORT_TESTOW_KONCOWY.md`, w tym błędy wejściowe, GUI i zapis plików. Testy automatyczne nie zastępują ręcznej demonstracji. Starsze ostrzeżenia zgodności Seaborn/Matplotlib mogą pojawiać się przy rysowaniu boxplotu i nie oznaczają błędu testu.

## Ograniczenia

- Dostarczono **syntetyczny** CSV; przed obroną warto użyć referencyjnego pliku prowadzącej.
- Dla wykresu słupkowego ograniczono liczbę różnych kategorii do 25. Dla scatter wymagane są dwie różne, zmienne kolumny liczbowe.
- Podgląd tabeli ograniczony do 300 wierszy ze względów wydajności; przetwarzany jest cały zbiór.
- Wybranie danych do wizualizacji i późniejsza modyfikacja nie aktualizuje wcześniejszego wykresu automatycznie; trzeba ponownie kliknąć „Pokaż wykres”.
- Test GUI wymaga środowiska graficznego; bez niego jest pomijany.

## Źródła, biblioteki i AI

- Instrukcja projektowa „Programowanie V — Projekt 2”, 5.10.2026.
- pandas: https://pandas.pydata.org/docs/
- Matplotlib: https://matplotlib.org/stable/
- Seaborn: https://seaborn.pydata.org/
- Python Tkinter: https://docs.python.org/3/library/tkinter.html
- Do pomocy przy tworzeniu i testowaniu kodu oraz dokumentacji wykorzystano ChatGPT (OpenAI). Kod należy rozumieć i umieć go zmienić podczas obrony.

## Dziennik pracy

- 2026-11-16: przygotowano profilowanie, pipeline czyszczenia i wykresy.
- 2026-11-22: dodano walidacje, interpretację korelacji, raport i testy.
- 2026-12-07: domknięto GUI, eksport CSV i wykresów PNG/PDF/SVG, profil opisowy, testy i dokumentację do obrony.

Autor: uzupełnij imię i nazwisko przed oddaniem.
