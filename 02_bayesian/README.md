# How likely is the free trial to pay for itself?

**Keep the standard £9.99 offer.** The free month has an estimated **6.5% chance of covering its cost** if each additional paying customer contributes £80 after day 90. In plain terms, the free month is unlikely to earn its money back, and the odds only turn even if each new subscriber is worth about £100.

## What is Bayesian analysis?

Bayesian analysis combines what we believed before seeing new evidence with what the data tells us. It gives more weight to outcomes that fit the evidence. This lets a team ask how likely it is to clear a business target.

Imagine a retailer deciding whether to repeat a coupon campaign. Here is a simplified example of 100 possible outcomes drawn from an updated model.

| Outcome after coupon costs | How often it appears |
|---|---:|
| Earn £100 | 70 times |
| Lose £300 | 30 times |

The model gives the campaign a **70% chance of profit**. Yet the profitable outcomes earn £7,000 in total, while the losses cost £9,000. Spread the difference across 100 outcomes and the average is a **£20 loss**.

That average is the **expected value**. It accounts for how often each outcome occurs and how much money is at stake. A high chance of success can still be a poor bet when the downside is large.

## 1. Identify what the first test left open

In [Finora’s simulated experiment](../01_experimentation/README.md), 14,061 customers in the trial group had paid coverage on day 90, compared with 13,057 in the standard group. Each group had 500,000 customers.

That works out to about 20 extra paying customers per 10,000 offers. The bank needed 25. The original analysis left open the possibility that the true gain was high enough to cover costs. How much weight should the bank give that possibility?

## 2. Update expectations with the evidence

Bayesian analysis starts with a view of what might happen and updates it using observed results. A support team could use the same approach to estimate the chance of exceeding staffing capacity after a product launch.

I started with no preference for any subscription rate. Once the data came in, rates close to the observed results carried much more weight. I repeated the analysis starting closer to the bank’s historical expectation. The chance of profit moved from 6.5% to 6.4%, so the starting assumption made little difference.

## 3. Translate subscription rates into money

I used a Bayesian model to estimate which subscription rates were plausible given the results. I compared customers with similar card activity and prior interest in Premium, then combined the six groups according to their share of the audience.

For each of 250,000 possible comparisons, I calculated how much the extra subscriptions would earn and deducted the campaign cost once. At £80 per subscriber, roughly 65 in every 1,000 comparisons came out ahead.

These probabilities describe uncertainty about the average return under each scenario. They assume the same customer mix and a fixed cost and subscriber value. All customer records are simulated.

## 4. What would change the decision?

The largest commercial unknown is how much new subscribers will contribute after the experiment ends. The table holds the campaign cost at £200,000 for one million offers.

| Future contribution per extra subscriber | Chance of profit | Expected result |
|---:|---:|---:|
| £60 | Under 0.1% | £79,500 loss |
| **£80 (planning estimate)** | **6.5%** | **£39,400 loss** |
| £100 | 51.0% | £800 gain |
| £120 | 85.3% | £40,900 gain |

Even at £100, the campaign is about as likely to lose money as it is to make money. The bank would need strong evidence that customers keep paying beyond the trial before relying on the higher estimates.

## 5. Is another test worth paying for?

At £80 per subscriber, keeping the standard offer risks missing out on about **£740 in potential gains on average**. That is the most that extra certainty about adoption could ever be worth for this one campaign, so another test of the same offer is not worth paying for.

**Skip a repeat of the same test.** Finance should first use renewal and servicing records to check the £80 assumption. Product should investigate a shorter trial only if it can reduce the first 90 days’ lost earnings from 34p per customer to within the 20p limit. Account closure risk also remains unresolved.

[Model and assumptions](analysis.ipynb) · [Python calculations](decision.py)
