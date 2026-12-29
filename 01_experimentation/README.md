# Should Finora offer a free month of Premium?

**Keep the £9.99 monthly offer.** The free month would cost Finora more than the extra subscriptions bring in, a projected shortfall of £39,360 for every million offers. In plain terms, too many of the people who took the free month would have paid anyway.

## What is an A/B test?

An A/B test randomly assigns people to two versions of an experience. One group gets the usual version, called the **control**. The other gets the proposed change, called the **treatment**. Random assignment gives both groups a similar mix of people on average, making it easier to separate the effect of the change from differences customers brought with them.

Imagine a retailer testing a checkout reminder. These are illustrative numbers.

| Checkout experience | Shoppers assigned | Completed orders | Share who ordered |
|---|---:|---:|---:|
| Usual checkout | 1,000 | 100 | 10% |
| Checkout with reminder | 1,000 | 120 | 12% |

Subtract the usual order rate from the reminder rate. The estimated gain is **2 percentage points**, or 20 extra orders per 1,000 shoppers. Relative to the original 100 orders, that is a **20% increase**. Both figures describe the same change.

The next questions are whether chance could explain the gap and whether the extra orders cover the cost. Finora faces those same questions with subscriptions.

## Business context

Finora is a fictional UK bank. Its product team wants more long-term paying customers. A free trial could persuade some people to subscribe, but it would also delay payments from customers already willing to pay.

## 1. Set up a fair comparison

I simulated one million active customers who had never subscribed to Premium. Half received the usual £9.99 offer. The other half could start a 30-day free trial before paying the same monthly price. Both groups received the same campaign schedule.

I grouped customers by card activity and whether they had viewed Premium pricing. I then assigned offers at random within each group. This kept the two audiences comparable on spending habits and prior interest.

## 2. Check the groups before comparing results

I checked the assignment process first, then compared the planned customer list with the actual groups. SQL confirmed one assignment per person and the exact planned split in each of six segments. A 50/50 total alone could hide a problem, such as every frequent card user getting the free offer.

The [randomization review](docs/experiment_design.md#how-i-check-random-assignment) explains how I check a campaign tool, customer history, delivery and tracking. The same process applies to an email reminder or a new onboarding screen.

## 3. Measure paid subscriptions

I compared the share of each group with a paid subscription on day 90. That gave trial customers time to face a real payment decision. I included everyone assigned an offer, even those who ignored it, because Finora needs to know the effect of sending the campaign to its entire audience.

![Sign-ups rose from 4.08% to 9.20%. Paid subscriptions on day 90 rose from 2.61% to 2.81%.](figures/adoption.png)

## 4. Compare the gain with the cost

I divided the campaign cost by the expected earnings from one extra subscriber. That gave the number of extra subscribers needed to break even.

For every 10,000 offers, the trial added **20 paying customers** by day 90. Finora needed **25** to break even.

![Projected contribution of £160,640 falls £39,360 short of the £200,000 campaign cost.](figures/shortfall.png)

This projection assumes each extra paying customer contributes £80 after day 90. At the observed sign-up and retention rates, Finora would need about £100 each to break even.

## 5. Did the trial meet the bank’s limits?

| Measure | Change with the free month | Bank’s limit | Verdict |
|---|---:|---:|---|
| Earnings per customer over 90 days | 34p less | 20p loss | **Loss too high** |
| Support cases per 10,000 customers | 12 more | 20 more | Within limit |
| Refund requests per 10,000 customers | 3 more | 15 more | Within limit |
| Account closures per 10,000 customers | 2 more | 5 more | **Still uncertain** |

In plain terms, the free month costs the bank more per customer than it is willing to lose. We saw about two extra account closures per 10,000 customers, but the results are also consistent with six extra. That would break the bank’s limit, so this one stays unresolved.

## 6. Business recommendation

**Keep the current offer.** The extra subscriptions fell short of the break-even target, and the loss per customer exceeded the bank’s limit. The trial also left too much uncertainty about account closures.

Before testing a shorter trial, Finance should check whether earlier billing could bring the loss below 20p per customer. The product team should keep the pre-billing reminder and track account closures through day 90.

These estimates come from simulated behavior. A live decision would require Finora’s actual renewal rates, customer costs and closure history.

[One-page summary](Finora.pdf) · [Experiment design](docs/experiment_design.md) · [Metric definitions](docs/metric_definitions.md) · [Sample size analysis](notebooks/01_power_analysis.ipynb) · [Results](notebooks/02_trial_results.ipynb) · [SQL](sql/customer_outcomes.sql)
