# Projekt 2 — Kamień milowy 2 (laboratorium 7)

**Programowanie V: Studio jakości i wizualizacji danych**

## Zakres etapu

- 4 wykresy: histogram, punktowy (scatter), pudełkowy (box) i słupkowy (bar).
- Walidacja typów kolumn, tytuły i opisy osi.
- Wykresy danych **przed i po** czyszczeniu (8 podstawowych PNG + 2 dodatkowe wykresy scatter z przybliżoną osią X).
- Funkcja `make_figure(df, kind, x, y=None, title=None)` zwracająca `matplotlib.figure.Figure` — nadaje się do wykorzystania w GUI z Tkinter w kolejnych etapach.
- Korelacja Pearsona z kontrolą poprawności danych oraz ostrożną interpretacją.
- Podstawowy pipeline czyszczenia z poprzedniego etapu: pełne duplikaty, imputacja medianą / modą, opcjonalna reguła zakresu i oznaczanie outlierów metodą IQR. Dane surowe pozostają bez zmian.
- Raport działań i profil danych w plikach wynikowych.

**Uwaga:** `data/demo_housing.csv` to **syntetyczne dane demonstracyjne**, a NIE referencyjny California Housing udostępniony przez prowadzącą. Przed oddaniem najlepiej uruchomić na właściwym CSV.

## Instalacja i uruchomienie

Wymagany Python 3.10+.

```bash
python -m pip install -r requirements.txt
python generate_demo.py
python analysis.py
```

Dodatkowy wykres punktowy z czytelną osią X jest generowany domyślnie z prawą granicą 15. Można ją zmienić, np. `python analysis.py --scatter-xmax 12`. Jest to tylko zbliżenie widoku: **rekordy odstające nie są usuwane i pozostają uwzględnione w korelacji**. Na wykresie podana jest liczba punktów znajdujących się poza prawą krawędzią.

Pliki powstaną w `outputs/`. Aby uruchomić na własnym zbiorze:

```bash
python analysis.py --csv "sciezka/do/pliku.csv" --x MedInc --y MedHouseVal --category Region
```

Nazwy kolumn trzeba dostosować do własnego CSV. Kolumny `x` i `y` muszą być liczbowe, `category` powinna mieć nie więcej niż 25 kategorii. Opcjonalne sprawdzenie zakresu (wartości poza przedziałem najpierw są zamieniane na NaN, potem imputowane):

```bash
python analysis.py --csv data/demo_housing.csv --x MedInc --y MedHouseVal --category Region --range-column HouseAge --min 1 --max 52
```

## Wyniki

- `histogram_przed.png`, `histogram_po.png`
- `scatter_przed.png`, `scatter_po.png` (pełne zakresy)
- `scatter_zoom_przed.png`, `scatter_zoom_po.png` (zbliżenie X, bez zmian w danych)
- `box_przed.png`, `box_po.png`
- `bar_przed.png`, `bar_po.png`
- `cleaned.csv`, `profil_przed.csv`, `profil_po.csv`, `raport.json`

## Testy

```bash
python -m unittest discover -s tests -v
```

## Interpretacja korelacji

W `outputs/raport.json` znajdują się współczynniki Pearsona dla `MedInc` i `MedHouseVal` przed i po czyszczeniu. Znak mówi o kierunku współzmienności, a wartość bezwzględna o sile **liniowego** związku. Obserwacje odstające mogą istotnie wpływać na współczynnik. Nawet silna korelacja **nie oznacza**, że zmiana jednej cechy powoduje zmianę drugiej. Usuwanie duplikatów i imputacja może zmieniać korelację. W tej wersji IQR jedynie **oznacza** outliery, bez automatycznego usuwania.

## Ograniczenia

- Ten etap nie obejmuje jeszcze Tkinter ani eksportu PDF/SVG — zgodnie z harmonogramem będą realizowane podczas laboratoriów 8–9.
- Automatyczna imputacja stosuje medianę do kolumn liczbowych i modę do pozostałych. Reguły dziedzinowe należy dobierać świadomie dla realnego zbioru.
- Plik CSV powinien zawierać nagłówek. Wczytywanie wykrywa separator automatycznie (m.in. `,`, `;`).
- Wykres słupkowy przedstawia liczebności kategorii, a nie średnie wartości.
- Nie stosuje się automatycznego usuwania outlierów; znacznik ma nazwę `<kolumna>_odstajaca_IQR`.

## Struktura

`analysis.py` — logika, funkcja generująca wykresy i CLI. `generate_demo.py` — generator danych. `tests/` — testy. `data/` — plik przykładowy. `outputs/` — wyniki do pokazania.

## Źródła i narzędzia

- Instrukcja projektowa „Programowanie V — Projekt 2”, wersja 5.10.2026, szczególnie harmonogram laboratorium 7.
- Dokumentacja pandas: https://pandas.pydata.org/docs/
- Matplotlib: https://matplotlib.org/stable/
- Seaborn: https://seaborn.pydata.org/

## Dziennik pracy

- 2026-11-16: przygotowano samodzielny skrypt lab. 7, cztery typy wykresów, zestaw przed/po, korelację, przykładowy CSV, testy i README.
- 2026-11-22: rozszerzono walidację wykresów, podpisy i testy (14 przypadków); dodano raport Lab. 7.

## Odtworzenie wyników oddawanych na Lab. 7

```bash
python analysis.py --csv data/demo_housing.csv --range-column HouseAge --min 1 --max 52
python -m unittest discover -s tests -v
```

Wyniki opisano w `RAPORT_LAB7.md`, a zapis testów znajduje się w `TESTY_LAB7.txt`. Dla innego CSV wybierz odpowiednie kolumny i reguły; np. jeśli nie ma Region, wybierz kolumnę o maksymalnie 25 różnych wartościach (może być dyskretną kolumną liczbową).

## Kamien milowy 3 - Laboratorium 8

Dodano interfejs graficzny w Tkinter/ttk (gui.py).

Funkcjonalnosci:
- wczytywanie plikow CSV z przecinkiem lub srednikiem,
- kontrolowana obsluga bledow odczytu,
- podglad pierwszych 200 rekordow,
- profil kolumn: typy, braki, procent brakow i unikalne wartosci,
- wyswietlanie liczby rekordow, kolumn i duplikatow,
- wybor kolumn i rodzaju wykresu,
- walidacja wyboru kolumn liczbowych,
- usuwanie pelnych duplikatow,
- uzupelnianie brakow,
- przywracanie danych surowych,
- przechowywanie stanu w obiekcie DataSession.

Uruchomienie:
    python -m pip install -r requirements.txt
    python gui.py

Testy:
    python -m unittest discover -s tests -v

GUI wykorzystuje logike z analysis.py.
Wizualizacja wykresow w oknie i eksport przez GUI
sa przewidziane na laboratorium 9.

Dane demo_housing.csv sa syntetyczne, a nie
oficjalnym zbiorem przekazanym przez prowadzaca.

Przy przygotowaniu kodu wykorzystano ChatGPT (OpenAI).
