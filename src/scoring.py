"""Value, risk and the recommended treatment for each contact reason.

For every reason we price four options and recommend the best one that is allowed:

  automate   the AI resolves the contact end to end
  assist     the AI drafts, a person decides (shorter handling, few errors reach the customer)
  fix        remove the cause at the source, so the contact never happens
  keep       leave it with people

All formulas are simple on purpose, so a business owner can argue with them. Assumptions are in ASSUMPTIONS.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

ASSUMPTIONS = {
    "months": 12,                 # horizon for value
    "assist_time_saved": 0.25,    # share of handling cost removed when the AI drafts
    "assist_coverage": 0.80,      # share of contacts where the draft is usable
    "assist_error_factor": 0.20,  # a person in the loop catches most errors
    "base_error_rate": 0.03,      # AI error rate on an easy contact
    "automate_cost": 150_000,     # R$ to build and run one automated flow for a year
    "assist_cost": 60_000,        # R$ for one assisted flow for a year
    "max_error_cost_to_automate": 100,  # R$ per wrong resolution above which a person must stay in the loop
    "max_complexity_to_automate": 3,
}


def automation_rate(df, a=ASSUMPTIONS) -> pd.Series:
    """Share of contacts the AI could resolve alone: rules must be clear, data must be there, and complexity hurts."""
    return df["rule_clarity"] * df["data_readiness"] * (1 - 0.12 * (df["complexity"] - 1))


def error_rate(df, a=ASSUMPTIONS) -> pd.Series:
    """AI error rate on the contacts it handles: higher with complexity and with upset customers."""
    rate = a["base_error_rate"] * (1 + 0.5 * (df["complexity"] - 1))
    return rate * np.where(df["emotion"] >= 4, 1.5, 1.0)


def price_options(df: pd.DataFrame, a: dict = ASSUMPTIONS, auto_scale: float = 1.0, err_scale: float = 1.0,
                  fix_scale: float = 1.0) -> pd.DataFrame:
    """Net value per year of each option. The three scales let us stress the assumptions."""
    d = df.copy()
    spend = d["monthly_volume"] * a["months"] * d["cost_per_contact"]
    n = d["monthly_volume"] * a["months"]
    ar = (automation_rate(d, a) * auto_scale).clip(0, 1)
    er = (error_rate(d, a) * err_scale).clip(0, 1)

    d["net_automate"] = spend * ar - n * ar * er * d["error_cost"] - a["automate_cost"]
    d["net_assist"] = (spend * a["assist_time_saved"] * a["assist_coverage"]
                       - n * a["assist_coverage"] * er * a["assist_error_factor"] * d["error_cost"] - a["assist_cost"])
    d["net_fix"] = spend * (d["preventable_share"] * fix_scale).clip(0, 1) - d["fix_cost"]
    d["net_keep"] = 0.0
    d["auto_rate"], d["error_rate"] = ar, er
    # a person must stay in the loop when the contact is regulated, complex, or a mistake is very expensive
    d["automation_allowed"] = ((d["regulated"] == 0) & (d["complexity"] <= a["max_complexity_to_automate"])
                               & (d["error_cost"] <= a["max_error_cost_to_automate"]))
    return d


def recommend(priced: pd.DataFrame) -> pd.DataFrame:
    d = priced.copy()
    options = d[["net_automate", "net_assist", "net_fix", "net_keep"]].copy()
    options.loc[~d["automation_allowed"], "net_automate"] = -np.inf
    best = options.idxmax(axis=1).str.replace("net_", "", regex=False)
    best[options.max(axis=1) <= 0] = "keep"  # no option pays for itself: leave it with people
    d["recommendation"] = best
    d["net_value"] = options.max(axis=1).clip(lower=0)
    # "fix" and "automate" are not exclusive in practice, but we recommend the biggest lever first
    d["runner_up"] = options.apply(lambda r: r.drop(labels=["net_" + best[r.name]]).idxmax().replace("net_", ""), axis=1)
    return d


def wave(rec: pd.DataFrame) -> pd.Series:
    """Wave 1: clearly valuable and cheap to do. Wave 2: valuable. Wave 3: later or not worth doing."""
    cost = np.select([rec["recommendation"] == "automate", rec["recommendation"] == "assist", rec["recommendation"] == "fix"],
                     [ASSUMPTIONS["automate_cost"], ASSUMPTIONS["assist_cost"], rec["fix_cost"]], 0)
    roi = rec["net_value"] / np.where(cost > 0, cost, np.nan)
    return pd.Series(np.select([(rec["net_value"] >= 150_000) & (roi >= 3), rec["net_value"] >= 50_000], ["Wave 1", "Wave 2"], "Wave 3"),
                     index=rec.index)


def robustness(df: pd.DataFrame, runs: int = 1000, seed: int = 0) -> pd.DataFrame:
    """Re-price everything with the key assumptions wobbling, and see how often the recommendation holds."""
    rng = np.random.default_rng(seed)
    base = recommend(price_options(df))
    stay, wave1 = np.zeros(len(df)), np.zeros(len(df))
    base_rec = base["recommendation"].to_numpy()
    for _ in range(runs):
        r = recommend(price_options(df, auto_scale=rng.uniform(0.7, 1.2), err_scale=rng.uniform(0.8, 2.0),
                                    fix_scale=rng.uniform(0.5, 1.2)))
        stay += (r["recommendation"].to_numpy() == base_rec)
        wave1 += (wave(r).to_numpy() == "Wave 1")
    out = base[["reason", "recommendation"]].copy()
    out["recommendation_holds"] = stay / runs
    out["in_wave_1"] = wave1 / runs
    return out
