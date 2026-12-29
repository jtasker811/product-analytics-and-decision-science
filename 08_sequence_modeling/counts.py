"""Hold tree settings constant and remove all timing information."""
from journeys import simulate, tabular, N
from xgboost import XGBClassifier
import numpy as np


def check():
    x, y = simulate()
    counts = tabular(x)[:, :N]
    model = XGBClassifier(n_estimators=55, learning_rate=.13, max_depth=4,
                          random_state=811, n_jobs=2, objective="multi:softprob")
    model.fit(counts[:14000], y[:14000])
    return int(np.sum(model.predict(counts[17000:]) == y[17000:]))


if __name__ == "__main__":
    print(check())
