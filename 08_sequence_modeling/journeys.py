"""Synthetic banking histories. Zero is padding and never a real action."""
import numpy as np

EVENTS = ["Open app", "Check balance", "Salary deposit", "View savings",
          "Move to savings", "Card purchase", "Pay a bill", "Send money"]
N = len(EVENTS)
EXAMPLES = {
    "After payday": [1, 2, 3, 4, 2],
    "Before payday": [1, 2, 4, 3, 2],
    "Everyday spending": [1, 6, 2, 6, 2],
}


def simulate(seed=811, n=20000):
    """Generate independent customers. Predict the event after the visible prefix."""
    rng = np.random.default_rng(seed)
    lengths = rng.integers(3, 33, n)
    history = np.zeros((n, 33), dtype=int)
    history[:, 0] = 1
    rows = np.arange(n)
    favorite = rng.choice([5, 6, 7, 8], n, p=[.2, .45, .2, .15])
    for t in range(1, 33):
        past = history[:, :t]
        last = past[:, -1]
        weights = np.tile([6., 9., 3., 5., 2., 12., 4., 4.], (n, 1))
        weights[rows, favorite - 1] += 16
        weights[last == 1, 1] += 68
        weights[last == 3, 1] += 58
        weights[last == 4, 4] += 70
        weights[last == 6, 5] += 22
        weights[last == 2, 3] += 12
        # An unresolved savings visit after payday can carry across a balance check.
        i = np.arange(t)
        def latest(event):
            return np.where(past == event, i, -99).max(axis=1)
        salary, view, saved = latest(3), latest(4), latest(5)
        fresh = (t - salary <= 6) & (salary > saved)
        weights[fresh & (view > salary), 4] += 180
        weights[fresh & (view < salary) & (last == 2), 6] += 112
        weights[rows, last - 1] *= .15
        cutoff = rng.random(n) * weights.sum(1)
        history[:, t] = 1 + (weights.cumsum(1) < cutoff[:, None]).sum(1)
    target = history[rows, lengths] - 1
    x = np.where(np.arange(32) < lengths[:, None], history[:, :32], 0)
    return x, target


def tabular(x):
    """Give the trees event counts, recency and the last three positions."""
    counts = np.stack([(x == i).sum(1) for i in range(1, N+1)], 1)
    length = counts.sum(1)
    gap = np.stack([np.where(x == i, length[:, None]-1-np.arange(32), 33).min(1)
                    for i in range(1, N+1)], 1)
    last = x[np.arange(len(x))[:, None], length[:, None]-np.arange(1, 4)]
    return np.column_stack([counts, gap, last]).astype('float32')
