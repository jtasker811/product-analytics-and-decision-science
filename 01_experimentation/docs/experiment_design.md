# How the test would work

**Decision** — Should Finora replace its standard Premium campaign with a 30-day trial?

## What makes an experiment a fair comparison?

A randomized experiment lets chance determine who gets each offer. This reduces the risk that a customer’s existing interest drives the result. For example, if only recent visitors to a pricing page received a discount, higher sales might simply reflect their earlier interest.

The **unit of randomization** is the thing assigned to one group. Here it is a customer. A customer with a phone and a tablet must see the same offer on both. A store testing new signage would instead assign whole stores because shoppers share the same signs.

## Who qualifies?

Check eligibility once, before the offer. Include open, unrestricted Standard accounts at least 90 days old with permission for the campaign channels. Exclude previous Premium subscribers and anyone previously given a trial.

Require an authenticated login or a completed financial transaction in the last 30 days. Count purchases, transfers, direct debits, cash withdrawals and salary deposits. Exclude failures, reversals and interest adjustments.

## What changes?

Assign each customer once before sending anything. Keep the assignment across devices. Split each group below equally between offers using shuffled blocks and a recorded random seed.

- Split by whether customers viewed Premium pricing in the past 90 days.
- Within each group, split by completed card purchases in the past 30 days (0–9, 10–29 or 30+).

Check these six groups against historical data before locking the plan. Keep them if they predict adoption and have enough customers.

Both groups get the same campaign schedule. The usual offer costs £9.99 immediately. The trial offer lasts seven days after assignment and gives 30 free days from activation. Show the first charge date, remind customers three days beforehand and allow cancellation anytime. After the offer closes, standard pricing applies.

## How I check random assignment

Randomization means chance decides who receives each offer. This helps prevent a marketing team from unintentionally sending the trial to people already likely to subscribe. Two perfectly equal groups could still be biased if the most active customers all received the trial.

### 1. Verify how the groups were created

Before launch, save the eligible customer list and the intended split. Confirm that the campaign tool assigns by stable customer ID before any message is sent. Check that reentry, another device or a second channel cannot change the assignment.

Finora uses **stratified randomization**. Customers are grouped by prior interest and card activity, then offer labels are shuffled within each group. This keeps those characteristics balanced. The simulation records the starting number for the shuffle so the assignment can be reproduced. In a live campaign I would review the configuration and keep a timestamped copy of the original assignments.

### 2. Reconcile the audience in SQL

Compare the saved list against the assignment log in both directions. Look for missing customers, unexpected IDs, duplicates and people assigned to both offers. Count everyone assigned, including customers whose messages bounced. Starting with message opens would select people based on behavior after assignment.

The [SQL audit](../sql/assignment_audit.sql) and [validation code](../src/audit.py) check the simulated roster. All one million planned IDs appeared once. Every segment had its expected counts. For a live test the roster would come from a separate eligibility snapshot.

### 3. Compare actual and planned group sizes

A **sample ratio mismatch** means the split differs from the plan by more than chance would reasonably explain. The right check depends on the assignment method.

| Assignment method | What I check |
|---|---|
| Fixed quotas, as in Finora | Each completed group must match the promised counts exactly. A mismatch triggers an investigation. |
| Independent random choice for each customer | Small differences are expected. A chi-square goodness-of-fit test compares actual counts with expected counts, taking the audience size into account. |

For example, an independent 50/50 split of 10,000 people could easily produce 5,020 and 4,980. A split of 5,500 and 4,500 would be extremely unlikely. I would set the alert threshold before launch, check overall totals and planned segments, and investigate any alert before interpreting outcomes.

### 4. Check who landed in each group

Compare only information recorded before assignment. For a card campaign I would compare prior swipe counts, available balances, account age and the share receiving direct deposits.

A **standardized mean difference** puts gaps measured in dollars, days or counts on a common scale. Divide the gap between the two averages by the typical spread within the groups. A gap above one tenth of that spread is a common review flag. It cannot tell us by itself whether the assignment process failed. I would also inspect unusually large balances and the share with zero swipes.

Finora balances the six planned segments by construction. The simulation has no separate live CRM history to audit. These additional balance checks are part of the live design.

### 5. Verify delivery and tracking

Before a major launch, an **A/A test** can send the same experience to two randomly assigned groups. A persistent gap can expose tracking problems. For example, one message template might fail to record clicks on Android.

During the test, check whether either group received the wrong offer and whether records disappeared between assignment, delivery and billing. If assignment is balanced but billing records are missing from one group, investigate the data pipeline first.

### 6. Decide whether the comparison is credible

Pause interpretation if unexplained differences remain. Trace exclusions, duplicate identities and routing rules. Document the cause and rerun the test if a valid comparison cannot be recovered. Never reshuffle customers to make the results look balanced.

When the checks pass, analyze everyone in the group originally assigned. This is **intention-to-treat**. It estimates what happens when the bank offers the campaign, including the reality that some customers ignore it.

## How we decide

**Power** is how often a test would detect a real improvement of a chosen size. With 90% power, about 90 of 100 comparable experiments would detect that improvement if it existed. A **two-sided test** looks for changes in either direction. The 5% threshold limits how often the test would flag a change when there is none, assuming one planned analysis and a valid design.

A **confidence interval** describes how precisely the effect was measured. If a campaign needs 25 extra customers per 10,000 offers, an estimated range from 14 to 26 leaves profitability open. A range from 28 to 40 clears that target. The bank must also check for harm.

Compare all assigned customers in their original group, including those who ignored the campaign. Weight each group's difference by its share of the audience. Check assignment counts, missing billing events and crossovers before interpreting results.

- Measure paid coverage 90 days after assignment. Wait for everyone to reach that date. Review longer term costs at day 180.
- Use a two-sided 5% test for a change in adoption. For rollout, require the lower end of the 95% range to exceed the break-even gain and all four safeguards to pass.
- Pause if any range crosses its limit. Investigate clear harm immediately. Do not keep extending the test until a favorable result appears.

The notebook assumes equal groups and independent customers. It gives no sample size credit for grouping or historical adjustments. The 90% goal applies separately to each check. Simulate the combined decision before setting the final sample.

## When past behavior helps (CUPED)

**CUPED** uses information recorded before a test to reduce noise in a comparison. For example, if one coupon group already spent £10 more per month and past spending predicts £6 of a later £8 gap, subtract that predictable £6. The adjusted gap is £2. The adjustment depends on the relationship between earlier and later spending, so subtracting the entire £10 would be misleading.

Some customers already spend more than others. If past spending predicts future spending, accounting for it can make the comparison more precise.

Use the 90 days before assignment. For each customer, subtract the predictable part of their distance from the average. Estimate the adjustment from the relationship between past and current outcomes across both groups. Compare the adjusted and raw estimates and their uncertainty.

Use this for repeat activity like card spending if it improves precision in historical checks. Everyone starts without Premium, so previous subscription status cannot help. Never adjust for behavior caused by the offer.
