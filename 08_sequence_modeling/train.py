"""Run from this folder. Timings exclude feature preparation and disk access."""
import json
from pathlib import Path
from time import perf_counter
import numpy as np
import torch
from xgboost import XGBClassifier
from journeys import simulate, tabular, N
from networks import SequenceModel


def assess(y, p):
    order = np.argsort(-p, axis=1, kind="stable")
    return dict(correct=int((order[:, 0] == y).sum()),
                top3=int((order[:, :3] == y[:, None]).any(1).sum()),
                loss=float(-np.log(p[np.arange(len(y)), y].clip(1e-9)).mean()))


def train_net(name, x, y):
    torch.manual_seed(811)
    net = SequenceModel(name)
    opt = torch.optim.AdamW(net.parameters(), lr=.004)
    best = float("inf")
    for epoch in range(12):
        net.train()
        for ids in torch.randperm(14000).split(256):
            opt.zero_grad()
            loss = torch.nn.functional.cross_entropy(net(x[ids]), y[ids])
            loss.backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            val = torch.nn.functional.cross_entropy(net(x[14000:17000]), y[14000:17000]).item()
        print(name, epoch+1, round(val, 4), flush=True)
        if val < best:
            best, chosen = val, epoch+1
            weights = {k: v.detach().clone() for k, v in net.state_dict().items()}
    net.load_state_dict(weights)
    return net, chosen


def benchmark(predict, data):
    # Median of warm single-customer calls on already prepared input.
    one = data[:1]
    predict(one)
    times = []
    for _ in range(100):
        start = perf_counter()
        predict(one)
        times.append((perf_counter()-start)*1e6)
    return round(float(np.median(times)), 1)


def run():
    torch.set_num_threads(2)
    x, y = simulate()
    table = tabular(x)
    tokens = torch.tensor(x)
    result = {}
    predictions = {}
    for name in ["XGBoost", "GRU", "Transformer"]:
        start = perf_counter()
        if name == "XGBoost":
            tree = XGBClassifier(n_estimators=55, learning_rate=.13, max_depth=4,
                                 random_state=811, n_jobs=2, objective="multi:softprob")
            tree.fit(table[:14000], y[:14000])
            elapsed = perf_counter()-start
            size = len(tree.get_booster().save_raw())
            predict, data, chosen = tree.predict_proba, table, 55
        else:
            model, chosen = train_net(name, tokens, torch.tensor(y))
            elapsed = perf_counter()-start
            params = {k: v.detach().numpy() for k, v in model.state_dict().items()}
            np.savez(name.lower()+".npz", **params)
            size = Path(name.lower()+".npz").stat().st_size
            @torch.inference_mode()
            def predict(batch):
                return model(batch).softmax(1).numpy()
            data = tokens
        p = predict(data[17000:])
        predictions[name] = p.argmax(1)
        result[name] = dict(**assess(y[17000:], p), seconds=round(elapsed, 2),
                            microseconds=benchmark(predict, data), bytes=size, step=chosen,
                            validation=assess(y[14000:17000], predict(data[14000:17000])))
        print(name, result[name], flush=True)
    # A simple transition table uses only the last event, fitted on training data.
    last = x[np.arange(len(x)), (x != 0).sum(1)-1]
    counts = np.ones((N+1, N))
    np.add.at(counts, (last[:14000], y[:14000]), 1)
    rates = counts / counts.sum(1, keepdims=True)
    result["Last event"] = assess(y[17000:], rates[last[17000:]])
    result["Last event"]["validation"] = assess(y[14000:17000], rates[last[14000:17000]])
    result["selected"] = min(result, key=lambda k: result[k]["validation"]["loss"])
    # Paired uncertainty in top-choice accuracy on the same people.
    diff = ((predictions['Transformer'] == y[17000:]).astype(float)
            - (predictions['XGBoost'] == y[17000:]))
    rng = np.random.default_rng(811)
    result["gap95"] = np.quantile(rng.choice(diff, (2000, len(diff))).mean(1), [.025, .975]).tolist()
    Path("results.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    run()
