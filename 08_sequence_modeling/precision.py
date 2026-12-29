"""Reproduce the first-choice results by event on the untouched test split."""
import torch  # Load the shared OpenMP runtime before XGBoost on macOS.
from xgboost import XGBClassifier
from journeys import EVENTS, simulate, tabular


def report():
    x, y = simulate()
    table = tabular(x)
    model = XGBClassifier(n_estimators=55, learning_rate=.13, max_depth=4,
                          random_state=811, n_jobs=2, objective="multi:softprob")
    model.fit(table[:14000], y[:14000])
    predicted = model.predict(table[17000:])
    actual = y[17000:]
    for i, event in enumerate(EVENTS):
        count = int(sum(predicted == i))
        hits = int(sum((predicted == i) & (actual == i)))
        precision = f"{hits/count:.1%}" if count else "No predictions"
        print(f"{event:18} {hits:4} correct / {count:4} predictions   {precision}")


if __name__ == "__main__":
    report()
