"""Illustrative card spending in two consecutive 90-day windows."""
import numpy as np


def spending(db):
    # Reuse the actual assignment. Shared spending habits link the two windows.
    rows = db.execute('SELECT stratum, arm FROM assignment ORDER BY customer_id')
    group = np.fromiter((2*s+a for s, a in rows), dtype=int)
    rng = np.random.default_rng(811)
    typical = np.array([350, 1200, 2400])[group // 2 % 3]
    habit = typical * rng.lognormal(-0.08, 0.4, len(group))
    prior = habit * rng.lognormal(-0.045, 0.3, len(group))
    current = habit * rng.lognormal(-0.045, 0.3, len(group)) + 3 * (group % 2)
    return group, prior, current


def compare(group, prior, current):
    # Each pair of consecutive groups is one stratum, standard then trial.
    counts = np.bincount(group).reshape(-1, 2)
    assert (counts > 1).all() and (counts[:, 0] == counts[:, 1]).all()
    weights = counts.sum(axis=1) / len(group)

    def means(values):
        return np.bincount(group, weights=values).reshape(-1, 2) / counts

    def residual(values):
        return values - means(values).ravel()[group]

    def estimate(values):
        control, trial = means(values).T
        variance = means(residual(values)**2) / (counts - 1)
        se = np.sqrt(np.sum(weights**2 * variance.sum(axis=1)))
        return weights @ (trial - control), se

    # Pool within-arm, within-stratum covariance to avoid credit for blocking.
    x = residual(prior)
    denominator = x @ x
    theta = (x @ residual(current)) / denominator if denominator else 0
    adjusted = current - theta * (prior - prior.mean())
    return estimate(current), estimate(adjusted)
