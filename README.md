# ai-use-case-prioritization

**Where should a customer-service operation use AI first, and where should it not?**

> Anonymized and modified case file based on real operations I have worked with. Identifiers and sensitive details have been removed or changed, and selected inputs are adjusted for scenario analysis. No identifiable company, customer or employee data is included.

## In one minute

| | |
|---|---|
| **Question** | An operation handles 24 kinds of contact and wants to use AI. Which ones first? Which ones should AI never touch? |
| **What I built** | A case file with the facts a deployment team collects (volume, cost, how clear the rules are, how ready the data is, cost of a wrong answer, who owns the root cause). A model prices four options for each contact reason, **automate**, **assist**, **fix the cause** or **keep with people**, and recommends the best one that is allowed. It then builds a roadmap in waves and stress-tests it. |
| **Result** | Under the case assumptions, the model estimates **R$ 6.6M in illustrative annual net value** after modeled build costs and AI error costs; this is not measured or validated savings. **Four Wave 1 reasons account for R$ 3.7M** of that scenario output (57%). Only 10 of 24 reasons are recommended for full automation. **Eight are recommended for fixing at the source**, and 4 stay with people. |
| **The surprise** | In this scenario, automating the 10 busiest reasons estimates R$ 5.2M in annual net value; the recommended plan estimates R$ 6.6M by accounting for error costs and fix-first opportunities. Both are model outputs under the stated assumptions, not realized or validated savings. |
| **The catch** | The inputs are anonymized and modified from real operations, and some values are modeled for scenario analysis. The formulas are intentionally simple. The R$ 6.6M figure is an illustrative model output, not a forecast or realized saving. The least certain input is how much a fix would remove, because that depends on another team. |

![Where AI pays off, and where it does not](results/opportunity_map.png)

## What it does

1. **Describes** each contact reason with 11 facts: volume, cost per contact, rule clarity, data readiness, complexity, customer emotion, cost of a wrong resolution, whether it is regulated, who owns the root cause, how much a fix would remove, and what the fix costs.
2. **Prices four options** per reason over a year:
   - *Automate*: the AI resolves the contact alone. It saves handling cost on the share it can resolve (clear rules x ready data x lower complexity) and loses money on its mistakes.
   - *Assist*: the AI drafts and a person decides. Savings are smaller but few errors reach the customer.
   - *Fix*: remove the cause so the contact never happens. Often the biggest lever, and not an AI one.
   - *Keep*: leave it with people.
3. **Applies guardrails.** A reason is never fully automated if it is regulated, too complex, or very expensive to get wrong. Nothing that loses money is recommended.
4. **Builds waves.** Wave 1 is clearly valuable and quick to pay back. Wave 2 is valuable. Wave 3 is later or not worth doing.
5. **Stress-tests the call.** 1,000 runs re-price everything with the AI's resolution share, its error rate and the effect of a fix moving around. `recommendation_holds` shows how often a recommendation survives.

## Results

| Wave | Reasons | Illustrative model output per year |
|---|---|---|
| Wave 1 | 4 (order status, late delivery, refund status, missing item) | R$ 3.7M |
| Wave 2 | 13 | R$ 2.8M |
| Wave 3 | 7 | R$ 0.07M |

| Best option | Reasons | Net value per year |
|---|---|---|
| Automate with AI | 10 | R$ 5.3M |
| Fix the cause | 8 | R$ 1.2M |
| AI assists a person | 2 | R$ 0.03M |
| Keep with people | 4 | none |

Six reasons are blocked from full automation by rule. In the stress test, six recommendations hold in fewer than 80% of runs (coupon not applied, login problem, refund request, fee complaint, address change, account blocked). Those are the ones to validate with a small pilot before committing. Full table in `results/report.md`.

![How solid is each recommendation](results/robustness.png)

## How I would use this in a first month of an AI deployment

- **Week 1:** collect these 11 facts with the operations, finance and product owners. Arguing over the inputs is the useful part.
- **Week 2:** run the model, show the map, and agree on Wave 1 and on what stays human.
- **Weeks 3 to 4:** start a pilot on one Wave 1 reason, with a control group (see the `impact-measurement` repo), and carry the fix-first reasons to the teams that own the cause.

## Limitations

- **Anonymized and modified inputs.** Some values are modeled for scenario analysis, so the case file is not a direct measurement of any original operation. Change `src/generate_data.py` or point `evaluate.py` at your own CSV.
- **Simple formulas.** Automation share and error rate are rules of thumb, not trained models. They are meant to be argued with.
- **Fix value is the shakiest.** It assumes a team can remove a share of the contacts at a known cost. The stress test varies it but does not make it certain.
- **The options are not exclusive.** A reason can be fixed and automated. The model recommends the biggest single lever and shows the runner-up.
- Customer experience beyond handling cost, such as satisfaction and churn, is not counted.

## Run it

```bash
pip install -r requirements.txt
python src/generate_data.py      # writes data/contact_reasons.csv
python src/evaluate.py           # writes results/report.md, recommendations.csv and two charts
python -m pytest -q              # 5 tests
```

```
src/generate_data.py   the case file: 24 contact reasons with 11 facts each
src/scoring.py         prices the four options, applies guardrails, builds waves, stress test
src/evaluate.py        roadmap, comparison with the "busiest first" plan, charts, report
tests/                 guardrails, monotonic value, no loss-making recommendation, stress test
```

MIT license.
