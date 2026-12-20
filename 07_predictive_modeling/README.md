# Which cardholders are likely to stop making purchases?

**Pilot a support message with customers ranked by Random Forest.** With room to contact 1,000 people, the model identified 477 who went on to make no purchases for 30 days. Choosing people who had gone longest without a purchase identified 347. That gives the team 130 more opportunities to help. How many customers would respond is still unknown.

*Finora · 60,000 simulated cardholders · March through August 2026*

[Step-by-step notebook](analysis.ipynb) · [Simulation and models](retention.py) · [Checks](test_retention.py)

![Of 1,000 selected customers, 191 would be expected to go inactive under random selection, compared with 347 using the longest gap and 477 using Random Forest.](targeting.png)

## 1. What are we predicting?

Predictive modeling uses patterns in past behavior to estimate what might happen next. A retailer might predict who will reorder. A subscription service might predict who will miss a renewal.

Finora has 10,000 active cardholders each month and can contact 1,000. I defined active as making at least one purchase in the previous 30 days. The outcome is **zero purchases in the next 30 days**. A temporary pause counts, even if the account stays open.

## 2. What could the team know on decision day?

I simulated daily purchase counts for six separate groups of customers. Some normally shop less often. Others slow down or experience payment problems. These patterns are assumptions built into the simulation, so the results tell us how the approach works here. Finora would need to validate it on real transactions before launch.

I turned 60 days of history into five inputs. This is called **feature engineering**.

| Input | Why it might help |
|---|---|
| Days since the last purchase | A long gap can be an early warning. |
| Purchases in the last 30 days | How often does the customer use the card now? |
| Purchases in the preceding 30 days | Is that frequency typical for this person? |
| Declined attempts in the last 30 days | A customer may be trying to use the card and running into problems. |
| Spending in the last 30 days | The same purchase count can represent very different levels of use. |

I kept the next 30 days separate. Including a future transaction date would give the model part of the answer, a mistake called **data leakage**.

## 3. Which approach earned a pilot?

I trained the models on March through June and used July to select the one that found the most inactive customers in 1,000 places. I then checked the same models on August customers who had played no part in that choice.

| Approach | How it ranks customers | July | August |
|---|---|---:|---:|
| Longest gap | Start with the earliest last purchase | 349 | 347 |
| Logistic regression | Combine the five clues into one risk estimate | 414 | 421 |
| Random Forest | Average the predictions of many decision trees | **461** | **477** |
| XGBoost | Build trees in sequence to correct earlier mistakes | 458 | 479 |

Random Forest won July by three customers. XGBoost led August by two. I kept the July choice because switching after seeing August would undermine the independent check. I would treat the two models as close contenders.

## 4. How much did the ranking help?

Of the 10,000 August cardholders, 1,908 went inactive.

| Measure | Random Forest | What it tells the team |
|---|---:|---|
| Precision | 47.7% | Of the 1,000 selected, 477 went inactive and 523 kept spending. |
| Recall | 25.0% | The list captured one in four future inactive customers. It missed 1,431. |
| Lift | 2.5× | The selected group’s inactivity rate was two and a half times the overall rate. |
| ROC-AUC | 0.747 | Given one inactive and one active customer, the model ranked the inactive one higher about three times in four, giving half credit for ties. |

**Can we trust the percentages?** The model predicted 44.2% inactivity for the contact list. The actual rate was 47.7%. Checking how closely predictions match reality is called calibration. I would use the ranking for a pilot and check more months before forecasting campaign volume from these scores.

## 5. Why flag someone who used the card yesterday?

The customer ranked 500th had made three purchases this month and five the month before. They also had **four declined attempts**. A team looking only at time since the last purchase would have missed them.

SHAP explains how much each input moved a prediction away from a starting estimate. Here I started with the average score for 250 training customers and introduced this customer’s details in every possible order. Averaging each input’s contribution across those orders helps account for clues that work together.

![Declined attempts raised this customer's estimated risk by 21.1 percentage points, the largest contribution.](drivers.png)

The score rose from **18.5% to 43.3%**. Declines contributed 21.1 percentage points. That explains the model’s reasoning. I would check payment failure reasons before assuming a technical issue caused someone to stop spending.

## 6. What would I recommend?

1. **Test support before offering a reward.** Among the top 1,000 eligible customers, randomly assign 500 to receive a help message and 500 to normal service. Check the split and compare prior spending and decline rates before sending.
2. **Measure actual retention.** Compare the share making a purchase in the next 30 days across everyone assigned. Check the following month for sustained activity and monitor complaints and opt-outs.
3. **Set a break-even point.** At an assumed £0.20 per message, 500 messages cost £100. If each additional active customer contributes £10, the contacted group needs 10 more active customers than the comparison group to cover costs. That is a two percentage point improvement. Check sample size before launch and plan multiple monthly groups if necessary.
4. **Monitor the ranking separately.** Check missing transactions and unusual shifts in declines before scoring. Once outcomes mature, compare precision, recall, lift and predicted versus actual rates in an untouched sample. Investigate sustained deterioration against the simple rule before retraining.

High-risk customers might be hard to influence. If the test shows a benefit, I would use [uplift modeling](../04_uplift/README.md) to investigate who changes behavior because of the message.

### Reproducibility

The [notebook](analysis.ipynb) includes the saved results. It runs from this directory with Python 3.13 and the packages in [requirements.txt](requirements.txt). XGBoost needs an OpenMP runtime on macOS. The simulation uses fixed seeds and requires no customer files. Run `python -m unittest` here to check eligibility, timing, customer separation, ranking and SHAP totals.
