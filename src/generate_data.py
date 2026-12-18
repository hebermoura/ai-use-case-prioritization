"""An anonymized and modified case file based on customer-service operations I have worked with.

It covers 24 contact reasons and the facts a deployment team may collect: contact volume and cost,
rule clarity, data readiness, the cost of a wrong answer, root-cause ownership and the estimated effect
and cost of a fix. Identifiers and sensitive details have been removed or changed. Some inputs are
modeled for scenario analysis, so generated results are illustrative and are not measured savings from
an original operation.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

COLUMNS = ["reason", "monthly_volume", "cost_per_contact", "rule_clarity", "data_readiness", "complexity",
           "emotion", "error_cost", "regulated", "root_cause_owner", "preventable_share", "fix_cost"]

# reason, volume/month, R$/contact, rule clarity 0-1, data readiness 0-1, complexity 1-5, emotion 1-5,
# R$ lost per wrong resolution, regulated (0/1), root-cause owner, share a fix would remove, fix cost (R$)
ROWS = [
    ("order_status",            42000, 4.2, 0.95, 0.95, 1, 2,   2, 0, "Product",    0.55,  90_000),
    ("late_delivery",           38000, 5.0, 0.80, 0.85, 2, 4,  25, 0, "Logistics",  0.20, 400_000),
    ("missing_item",            21000, 6.1, 0.85, 0.80, 2, 3,  30, 0, "Restaurants", 0.15, 250_000),
    ("wrong_item",              13000, 6.1, 0.85, 0.80, 2, 3,  30, 0, "Restaurants", 0.15, 250_000),
    ("refund_status",           19000, 4.8, 0.90, 0.90, 1, 3,  10, 0, "Payments",   0.40, 120_000),
    ("refund_request",          17000, 7.5, 0.70, 0.75, 3, 3,  60, 0, "Policy",     0.10,  60_000),
    ("coupon_not_applied",      15000, 4.5, 0.90, 0.85, 2, 3,  12, 0, "Product",    0.45, 110_000),
    ("promo_rules_question",    11000, 3.8, 0.95, 0.90, 1, 1,   3, 0, "Marketing",  0.35,  40_000),
    ("payment_failed",          14000, 5.5, 0.75, 0.80, 3, 4,  20, 0, "Payments",   0.50, 180_000),
    ("duplicate_charge",         6000, 8.0, 0.80, 0.85, 3, 5,  90, 1, "Payments",   0.60, 200_000),
    ("unrecognised_charge",      7000, 9.0, 0.60, 0.70, 4, 5, 120, 1, "Payments",   0.50, 150_000),
    ("account_blocked",          9000, 8.5, 0.55, 0.65, 4, 5, 110, 1, "Risk",       0.35, 220_000),
    ("login_problem",           12000, 4.0, 0.90, 0.80, 2, 2,   4, 0, "Product",    0.40,  80_000),
    ("app_crash",                8000, 4.4, 0.60, 0.55, 3, 3,   6, 0, "Product",    0.70, 300_000),
    ("address_change",           7000, 3.9, 0.95, 0.90, 1, 1,   3, 0, "Product",    0.60,  70_000),
    ("cancel_order",            16000, 4.6, 0.85, 0.90, 2, 3,  15, 0, "Product",    0.30,  90_000),
    ("courier_behaviour",        3500, 9.5, 0.50, 0.60, 4, 5,  70, 0, "Logistics",  0.10, 150_000),
    ("food_safety_complaint",     900, 18.0, 0.40, 0.50, 5, 5, 500, 1, "Restaurants", 0.05, 100_000),
    ("partner_payout",           4200, 10.5, 0.70, 0.75, 3, 3,  80, 0, "Finance",    0.45, 130_000),
    ("partner_onboarding",       2800, 12.0, 0.65, 0.60, 3, 2,  40, 0, "Operations", 0.30, 120_000),
    ("fee_complaint",            9500, 5.2, 0.75, 0.80, 2, 4,  18, 0, "Pricing",     0.50, 140_000),
    ("delivery_area_question",   5200, 3.6, 0.95, 0.85, 1, 1,   2, 0, "Product",    0.40,  50_000),
    ("feedback_suggestion",      4000, 3.2, 0.80, 0.70, 1, 1,   1, 0, "Product",    0.00,       0),
    ("data_privacy_request",      600, 25.0, 0.70, 0.60, 4, 2, 300, 1, "Legal",      0.00,       0),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("data/contact_reasons.csv"))
    a = ap.parse_args()
    a.out.parent.mkdir(exist_ok=True)
    pd.DataFrame(ROWS, columns=COLUMNS).to_csv(a.out, index=False)
    print(f"wrote {len(ROWS)} contact reasons to {a.out}")


if __name__ == "__main__":
    main()
