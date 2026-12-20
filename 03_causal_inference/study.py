"""Synthetic Finora debit card launch. One row per eligible customer."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import sem


def simulate(seed=811, hidden_shock=0):
    rng = np.random.default_rng(seed)
    n = 40000
    tenure = rng.integers(3, 49, n)
    salary = rng.binomial(1, .45, n)
    transfers = rng.poisson(3 + salary, n)
    activity = rng.normal(size=n)
    base = -1.6 + .6*salary + .11*transfers + .55*activity
    weeks = np.arange(-8, 8)
    p = expit(base[:, None] + .012*weeks + .08*(weeks >= 0))
    days = rng.binomial(7, p).astype(float)
    previous = days[:, :4].mean(axis=1)
    x = np.column_stack([tenure, salary, transfers, previous])
    score = -1.95 + .015*(tenure-24) + .65*salary + .15*(transfers-3) + .45*(previous-2)
    opened = rng.random(n) < expit(score)
    # A card adds an active day to some weeks. A simultaneous unrelated
    # campaign can do the same for openers in the sensitivity scenario.
    extra = rng.random((n, 8))
    available = (days[:, 8:] < 7) & opened[:, None]
    card = (extra < .18) & available
    other = (extra >= .18) & (extra < .18 + hidden_shock) & available
    days[:, 8:] += card + other
    return x, opened, days, card[opened].mean()


def match(x, opened):
    """Fit a logistic model and match opposite groups on log odds, no reuse."""
    z = (x - x.mean(0)) / x.std(0)
    z = np.column_stack([np.ones(len(x)), z])
    def loss(b):
        eta = z @ b
        return (np.logaddexp(0, eta) - opened*eta).mean(), z.T @ (expit(eta)-opened)/len(x)
    fit = minimize(loss, np.zeros(z.shape[1]), jac=True, method='BFGS')
    if not fit.success:
        raise RuntimeError(fit.message)
    odds = z @ fit.x
    limit = .2 * odds.std()
    pool = sorted(np.flatnonzero(~opened), key=odds.__getitem__)
    scores = list(odds[pool])
    from bisect import bisect_left
    pairs = []
    for i in sorted(np.flatnonzero(opened), key=odds.__getitem__, reverse=True):
        j = bisect_left(scores, odds[i])
        j = min(range(max(0, j-1), min(len(pool), j+1)), key=lambda k: abs(scores[k]-odds[i]))
        if abs(scores[j]-odds[i]) <= limit:
            pairs.append((i, pool.pop(j)))
            scores.pop(j)
    return np.array(pairs).T


def balance(x, opened, a, b):
    scale = np.sqrt((x[opened].var(0)+x[~opened].var(0))/2)
    return np.abs(x[a].mean(0)-x[b].mean(0))/scale


def change(days, a, b, start=4, split=8, end=16):
    gap = days[a] - days[b]
    effects = gap[:, split:end].mean(1) - gap[:, start:split].mean(1)
    estimate = effects.mean()
    half = 1.96 * sem(effects)
    return np.array([estimate, estimate-half, estimate+half])
