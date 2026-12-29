# Is £70 a reasonable price for a new customer?

**Decline the £70 quote.** A marketing partner wants £70 per new Finora account. I estimate the bank would recover **£55.26** in the first two years. For 10,000 signups, that leaves a projected **£147,376 shortfall**. In plain terms, the partner is charging more for each signup than the bank earns back from that customer within two years.

## What is customer lifetime value?

Customer lifetime value, or **LTV**, estimates how much a customer contributes over the time they stay with a business. Start with what the customer pays, subtract what it costs to serve them, then account for how long they are likely to stay.

Consider two gym memberships with the same £60 signup marketing cost. This simple example ignores the timing of payments.

| Plan | Monthly earnings after service costs | Time as a member | Total contribution | After marketing cost |
|---|---:|---:|---:|---:|
| Basic | £8 | 12 months | £96 | £36 gain |
| Premium | £15 | 3 months | £45 | £15 loss |

The basic plan earns less each month but more over the relationship. That changes how much the gym can afford to spend attracting each member.

**Customer acquisition cost** is the amount spent to win one new customer. A £600 campaign that brings in ten new members costs £60 per signup. Comparing that cost with contribution shows whether the business earns its money back.

## 1. Set the time limit

Finora wants to recover what it spends on a new customer within two years. I counted earnings over those 24 months only. A customer might remain profitable for years afterward and still miss this deadline.

## 2. Compare customers from the day they joined

I simulated 48,000 customers and grouped them by the products they chose at signup. All started with a bank account. Some also chose a debit card, savings or both. Using signup choices keeps customers who leave early in the comparison. Grouping by products added later would favor customers who stayed long enough to add them.

A **cohort** is a group that starts around the same time. I used four monthly cohorts to forecast value and reserved two later cohorts to check the forecast. The first four had completed two years before the later customers joined.

## 3. Estimate how much each signup contributes

Each month I deducted the variable costs of serving customers from the revenue they generated. Closed accounts contributed zero. I divided the total by everyone who originally signed up, so lost customers still counted.

I then converted future earnings into today’s money using an assumed 10% annual discount rate. This accounts for paying the partner upfront and earning the money back gradually.

![Estimated two-year contribution by signup products compared with the partner price](value.png)

| Products at signup | Still active in month 24 | Two-year value | After £70 fee |
|---|---:|---:|---:|
| Account only | 24.4% | £29.70 | −£40.30 |
| Account and card | 43.5% | £70.30 | +£0.30 |
| Account and savings | 55.7% | £55.59 | −£14.41 |
| Account, card and savings | 63.7% | £104.39 | +£34.39 |

Savings customers stayed longer than card customers, yet generated less. The extra months did not make up for lower monthly earnings.

## 4. Price the audience the partner expects to bring in

The proposed mix is 40% account only, 35% card, 15% savings and 10% both. I gave each group its expected share of signups when calculating the average. The bank would recover an estimated **£34.63 after one year** and **£55.26 after two**.

If 15 out of every 100 signups chose only an account instead of adding a card, the estimate would fall to **£49.17**. The partner’s customer mix matters as much to the negotiation as the headline fee.

## 5. Check the forecast against later customers

I left the original forecast unchanged and compared it with what later customers generated, using the same proposed mix. The later customers left sooner and generated less revenue. Their two-year value was **£51.18**, so the original estimate was **£4.08 too high**.

## 6. Negotiate a smaller pilot

In the later cohorts, the less favorable mix would return **£45.47**. I would negotiate below that figure for a limited pilot, allowing room for any additional campaign costs and the bank’s required profit. Even £45.47 only breaks even in that scenario.

Track the actual signup mix, monthly account closures and earnings before committing to more volume. Customers chose their own products, so the higher value of multi-product customers does not establish that promoting another product would cause the same gain.

Finora and the partner proposal are fictional. The simulation assumes complete histories, permanent account closure and no additional acquisition costs beyond the fee.

[Forecast and validation](analysis.ipynb) · [Python model](value.py)
