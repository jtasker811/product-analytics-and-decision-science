import unittest
import numpy as np
from study import simulate, match, balance, change


class Study(unittest.TestCase):
    def test_design_and_recovery(self):
        x, t, y, truth = simulate()
        a, b = match(x, t)
        self.assertTrue(t[a].all() and not t[b].any())
        self.assertEqual(len(np.unique(np.r_[a, b])), 2*len(a))
        self.assertGreater(len(a)/t.sum(), .95)
        self.assertLess(balance(x, t, a, b).max(), .1)
        self.assertLess(abs(change(y, a, b)[0]-truth), .03)
        _, _, other, effect = simulate(hidden_shock=.15)
        np.testing.assert_array_equal(y[:, :8], other[:, :8])
        self.assertEqual(truth, effect)
        self.assertGreater(change(other, a, b)[0]-effect, .12)

    def test_shared_trend_cancels(self):
        y = np.array([[1, 3], [2, 4], [0, 2], [1, 3]])
        np.testing.assert_allclose(change(y, [0,1], [2,3], 0,1,2), 0)
