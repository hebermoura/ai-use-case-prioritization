"""Turn the scoring into a roadmap and check how much to trust it."""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scoring import ASSUMPTIONS, price_options, recommend, robustness, wave

COLORS = {"automate": "#1e8449", "assist": "#2e86c1", "fix": "#d68910", "keep": "#aab7b8"}
LABEL = {"automate": "Automate with AI", "assist": "AI assists a person", "fix": "Fix the cause upstream", "keep": "Keep with people"}


def naive_volume_plan(priced: pd.DataFrame, top: int = 10) -> float:
    """The tempting plan: automate the busiest reasons, whatever they are. Priced with the same errors."""
    chosen = priced.sort_values("monthly_volume", ascending=False).head(top)
    return float(chosen["net_automate"].sum())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=Path("data/contact_reasons.csv"))
    ap.add_argument("--out", type=Path, default=Path("results"))
    a = ap.parse_args()
    a.out.mkdir(exist_ok=True)

    df = pd.read_csv(a.data)
    priced = price_options(df)
    rec = recommend(priced)
    rec["wave"] = wave(rec)
    rob = robustness(df)
    rec = rec.merge(rob[["reason", "recommendation_holds", "in_wave_1"]], on="reason")
    rec["annual_spend"] = rec["monthly_volume"] * ASSUMPTIONS["months"] * rec["cost_per_contact"]
    rec = rec.sort_values("net_value", ascending=False).reset_index(drop=True)
    cols = ["reason", "monthly_volume", "annual_spend", "recommendation", "runner_up", "net_value", "wave",
            "recommendation_holds", "in_wave_1", "automation_allowed", "auto_rate", "error_rate"]
    rec[cols].to_csv(a.out / "recommendations.csv", index=False)

    total = rec["net_value"].sum()
    by_rec = rec.groupby("recommendation")["net_value"].agg(["count", "sum"]).reindex(["automate", "assist", "fix", "keep"]).fillna(0)
    naive = naive_volume_plan(priced)
    w1 = rec[rec["wave"] == "Wave 1"]
    fragile = rec[(rec["net_value"] > 50_000) & (rec["recommendation_holds"] < 0.8)]
    blocked = rec[(~rec["automation_allowed"])]

    # --- charts ---------------------------------------------------------------------------
    top = rec[rec["net_value"] > 0].sort_values("net_value")
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.barh(top["reason"], top["net_value"] / 1000, color=[COLORS[r] for r in top["recommendation"]])
    for y, (v, w) in enumerate(zip(top["net_value"] / 1000, top["wave"])):
        ax.text(v + 15, y, w.replace("Wave ", "W"), va="center", fontsize=8, color="#555")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in COLORS.values()]
    ax.legend(handles, [LABEL[k] for k in COLORS], loc="lower right", frameon=False, fontsize=9)
    ax.set_xlabel("net value per year, R$ thousand (after build cost and the cost of AI errors)")
    ax.set_title("Where AI pays off, and where it does not", loc="left")
    ax.grid(alpha=0.25, axis="x")
    fig.tight_layout()
    fig.savefig(a.out / "opportunity_map.png", dpi=130)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    seg = rec[rec["net_value"] > 0].sort_values("net_value", ascending=False).head(12)
    ax.bar(seg["reason"], seg["recommendation_holds"] * 100, color=[COLORS[r] for r in seg["recommendation"]])
    ax.axhline(80, color="black", ls="--", lw=1)
    ax.text(len(seg) - 0.5, 81.5, "80%", ha="right", fontsize=9)
    ax.set_ylim(0, 105)
    ax.set_ylabel("% of 1,000 stress runs with the same call")
    ax.set_title("How solid is each recommendation? (top 12 by value)", loc="left")
    plt.setp(ax.get_xticklabels(), rotation=40, ha="right", fontsize=8)
    ax.grid(alpha=0.25, axis="y")
    fig.tight_layout()
    fig.savefig(a.out / "robustness.png", dpi=130)
    plt.close(fig)

    # --- report ---------------------------------------------------------------------------
    money = lambda v: f"R$ {v / 1e6:,.1f}M" if abs(v) >= 1e6 else f"R$ {v / 1e3:,.0f}k"  # noqa: E731
    lines = [
        "# Use-case prioritisation (anonymized and modified scenario)",
        "",
        f"{len(rec)} contact reasons, {rec['monthly_volume'].sum():,.0f} contacts a month, {money(rec['annual_spend'].sum())} a year in handling cost.",
        "",
        "Inputs are anonymized and modified from real operations; some values are modeled for scenario analysis. All values below are illustrative model outputs, not realized or validated savings.",
        "",
        "## Headline",
        "",
        f"- Under these assumptions, the roadmap estimates **{money(total)} in illustrative annual net value** after modeled build costs and AI error costs.",
        f"- Only {by_rec.loc['automate', 'count']:.0f} of {len(rec)} reasons are best handled by full automation. "
        f"{by_rec.loc['fix', 'count']:.0f} are better fixed at the source ({money(by_rec.loc['fix', 'sum'])} of the value), "
        f"{by_rec.loc['assist', 'count']:.0f} get AI assistance and {by_rec.loc['keep', 'count']:.0f} stay with people.",
        f"- In this scenario, automating the 10 busiest reasons estimates {money(naive)} in annual net value, against {money(total)} for the recommended plan.",
        f"- {len(blocked)} reasons are blocked from full automation by rule (regulated, complex or very expensive to get wrong).",
        "",
        "![Opportunity map](opportunity_map.png)",
        "",
        "## Wave 1: start here",
        "",
        w1[["reason", "recommendation", "net_value"]].assign(net_value=lambda x: x["net_value"].map(money)).to_markdown(index=False),
        "",
        "## Every recommendation",
        "",
        rec[["reason", "recommendation", "runner_up", "net_value", "wave", "recommendation_holds"]]
        .assign(net_value=lambda x: x["net_value"].map(money), recommendation_holds=lambda x: x["recommendation_holds"].map("{:.0%}".format))
        .to_markdown(index=False),
        "",
        "## How much to trust it",
        "",
        "Each of 1,000 runs re-prices everything with the share the AI can resolve between 70% and 120% of the assumption, "
        "the AI error rate between 0.8x and 2x, and the share of contacts a fix would remove between 50% and 120% of the assumption. "
        "`recommendation_holds` is how often the call stayed the same.",
        "",
        f"- {len(fragile)} of the reasons worth more than R$ 50k have a recommendation that holds in fewer than 80% of runs"
        + (": " + ", ".join(fragile['reason']) + "." if len(fragile) else "."),
        "",
        "![Robustness](robustness.png)",
        "",
        "## Assumptions",
        "",
        *[f"- {k}: {v:,}" for k, v in ASSUMPTIONS.items()],
        "",
    ]
    (a.out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:60]))


if __name__ == "__main__":
    main()
