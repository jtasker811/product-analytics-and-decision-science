"""Rebuild the fictional day-90 readout with Python and SQLite."""
import random
import sqlite3
from math import sqrt
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
# Prior pricing view x three card activity bands. Each block has equal arms.
BLOCKS = [100_000, 150_000, 100_000, 40_000, 70_000, 40_000]
METRICS = ['signup', 'paid', 'renewed', 'tickets', 'refund', 'closed', 'margin']


def simulate(db):
    rng = random.Random(811)
    churn = random.Random(42)
    db.executescript("""
        CREATE TABLE assignment(customer_id INTEGER PRIMARY KEY, stratum, arm,
                                signup, refund, closed, margin);
        CREATE TABLE billing(customer_id INTEGER, start_day, end_day, status);
        CREATE TABLE support(case_id INTEGER PRIMARY KEY, customer_id INTEGER, day);
    """)
    uid = 0
    for s, size in enumerate(BLOCKS):
        arms = [0, 1] * size
        rng.shuffle(arms)
        customers, bills, cases = [], [], []
        for trial in arms:
            uid += 1
            # A trial attracts more sign-ups but fewer reach their first bill.
            interest = [0.7, 0.9, 1, 1.2, 1.4, 1.6][s]
            signup = rng.random() < interest * (0.09 if trial else 0.04)
            closed = rng.random() < 0.01
            first = signup and rng.random() < (0.44 if trial else 0.92)
            refund = first and rng.random() < 0.13
            active = first and not refund and not closed and rng.random() < 0.81
            start = rng.randrange(1, 8) + 30 * trial
            count = (3 - trial if active else 1 + int(not trial and not refund and churn.random() < 0.5)) if first else 0
            for month in range(count):
                day = start + 30 * month
                bills.append((uid, day, day + 30, 'refunded' if refund else 'settled'))
            tickets = int(rng.random() < 0.009 + trial * 0.001)
            if tickets:
                tickets += int(rng.random() < 0.1)
                for _ in range(tickets):
                    cases.append((uid, rng.randint(0, 90)))
            # Synthetic ledger proxy. The commercial model uses a separate fixed budget.
            margin = rng.gauss(1.3, 3) + 9.99 * count * (not refund) - 3*tickets - trial*signup
            customers.append((uid, s, trial, signup, refund, closed, margin))
        db.executemany('INSERT INTO assignment VALUES (?,?,?,?,?,?,?)', customers)
        db.executemany('INSERT INTO billing VALUES (?,?,?,?)', bills)
        db.executemany('INSERT INTO support VALUES (NULL,?,?)', cases)


def analyze(db):
    query = (ROOT / 'sql/customer_outcomes.sql').read_text()
    moments = ', '.join(f'AVG({m}), AVG({m}*{m})' for m in METRICS)
    rows = db.execute(f"""SELECT stratum, arm, COUNT(*), COUNT(DISTINCT customer_id),
                         {moments} FROM ({query}) GROUP BY stratum, arm""").fetchall()
    assert len(rows) == 12
    results = {}
    for i, metric in enumerate(METRICS):
        means, variance = [0, 0], 0
        for s, arm, n, unique, *stats in rows:
            assert n == unique == BLOCKS[s]
            weight = n / sum(BLOCKS)
            mean, square = stats[2*i:2*i+2]
            means[arm] += weight * mean
            variance += weight**2 * (square - mean**2) / (n - 1)
        delta = means[1] - means[0]
        width = NormalDist().inv_cdf(0.975) * sqrt(variance)
        results[metric] = (*means, delta, delta-width, delta+width)
    return results


if __name__ == '__main__':
    db = sqlite3.connect(':memory:')
    simulate(db)
    print('Metric: standard, trial, difference, lower 95%, upper 95% (per customer)')
    for name, values in analyze(db).items():
        print(name, *(f'{x:.7f}' for x in values))
