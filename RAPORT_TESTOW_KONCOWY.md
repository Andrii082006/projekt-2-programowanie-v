# Raport testów — wersja końcowa

## Testy automatyczne

Polecenie: `python -m unittest discover -s tests -v`.

W sprawdzonym środowisku testowym 7 grudnia 2026 wykonano **18 testów — OK**, obejmujących profilowanie, duplikaty, imputację, zakres, reset, IQR i cztery wykresy, błędne kolumny, korelację, zapis/ponowny odczyt CSV, eksport PNG/PDF/SVG oraz podstawowy test GUI. Sprawdzenie GUI przeprowadzono w wirtualnym środowisku graficznym Xvfb; lokalną demonstrację na komputerze z Windows należy wykonać osobno.

## Ręczna macierz testów (do przejścia przed oddaniem)

| Przypadek | Plik / czynność | Oczekiwany efekt |
|---|---|---|
| Przecinek + braki tekstowe/liczbowe | `data/testowe/przecinek_braki_duplikaty.csv` | 5 wierszy, 2 kolumny; braki wykazane w profilu; imputacja / usunięcie po wyborze strategii |
| Pełne duplikaty | jw., „Usuń duplikaty” | 1 usunięty rekord, 4 pozostałe |
| Średnik | `data/testowe/srednik_zakres.csv` | 3 kolumny i 4 wiersze po wczytaniu |
| Wartość poza zakresem | jw., reguła `wiek` 0–120 | 1 podejrzany rekord; modyfikacja dopiero po wciśnięciu „Zastosuj zakres” |
| IQR | `data/testowe/outliery.csv` | raport ilości obserwacji odstających; nieusuwanie bez decyzji |
| Błędne dane wejściowe | wybierz plik nie-CSV / pusty | komunikat, program nie kończy pracy |
| Zmienna nieliczbowa w histogramie | wybierz kategorię | brak możliwości wyboru niedozwolonej kolumny lub komunikat walidacyjny |
| Brak zmienności / niepoprawny scatter | pojedyncza/stała kolumna | walidacja blokuje wykres |
| Zmiana zbioru | wczytaj inny CSV | listy kolumn i podgląd odświeżone |
| Reset | zmień dane i kliknij „Reset danych” | rekordy takie jak w surowym CSV |
| Eksport CSV | zapis `cleaned.csv` i ponowny odczyt | plik poprawny i można otworzyć |
| Eksport wykresu | stwórz wykres, zapisz PNG, PDF, SVG | wszystkie trzy formaty można otworzyć |
| Eksport zmian | zapisz JSON | liczby przed/po i lista operacji |

## Dane testowe

- `data/demo_housing.csv` — syntetyczne dane demonstracyjne z brakami, duplikatami i odstającymi wartościami.
- `data/testowe/przecinek_braki_duplikaty.csv` — separator przecinek, braki, pełna para duplikatów.
- `data/testowe/srednik_zakres.csv` — separator średnik, zły wiek i brak dochodów.
- `data/testowe/outliery.csv` — pojedynczy wyraźnie odstający punkt.

**Uwaga:** macierz testów ręcznych opisuje scenariusze i oczekiwania, a nie potwierdzone wykonanie wszystkich tych czynności na komputerze studenta.
