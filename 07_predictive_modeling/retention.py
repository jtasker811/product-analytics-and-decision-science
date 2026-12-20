"""Finora card inactivity study. Day zero is the start of the forecast."""
from math import comb

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

DATES = pd.date_range("2026-03-01", periods=6, freq="MS")
FEATURES = ["Days since purchase", "Recent purchases", "Earlier purchases",
            "Recent declines", "Recent spend (£)"]


def transactions(month, size=10000):
    """One daily count per card for 60 past days and 30 future days."""
    rng = np.random.default_rng(811 + month)
    rate = rng.lognormal(-1.65, .85, size)
    fading = rng.random(size) < .19 + .01 * month
    friction = rng.random(size) < .12
    recent_rate = rate * np.where(fading, .38, 1)
    early = rng.poisson(rate[:, None], (size, 30))
    recent = rng.poisson(recent_rate[:, None], (size, 30))
    # Sample from the population conditional on at least one recent purchase.
    while (empty := recent.sum(1) == 0).any():
        recent[empty] = rng.poisson(recent_rate[empty, None], (empty.sum(), 30))
    declines = rng.poisson(.15 + 2 * friction, size)
    spend = rng.gamma(recent.sum(1) * 2, 9).round(2)
    # A subset pauses use. Others may still make zero purchases by chance.
    pause = rng.random(size) < .025 + .28*fading + .22*friction + .27*(friction & fading)
    future = rng.poisson((recent_rate * ~pause)[:, None], (size, 30))
    return np.hstack([early, recent, future]), declines, spend


def features(history, declines, spend):
    if history.shape[1] != 60 or (history[:, -30:].sum(1) == 0).any():
        raise ValueError("Expected 60 days of history and an active card")
    recent = history[:, -30:]
    gap = 1 + (recent[:, ::-1] > 0).argmax(1)
    return pd.DataFrame(dict(zip(FEATURES, [gap, recent.sum(1), history[:, :30].sum(1),
                                            declines, spend])))


def sample(month):
    daily, declines, spend = transactions(month)
    x = features(daily[:, :60], declines, spend)
    x["inactive"] = (daily[:, 60:].sum(1) == 0).astype(int)
    x["date"] = DATES[month]
    x["customer"] = month * len(x) + np.arange(len(x))
    return x


def fit(train):
    models = {
        "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression()),
        "Random Forest": RandomForestClassifier(n_estimators=150, min_samples_leaf=60,
                                                 random_state=811, n_jobs=2),
        "XGBoost": XGBClassifier(n_estimators=85, max_depth=3, learning_rate=.08,
                                 random_state=811, n_jobs=2)
    }
    for model in models.values():
        model.fit(train[FEATURES], train.inactive)
    return models


def measure(y, score, k=1000):
    # Input order breaks ties and is independent of behavior in the simulation.
    selected = np.argsort(-np.asarray(score), kind="stable")[:k]
    hits = int(y[selected].sum())
    return dict(found=hits, precision=hits/k, recall=hits/y.sum(),
                lift=(hits/k)/y.mean(), auc=roc_auc_score(y, score))


def compare(models, data):
    scores = {name: model.predict_proba(data[FEATURES])[:, 1] for name, model in models.items()}
    scores["Longest gap"] = data[FEATURES[0]].to_numpy()
    return pd.DataFrame({name: measure(data.inactive.to_numpy(), score)
                         for name, score in scores.items()}).T


def explain(model, row, background):
    """Exact interventional SHAP over all subsets for a fixed reference sample."""
    p = len(FEATURES)
    masks = np.arange(2**p)[:, None] & (1 << np.arange(p))
    batches = np.where(masks[:, None, :], row.to_numpy(), background.to_numpy())
    inputs = pd.DataFrame(batches.reshape(-1, p), columns=FEATURES)
    values = model.predict_proba(inputs)[:, 1].reshape(len(masks), -1).mean(1)
    changes = []
    for j in range(p):
        # Average the change from adding this input across every ordering.
        changes.append(sum((values[s | (1 << j)] - values[s]) / (p * comb(p-1, s.bit_count()))
                           for s in range(2**p) if not s & (1 << j)))
    np.testing.assert_allclose(values[0] + sum(changes), values[-1], atol=1e-6)
    return values[0], pd.Series(changes, index=FEATURES), values[-1]
