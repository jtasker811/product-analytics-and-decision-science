# Does opening a debit card make customers more active?

**Test a targeted invitation before expanding the campaign.** New cardholders used the app on 0.84 more days per week than other customers. After accounting for how active they already were, the estimated increase was **0.18 days per week**, or roughly one extra active day every five to six weeks. In plain terms, most of the gap came from the kind of customers who open cards, not from the card itself, so heavy promotion may not pay off.

*Finora · Simulated debit card launch · 40,000 eligible customers*

## What is causal inference?

Causal inference asks how much of a change an action actually caused. The missing piece is what would have happened to the same people without that action. Analysts call this the **counterfactual**.

Imagine a retailer extending opening hours at its busiest stores. To estimate what those stores might have sold under their old hours, the team finds similar stores that kept their hours unchanged.

| Average weekly orders per store | Before | After | Change |
|---|---:|---:|---:|
| Extended hours | 110 | 140 | 30 more |
| Usual hours | 100 | 120 | 20 more |

The stores with longer hours finished 20 orders ahead. They already had a 10-order lead. Subtracting the two changes leaves **10 additional orders per store** potentially attributable to longer hours.

This comparison depends on both groups having similar underlying trends. A local festival near only the stores with longer hours could also explain the gain.

## Why the comparison matters

Finora is considering spending more to promote its new debit card. Customers chose whether to open one at launch. People who already use the app often may be more likely to want a card, so crediting the card for the entire gap could lead the bank to overspend.

I measured the number of days each week a customer used the app. Opening it five times on Monday counts as one active day.

## 1. Identify selection bias

Selection bias can make a product look more effective when people who choose it were already more engaged. The same issue arises when comparing loyalty program members with other shoppers. Frequent shoppers may be the first to join.

## 2. Find comparable customers

I paired each new cardholder with a customer who had a similar likelihood of opening a card but did not open one. I estimated that likelihood from account age, salary deposits, transfers and earlier app activity. This gave me 7,874 pairs. I excluded 113 cardholders without a close match.

This is called **propensity score matching**. It balances characteristics the bank can observe. It cannot account for a private intention to start using Finora as a primary bank.

## 3. Compare changes over time

I then compared how both groups changed over the same weeks. This accounts for increases that would have happened across the bank anyway, provided both groups would have followed similar trends without the card.

![Both groups rose after launch, with a larger increase for cardholders.](activity.png)

| Average active days per week | 4 weeks before launch | 8 weeks after launch | Change |
|---|---:|---:|---:|
| New cardholders | 2.51 | 2.93 | +0.41 |
| Similar customers without a card | 2.51 | 2.73 | +0.23 |
| **Additional increase for cardholders** | | | **+0.18** |

Changes use unrounded averages. The initial 0.84-day gap compares all customers after launch. The table uses only matched customers.

This approach is called **difference-in-differences**. I calculated the change for cardholders, then subtracted the change among similar customers without cards. A retailer could use the same method to compare sales growth in stores with and without a new checkout system.

## 4. Check whether the comparison is credible

The **parallel trends assumption** means that without the launch, both groups would have changed at a similar pace. I checked earlier weeks for signs that the groups were already moving apart.

The groups moved slightly differently before launch. In a comparison using only earlier weeks, cardholders’ activity fell by 0.025 days per week relative to their peers. That small difference gives us a reason to treat the estimate as approximate.

A separate simulation shows why this matters. When only cardholders also received an unrelated campaign at launch, the method attributed **0.33 days** to the card even though the card itself still added about **0.18 days**. Matching cannot separate two changes that happen to the same people at the same time.

## 5. Business recommendation

**Run a randomized invitation test.** Keep card access open to everyone and randomly select half the eligible customers to receive an invitation. Compare all invited customers with everyone assigned to the usual experience, including people who ignore the message.

Measure card openings, active days and earnings after rewards and servicing costs. Expand only if the additional earnings cover the campaign cost and complaints stay within the agreed limit. This test would measure the value of sending invitations. Opening a card would still be a customer choice.

[Analysis and diagnostic checks](analysis.ipynb) · [Simulation and matching code](study.py)
