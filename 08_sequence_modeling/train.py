"""Run from this folder. Timings exclude feature preparation and disk access."""
import json
from pathlib import Path
from time import perf_counter
import numpy as np
import torch
from xgboost import XGBClassifier
from banking_events import sessions, tabular, N, TASKS, LABELS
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


def run():
    torch.set_num_threads(2)
    x, y = sessions()
    test = slice(17000, None)
    scores = {}


    def record(name, p):
        scores[name] = assess(y[test], p)
        guesses = p.argmax(1)
        scores[name]['precision_counts'] = {
            label: [int(((guesses == i) & (y[test] == i)).sum()), int((guesses == i).sum())]
            for i, label in enumerate(LABELS)}
        print(name, scores[name], flush=True)

    for name in ['GRU', 'Transformer']:
        start = perf_counter()
        model, epoch = train_net(name, torch.tensor(x), torch.tensor(y))
        elapsed = perf_counter() - start
        np.savez(name.lower()+'.npz', **{k: v.detach().numpy() for k,v in model.state_dict().items()})
        with torch.no_grad():
            record(name, model(torch.tensor(x[test])).softmax(1).numpy())
        scores[name].update(epoch=epoch, seconds=round(elapsed, 2))

    starts = np.nonzero(x == 1)[1].reshape(len(x), 4)
    first = x[np.arange(len(x))[:, None], starts[:, :3] + 2]
    counts = (first[:, :, None] == np.arange(1, N+1)).sum(1)
    features = tabular(x)
    for name, table in [('XGBoost', features), ('XGBoost with session counts', np.c_[features, counts])]:
        model = XGBClassifier(n_estimators=55, learning_rate=.13, max_depth=4,
                              random_state=811, n_jobs=2, objective='multi:softprob')
        start = perf_counter()
        model.fit(table[:14000], y[:14000])
        elapsed = perf_counter() - start
        record(name, model.predict_proba(table[test]))
        scores[name]["seconds"] = round(elapsed, 2)
    # Break three-way ties by most recent task.
    pick = np.where(first[:, 0] == first[:, 1], first[:, 0], first[:, 2])
    scores['Repeat rule'] = {'correct': int((pick[test] == np.array(TASKS)[y[test]]).sum())}
    Path('results.json').write_text(json.dumps(scores, indent=2)+'\n')


if __name__ == '__main__':
    run()
