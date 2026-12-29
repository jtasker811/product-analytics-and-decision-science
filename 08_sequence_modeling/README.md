# Can the order of banking activity help predict what happens next?

**Start with XGBoost as the benchmark.** On 3,000 simulated customers held out for testing, it predicted 117 more next events correctly than a rule using only the last event. Neither neural network improved on that result. The Transformer took about 29 seconds to train on a laptop, so testing the idea was inexpensive.

[Open the interactive demo](https://finora-analytics.streamlit.app/?project=next-action) · [Read the notebook](analysis.ipynb) · [Model code](networks.py)

![Next event accuracy was 34.1% using the last event, 37.2% with the Transformer, 37.7% with the GRU and 38.0% with XGBoost.](accuracy.png)

## The product decision

Finora is considering shortcuts on its app home screen. Should it invest in a neural network to personalize them? I started with a smaller question. Given a customer's recent history, how well can we predict the very next recorded event?

The history includes app activity and payments. A salary deposit can arrive without the customer opening the app. That makes this a useful test of sequence prediction, but it also limits what we can do with the answer. Before showing shortcuts I would train on actions a customer can take from the home screen.

## Is 38% good enough for a shortcut?

I built a small dataset of 20,000 simulated banking histories with eight possible next events. I used familiar patterns, like checking a balance after payday, and added randomness so the same history could lead to different outcomes. I chose how often those patterns occur. Real customer data could be more predictable or less.

**Accuracy** asks how often the first guess was right across all 3,000 test customers. XGBoost got 1,141 right (38.0%). A simple rule that uses only the last event got 1,024 right (34.1%). That works out to **39 extra correct predictions per 1,000 customers**. Even with that improvement, the first guess was wrong about six times in ten.

**Precision** asks a narrower question. When the model suggested a particular action, how often did that action happen next?

| XGBoost’s first guess | Times predicted | Times correct | Precision |
|---|---:|---:|---:|
| Move to savings | 425 | 235 | 55.3% |
| Pay a bill | 279 | 142 | 50.9% |
| Check balance | 874 | 341 | 39.0% |
| Card purchase | 1,192 | 370 | 31.0% |

[Code for all eight events](precision.py). The model rarely picked some events first. For example, it predicted a salary deposit just twice, too few times to judge its reliability.

**What would I expect in practice?** A support ticket often follows a set workflow. One [study of help desk records (Table 4)](https://kodu.ut.ee/~dumas/pubs/bpm2019lstm.pdf#page=15) reported 78.9% next-event accuracy. A customer checking a balance has more freedom to choose what happens next. Different event definitions and workflows make that score a poor target for a banking app.

If Finora has room for three shortcuts, the actual event appeared in XGBoost’s top three 68.2% of the time, versus 65.5% for the simple rule. Some events, like incoming deposits, cannot be shortcuts. I’d first narrow the choices to tasks customers can start, then test whether adding time since payday and the customer’s usual tasks improves results on a later month. I’d compare against the three shortcuts already on screen and check new and returning customers separately.

## What changes when two events trade places?

Imagine two customers who both open the app, check their balance and later check it again. Both visit the savings page and receive their salary in between. Only the order changes.

| Between balance checks | GRU’s first choice | Transformer’s first choice |
|---|---|---|
| Salary arrives, then customer views savings | Move to savings (42.5%) | Pay a bill (64.7%) |
| Customer views savings, then salary arrives | Pay a bill (72.7%) | Pay a bill (69.0%) |

These are model scores for two examples. The [simulation](journeys.py) deliberately makes a savings transfer more likely after a deposit followed by a savings visit. The GRU picked up that pattern here. The Transformer still favored a bill payment in both cases. The demo shows how easy it is to get a confident prediction that misses a useful clue.

## How the comparison works

I generated one history for each of 20,000 simulated customers. Each history contains 3 to 32 events. I used 14,000 customers to teach the models, 3,000 to choose between them and 3,000 for the final check. I removed the next event from each input before training.

- **Last event** looks up the most common action after the one just observed.
- **XGBoost** builds decision trees in sequence. I gave it event counts, the number of steps since each event and the last three events in order. It already has clues about timing.
- **A gated recurrent unit (GRU)** reads the history one event at a time. It learns which details to keep in a running summary. A retailer could use the same approach to predict whether a shopper will return to their cart.
- **A Transformer** compares events directly through a process called attention. A balance check can draw on an earlier payday as well as the previous event. The same principle lets a language model use earlier words when predicting what comes next.

I chose the model with the best validation **log loss**. This measure penalizes a confident wrong answer more heavily than an uncertain one. It matters when deciding whether a prediction is strong enough to act on.

## What the extra complexity bought

| Method | Correct first choice | Actual event in top three | Test log loss ↓ |
|---|---:|---:|---:|
| Last event | 1,024 | 65.5% | 1.765 |
| XGBoost | 1,141 | 68.2% | 1.705 |
| GRU | 1,131 | 67.9% | 1.722 |
| Transformer | 1,116 | 67.6% | 1.727 |

I repeatedly resampled the same test customers to see how much the gap could vary. The 95% interval for Transformer accuracy relative to XGBoost ran from 1.9 percentage points lower to 0.3 points higher. The results leave room for a small advantage either way.

**Does timing help?** In a [follow-up check](counts.py), I kept XGBoost’s settings the same and removed recency and the last three event positions. Using counts alone, it got 751 predictions right (25.0%). Restoring the timing information raised that to 1,141 (38.0%). This comparison measures their combined benefit.

| Model | Training time | One prediction | Saved size |
|---|---:|---:|---:|
| XGBoost | 0.13 s | 0.068 ms | 723 KB |
| GRU | 4.45 s | 0.228 ms | 29 KB |
| Transformer | 29.34 s | 0.180 ms | 82 KB |

One CPU run on an Apple Silicon Mac, using two threads. Prediction times are medians of 100 warm calls with inputs prepared, excluding the web app. Sizes cover saved trees or network weights. The GRU had the smallest file. XGBoost trained fastest in this setup.

## What I would test before launch

First, check the ranking on later, real customer journeys using only events available when the app opens. Then randomly assign eligible customers to the current home screen or a personalized version. Compare task completion and time to completion. Watch for accidental taps, reversals and support requests. A model that anticipates behavior can still make the app harder to use.

### Reproducing the analysis

From this folder, install the packages in [requirements.txt](requirements.txt). Run `python train.py` to train the models and rewrite the saved results, then `python chart.py` and `python -m unittest`. The [notebook](analysis.ipynb) uses the saved run. Timings and fitted scores can vary by environment.

The [demo](demo.py) runs with `streamlit run demo.py`. It only needs Streamlit and NumPy. The [prediction code](inference.py) uses the saved neural network weights locally. No paid API, customer records or model downloads are needed by visitors.
