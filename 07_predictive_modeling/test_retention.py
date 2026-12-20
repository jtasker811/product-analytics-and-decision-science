import unittest
from retention import DATES, FEATURES, sample, transactions, features, measure, explain
import numpy as np
from sklearn.linear_model import LogisticRegression


class RetentionTests(unittest.TestCase):
    def test_cutoff_and_eligibility(self):
        daily, d, s = transactions(0)
        x = features(daily[:, :60], d, s)
        self.assertTrue(x.equals(sample(0)[FEATURES]))
        self.assertTrue(x[FEATURES[0]].between(1, 30).all())
        np.testing.assert_array_equal(sample(0).inactive, daily[:, 60:].sum(1) == 0)
        with self.assertRaises(ValueError):
            features(daily, d, s)
        daily[0, 30:60] = 0
        with self.assertRaises(ValueError):
            features(daily[:, :60], d, s)

    def test_disjoint_customers_and_mature_labels(self):
        ids = np.concatenate([sample(i).customer for i in range(6)])
        self.assertEqual(len(set(ids)), 60000)
        self.assertTrue((np.diff(DATES.values) >= np.timedelta64(30, "D")).all())

    def test_budget_and_ties(self):
        result = measure(np.array([1, 0, 1, 0]), [.9, .5, .5, .2], 2)
        self.assertEqual(result["found"], 1)
        self.assertEqual(result["lift"], 1)

    def test_shap_reconstructs_probability(self):
        data = sample(0)
        x = data[FEATURES]
        model = LogisticRegression(max_iter=1000).fit(x, data.inactive)
        base, contributions, score = explain(model, x.iloc[0], x.iloc[:50])
        self.assertAlmostEqual(base + contributions.sum(), score)
        self.assertAlmostEqual(score, model.predict_proba(x.iloc[:1])[0, 1])
