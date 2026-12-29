"""Synthetic banking histories. Zero is padding and never a real action."""
import numpy as np

EVENTS = ["Open app", "Check balance", "Salary deposit", "View savings",
          "Move to savings", "Card purchase", "Pay a bill", "Send money",
          "View transactions", "Manage card"]
N = len(EVENTS)
TASKS = [4, 5, 7, 8, 9, 10]
LABELS = [EVENTS[i-1] for i in TASKS]


def sessions(seed=811):
    rng = np.random.default_rng(seed)
    x = np.zeros((20000, 32), dtype=int)
    y = np.empty(len(x), dtype=int)
    tasks = TASKS
    for i, row in enumerate(x):
        usual = rng.choice(tasks)
        others = [t for t in tasks if t != usual]
        events = []
        for _ in range(3):
            events.extend([1, 2, usual if rng.random() < .8 else rng.choice(others)])
            # Later activity in the session may obscure the initial goal.
            events.extend(rng.choice([2, *TASKS], rng.integers(1, 6)))
        events.extend([1, 2])
        row[:len(events)] = events
        y[i] = tasks.index(usual if rng.random() < .8 else rng.choice(others))
    return x, y


def tabular(x):
    """Give the trees event counts, recency and the last three positions."""
    counts = np.stack([(x == i).sum(1) for i in range(1, N+1)], 1)
    length = counts.sum(1)
    gap = np.stack([np.where(x == i, length[:, None]-1-np.arange(32), 33).min(1)
                    for i in range(1, N+1)], 1)
    last = x[np.arange(len(x))[:, None], length[:, None]-np.arange(1, 4)]
    return np.column_stack([counts, gap, last]).astype('float32')
