import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from cuped import compare


class Cuped(unittest.TestCase):
    def test_known_effect(self):
        groups = np.repeat(np.arange(4), 3)
        x = np.arange(12.)
        y = 2*x + 3*(groups % 2)
        raw, adjusted = compare(groups, x, y)
        self.assertEqual(adjusted, (3, 0))
        self.assertEqual(compare(groups, x*0, y), (raw, raw))
