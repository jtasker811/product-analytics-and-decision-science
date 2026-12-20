# Finora | Root Cause Investigator

[Download the interactive dashboard (ZIP)](https://github.com/jtasker811/product-analytics-and-decision-science/raw/refs/heads/main/06_applied_ai/Finora.zip) · [Live Streamlit version](https://finora-analytics.streamlit.app/)

Unzip the download and open **Finora.html** in a browser. It includes all 480 comparisons and precomputed anomaly flags. The live version also supports follow-up questions and report downloads.

![Weekly card adoption fell by 3.39 percentage points, with 2.51 points attributable to customer mix.](preview.png)

**Investigate onboarding for new customers from partners first.** In the simulated week ending December 13, 2026, weekly card adoption fell from 57.99% to 54.61%. Most of that decline reflected a change in who was eligible. A separate drop within the new customer group merits investigation.

## What is root cause analysis?

Root cause analysis starts with a change in a business metric and narrows down what could explain it. An investigation can show where the change occurred. Confirming why it happened usually takes more evidence.

Imagine a store with 100 visitors a day. Half of returning visitors buy something, compared with one in ten first-time visitors.

| Day | Returning visitors | First-time visitors | Total buyers |
|---|---:|---:|---:|
| Monday | 80 | 20 | 42 |
| Tuesday | 50 | 50 | 30 |

Sales fell by 12 even though both groups bought at the same rates. This is a **mix effect**. The store attracted a different balance of visitors. Fixing the checkout would be premature.

## 1. Establish the baseline

The app generates 756,136 synthetic customer-week records across 113 weeks. Each weekly snapshot is independent. SQL counts eligible customers, buyers, purchases and revenue by tenure, channel, device and account type. Customers with zero purchases stay in the denominator.

Weekly card adoption is the share of eligible customers who made at least one purchase. Comparisons use either the previous week or the single week four weeks earlier.

## 2. Flag unusual changes

An **isolation forest** is a machine learning model that looks for unusual observations. Imagine sorting transactions into smaller and smaller groups by amount and time of day. An exceptionally large payment at an unusual hour may stand out after just a few splits. The model repeats this process many times.

Here it considers the size of the change and how it compares with the equivalent change 52 weeks earlier. Only earlier periods train the model. The top 5% of historical scores set the alert threshold. The short history makes this a screening aid. A flag alone cannot establish a cause or statistical significance.

## 3. Explain the movement without double counting

For each group, I measured how its share changed and how its result changed. The calculation uses the average of both weeks’ rates to value changes in share, and the average of both weeks’ shares to weight changes in rates. This splits their joint effect evenly.

| Weekly adoption by tenure | Contribution to the change |
|---|---:|
| Customer mix | −2.51 percentage points |
| Changes within tenure groups | −0.88 percentage points |
| **Total** | **−3.39 percentage points** |

The calculations use unrounded numbers. Each breakdown explains the same total. Adding device and tenure effects together would count the decline twice.

## 4. Narrow the investigation

The share of customers in their first 30 days rose from 28.2% to 34.7%. Holding the previous tenure mix fixed while applying current adoption rates gives **57.29%**. This alternative calculation answers a different question from the two-week average above.

Within the first 30 days, adoption among customers acquired through partners fell from 26.58% to 18.18%. Direct acquisition rose from 39.24% to 40.35%. The next step is to check partner traffic, card delivery, onboarding completion and declined first purchases before changing the offer.

## 5. Check the evidence

The simulation deliberately changes customer mix and adoption. The model does not see the generator’s rules. The data cannot prove a particular onboarding problem. In a production deployment I would reconcile totals against payment records and review release dates before recommending a change.

The [tests](test_investigator.py) cover all 480 main comparisons, isolated shifts in mix and behavior, missing data, future-data leakage, simulated shocks and follow-up routing.

## How the app is built

The [Streamlit interface](streamlit_app.py) runs [SQL](weekly.sql) against an in-memory SQLite database. [Python](engine.py) calculates the numbers and fits the anomaly detector. The summary uses those numbers in a fixed template. Follow-up questions select one of six views. The public deployment uses keyword matching. An optional [local Ollama connection](guide.py) can select a view by name but cannot generate SQL or change the results.

### What the AI analyst adds

A large language model (LLM) turns evidence into a written interpretation. For example, if card adoption falls, the analyst can compare acquisition channels among new customers and suggest how to test a possible explanation. The same approach could help a retailer investigate a drop in checkout completion by device.

The [optional AI analyst](finora_hypotheses.py) sends a preset business question and simulated group results to GPT-4.1 mini. Readers can inspect the evidence alongside the answer. Python displays the figures and highlights the breakdown with the widest gap between groups’ changes. The model suggests a possible explanation and a way to test it. The app withholds AI answers containing digits. An explanation can still be wrong. The analyst cannot query the database or change the calculations.

This feature requires a server-side API key. Without one, the dashboard shows calculated results only. The offline dashboard does not call an AI service.

## Streamlit in my day job

In my role as a Senior Data Analyst, I build Streamlit apps on top of our data warehouse so colleagues can answer routine questions themselves. That leaves more of the analytics team’s time for explaining why key metrics change and weighing which product decisions are worth pursuing.

I often reach for Streamlit when I want more control over how people interact with a dashboard than I typically get in Tableau. With the data ready, I can use a large language model to help draft the Python code and build a working prototype in minutes. Before release, the team still needs to verify the calculations, review permissions and test the workflow with users.

The Finora app is an independent simulation built on my own time. It uses no employer systems, code or data, and it does not describe any employer’s products, metrics or results.
