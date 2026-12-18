# Use-case prioritisation (anonymized and modified scenario)

24 contact reasons, 285,700 contacts a month, R$ 18.9M a year in handling cost.

Inputs are anonymized and modified from real operations; some values are modeled for scenario analysis. All values below are illustrative model outputs, not realized or validated savings.

## Headline

- Under these assumptions, the roadmap estimates **R$ 6.6M in illustrative annual net value** after modeled build costs and AI error costs.
- Only 10 of 24 reasons are best handled by full automation. 8 are better fixed at the source (R$ 1.2M of the value), 2 get AI assistance and 4 stay with people.
- In this scenario, automating the 10 busiest reasons estimates R$ 5.2M in annual net value, against R$ 6.6M for the recommended plan.
- 6 reasons are blocked from full automation by rule (regulated, complex or very expensive to get wrong).

![Opportunity map](opportunity_map.png)

## Wave 1: start here

| reason        | recommendation   | net_value   |
|:--------------|:-----------------|:------------|
| order_status  | automate         | R$ 1.7M     |
| late_delivery | automate         | R$ 754k     |
| refund_status | automate         | R$ 681k     |
| missing_item  | automate         | R$ 566k     |

## Every recommendation

| reason                 | recommendation   | runner_up   | net_value   | wave   | recommendation_holds   |
|:-----------------------|:-----------------|:------------|:------------|:-------|:-----------------------|
| order_status           | automate         | fix         | R$ 1.7M     | Wave 1 | 98%                    |
| late_delivery          | automate         | assist      | R$ 754k     | Wave 1 | 100%                   |
| refund_status          | automate         | fix         | R$ 681k     | Wave 1 | 100%                   |
| missing_item           | automate         | assist      | R$ 566k     | Wave 1 | 100%                   |
| cancel_order           | automate         | fix         | R$ 357k     | Wave 2 | 97%                    |
| coupon_not_applied     | automate         | fix         | R$ 330k     | Wave 2 | 78%                    |
| wrong_item             | automate         | assist      | R$ 293k     | Wave 2 | 100%                   |
| payment_failed         | fix              | automate    | R$ 282k     | Wave 2 | 91%                    |
| promo_rules_question   | automate         | fix         | R$ 269k     | Wave 2 | 98%                    |
| unrecognised_charge    | fix              | keep        | R$ 228k     | Wave 2 | 100%                   |
| login_problem          | automate         | fix         | R$ 199k     | Wave 2 | 80%                    |
| refund_request         | automate         | assist      | R$ 167k     | Wave 2 | 26%                    |
| fee_complaint          | fix              | automate    | R$ 156k     | Wave 2 | 78%                    |
| duplicate_charge       | fix              | keep        | R$ 146k     | Wave 2 | 89%                    |
| address_change         | fix              | automate    | R$ 127k     | Wave 2 | 43%                    |
| partner_payout         | fix              | assist      | R$ 108k     | Wave 2 | 92%                    |
| account_blocked        | fix              | keep        | R$ 101k     | Wave 2 | 75%                    |
| delivery_area_question | fix              | automate    | R$ 40k      | Wave 3 | 57%                    |
| app_crash              | assist           | keep        | R$ 19k      | Wave 3 | 82%                    |
| partner_onboarding     | assist           | fix         | R$ 8k       | Wave 3 | 50%                    |
| courier_behaviour      | keep             | assist      | R$ 0k       | Wave 3 | 100%                   |
| food_safety_complaint  | keep             | fix         | R$ 0k       | Wave 3 | 100%                   |
| feedback_suggestion    | keep             | fix         | R$ 0k       | Wave 3 | 100%                   |
| data_privacy_request   | keep             | fix         | R$ 0k       | Wave 3 | 100%                   |

## How much to trust it

Each of 1,000 runs re-prices everything with the share the AI can resolve between 70% and 120% of the assumption, the AI error rate between 0.8x and 2x, and the share of contacts a fix would remove between 50% and 120% of the assumption. `recommendation_holds` is how often the call stayed the same.

- 6 of the reasons worth more than R$ 50k have a recommendation that holds in fewer than 80% of runs: coupon_not_applied, login_problem, refund_request, fee_complaint, address_change, account_blocked.

![Robustness](robustness.png)

## Assumptions

- months: 12
- assist_time_saved: 0.25
- assist_coverage: 0.8
- assist_error_factor: 0.2
- base_error_rate: 0.03
- automate_cost: 150,000
- assist_cost: 60,000
- max_error_cost_to_automate: 100
- max_complexity_to_automate: 3
