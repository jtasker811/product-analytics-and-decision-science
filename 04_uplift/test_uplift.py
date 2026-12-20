import unittest
import numpy as np
from uplift import simulate, select, evaluate


class Targeting(unittest.TestCase):
    def test_rankings(self):
        train = np.array([[.9,.9],[.7,.71],[.2,.4],[.1,.5]])
        policies = select(train)
        np.testing.assert_array_equal(policies['Likely spenders'], [0,1])
        np.testing.assert_array_equal(policies['Highest uplift'], [3,2])

    def test_no_incremental_response(self):
        result = evaluate(np.array([[.8,.8]]), [0])
        np.testing.assert_allclose(result[:4], [10000,0,16000,-16000])

    def test_projection(self):
        train, test = simulate()
        rows = select(train)['Highest uplift']
        result = evaluate(test, rows)
        np.testing.assert_allclose(result[:4], [20000,2214,14820,16176])
        self.assertLess(evaluate(test, rows, value=6)[3], 0)
