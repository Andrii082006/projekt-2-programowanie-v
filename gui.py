"""Kamień milowy 3 — GUI do analizy CSV (Tkinter/ttk)."""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

import pandas as pd
from analysis import DataSession


class DataStudioGUI(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=12)
        self.pack(fill="both", expand=True)

        self.session = None
        self.path = tk.StringVar(value="Nie wybrano pliku")
        self.column = tk.StringVar()
        self.strategy = tk.StringVar(value="median")
        self.chart = tk.StringVar(value="histogram")
        self.x_column = tk.StringVar()
        self.y_column = tk.StringVar()
        self.status = tk.StringVar(value="Wczytaj plik CSV")

        self.build()

        demo = Path(__file__).parent / "data" / "demo_housing.csv"
        if demo.is_file():
            self.load_csv(demo)

    def build(self):
        toolbar = ttk.Frame(self)
        toolbar.pack(fill="x", pady=(0, 10))

        ttk.Button(
            toolbar, text="Wczytaj CSV", command=self.choose_file
        ).pack(side="left", padx=5)

        ttk.Button(
            toolbar, text="Przywróć dane surowe", command=self.reset
        ).pack(side="left", padx=5)

        ttk.Label(
            toolbar, textvariable=self.path
        ).pack(side="left", padx=10)

        controls = ttk.LabelFrame(
            self, text="Parametry analizy", padding=10
        )
        controls.pack(fill="x", pady=8)

        ttk.Label(
            controls, text="Kolumna do czyszczenia:"
        ).grid(row=0, column=0)

        self.col_box = ttk.Combobox(
            controls, textvariable=self.column,
            state="readonly", width=19
        )
        self.col_box.grid(row=0, column=1, padx=5)

        ttk.Label(controls, text="Braki:").grid(row=0, column=2)

        self.strategy_box = ttk.Combobox(
            controls, textvariable=self.strategy,
            state="readonly", width=10,
            values=("median", "mean", "mode")
        )
        self.strategy_box.grid(row=0, column=3, padx=5)

        ttk.Button(
            controls, text="Uzupełnij braki",
            command=self.fill_missing
        ).grid(row=0, column=4, padx=5)

        ttk.Button(
            controls, text="Usuń duplikaty",
            command=self.remove_duplicates
        ).grid(row=0, column=5, padx=5)

        ttk.Label(
            controls, text="Rodzaj wykresu:"
        ).grid(row=1, column=0, pady=10)

        self.chart_box = ttk.Combobox(
            controls, textvariable=self.chart,
            state="readonly", width=19,
            values=("histogram", "scatter", "box", "bar")
        )
        self.chart_box.grid(row=1, column=1, padx=5)
        self.chart_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_columns()
        )

        ttk.Label(controls, text="Oś X:").grid(row=1, column=2)

        self.x_box = ttk.Combobox(
            controls, textvariable=self.x_column,
            state="readonly", width=13
        )
        self.x_box.grid(row=1, column=3, padx=5)
        self.x_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_columns()
        )

        ttk.Label(controls, text="Oś Y:").grid(row=1, column=4)

        self.y_box = ttk.Combobox(
            controls, textvariable=self.y_column,
            state="disabled", width=13
        )
        self.y_box.grid(row=1, column=5, padx=5)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        data_page = ttk.Frame(notebook)
        profile_page = ttk.Frame(notebook)

        notebook.add(data_page, text="Podgląd danych")
        notebook.add(profile_page, text="Profil danych")

        self.data_tree = self.create_table(data_page)
        self.profile_tree = self.create_table(profile_page)

        ttk.Label(
            self, textvariable=self.status
        ).pack(fill="x", pady=10)

    @staticmethod
    def create_table(parent):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)

        tree = ttk.Treeview(frame, show="headings")

        vertical = ttk.Scrollbar(
            frame, orient="vertical", command=tree.yview
        )
        horizontal = ttk.Scrollbar(
            frame, orient="horizontal", command=tree.xview
        )

        tree.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        return tree

    @staticmethod
    def display_table(tree, frame):
        tree.delete(*tree.get_children())

        columns = [str(c) for c in frame.columns]
        tree["columns"] = columns

        for name in columns:
            tree.heading(name, text=name)
            tree.column(
                name, width=145, minwidth=70, stretch=False
            )

        for row in frame.itertuples(index=False, name=None):
            values = [
                "" if pd.isna(value) else str(value)
                for value in row
            ]
            tree.insert("", "end", values=values)

    def choose_file(self):
        filename = filedialog.askopenfilename(
            title="Wybierz plik CSV",
            filetypes=[
                ("Pliki CSV", "*.csv"),
                ("Wszystkie pliki", "*.*")
            ]
        )

        if filename:
            self.load_csv(filename)

    def load_csv(self, filename):
        try:
            candidate = DataSession.from_csv(filename)
        except (ValueError, OSError, UnicodeError) as error:
            messagebox.showerror(
                "Błąd wczytywania CSV", str(error)
            )
            return

        self.session = candidate
        self.path.set(str(filename))
        self.refresh()

    def refresh_columns(self):
        if self.session is None:
            return

        df = self.session.current
        all_columns = list(df.columns)

        numeric = [
            col for col in all_columns
            if pd.api.types.is_numeric_dtype(df[col])
            and not pd.api.types.is_bool_dtype(df[col])
            and df[col].dropna().nunique() > 1
        ]

        self.col_box["values"] = all_columns

        if self.column.get() not in all_columns:
            self.column.set(
                all_columns[0] if all_columns else ""
            )

        options = (
            all_columns
            if self.chart.get() == "bar"
            else numeric
        )

        self.x_box["values"] = options

        if self.x_column.get() not in options:
            self.x_column.set(
                options[0] if options else ""
            )

        if self.chart.get() == "scatter":
            y_options = [
                c for c in numeric
                if c != self.x_column.get()
            ]
        else:
            y_options = []

        self.y_box["values"] = y_options

        if self.y_column.get() not in y_options:
            self.y_column.set(
                y_options[0] if y_options else ""
            )

        self.y_box.configure(
            state="readonly" if y_options else "disabled"
        )

    def refresh(self):
        if self.session is None:
            return

        df = self.session.current
        self.refresh_columns()

        self.display_table(
            self.data_tree, df.head(200)
        )

        profile = (
            self.session.profile()
            .reset_index()
            .rename(columns={"index": "kolumna"})
        )

        self.display_table(
            self.profile_tree, profile
        )

        self.status.set(
            f"Rekordy: {len(df)} | "
            f"Kolumny: {len(df.columns)} | "
            f"Braki: {int(df.isna().sum().sum())} | "
            f"Duplikaty: {int(df.duplicated().sum())} | "
            "Podgląd: maks. 200 rekordów"
        )

    def fill_missing(self):
        if self.session is None:
            return

        try:
            changed = self.session.fill_missing(
                self.column.get(),
                self.strategy.get()
            )
        except ValueError as error:
            messagebox.showerror(
                "Nieprawidłowe parametry", str(error)
            )
            return

        self.refresh()

        messagebox.showinfo(
            "Uzupełnienie braków",
            f"Zmieniono {changed} rekordów"
        )

    def remove_duplicates(self):
        if self.session is None:
            return

        changed = self.session.remove_duplicates()
        self.refresh()

        messagebox.showinfo(
            "Duplikaty",
            f"Usunięto {changed} pełnych duplikatów"
        )

    def reset(self):
        if self.session is None:
            return

        self.session.reset()
        self.refresh()

        messagebox.showinfo(
            "Reset", "Przywrócono dane surowe"
        )


def main():
    root = tk.Tk()
    root.title("Studio jakości danych — Kamień milowy 3")
    root.geometry("1190x700")
    root.minsize(850, 500)

    DataStudioGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
