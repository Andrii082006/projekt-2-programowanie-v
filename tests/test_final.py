"""Testy końcowego etapu: profil, eksport i minimalny przepływ GUI."""
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
import pandas as pd
from analysis import DataSession, make_figure
from gui import DataStudioGUI


class FinalTests(unittest.TestCase):
    def test_profile_statistics(self):
        session = DataSession(pd.DataFrame({'value': [1, 2, 3], 'name': ['a', 'b', 'b']}))
        self.assertEqual(session.profile().loc['value', 'mean'], 2.0)
        self.assertEqual(session.profile().loc['name', 'unikalne'], 2)

    def test_export_and_reimport_csv(self):
        with tempfile.TemporaryDirectory() as temp:
            session = DataSession(pd.DataFrame({'x': [1, 2, 2], 'y': ['a', 'b', 'b']}))
            session.remove_duplicates()
            output = Path(temp) / 'cleaned.csv'
            session.current.to_csv(output, index=False, encoding='utf-8-sig')
            loaded = DataSession.from_csv(output)
            pd.testing.assert_frame_equal(session.current.reset_index(drop=True), loaded.current)

    def test_export_image_formats(self):
        with tempfile.TemporaryDirectory() as temp:
            df = pd.DataFrame({'x': [1, 2, 3, 4], 'y': [4, 3, 2, 1]})
            figure = make_figure(df, 'scatter', 'x', 'y')
            for ext in ('.png', '.pdf', '.svg'):
                path = Path(temp) / ('chart' + ext)
                figure.savefig(path)
                self.assertGreater(path.stat().st_size, 100)

    def test_gui_smoke_and_refresh(self):
        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest('Brak graficznego środowiska Tk')
        try:
            root.withdraw()
            app = DataStudioGUI(root)
            app.session = DataSession(pd.DataFrame({'x': [1., 1., 2.], 'y': [3., 3., 5.], 'label': ['a', 'a', 'b']}))
            app.refresh()
            self.assertEqual(len(app.data_tree.get_children()), 3)
            app.drop_duplicates()
            self.assertEqual(len(app.session.current), 2)
            app.kind.set('scatter')
            app.refresh_columns()
            app.plot()
            self.assertIsNotNone(app.canvas)
            app.reset()
            self.assertEqual(len(app.session.current), 3)
        finally:
            root.destroy()


if __name__ == '__main__':
    unittest.main()
