import unittest
import pandas as pd
import numpy as np
from analysis import make_figure, correlation_report


class Lab7Tests(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({'x': [1., 2., 3., 4.], 'y': [2., 4., 6., 8.],
                                'const': [1]*4, 'category': ['A', 'B', 'A', None]})

    def test_constant_numeric_rejected(self):
        for kind in ('histogram', 'box', 'scatter'):
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                make_figure(self.df, kind, 'const', 'y' if kind == 'scatter' else None)

    def test_text_rejected_for_numeric_charts(self):
        for kind in ('histogram', 'box', 'scatter'):
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                make_figure(self.df, kind, 'category', 'y' if kind == 'scatter' else None)

    def test_labels_and_title(self):
        for kind, x, y in [('histogram', 'x', None), ('box', 'x', None),
                           ('scatter', 'x', 'y'), ('bar', 'category', None)]:
            with self.subTest(kind=kind):
                ax = make_figure(self.df, kind, x, y, title='Test').axes[0]
                self.assertEqual(ax.get_title(), 'Test')
                self.assertTrue(ax.get_xlabel())
                self.assertTrue(ax.get_ylabel())

    def test_known_correlation(self):
        self.assertAlmostEqual(correlation_report(self.df, 'x', 'y')['pearson_r'], 1.0)
        with self.assertRaises(ValueError):
            correlation_report(self.df, 'x', 'const')

    def test_bar_numeric_missing(self):
        df = pd.DataFrame({'group': [1, 2, np.nan, 2]})
        ax = make_figure(df, 'bar', 'group').axes[0]
        self.assertEqual(sum(p.get_height() for p in ax.patches), 4)

    def test_too_many_categories(self):
        with self.assertRaises(ValueError):
            make_figure(pd.DataFrame({'category': [str(i) for i in range(26)]}), 'bar', 'category')
