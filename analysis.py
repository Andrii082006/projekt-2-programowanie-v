"""Kamień milowy 2 (lab. 7) — analiza i wizualizacja CSV.

Warstwa logiki jest niezależna od interfejsu graficznego (GUI powstaje na lab. 8–9).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import argparse
import json
import math
from datetime import datetime

import matplotlib
matplotlib.use('Agg')  # wykresy również bez uruchomionego okna GUI
from matplotlib.figure import Figure
import numpy as np
import pandas as pd
import seaborn as sns


@dataclass
class DataSession:
    raw: pd.DataFrame
    current: pd.DataFrame = field(init=False)
    audit_log: list[dict] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.raw.empty or self.raw.shape[1] == 0:
            raise ValueError('CSV nie zawiera danych.')
        self.current = self.raw.copy(deep=True)

    @classmethod
    def from_csv(cls, path: str | Path) -> 'DataSession':
        path = Path(path)
        try:
            # sep=None obsługuje m.in. CSV z przecinkiem i średnikiem.
            frame = pd.read_csv(path, sep=None, engine='python', encoding='utf-8-sig', on_bad_lines='error')
        except (OSError, UnicodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
            raise ValueError(f'Nie można wczytać pliku {path}: {exc}') from exc
        return cls(frame)

    def profile(self, which: str = 'current') -> pd.DataFrame:
        df = self.raw if which == 'raw' else self.current
        numeric = df.select_dtypes(include='number')
        stats = numeric.agg(['mean', 'median', 'std', 'min', 'max']).T if not numeric.empty else pd.DataFrame()
        profile = pd.DataFrame({
            'typ': df.dtypes.astype(str),
            'braki': df.isna().sum(),
            'braki_procent': (df.isna().mean() * 100).round(2),
            'unikalne': df.nunique(dropna=True),
        })
        for name in ('mean', 'median', 'std', 'min', 'max'):
            profile[name] = stats[name].reindex(profile.index).round(3) if name in stats else float('nan')
        return profile

    def _record(self, operation: str, before: int, affected: int, **params) -> None:
        self.audit_log.append({'czas': datetime.now().isoformat(timespec='seconds'), 'operacja': operation, 'przed': before,
                               'po': len(self.current), 'dotkniete_rekordy': int(affected),
                               'parametry': params})

    def remove_duplicates(self) -> int:
        before = len(self.current)
        self.current = self.current.drop_duplicates().copy()
        changed = before - len(self.current)
        self._record('usuniecie_pelnych_duplikatow', before, changed)
        return changed

    def fill_missing(self, column: str, strategy: str = 'median') -> int:
        _check_column(self.current, column)
        if strategy not in ('median', 'mean', 'mode'):
            raise ValueError('Strategia braków: median, mean lub mode.')
        before = len(self.current)
        missing = self.current[column].isna()
        count = int(missing.sum())
        if count:
            series = self.current[column]
            if strategy in ('median', 'mean'):
                _require_numeric(self.current, column)
                value = getattr(series, strategy)()
            else:
                modes = series.mode(dropna=True)
                value = modes.iloc[0] if not modes.empty else np.nan
            if pd.isna(value):
                raise ValueError(f'Nie można uzupełnić kolumny {column}: brak wartości referencyjnej.')
            self.current.loc[missing, column] = value
        self._record('uzupelnienie_brakow', before, count, kolumna=column, strategia=strategy)
        return count

    def limit_range(self, column: str, minimum: float, maximum: float,
                    action: str = 'nan') -> int:
        _require_numeric(self.current, column)
        if not np.isfinite([minimum, maximum]).all() or minimum > maximum:
            raise ValueError('Zakres musi mieć skończone granice min <= max.')
        if action not in ('nan', 'clip'):
            raise ValueError('Dostępne akcje: nan albo clip.')
        before = len(self.current)
        values = self.current[column]
        mask = values.notna() & ~values.between(minimum, maximum)
        count = int(mask.sum())
        if action == 'nan':
            self.current.loc[mask, column] = np.nan
        else:
            self.current.loc[mask, column] = values.loc[mask].clip(minimum, maximum)
        self._record('wartosci_poza_zakresem', before, count,
                     kolumna=column, minimum=minimum, maximum=maximum, akcja=action)
        return count

    def outliers_iqr(self, column: str, factor: float = 1.5) -> pd.Series:
        _require_numeric(self.current, column)
        if not math.isfinite(factor) or factor <= 0:
            raise ValueError('Współczynnik IQR musi być dodatni i skończony.')
        series = self.current[column].dropna()
        q1, q3 = series.quantile([0.25, 0.75])
        spread = q3 - q1
        if pd.isna(spread) or spread == 0:
            return pd.Series(False, index=self.current.index)
        return (self.current[column] < q1 - factor * spread) | (self.current[column] > q3 + factor * spread)

    def mark_outliers(self, column: str, factor: float = 1.5) -> int:
        mask = self.outliers_iqr(column, factor)
        marker = f'{column}_odstajaca_IQR'
        if marker in self.current.columns:
            raise ValueError(f'Kolumna {marker} już istnieje.')
        before = len(self.current)
        self.current[marker] = mask.fillna(False).astype(bool)
        self._record('oznaczenie_odstajacych', before, int(mask.sum()), kolumna=column, wspolczynnik=factor)
        return int(mask.sum())

    def reset(self) -> None:
        before = len(self.current)
        self.current = self.raw.copy(deep=True)
        self._record('reset', before, len(self.current))


def _check_column(df: pd.DataFrame, col: str) -> None:
    if col not in df.columns:
        raise ValueError(f'Brak kolumny: {col}. Dostępne: {list(df.columns)}')


def _require_numeric(df: pd.DataFrame, col: str) -> None:
    _check_column(df, col)
    if not pd.api.types.is_numeric_dtype(df[col]) or pd.api.types.is_bool_dtype(df[col]):
        raise ValueError(f'Kolumna {col} nie jest liczbowa.')
    if df[col].dropna().empty:
        raise ValueError(f'Kolumna {col} nie zawiera wartości liczbowych.')


def make_figure(df: pd.DataFrame, kind: str, x: str, y: str | None = None,
                title: str | None = None, x_max: float | None = None) -> Figure:
    """Zwraca Figure — gotowe do zapisania lub osadzenia w przyszłym GUI."""
    kinds = ('histogram', 'scatter', 'box', 'bar')
    if kind not in kinds:
        raise ValueError(f'Typ wykresu: {", ".join(kinds)}.')
    _check_column(df, x)
    if kind in ('histogram', 'box', 'scatter'):
        _require_numeric(df, x)
    if x_max is not None:
        if kind != 'scatter':
            raise ValueError('Ograniczenie osi X jest dostępne tylko dla scatter.')
        if not math.isfinite(x_max) or x_max <= 0:
            raise ValueError('Górna granica osi X musi być dodatnia i skończona.')
    if kind == 'scatter':
        if y is None:
            raise ValueError('Scatter wymaga kolumny Y.')
        _require_numeric(df, y)
        if x == y:
            raise ValueError('Dla scatter wybierz dwie różne kolumny.')
    if kind in ('histogram', 'box', 'scatter'):
        for column in ([x, y] if kind == 'scatter' else [x]):
            values = df[column].replace([np.inf, -np.inf], np.nan).dropna()
            if values.nunique() < 2:
                raise ValueError(f'Kolumna {column} musi mieć co najmniej dwie różne skończone wartości.')
    if kind == 'bar' and df[x].nunique(dropna=True) == 0:
        raise ValueError('Brak kategorii do wyświetlenia.')
    if kind == 'bar' and (df[x].nunique(dropna=True) > 25):
        raise ValueError('Wykres słupkowy: zbyt wiele kategorii (maksymalnie 25).')
    fig = Figure(figsize=(8, 5), dpi=120)
    ax = fig.subplots()
    if kind == 'histogram':
        sns.histplot(data=df[x].replace([np.inf, -np.inf], np.nan).dropna(), bins='auto', ax=ax, edgecolor='white', color='#4C78A8')
        ax.set(xlabel=x, ylabel='Liczba rekordów')
    elif kind == 'scatter':
        plot_df = df[[x, y]].replace([np.inf, -np.inf], np.nan).dropna()
        if plot_df.empty:
            raise ValueError('Brak kompletnych par wartości liczbowych.')
        sns.scatterplot(data=plot_df, x=x, y=y, ax=ax, alpha=.6, s=30)
        ax.set(xlabel=x, ylabel=y)
        if x_max is not None:
            excluded = int((plot_df[x] > x_max).sum())
            # Zakres dotyczy wyłącznie widoku: dane i korelacja pozostają bez zmian.
            ax.set_xlim(right=x_max)
            fig.text(0.5, 0.012,
                     f'Widok powiększony: {excluded} punkt(ów) poza prawą krawędzią osi X; dane zachowane.',
                     ha='center', va='bottom', fontsize=8, color='#555555')
    elif kind == 'box':
        sns.boxplot(y=df[x].replace([np.inf, -np.inf], np.nan).dropna(), ax=ax)
        ax.set(xlabel='Rozkład wartości', ylabel=x)
    elif kind == 'bar':
        counts = df[x].astype('string').fillna('(brak)').value_counts()
        if counts.empty:
            raise ValueError('Brak kategorii do wyświetlenia.')
        sns.barplot(x=counts.index.tolist(), y=counts.values, ax=ax, color='#4C78A8')
        ax.set(xlabel=x, ylabel='Liczba rekordów')
        ax.tick_params(axis='x', labelrotation=25)
    ax.set_title(title or {'histogram': f'Histogram: {x}', 'scatter': f'Zależność: {x} i {y}',
                           'box': f'Wykres pudełkowy: {x}', 'bar': f'Liczność kategorii: {x}'}[kind])
    ax.grid(alpha=.15)
    fig.tight_layout(rect=(0, 0.045, 1, 1) if x_max is not None else (0, 0, 1, 1))
    return fig


def correlation_report(df: pd.DataFrame, x: str, y: str) -> dict:
    _require_numeric(df, x)
    _require_numeric(df, y)
    if x == y:
        raise ValueError('Wybierz dwie różne kolumny.')
    sample = df[[x, y]].replace([np.inf, -np.inf], np.nan).dropna()
    if len(sample) < 3 or sample[x].nunique() < 2 or sample[y].nunique() < 2:
        raise ValueError('Korelacja wymaga minimum 3 par oraz zmienności obu kolumn.')
    result = float(sample[x].corr(sample[y], method='pearson'))
    return {'x': x, 'y': y, 'liczba_par': int(len(sample)), 'pearson_r': round(result, 4),
            'uwaga': 'Korelacja nie dowodzi związku przyczynowo-skutkowego.'}


def run(input_csv: Path, output_dir: Path, x: str, y: str, category: str,
        range_column: str | None = None, min_value: float | None = None,
        max_value: float | None = None, scatter_xmax: float = 15.0) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    if not math.isfinite(scatter_xmax) or scatter_xmax <= 0:
        raise ValueError('Parametr --scatter-xmax musi być dodatnią liczbą skończoną.')
    session = DataSession.from_csv(input_csv)
    raw = session.raw.copy(deep=True)
    # Pipeline świadomie uruchamia tylko jawnie opisane operacje.
    session.remove_duplicates()
    if range_column is not None:
        if min_value is None or max_value is None:
            raise ValueError('Dla --range-column podaj także --min i --max.')
        session.limit_range(range_column, min_value, max_value, action='nan')
    for col in session.current.select_dtypes(include='number').columns:
        if session.current[col].notna().any():
            session.fill_missing(col, 'median')
    for col in session.current.select_dtypes(exclude='number').columns:
        if session.current[col].notna().any():
            session.fill_missing(col, 'mode')
    session.mark_outliers(x)
    clean = session.current
    (output_dir / 'profil_przed.csv').write_text(session.profile('raw').to_csv(), encoding='utf-8-sig')
    (output_dir / 'profil_po.csv').write_text(session.profile().to_csv(), encoding='utf-8-sig')
    clean.to_csv(output_dir / 'cleaned.csv', index=False, encoding='utf-8-sig')
    all_correlations = {}
    for name, frame in [('przed', raw), ('po', clean)]:
        for kind, col_x, col_y in [
            ('histogram', x, None), ('scatter', x, y),
            ('box', x, None), ('bar', category, None),
        ]:
            fig = make_figure(frame, kind, col_x, col_y,
                              f'{ {"histogram": "Histogram", "scatter": "Wykres punktowy", "box": "Wykres pudełkowy", "bar": "Wykres słupkowy"}[kind]}: {col_x}'
                              + (f' i {col_y}' if col_y else '')
                              + (' — przed czyszczeniem' if name == 'przed' else ' — po czyszczeniu'))
            fig.savefig(output_dir / f'{kind}_{name}.png', dpi=140)
            if kind == 'scatter':
                zoom_fig = make_figure(frame, kind, col_x, col_y,
                                       f'Scatter — {"przed czyszczeniem" if name == "przed" else "po czyszczeniu"} (zbliżenie)',
                                       x_max=scatter_xmax)
                zoom_fig.savefig(output_dir / f'scatter_zoom_{name}.png', dpi=140)
        all_correlations[name] = correlation_report(frame, x, y)
    report = {'plik': input_csv.name, 'rekordy_przed': len(raw), 'rekordy_po': len(clean),
              'duplikaty_przed': int(raw.duplicated().sum()),
              'braki_przed': int(raw.isna().sum().sum()),
              'braki_po': int(clean.isna().sum().sum()),
              'operacje': session.audit_log, 'korelacja': all_correlations,
              'scatter_zoom': {'gorna_granica_x': scatter_xmax,
                               'uwaga': 'Ograniczenie dotyczy tylko wykresu, nie danych ani korelacji.'},
              'wniosek': 'Korelacja opisuje współzmienność; nie jest dowodem przyczynowości.'}
    (output_dir / 'raport.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Gotowe: {output_dir.resolve()} | {len(raw)} -> {len(clean)} rekordów')
    for name, item in all_correlations.items():
        print(f'Korelacja {name}: r={item["pearson_r"]}, n={item["liczba_par"]}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Kamień milowy 2: wykresy przed/po czyszczeniu CSV')
    p.add_argument('--csv', type=Path, default=Path(__file__).parent / 'data' / 'demo_housing.csv')
    p.add_argument('--out', type=Path, default=Path(__file__).parent / 'outputs')
    p.add_argument('--x', default='MedInc')
    p.add_argument('--y', default='MedHouseVal')
    p.add_argument('--category', default='Region')
    p.add_argument('--scatter-xmax', type=float, default=15.0,
                   help='Prawa granica osi X na dodatkowych wykresach scatter_zoom (domyślnie 15)')
    p.add_argument('--range-column', default=None)
    p.add_argument('--min', type=float, default=None)
    p.add_argument('--max', type=float, default=None)
    a = p.parse_args()
    try:
        run(a.csv, a.out, a.x, a.y, a.category, a.range_column, a.min, a.max, a.scatter_xmax)
    except (ValueError, KeyError) as exc:
        p.exit(2, f'Błąd: {exc}\n')
