# Who should get a £2 card reward?

**Pilot the offer with occasional card users.** In the simulation, reaching 20,000 customers selected by expected behavior change generated an estimated **£16,176 gain**. Sending the same number of offers to frequent spenders produced a **£31,596 loss**. In plain terms, rewarding people who would have hit five purchases anyway is what loses the money.

## What is uplift modeling?

**Uplift modeling estimates how much an offer changes the chance of a customer taking an action.** It helps a team decide who should receive the offer when it cannot afford to reach everyone.

Imagine sending a reward for making five purchases. Here’s a simplified example with 100 people in each comparison group.

| Customer group | Reach five without the offer | Reach five with the offer | Estimated uplift |
|---|---:|---:|---:|
| Frequent shoppers | 80 of 100 | 82 of 100 | 2 extra per 100 |
| Occasional shoppers | 20 of 100 | 30 of 100 | 10 extra per 100 |

Frequent shoppers are more likely to reach five purchases. But if Finora can send only 100 offers, it expects **five times as many additional qualifiers** by choosing occasional shoppers. It also pays fewer rewards to people who would have qualified anyway.

### How does the model learn?

1. **Compare similar customers.** We cannot observe the same person both receiving and missing the offer. Randomly assigning the offer within each customer group gives us a comparison.
2. **Estimate the change.** For each group, subtract the percentage who qualified without the offer from the percentage who qualified with it. That gap is the group’s uplift score.
3. **Use the scores to choose an audience.** This model gives new customers the score for their group and prioritizes the highest scores. It cannot identify exactly which individuals changed their minds.
4. **Check the decision on separate data.** Compare the extra customers who qualified and the cost of all rewards paid. The biggest behavior change may still be too expensive.

A streaming service could use the same approach to decide which subscribers to offer a renewal discount. If someone is already likely to renew, the discount may simply reduce revenue.

## 1. Define the decision

Finora wants more customers to make at least five card purchases in 30 days. Customers who receive the offer earn £2 once they reach five purchases. The bank pays everyone who qualifies, including people who would have reached five anyway.

This creates a targeting problem. Someone who already makes ten purchases a month is likely to earn the reward, but the bank may gain nothing by paying them.

## 2. Learn from a randomized campaign

I simulated 320,000 customers in eight equally sized groups based on two facts known before launch. How often did they use the card in the previous 30 days? Did they receive a direct deposit?

Within each group, half received the offer and half continued as usual. I used 240,000 customers to choose the audiences and set aside 80,000 to evaluate those choices. Keeping the evaluation data separate helps reveal whether a promising pattern holds up with different customers.

## 3. Compare two ways to choose customers

**Likelihood** asks who would reach five purchases without a reward. **Uplift** asks how much more likely a group is to reach five because of the offer. I estimated uplift by subtracting the usual success rate from the rate among customers offered the reward.

The same distinction matters for subscription discounts. Customers most likely to renew may have the least need for a discount.

This is the difference between **propensity modeling** and **uplift modeling**. The first predicts a person’s likelihood of acting under a given condition. For this comparison, I used the share who qualified without an offer. The second estimates how much the offer changes that likelihood.

Both targeting methods selected two groups. Likelihood picked customers already making five or more purchases. Uplift picked the following groups, shown here with their results in the separate evaluation audience.

| Prior 30 days | Reached five without reward | Reached five with offer | Extra qualifiers per 10,000 offers |
|---|---:|---:|---:|
| 1–2 purchases, direct deposit | 20.24% | 29.92% | 968 |
| 3–4 purchases, no direct deposit | 31.72% | 44.18% | 1,246 |

These are group averages. We cannot tell which individual customers would have behaved differently.

## 4. Count the rewards paid to existing users

I assumed each additional customer reaching five purchases contributes £14 in future earnings before rewards. I multiplied the extra qualifiers by £14, then deducted £2 for every qualifying customer who received the offer.

| Strategy | Offers | Extra qualifiers | Rewards paid | Estimated net gain |
|---|---:|---:|---:|---:|
| No campaign | 0 | 0 | £0 | £0 |
| Everyone | 80,000 | 3,344 | £61,716 | −£14,900 |
| Likely spenders | 20,000 | 32 | £32,044 | −£31,596 |
| **Highest uplift** | **20,000** | **2,214** | **£14,820** | **+£16,176** |

Each row projects a different decision for the same 80,000 customers. The targeted campaigns send the same number of offers, but their costs differ because only qualifying customers earn rewards.

## 5. Decide what to test next

**Run a randomized pilot in the two selected groups.** Keep a comparison group without the reward and track spending for another 60 days after the offer ends. Check whether customers keep using the card or simply move purchases forward.

At the observed response rates, each extra qualifier needs to generate about **£6.69** to cover rewards alone. Include delivery and servicing costs before expanding. The £14 assumption is unverified, and making five purchases does not establish lasting value.

The simulation deliberately gives some groups a stronger response. It demonstrates how to evaluate a targeting rule. A real campaign would need fresh evidence before using these groups.

[Analysis and uncertainty](analysis.ipynb) · [Python model](uplift.py)
