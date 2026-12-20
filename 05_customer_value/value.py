"""Synthetic 24-month customer contribution, grouped by signup bundle."""
import numpy as np

BUNDLES = ['Account only', 'Account + card', 'Account + savings', 'Account + both']
MIX = np.array([.40, .35, .15, .10])
PRICE = 70
MONTHS = np.arange(1, 25)


def histories(seed=811):
    """Four monthly cohorts followed by two after a 24-month gap, 2,000 customers per bundle in each cohort."""
    rng = np.random.default_rng(seed)
    shape = (6, 4, 2000, 24)
    age = MONTHS[None, None, None, :]
    later = np.arange(6)[:, None, None, None] >= 4
    # Higher cancellation risk in the first three months and a weaker later market.
    hazard = np.array([.055, .033, .024, .018])[None, :, None, None]
    exits = rng.random(shape) < hazard * (1 + .55*(age <= 3) + .12*later)
    active = np.ones(shape, dtype=bool)
    active[..., 1:] = np.cumprod(~exits[..., :-1], axis=-1)
    revenue = np.array([4., 6.6, 5., 8.2])[None, :, None, None]
    costs = np.array([1.4, 1.8, 1.6, 2.2])[None, :, None, None]
    margin = revenue*(1 - .03*later) - costs + rng.normal(0, 1.6, shape)
    return active, active*margin


def forecast(active, cash, annual=.10):
    """Average monthly earnings per original signup, including closed accounts."""
    if active.shape != cash.shape or cash.shape[-1] != 24:
        raise ValueError('Complete aligned 24-month histories required')
    retention = active.mean(axis=(0, 2))
    per_signup = cash.mean(axis=(0, 2))
    cumulative = np.cumsum(per_signup/(1+annual)**(MONTHS/12), axis=1)
    return retention, cumulative


def campaign(paths, mix=MIX, price=PRICE):
    if np.any(mix < 0) or not np.isclose(mix.sum(), 1):
        raise ValueError('Signup shares must be nonnegative and total 100%')
    path = mix @ paths
    hit = np.flatnonzero(path >= price)
    return path[-1], int(hit[0]+1) if hit.size else None
