import contextlib
import io
import json
from pathlib import Path
import unittest


class Plan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).parents[1] / 'notebooks/01_power_analysis.ipynb'
        cls.data = {}
        with contextlib.redirect_stdout(io.StringIO()):
            for cell in json.loads(path.read_text())['cells']:
                if cell['cell_type'] == 'code':
                    exec(cell['source'], cls.data)

    def test_economics(self):
        d = self.data
        self.assertEqual(d['net_benefit'](d['break_even']), 0)
        self.assertEqual(d['net_benefit'](.001), -120000)
        self.assertIsNone(d['commercial_size'](d['break_even']))

    def test_power(self):
        d = self.data
        n = d['sales_sample']
        self.assertEqual(n % 2, 0)
        self.assertAlmostEqual(d['detection_chance'](n, d['break_even']), .9, places=4)
        self.assertGreater(d['commercial'], n)

    def test_constraint(self):
        d = self.data
        self.assertEqual(d['required'], d['samples']['Bank closures'])
        self.assertGreater(d['required'], d['customers'])
        self.assertLess(d['chance'], d['target_power'])
