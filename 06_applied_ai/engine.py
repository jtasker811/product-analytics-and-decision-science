"""Reproducible weekly snapshots and additive mix/rate decomposition."""
from datetime import date, timedelta
from pathlib import Path
import sqlite3
import numpy as np
from sklearn.ensemble import IsolationForest

DATES = [date(2024, 10, 20) + timedelta(weeks=i) for i in range(113)]
DIMS = ['Customer tenure', 'Acquisition channel', 'Device', 'Account type']
METRICS = ['Card adoption', 'Purchases per customer', 'Revenue per customer']
DEFINITIONS = [
    'Share of eligible customers making at least one card purchase during the week.',
    'Total weekly card purchases divided by all eligible customers, including those who made none.',
    'Weekly fee and transaction revenue divided by all eligible customers. This excludes costs.',
]


def warehouse(seed=811):
    rng = np.random.default_rng(seed)
    db = sqlite3.connect(':memory:')
    try:
        db.execute("""CREATE TABLE activity(week INTEGER, customer INTEGER, tenure TEXT,
          channel TEXT, platform TEXT, plan TEXT, purchases INTEGER CHECK(purchases>=0),
          revenue_pence INTEGER CHECK(revenue_pence>=0), PRIMARY KEY(week,customer))""")
        for w in range(len(DATES)):
            n = 6000 + 12*w + (1100 if w >= 111 else 0)
            new = rng.random(n) < (.18 + .006*np.sin(w) + (.10 if w==111 else .18 if w==112 else 0))
            partner = rng.random(n) < np.where(new, .57, .20)
            ios = rng.random(n) < .54
            premium = rng.random(n) < np.where(new, .10, .25)
            seasonal = .028*np.sin(2*np.pi*w/52)
            probability = .66 - .29*new - .07*partner + .09*premium + seasonal
            if w >= 111:
                probability -= (new & partner)*(.065 if w==111 else .15)
            if w==107:
                probability -= .09*(~ios)
            buyer = rng.random(n) < probability
            purchases = buyer*(1+rng.poisson(2.6+.9*premium-.55*new, n))
            revenue = purchases*rng.integers(15, 34, n) + premium*230
            if w == 109:
                revenue = np.rint(revenue*.78).astype(int)
            db.executemany('INSERT INTO activity VALUES (?,?,?,?,?,?,?,?)',
                ((w,i,'First 30 days' if new[i] else 'Established',
                  'Partner' if partner[i] else 'Direct','iOS' if ios[i] else 'Android',
                  'Premium' if premium[i] else 'Standard',int(purchases[i]),int(revenue[i]))
                 for i in range(n)))
        rows = db.execute(Path(__file__).with_name('weekly.sql').read_text()).fetchall()
        assert sum(r[5] for r in rows) == db.execute('SELECT COUNT(*) FROM activity').fetchone()[0]
        return rows
    finally:
        db.close()


def series(rows, metric, dim=None, filters=()):
    groups = {}
    for row in rows:
        if any(row[i+1] != label for i,label in filters):
            continue
        group = row[1+dim] if dim is not None else 'All'
        if group not in groups:
            groups[group] = np.zeros((len(DATES), 2))
        groups[group][row[0]] += (row[5], row[6+metric])
    if not groups or any((v[:,0] == 0).any() for v in groups.values()):
        raise ValueError('Missing customer group or weekly denominator')
    total = sum(groups.values())
    scale = [100,1,.01][metric]
    return total[:,1]/total[:,0]*scale, groups, scale


def explain(rows, metric, dim, w, lag=1, filters=()):
    if not 0 < lag <= w < len(DATES):
        raise ValueError('Invalid comparison window')
    y,groups,scale = series(rows,metric,dim,filters)
    idx = [w-lag,w]
    total = sum(groups.values())[idx,0]
    parts = []
    for name,g in groups.items():
        n = g[idx,0]
        share = n/total
        rates = g[idx,1]*scale/n
        # Centering allocates mix contributions relative to the portfolio midpoint.
        mix = (share[1]-share[0])*(rates.mean()-y[idx].mean())
        within = (rates[1]-rates[0])*share.mean()
        parts.append(dict(name=name, share=share, rates=rates, n=n,
                          mix=mix, within=within, net=mix+within))
    delta = y[w]-y[w-lag]
    if not np.isclose(sum(r['net'] for r in parts), delta, atol=1e-9):
        raise ArithmeticError('Contributions failed to reconcile')
    return y, sorted(parts,key=lambda r: -abs(r['net'])), total


def anomaly(y, w, lag=1):
    # Include the same-period change last year to account for annual patterns.
    changes = y[lag:] - y[:-lag]
    i = w-lag
    features = np.column_stack((changes[52:i+1], changes[52:i+1]-changes[:i-51]))
    history = features[:-1]
    if len(history) < 30:
        raise ValueError('Insufficient history')
    model = IsolationForest(n_estimators=100, random_state=811, contamination='auto')
    model.fit(history)
    scores = -model.score_samples(features)
    unusual = scores[-1] >= np.quantile(scores[:-1], .95)
    return bool(unusual), len(history), float(np.median(history[:,0]))


def fmt(x,m,delta=False):
    sign = ('-' if x < 0 else '+' if delta else '') if abs(x) >= .0005 else ''
    if m==0:
        return f'{sign}{abs(x):.2f}' + (' pp' if delta else '%')
    return f'{sign}{"£" if m==2 else ""}{abs(x):.3f}'
