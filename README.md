# Product analytics and decision science

Jordan Tasker · Senior Data Analyst

Eight case studies at Finora, a fictional UK bank, covering experimentation, causal inference, modeling and applied AI. Each one starts with a business question, uses simulated data and ends with a recommendation. Each project includes a plain-English summary, code and tests.

**Start here.** [A/B testing](01_experimentation/README.md) shows how I design and check an experiment, then turn the result into a business decision. [Predictive modeling](07_predictive_modeling/README.md) shows how I compare models with a simple baseline and test them on later customers.

## How I approach analysis

I came to analytics through a degree in modern languages. Over my last few roles, I’ve learned from working with stakeholders that the most useful analyses start with the decision a team needs to make. I explain the calculations in plain English so people can follow the reasoning, challenge the assumptions and decide what to do next without having to read the code.

| Method | Business question | How the analysis works |
|---|---|---|
| A/B testing | [Would a free trial pay for itself?](01_experimentation/README.md) | Randomly assign offers, verify the groups, then compare paid subscriptions and customer outcomes. |
| Bayesian analysis | [Is another test worth funding?](02_bayesian/README.md) | Use the first experiment to estimate the chance of profit and the value of learning more. |
| Causal inference | [Does a card change behavior?](03_causal_inference/README.md) | When customers choose for themselves, compare similar people and measure how each group changed. |
| Uplift modeling | [Who should get a card reward?](04_uplift/README.md) | Compare customers likely to spend with those whose behavior the offer could change. |
| Customer lifetime value | [Is £70 a reasonable price for a signup?](05_customer_value/README.md) | Forecast two-year earnings and check the estimate against later customers. |
| Applied AI | [Why did weekly card adoption fall?](06_applied_ai/README.md) | Flag unusual changes and separate shifts in customer mix from changes in behavior. |
| Predictive modeling | [Who is likely to stop using their card?](07_predictive_modeling/README.md) | Compare three models with a simple purchase rule and test the ranking on later customers. |
| Deep learning | [Can sequence models predict the next action?](08_sequence_modeling/README.md) | Compare a GRU and a Transformer with XGBoost on the same customer histories. |

## A/B testing — Would a free month of Premium pay for itself?

Finora, a fictional UK bank, charges £9.99 a month for Premium. A free trial could attract new subscribers, but it also gives a free month to customers who would have paid anyway.

An A/B test compares two groups chosen at random. I simulated one million customers to estimate how many more would still be paying after 90 days and whether those subscriptions would cover the cost.

![Sign-ups rose from 4.08% to 9.20%, while paid adoption rose from 2.61% to 2.81%.](01_experimentation/figures/adoption.png)

**Keep the standard offer.** The free month added about 20 paying customers per 10,000 offers. Finora needed 25 to break even. Across one million offers, the projected shortfall was **£39,360**.

[Business case and recommendations](01_experimentation/README.md) · [One-page summary](01_experimentation/Finora.pdf) · [Analysis](01_experimentation/notebooks/02_trial_results.ipynb)

## Bayesian analysis — How likely is the free trial to cover its cost?

Bayesian analysis updates our expectations as evidence comes in. At £80 per additional subscriber, the model puts the chance of covering costs at 6.5%.

| Future contribution per additional subscriber | Chance of profit |
|---:|---:|
| £80 | 6.5% |
| £100 | 51.0% |
| £120 | 85.3% |

**Check renewal behavior before funding another test.** At £80 per subscriber, even perfect information about adoption would be worth only about £740 for this campaign.

[Bayesian business case](02_bayesian/README.md) · [Model and assumptions](02_bayesian/analysis.ipynb)

## Causal inference — Does opening a debit card make customers more active?

Causal inference asks what would have happened without a change. I used customers who did not open a card to estimate how cardholders’ activity might have changed anyway.

After Finora’s simulated launch, new cardholders used the app on **0.84 more days per week** than other customers. They were already more active before launch. Matching similar customers and comparing changes over time reduced the estimated effect to **0.18 days per week**.

**Test the invitation before expanding the campaign.** A randomized test can show whether promoting the card generates enough additional earnings to justify the cost.

[Debit card business case](03_causal_inference/README.md) · [Causal analysis](03_causal_inference/analysis.ipynb)

## Uplift modeling — Who should get a £2 card reward?

[Uplift modeling](04_uplift/README.md#what-is-uplift-modeling) estimates how much an offer changes behavior. It compares similar customers who did and did not receive the offer to learn where sending it makes the biggest difference.

I compared three ways to distribute a reward for making five purchases. With 20,000 offers, targeting frequent spenders produced a projected **£31,596 loss**. Targeting the groups with the largest estimated change in behavior produced a **£16,176 gain** under the same assumptions.

**Pilot the offer with occasional users.** Check whether the additional spending lasts after the reward ends.

[Targeting decision](04_uplift/README.md) · [Uplift analysis](04_uplift/analysis.ipynb)

## Customer lifetime value — How much can Finora afford to spend on a new customer?

Customer lifetime value estimates what a customer contributes while they stay with the business. Finora needs to recover its costs within two years, so I counted only those first 24 months.

A partner quoted £70 per signup. Using customer retention and earnings by product combination, I forecast **£55.26** in two-year value. Later customers generated **£51.18** at the same product mix.

**Decline the quote.** Negotiate a smaller pilot with a lower fee and check how many customers choose each product before committing to more volume.

[Customer value case](05_customer_value/README.md) · [Forecast and validation](05_customer_value/analysis.ipynb)

## Applied AI — Why did weekly card adoption fall?

The [Root Cause Investigator](06_applied_ai/README.md) flags unusual changes and shows how much came from a shift in the customer mix. In one week, adoption fell 3.39 percentage points. A larger share of new customers accounted for 2.51 points of that decline.

**Check partner onboarding first.** Among new customers, adoption fell for those joining through partners while it rose slightly for those joining directly. The app suggests a possible explanation and a check that could rule it out.

## Predictive modeling — Which cardholders are at risk of inactivity?

A predictive model uses past behavior to estimate what might happen next. Finora can contact 1,000 of 10,000 active cardholders. I compared three models with a simple rule of starting with customers who had gone longest without a purchase.

**Pilot a support message.** Random Forest identified 477 customers who went on to make no purchases for 30 days, compared with 347 using the simple rule. A randomized test would show how many customers the message actually helps retain.

[Retention decision](07_predictive_modeling/README.md) · [Model comparison and SHAP explanation](07_predictive_modeling/analysis.ipynb)

## Deep learning — Which banking shortcut should come first?

I trained a Transformer encoder and a GRU to predict what customers do after checking their balance. Both picked up on the order of tasks across visits, even when the totals stayed the same.

**The GRU reached 74.2% accuracy and the Transformer reached 73.9%** across six possible shortcuts for 3,000 simulated test customers. A simple repeat rule reached 74.4%. I’d test the rule first and keep the networks as benchmarks for more varied customer histories.

[Sequence modeling case study](08_sequence_modeling/README.md) · [Model comparison](08_sequence_modeling/analysis.ipynb)

## Run it yourself

The code needs Python 3.13. Each project includes its own instructions where extra setup is needed.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Folders 06, 07 and 08 have their own `requirements.txt` with extra packages. Install the one for the project you want to run, then run `python -m unittest` from that folder. In `01_experimentation`, run `python -m unittest discover -s tests`. XGBoost on macOS needs an OpenMP runtime (`brew install libomp`). All data is generated from fixed seeds, so no external dataset is required.
