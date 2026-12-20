"""Bayesian estimates for Finora's simulated Premium trial."""
from pathlib import Path
import sqlite3
import sys
import numpy as np

CASE = Path(__file__).resolve().parents[1] / '01_experimentation'
sys.path.insert(0, str(CASE / 'src'))
from run_case import simulate


def counts():
    db = sqlite3.connect(':memory:')
    try:
        simulate(db)
        query = (CASE / 'sql/customer_outcomes.sql').read_text()
        rows = db.execute(f"""SELECT stratum, arm, COUNT(*), SUM(paid)
                              FROM ({query}) GROUP BY stratum, arm
                              ORDER BY stratum, arm""").fetchall()
        assert [(s, a) for s, a, _, _ in rows] == [(s, a) for s in range(6) for a in range(2)]
        return np.array([r[2:] for r in rows]).reshape(6, 2, 2)
    finally:
        db.close()


def sample_gain(data, prior=(1, 1), draws=250_000, seed=811):
    """One draw represents a plausible difference in population adoption rates."""
    rng = np.random.default_rng(seed)
    gain = np.zeros(draws)
    total = data[:, :, 0].sum()
    for segment in data:
        weight = segment[:, 0].sum() / total
        for sign, (assigned, paid) in zip((-1, 1), segment):
            rate = rng.beta(paid + prior[0], assigned - paid + prior[1], draws)
            gain += sign * weight * rate
    return gain


def net_value(gain, value=80, cost=200_000):
    return gain * 1_000_000 * value - cost


def decision_costs(net):
    """Expected missed upside if we keep standard, downside if we launch."""
    return np.maximum(net, 0).mean(), np.maximum(-net, 0).mean()


if __name__ == '__main__':
    data = counts()
    print(data.sum(axis=0))
    for prior in [(1, 1), (2.5, 97.5)]:
        gain = sample_gain(data, prior)
        print(prior, (gain > 0).mean(), decision_costs(net_value(gain)))
        for value in [60, 80, 100, 120]:
            net = net_value(gain, value)
            print(value, (net > 0).mean(), net.mean(), np.quantile(net, [.025, .975]))
