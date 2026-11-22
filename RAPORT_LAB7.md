# Projekt 2 — raport z laboratorium 7

## Dane i metoda
Zbiór demonstracyjny `data/demo_housing.csv` (syntetyczny, wygenerowany ze stałym ziarnem 2026; nie jest oficjalnym zbiorem prowadzącej). Porównano dane surowe i oczyszczone. Polecenie odtwarzające wyniki:

```bash
python analysis.py --csv data/demo_housing.csv --range-column HouseAge --min 1 --max 52
```

| Wskaźnik | Przed | Po |
|---|---:|---:|
| Rekordy | 223 | 220 |
| Brakujące komórki | 8 | 0 |
| Kompletne pary MedInc i MedHouseVal | 217 | 220 |
| Korelacja Pearsona | 0,1972 | 0,1924 |

Usunięto 3 pełne duplikaty. Dla demonstracyjnej kolumny HouseAge jawnie przyjęto zakres 1–52: jedna wartość 300 została zamieniona na brak i uzupełniona medianą. Pozostałe braki liczbowe uzupełniono medianą, tekstowe modą. Oznaczono 9 obserwacji odstających MedInc metodą IQR (1,5 × IQR), bez ich usuwania. Reguły należy dostosować do rzeczywistego zbioru.

## Wykresy i wnioski

| Typ | Pliki w outputs/ | Wniosek |
|---|---|---|
| Histogram | histogram_przed.png, histogram_po.png | Rozkład MedInc jest prawostronny; maksimum 95 rozciąga zakres. Mediana zmienia się z 3,49 na 3,48. |
| Punktowy | scatter_przed.png, scatter_po.png | Większość punktów ma niewielkie MedInc; jeden punkt przy 95 jest odległy od reszty. |
| Pudełkowy | box_przed.png, box_po.png | Środkowe 50% MedInc pozostaje w zbliżonym zakresie: przed 2,49–4,59, po 2,495–4,575. |
| Słupkowy | bar_przed.png, bar_po.png | Liczebności regionów: East 62→62, West 58→57, North 54→54, South 47→47, brak 2→0. |

Dodatkowe wykresy `scatter_zoom_przed.png` i `scatter_zoom_po.png` pokazują obszar do X=15. Jeden punkt pozostaje poza widokiem; nie jest usuwany z danych ani z obliczeń.

## Korelacja
Współczynnik Pearsona wskazuje słabą dodatnią zależność liniową na pełnych danych. Zmiana z 0,1972 do 0,1924 jest niewielka. Odległy punkt przy MedInc=95 może wpływać na wynik; zbliżenia nie wolno traktować jako nowej próby do obliczenia korelacji. Korelacja nie dowodzi przyczynowości. Dane syntetyczne nie pozwalają na wnioskowanie o rzeczywistym rynku nieruchomości.

## Walidacja i testy
`make_figure(df, kind, x, y=None, title=None, x_max=None)` zwraca Figure. Sprawdza obecność kolumn, typ liczbowy i zmienność dla wykresów liczbowych, kompletne pary dla scatter oraz liczbę kategorii dla bar. Testy: 14/14 na środowisku przygotowującym paczkę; zob. TESTY_LAB7.txt. Ostrzeżenie o parametrze vert pochodzi z biblioteki Seaborn, nie oznacza niepowodzenia testu.

Źródła i informacja o wykorzystaniu AI: README.md.
