# Can a neural network learn a customer’s banking routine?

After a balance check, Finora has space for one prominent shortcut. Should it highlight **View savings**, **Move to savings**, **Pay a bill**, or **Send money**?

I trained a Transformer encoder and a GRU in PyTorch using 20,000 simulated customer histories. **The Transformer predicted the next task correctly 74.0% of the time.** It matched a rule that picks the most frequent first task from the last three visits. I’d test that rule first.

[Interactive demo](https://finora-analytics.streamlit.app/?project=next-action) · [Notebook](analysis.ipynb) · [Network architecture](networks.py)

## What the networks learned

Imagine someone pays a bill and moves money to savings on every visit. Counting those events gives us a tie. Looking at which task they usually do first gives us a clue.

I changed the order on just the oldest visit. Each row shows the first task after checking the balance. Both tasks still happen on every visit.

| Oldest visit | Second visit | Latest visit | Transformer’s pick | GRU’s pick |
|---|---|---|---|---|
| Pay a bill | Save | Pay a bill | Pay a bill (65.3%) | Pay a bill (78.1%) |
| Save | Save | Pay a bill | Save (61.6%) | Save (61.6%) |

Both networks changed their prediction even though the most recent visit stayed the same. The percentages are scores for these examples. Accuracy measures how often the first choice was right across the entire test group.

## How I set up the test

1. **Build a routine.** I gave each simulated customer two possible first tasks. On each visit they choose their usual one 80% of the time and the other 20%. I added one to five later events to each completed visit. These assumptions make repeat behavior easy to study. The frequencies are invented.
2. **Stop at the decision.** The models see three past visits and the start of a fourth, ending at the balance check. I keep the next task separate as the answer. Every simulated customer continues to a task. A live app would also need to handle customers who leave.
3. **Train and check.** I used 14,000 customers to train each network, 3,000 to choose which training round to keep and 3,000 to measure final performance. Each round compares predictions with actual tasks and adjusts the network. I kept the round that penalized confident mistakes least on the middle group.
4. **Compare like with like.** Every method gets the same customers and cutoff. The comparisons below change how much detail each method gets about the order of events.

## Why a Transformer encoder?

An **encoder** reads the history we already have and turns it into a summary. Here, each event gets a list of 32 learned numbers called an embedding. A second list marks its position within the visit. Positions start over when the app opens, so the first tasks on different visits line up.

**Attention** lets the network weigh earlier events when interpreting the latest balance check. I used two layers, each with four attention heads, so the model can compare several patterns at once. A final layer turns the summary at the last visible event into four scores. The network never sees the future task.

| Approach | When I would use it | Trade-off |
|---|---|---|
| Transformer encoder | Compare events across visits or classify a support message by topic | Can connect distant events directly. Comparing every pair gets expensive as histories grow. |
| GRU (gated recurrent unit) | Update a prediction as each new event arrives | Carries a compact memory forward. Earlier details can fade. |
| Tree model such as XGBoost | Work with a customer table of counts, recency and known habits | Trains quickly. An analyst has to decide which patterns to capture. |

A **decoder** can generate a sequence one step at a time, as in text generation. Finora needs one choice from a fixed menu, so an encoder with a classification layer is enough. [BERT4Rec](https://arxiv.org/abs/1904.06690) is another example of using encoders for recommendations. It learns by hiding items within histories. Here I hide only the next task.

## How well did the networks perform?

| Method | Correct out of 3,000 | Accuracy | Training time |
|---|---:|---:|---:|
| Transformer encoder | 2,219 | 74.0% | 30.25 s |
| GRU | 2,209 | 73.6% | 4.75 s |
| XGBoost with counts, recency and last three events | 1,848 | 61.6% | 0.08 s |
| XGBoost with first-task counts added | 2,216 | 73.9% | 0.09 s |
| Most frequent first task | 2,219 | 74.0% | No training |

Timings come from one laptop CPU run using two threads. **Precision** asks how often a particular suggestion was right. The Transformer picked “Move to savings” 753 times and got it right 575 times (76.4%).

The Transformer got 371 more answers right than the basic tree model. Giving the trees counts of how often each task came first reduced that gap to three. The neural networks learned a useful pattern from event sequences. Once I knew which pattern mattered, I could capture it with a simple count.

**Why 74%?** Even knowing the customer's usual task would give about 80% accuracy on average under these rules. Three visits give us an imperfect view of that preference. This is a controlled example with four choices and strong routines. The score cannot be compared directly with an eight-event forecast or treated as an expected banking industry result.

## Would the shortcut help?

My first step would be to evaluate later weeks of real sessions. I’d collect anonymous customer and visit IDs, timestamps, eligible shortcuts, what appeared on screen, and task completions or exits. I’d compare new and returning customers and retrain on progressively larger samples to see whether more history improves results.

Predicting what customers usually do answers only half the question. To learn **which action Finora should take**, I’d randomly assign customers to the existing layout or the repeat-rule shortcut. I’d compare completion rates, time to finish and accidental taps. I’d add a neural version only if it improves on the rule in later data and justifies its running cost.

### Reproduce the study

Install [requirements.txt](requirements.txt) in a Python 3.13 environment. Run `python train.py` to generate the [histories](bank_visits.py), fit the models and save weights and [results](results.json). Run `python -m unittest` and `streamlit run shortcut_demo.py`. The demo uses NumPy and the saved weights. No API key or GPU is required.
