"""Projekt 2 — kompletne GUI analizy jakości danych (Tkinter/ttk)."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from analysis import DataSession, correlation_report, make_figure


class DataStudioGUI(ttk.Frame):
    """Widok aplikacji, bez ukrytych globalnych danych sesji."""

    def __init__(self, master: tk.Tk) -> None:
        super().__init__(master, padding=10)
        self.pack(fill="both", expand=True)
        self.session: DataSession | None = None
        self.filename: Path | None = None
        self.canvas: FigureCanvasTkAgg | None = None
        self.figure = None
        self.log_lines: list[str] = []

        self.path_text = tk.StringVar(value="Nie wybrano pliku CSV")
        self.status = tk.StringVar(value="Wczytaj plik CSV lub użyj danych demonstracyjnych.")
        self.column = tk.StringVar()
        self.strategy = tk.StringVar(value="median")
        self.range_column = tk.StringVar()
        self.min_value = tk.StringVar(value="1")
        self.max_value = tk.StringVar(value="52")
        self.range_action = tk.StringVar(value="nan")
        self.iqr_column = tk.StringVar()
        self.iqr_factor = tk.StringVar(value="1.5")
        self.kind = tk.StringVar(value="histogram")
        self.x_column = tk.StringVar()
        self.y_column = tk.StringVar()
        self.view = tk.StringVar(value="current")
        self._building_widgets()
        demo = Path(__file__).parent / "data" / "demo_housing.csv"
        if demo.is_file():
            self.load_csv(demo)

    @staticmethod
    def _table(parent: ttk.Frame) -> ttk.Treeview:
        panel = ttk.Frame(parent)
        panel.pack(fill="both", expand=True)
        panel.rowconfigure(0, weight=1)
        panel.columnconfigure(0, weight=1)
        tree = ttk.Treeview(panel, show="headings")
        tree.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(panel, orient="vertical", command=tree.yview)
        horizontal = ttk.Scrollbar(panel, orient="horizontal", command=tree.xview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        return tree

    def _building_widgets(self) -> None:
        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", pady=(0, 7))
        ttk.Button(toolbar, text="Wczytaj CSV", command=self.choose_file).pack(side="left", padx=(0, 6))
        ttk.Button(toolbar, text="Reset danych", command=self.reset).pack(side="left", padx=6)
        ttk.Button(toolbar, text="Zapisz cleaned.csv", command=self.save_csv).pack(side="left", padx=6)
        ttk.Button(toolbar, text="Eksport raportu JSON", command=self.save_audit).pack(side="left", padx=6)
        ttk.Label(toolbar, textvariable=self.path_text).pack(side="left", padx=12)

        cleaner = ttk.LabelFrame(self, text="Jakość danych i czyszczenie — każda operacja jest jawna", padding=7)
        cleaner.pack(fill="x", pady=4)
        for col in range(10):
            cleaner.columnconfigure(col, weight=1)

        ttk.Label(cleaner, text="Kolumna braków").grid(row=0, column=0, sticky="w")
        self.col_box = ttk.Combobox(cleaner, textvariable=self.column, state="readonly", width=17)
        self.col_box.grid(row=1, column=0, padx=2, sticky="ew")
        ttk.Label(cleaner, text="Strategia").grid(row=0, column=1, sticky="w")
        self.strategy_box = ttk.Combobox(cleaner, textvariable=self.strategy, state="readonly", width=12,
                                         values=("median", "mean", "mode", "drop"))
        self.strategy_box.grid(row=1, column=1, padx=2, sticky="ew")
        ttk.Button(cleaner, text="Obsłuż braki", command=self.handle_missing).grid(row=1, column=2, padx=3, sticky="ew")
        ttk.Button(cleaner, text="Usuń duplikaty", command=self.drop_duplicates).grid(row=1, column=3, padx=3, sticky="ew")
        ttk.Label(cleaner, text="Kolumna zakresu").grid(row=0, column=4, sticky="w")
        self.range_box = ttk.Combobox(cleaner, textvariable=self.range_column, state="readonly", width=14)
        self.range_box.grid(row=1, column=4, padx=2, sticky="ew")
        ttk.Label(cleaner, text="Min").grid(row=0, column=5, sticky="w")
        ttk.Entry(cleaner, textvariable=self.min_value, width=8).grid(row=1, column=5, padx=2, sticky="ew")
        ttk.Label(cleaner, text="Max").grid(row=0, column=6, sticky="w")
        ttk.Entry(cleaner, textvariable=self.max_value, width=8).grid(row=1, column=6, padx=2, sticky="ew")
        ttk.Label(cleaner, text="Akcja zakresu").grid(row=0, column=7, sticky="w")
        ttk.Combobox(cleaner, textvariable=self.range_action, state="readonly", width=8,
                     values=("nan", "clip")).grid(row=1, column=7, padx=2, sticky="ew")
        ttk.Button(cleaner, text="Zastosuj zakres", command=self.handle_range).grid(row=1, column=8, padx=3, sticky="ew")

        ttk.Label(cleaner, text="IQR: kolumna").grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.iqr_box = ttk.Combobox(cleaner, textvariable=self.iqr_column, state="readonly", width=17)
        self.iqr_box.grid(row=3, column=0, sticky="ew")
        ttk.Label(cleaner, text="Mnożnik IQR").grid(row=2, column=1, sticky="w", pady=(8, 0))
        ttk.Entry(cleaner, textvariable=self.iqr_factor, width=10).grid(row=3, column=1, sticky="ew")
        ttk.Button(cleaner, text="Policz odstające", command=self.count_outliers).grid(row=3, column=2, padx=3, sticky="ew")
        ttk.Button(cleaner, text="Oznacz odstające", command=self.mark_outliers).grid(row=3, column=3, padx=3, sticky="ew")
        ttk.Label(cleaner, text="Uwaga: wartości odstające nie są usuwane automatycznie.").grid(
            row=3, column=4, columnspan=5, sticky="w", padx=8)

        chart_controls = ttk.LabelFrame(self, text="Wizualizacja i korelacja", padding=7)
        chart_controls.pack(fill="x", pady=5)
        ttk.Label(chart_controls, text="Wykres").pack(side="left", padx=3)
        self.kind_box = ttk.Combobox(chart_controls, textvariable=self.kind,
                                     values=("histogram", "scatter", "box", "bar"), state="readonly", width=12)
        self.kind_box.pack(side="left", padx=3)
        self.kind_box.bind("<<ComboboxSelected>>", lambda _event: self.refresh_columns())
        ttk.Label(chart_controls, text="X").pack(side="left", padx=3)
        self.x_box = ttk.Combobox(chart_controls, textvariable=self.x_column, state="readonly", width=16)
        self.x_box.pack(side="left", padx=3)
        self.x_box.bind("<<ComboboxSelected>>", lambda _event: self.refresh_columns())
        ttk.Label(chart_controls, text="Y").pack(side="left", padx=3)
        self.y_box = ttk.Combobox(chart_controls, textvariable=self.y_column, state="disabled", width=16)
        self.y_box.pack(side="left", padx=3)
        ttk.Radiobutton(chart_controls, text="Surowe", variable=self.view, value="raw").pack(side="left", padx=4)
        ttk.Radiobutton(chart_controls, text="Aktualne", variable=self.view, value="current").pack(side="left", padx=4)
        ttk.Button(chart_controls, text="Pokaż wykres", command=self.plot).pack(side="left", padx=4)
        ttk.Button(chart_controls, text="Zapisz PNG/PDF/SVG", command=self.save_plot).pack(side="left", padx=4)
        ttk.Button(chart_controls, text="Korelacja", command=self.correlation).pack(side="left", padx=4)

        pages = ttk.Notebook(self)
        pages.pack(fill="both", expand=True, pady=4)
        data_page = ttk.Frame(pages)
        profile_page = ttk.Frame(pages)
        plot_page = ttk.Frame(pages)
        log_page = ttk.Frame(pages)
        pages.add(data_page, text="Podgląd CSV")
        pages.add(profile_page, text="Profil przed / po")
        pages.add(plot_page, text="Wykres w aplikacji")
        pages.add(log_page, text="Dziennik operacji")
        self.data_tree = self._table(data_page)
        self.profile_tree = self._table(profile_page)
        self.chart_panel = ttk.Frame(plot_page)
        self.chart_panel.pack(fill="both", expand=True)
        ttk.Label(self.chart_panel, text="Wybierz kolumnę i kliknij «Pokaż wykres»").pack(pady=25)
        self.log_widget = tk.Text(log_page, height=10, wrap="word", state="disabled")
        self.log_widget.pack(fill="both", expand=True)
        ttk.Label(self, textvariable=self.status, anchor="w").pack(fill="x", pady=(4, 0))

    @staticmethod
    def _display(tree: ttk.Treeview, data: pd.DataFrame, limit: int = 300) -> None:
        tree.delete(*tree.get_children())
        columns = [str(column) for column in data.columns]
        tree["columns"] = columns
        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=145, minwidth=85, stretch=False)
        for row in data.head(limit).itertuples(index=False, name=None):
            tree.insert("", "end", values=["" if pd.isna(value) else str(value) for value in row])

    def _note(self, message: str) -> None:
        line = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} — {message}"
        self.log_lines.append(line)
        self.log_widget.configure(state="normal")
        self.log_widget.insert("end", line + "\n")
        self.log_widget.see("end")
        self.log_widget.configure(state="disabled")
        self.status.set(message)

    def _error(self, error: Exception) -> None:
        messagebox.showerror("Nie można wykonać operacji", f"{error}\n\nSprawdź dane i parametry.")

    def choose_file(self) -> None:
        name = filedialog.askopenfilename(title="Wczytaj CSV", filetypes=(("CSV", "*.csv"), ("Wszystkie", "*.*")))
        if name:
            self.load_csv(Path(name))

    def load_csv(self, path: str | Path) -> bool:
        try:
            candidate = DataSession.from_csv(path)
        except (ValueError, OSError, UnicodeError) as error:
            self._error(error)
            return False
        self.session = candidate
        self.filename = Path(path)
        self.path_text.set(str(self.filename))
        self._clear_chart()
        self.refresh()
        self._note(f"Wczytano: {self.filename.name} ({len(candidate.raw)} rekordów)")
        return True

    def refresh_columns(self) -> None:
        if self.session is None:
            return
        frame = self.session.current
        columns = list(frame.columns)
        numeric = [col for col in columns if pd.api.types.is_numeric_dtype(frame[col])
                   and not pd.api.types.is_bool_dtype(frame[col])
                   and frame[col].replace([float("inf"), -float("inf")], float("nan")).dropna().nunique() > 1]
        range_cols = [col for col in columns if pd.api.types.is_numeric_dtype(frame[col])
                      and not pd.api.types.is_bool_dtype(frame[col])]
        self.col_box["values"] = columns
        self.range_box["values"] = range_cols
        self.iqr_box["values"] = range_cols
        for variable, allowed in ((self.column, columns), (self.range_column, range_cols), (self.iqr_column, range_cols)):
            if variable.get() not in allowed:
                variable.set(allowed[0] if allowed else "")
        x_options = columns if self.kind.get() == "bar" else numeric
        self.x_box["values"] = x_options
        if self.x_column.get() not in x_options:
            self.x_column.set(x_options[0] if x_options else "")
        y_options = [col for col in numeric if col != self.x_column.get()] if self.kind.get() == "scatter" else []
        self.y_box["values"] = y_options
        self.y_box.configure(state="readonly" if y_options else "disabled")
        if self.y_column.get() not in y_options:
            self.y_column.set(y_options[0] if y_options else "")

    def refresh(self) -> None:
        if self.session is None:
            return
        self.refresh_columns()
        raw = self.session.raw
        current = self.session.current
        self._display(self.data_tree, current)
        a = self.session.profile("raw").reset_index().rename(columns={"index": "kolumna"})
        a.insert(0, "stan", "przed")
        b = self.session.profile().reset_index().rename(columns={"index": "kolumna"})
        b.insert(0, "stan", "po")
        self._display(self.profile_tree, pd.concat([a, b], ignore_index=True))
        self.status.set(f"Surowe: {len(raw)} | aktualne: {len(current)} | kolumny: {len(current.columns)} | "
                        f"braki: {int(current.isna().sum().sum())} | duplikaty: {int(current.duplicated().sum())}")

    def _require_session(self) -> DataSession:
        if self.session is None:
            raise ValueError("Najpierw wczytaj plik CSV.")
        return self.session

    def _operate(self, label: str, action) -> None:
        try:
            changed = action(self._require_session())
        except (ValueError, TypeError, KeyError) as error:
            self._error(error)
            return
        self.refresh()
        self._note(f"{label}: dotknięte rekordy = {changed}")

    def drop_duplicates(self) -> None:
        self._operate("Usunięcie pełnych duplikatów", lambda session: session.remove_duplicates())

    def handle_missing(self) -> None:
        def perform(session: DataSession) -> int:
            column = self.column.get()
            if column not in session.current:
                raise ValueError("Wybierz prawidłową kolumnę.")
            if self.strategy.get() == "drop":
                before = len(session.current)
                session.current = session.current.dropna(subset=[column]).copy()
                count = before - len(session.current)
                session._record("usuniecie_wierszy_z_brakami", before, count, kolumna=column)
                return count
            return session.fill_missing(column, self.strategy.get())
        self._operate("Obsługa braków", perform)

    def handle_range(self) -> None:
        self._operate("Reguła zakresu", lambda session: session.limit_range(
            self.range_column.get(), float(self.min_value.get()), float(self.max_value.get()), self.range_action.get()))

    def count_outliers(self) -> None:
        try:
            count = int(self._require_session().outliers_iqr(self.iqr_column.get(), float(self.iqr_factor.get())).sum())
            messagebox.showinfo("Diagnostyka IQR", f"Wykryto {count} obserwacji odstających.\nDanych nie zmieniono.")
            self._note(f"Diagnostyka IQR ({self.iqr_column.get()}): {count} rekordów; bez zmian")
        except (ValueError, TypeError) as error:
            self._error(error)

    def mark_outliers(self) -> None:
        self._operate("Oznaczono obserwacje odstające", lambda session: session.mark_outliers(
            self.iqr_column.get(), float(self.iqr_factor.get())))

    def reset(self) -> None:
        try:
            session = self._require_session()
        except ValueError as error:
            self._error(error)
            return
        session.reset()
        self._clear_chart()
        self.refresh()
        self._note("Przywrócono dane surowe")

    def _get_frame(self) -> pd.DataFrame:
        session = self._require_session()
        return session.raw if self.view.get() == "raw" else session.current

    def _build_figure(self):
        return make_figure(self._get_frame(), self.kind.get(), self.x_column.get(),
                           self.y_column.get() if self.kind.get() == "scatter" else None)

    def _clear_chart(self) -> None:
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None
        if self.figure is not None:
            self.figure.clear()
            self.figure = None

    def plot(self) -> None:
        try:
            fig = self._build_figure()
        except (ValueError, TypeError, KeyError) as error:
            self._error(error)
            return
        self._clear_chart()
        for child in self.chart_panel.winfo_children():
            child.destroy()
        self.figure = fig
        self.canvas = FigureCanvasTkAgg(fig, master=self.chart_panel)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self._note(f"Wykres {self.kind.get()}: {self.view.get()} — {self.x_column.get()}")

    def save_plot(self) -> None:
        if self.figure is None:
            messagebox.showwarning("Brak wykresu", "Najpierw kliknij «Pokaż wykres».")
            return
        filename = filedialog.asksaveasfilename(defaultextension=".png", filetypes=(
            ("PNG", "*.png"), ("PDF", "*.pdf"), ("SVG", "*.svg")))
        if filename:
            try:
                self.figure.savefig(filename, bbox_inches="tight", dpi=150)
            except (OSError, ValueError) as error:
                self._error(error)
                return
            self._note(f"Zapisano wykres: {filename}")

    def save_csv(self) -> None:
        try:
            session = self._require_session()
        except ValueError as error:
            self._error(error)
            return
        filename = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="cleaned.csv",
                                                filetypes=(("CSV", "*.csv"),))
        if filename:
            try:
                session.current.to_csv(filename, index=False, encoding="utf-8-sig")
            except (OSError, ValueError) as error:
                self._error(error)
                return
            self._note(f"Zapisano CSV: {filename}")

    def save_audit(self) -> None:
        try:
            session = self._require_session()
        except ValueError as error:
            self._error(error)
            return
        filename = filedialog.asksaveasfilename(defaultextension=".json", initialfile="raport_zmian.json",
                                                filetypes=(("JSON", "*.json"),))
        if filename:
            report = {
                "plik_wejsciowy": str(self.filename) if self.filename else None,
                "rekordy_przed": len(session.raw), "rekordy_po": len(session.current),
                "braki_przed": int(session.raw.isna().sum().sum()),
                "braki_po": int(session.current.isna().sum().sum()),
                "duplikaty_przed": int(session.raw.duplicated().sum()),
                "duplikaty_po": int(session.current.duplicated().sum()),
                "profil_przed": session.profile("raw").reset_index().to_dict("records"),
                "profil_po": session.profile().reset_index().to_dict("records"),
                "operacje": session.audit_log,
            }
            try:
                Path(filename).write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
            except (OSError, ValueError) as error:
                self._error(error)
                return
            self._note(f"Zapisano raport: {filename}")

    def correlation(self) -> None:
        try:
            result = correlation_report(self._get_frame(), self.x_column.get(), self.y_column.get())
        except (ValueError, TypeError) as error:
            self._error(error)
            return
        self._note(f"Pearson r={result['pearson_r']}, par={result['liczba_par']}; korelacja ≠ przyczynowość")
        messagebox.showinfo("Korelacja Pearsona", f"r = {result['pearson_r']}\n"
                            f"Liczba kompletnych par: {result['liczba_par']}\n\n{result['uwaga']}")


def main() -> None:
    root = tk.Tk()
    root.title("Studio jakości i wizualizacji danych — Projekt 2")
    root.geometry("1450x830")
    root.minsize(1000, 640)
    DataStudioGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
