# Can a neural network learn a customer’s banking routine?

After a balance check, Finora has space for one prominent shortcut. Should it highlight **View savings**, **Move to savings**, **Pay a bill**, **Send money**, **View transactions**, or **Manage card**?

I trained a GRU and a Transformer encoder in PyTorch on simulated banking histories. **Both predicted about 74% of next tasks correctly.** A simple rule that picks the most frequent first task from the last three visits scored 74.4%. Ties go to the most recent task. I’d test that rule first. In plain terms, the complex models did no better than suggesting whatever the customer did first last time, which is far cheaper to build and run.

*Finora · 20,000 simulated customers · six banking shortcuts*

[Interactive demo](https://finora-analytics.streamlit.app/?project=next-action) · [Notebook](analysis.ipynb) · [Network architecture](networks.py) · [Checks](test_sequence.py)

![The repeat rule scored 74.4%, the GRU 74.2% and the Transformer encoder 73.9%. XGBoost without first-task counts scored 57.9%.](accuracy.png)

## What is sequence modeling?

Sequence modeling predicts what comes next from the order of past events. A retailer might predict a shopper's next purchase from their last few orders. A streaming service might predict the next show from what someone watched this week.

Order matters when two customers have the same totals but different habits. Someone who always pays a bill before saving looks identical, by count alone, to someone who always saves first. Neural networks such as a GRU or a Transformer can read events in order. A simpler model can only use order if an analyst turns it into a number first.

## 1. Set up the test

**Build a routine.** I assigned each simulated customer one usual task. On each visit they choose it 80% of the time. The remaining 20% is split evenly across the other five tasks. I added one to five later events to each completed visit. These assumptions make repeat behavior easy to study. The frequencies are invented.

**Stop at the decision.** The models see three past visits and the start of a fourth, ending at the balance check. I keep the next task separate as the answer. Every simulated customer continues to a task. A live app would also need to handle customers who leave.

**Train and check.** I used 14,000 customers to train each network, 3,000 to choose which training round to keep and 3,000 to measure final performance. Each round compares predictions with actual tasks and adjusts the network. I kept the round that penalized confident mistakes least on the middle group.

**Compare like with like.** Every method gets the same customers and cutoff. The comparisons below change how much detail each method gets about the order of events.

## 2. What did the networks learn?

The demo includes four starting profiles. Each visit has two editable tasks. Adding a visit drops the oldest one. When both models agree, the demo highlights their choice. Otherwise it keeps the standard layout.

Imagine someone pays a bill and moves money to savings on every visit. Counting those events gives us a tie. Looking at which task they usually do first gives us a clue.

I changed the order on just the oldest visit. Each row shows the first task after checking the balance. Both tasks still happen on every visit.

| Oldest visit | Second visit | Latest visit | Transformer’s pick | GRU’s pick |
|---|---|---|---|---|
| Pay a bill | Save | Pay a bill | Pay a bill (75.1%) | Pay a bill (72.2%) |
| Save | Save | Pay a bill | Save (79.6%) | Save (76.1%) |

Both networks changed their prediction even though the most recent visit stayed the same. The percentages are scores for these examples. Accuracy measures how often the first choice was right across the entire test group.

## 3. Why a Transformer encoder?

An **encoder** reads the history we already have and turns it into a summary. Here, each event gets a list of 32 learned numbers called an embedding. A second list marks its position within the visit. Positions start over when the app opens, so the first tasks on different visits line up.

**Attention** lets the network weigh earlier events when interpreting the latest balance check. I used two layers, each with four attention heads, so the model can compare several patterns at once. A final layer turns the summary at the last visible event into six scores. The network never sees the future task.

| Approach | When I would use it | Trade-off |
|---|---|---|
| Transformer encoder | Compare events across visits or classify a support message by topic | Can connect distant events directly. Comparing every pair gets expensive as histories grow. |
| GRU (gated recurrent unit) | Update a prediction as each new event arrives | Carries a compact memory forward. Earlier details can fade. |
| Tree model such as XGBoost | Work with a customer table of counts, recency and known habits | Trains quickly. An analyst has to decide which patterns to capture. |

A **decoder** can generate a sequence one step at a time, as in text generation. Finora needs one choice from a fixed menu, so an encoder with a classification layer is enough. [BERT4Rec](https://arxiv.org/abs/1904.06690) is another example of using encoders for recommendations. It learns by hiding items within histories. Here I hide only the next task.

## 4. How well did the networks perform?

| Method | Correct out of 3,000 | Accuracy | Training time |
|---|---:|---:|---:|
| Transformer encoder | 2,218 | 73.9% | 29.46 s |
| GRU | 2,225 | 74.2% | 4.87 s |
| XGBoost with counts, recency and last three events | 1,736 | 57.9% | 0.12 s |
| XGBoost with first-task counts added | 2,215 | 73.8% | 0.13 s |
| Most frequent first task | 2,232 | 74.4% | No training |

Timings come from one laptop CPU run using two threads. **Precision** asks how often a particular suggestion was right. The Transformer picked “Move to savings” 529 times and got it right 390 times (73.7%).

The Transformer got 482 more answers right than the basic tree model. Giving the trees counts of how often each task came first reduced that gap to three. The neural networks learned a useful pattern from event sequences. Once I knew which pattern mattered, I could capture it with a simple count.

**What limits accuracy?** Even knowing the customer's usual task would give about 80% accuracy on average under these rules. Three visits give us an imperfect view of that preference. This is a controlled example with six choices and strong routines. The score cannot be compared directly with an eight-event forecast or treated as an expected banking industry result.

## 5. Why didn’t the larger Transformer do better?

The GRU got **seven more predictions right out of 3,000**. It got 51 right that the Transformer missed, while the Transformer got 44 right that the GRU missed.

I gave both networks just three past visits. In the simulation, customers choose their usual task 80% of the time. A running memory can capture that routine. The Transformer can compare events much farther apart, but these short histories give it little opportunity to use that strength.

**Could the lead be down to chance?** I drew 10,000 new samples from the test group, keeping each customer’s two predictions together. The middle 95% of results ranged from the GRU trailing by 0.4 percentage points to leading by 0.9. Either model could come out ahead. This check covers variation in test customers only. I trained each network once.

The GRU took about one-sixth of the Transformer’s training time on this laptop. I’d test the repeat rule first because it got 2,232 right with no training. I’d revisit the networks with longer histories where routines change around payday or vary across products.

## 6. What would I recommend?

My first step would be to evaluate later weeks of real sessions. I’d collect anonymous customer and visit IDs, timestamps, eligible shortcuts, what appeared on screen, and task completions or exits. I’d compare new and returning customers and retrain on progressively larger samples to see whether more history improves results.

Predicting what customers usually do answers only half the question. To learn **which action Finora should take**, I’d randomly assign customers to the existing layout or the repeat-rule shortcut. I’d compare completion rates, time to finish and accidental taps. I’d add a neural version only if it improves on the rule in later data and justifies its running cost.
