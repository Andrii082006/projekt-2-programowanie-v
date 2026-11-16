import unittest
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis import DataSession, make_figure, correlation_report

class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.frame = pd.DataFrame({'x': [1., 2., np.nan, 100., 1.],
                                   'y': [2., 4., 6., 8., 2.],
                                   'cat': ['a', 'b', 'a', 'b', 'a']})
        self.session = DataSession(self.frame)

    def test_duplicates_and_raw_immutable(self):
        self.assertEqual(self.session.remove_duplicates(), 1)
        self.assertEqual(len(self.session.raw), 5)
        self.assertEqual(len(self.session.current), 4)

    def test_missing_median(self):
        self.session.fill_missing('x', 'median')
        self.assertFalse(self.session.current['x'].isna().any())
        self.assertTrue(self.session.raw['x'].isna().any())

    def test_range_and_reset(self):
        self.assertEqual(self.session.limit_range('x', 0, 10), 1)
        self.assertTrue(pd.isna(self.session.current.loc[3, 'x']))
        self.session.reset()
        self.assertEqual(self.session.current.loc[3, 'x'], 100)

    def test_invalid_scatter(self):
        with self.assertRaises(ValueError):
            make_figure(self.frame, 'scatter', 'cat', 'y')

    def test_all_four_graphs(self):
        for kind, x, y in [('histogram', 'x', None), ('scatter', 'x', 'y'),
                           ('box', 'x', None), ('bar', 'cat', None)]:
            fig = make_figure(self.frame, kind, x, y)
            self.assertTrue(fig.axes)

    def test_scatter_zoom_does_not_change_data(self):
        before = self.frame.copy(deep=True)
        fig = make_figure(self.frame, 'scatter', 'x', 'y', x_max=15)
        self.assertAlmostEqual(fig.axes[0].get_xlim()[1], 15)
        pd.testing.assert_frame_equal(self.frame, before)
        self.assertIn('poza prawą krawędzią', fig.texts[0].get_text())

    def test_invalid_zoom_limit(self):
        with self.assertRaises(ValueError):
            make_figure(self.frame, 'scatter', 'x', 'y', x_max=-1)

    def test_corr_validation(self):
        report = correlation_report(self.frame, 'x', 'y')
        self.assertEqual(report['liczba_par'], 4)
        with self.assertRaises(ValueError):
            correlation_report(self.frame, 'cat', 'y')

if __name__ == '__main__':
    unittest.main()
