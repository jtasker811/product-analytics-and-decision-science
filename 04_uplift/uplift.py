"""Segment-level uplift for a fictional debit card reward."""
import numpy as np

LABELS = [f'{band} / {deposit}' for band in ('0', '1-2', '3-4', '5+')
          for deposit in ('no deposit', 'deposit')]


def simulate(seed=811):
    # Eight equally sized segments. Columns represent no offer and offer.
    rng = np.random.default_rng(seed)
    usual = np.array([.02, .05, .11, .19, .32, .45, .74, .85])
    lift = np.array([.005, .012, .045, .100, .120, .061, .012, .006])
    rates = np.column_stack((usual, usual + lift))
    # Random assignment within each segment with fixed counts per arm.
    # For independent binary outcomes, binomial totals suffice.
    return tuple(rng.binomial(n, rates)/n for n in (15000, 5000))


def select(train):
    usual, offered = train.T
    return {'Everyone': np.arange(len(train)),
            'Likely spenders': np.argsort(-usual)[:2],
            'Highest uplift': np.argsort(-(offered-usual))[:2]}


def evaluate(test, rows, value=14, reward=2, n=5000):
    """Project each policy to the same 80,000 eligible customers."""
    control, offer = test[rows].T
    scale = 2*n
    extra = scale*(offer-control).sum()
    payout = scale*reward*offer.sum()
    net = value*extra-payout
    # Each offered qualifier generates both value and a reward expense.
    variance = ((value-reward)**2*offer*(1-offer) +
                value**2*control*(1-control)).sum()/n
    width = 1.96*scale*np.sqrt(variance)
    return np.array([scale*len(rows), extra, payout, net, net-width, net+width])
