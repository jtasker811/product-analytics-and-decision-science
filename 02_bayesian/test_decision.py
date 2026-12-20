import unittest
import numpy as np
from decision import counts, sample_gain, net_value, decision_costs


class Decision(unittest.TestCase):
    def test_experiment_and_profit(self):
        data = counts()
        np.testing.assert_array_equal(data.sum(axis=0), [[500000, 13057], [500000, 14061]])
        gain = sample_gain(data)
        self.assertAlmostEqual(gain.mean(), .002008, delta=.000005)
        net = net_value(gain)
        self.assertAlmostEqual((net > 0).mean(), .065, delta=.003)
        keep, launch = decision_costs(net)
        self.assertAlmostEqual(keep - launch, net.mean())
        self.assertLess(keep, 800)

    def test_break_even_and_regret(self):
        self.assertEqual(net_value(.0025), 0)
        self.assertEqual(decision_costs(np.array([-30, 10])), (5, 15))

    def test_segment_weights(self):
        data = np.array([[[9000, 900], [9000, 1800]], [[1000, 200], [1000, 100]]])
        self.assertAlmostEqual(sample_gain(data).mean(), .08, delta=.001)
