import unittest
import numpy as np
from value import histories, forecast, campaign


class Value(unittest.TestCase):
    def test_closed_accounts_remain_in_denominator(self):
        active = np.ones((1, 1, 2, 24), dtype=bool)
        active[0, 0, 1, 1:] = False
        retention, paths = forecast(active, active * 2, annual=0)
        self.assertEqual(retention[0, -1], .5)
        self.assertEqual(paths[0, -1], 25)
        self.assertEqual(campaign(paths, np.array([1]), 3)[1], 2)

    def test_annual_discount(self):
        active = np.ones((1, 1, 1, 24), dtype=bool)
        cash = np.zeros_like(active, dtype=float)
        cash[..., 11] = 11
        self.assertAlmostEqual(forecast(active, cash)[1][0,-1], 10)

    def test_time_split(self):
        active, cash = histories()
        self.assertTrue((cash[~active] == 0).all())
        _, paths = forecast(active[:4], cash[:4])
        _, later = forecast(active[4:], cash[4:])
        self.assertAlmostEqual(campaign(paths)[0], 55.26, places=2)
        self.assertAlmostEqual(campaign(later)[0], 51.18, places=2)
        self.assertIsNone(campaign(paths)[1])
        with self.assertRaises(ValueError):
            campaign(paths, np.ones(4))
