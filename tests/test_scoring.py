import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from generate_data import COLUMNS, ROWS  # noqa: E402
from scoring import automation_rate, price_options, recommend, robustness, wave  # noqa: E402


def case():
    return pd.DataFrame(ROWS, columns=COLUMNS)


def test_regulated_reasons_are_never_fully_automated():
    rec = recommend(price_options(case()))
    regulated = rec[rec["regulated"] == 1]
    assert len(regulated) > 0 and (regulated["recommendation"] != "automate").all()


def test_more_volume_means_more_value_for_the_same_reason():
    df = case().iloc[[0]].copy()
    big = df.assign(monthly_volume=df["monthly_volume"] * 3)
    assert recommend(price_options(big))["net_value"].iloc[0] > recommend(price_options(df))["net_value"].iloc[0]


def test_nothing_that_loses_money_is_recommended():
    rec = recommend(price_options(case()))
    assert (rec["net_value"] >= 0).all()
    assert (rec.loc[rec["net_value"] == 0, "recommendation"] == "keep").all()


def test_automation_rate_falls_with_complexity_and_missing_data():
    base = case().iloc[[0]].copy()
    hard = base.assign(complexity=5)
    unready = base.assign(data_readiness=0.3)
    assert automation_rate(hard).iloc[0] < automation_rate(base).iloc[0]
    assert automation_rate(unready).iloc[0] < automation_rate(base).iloc[0]


def test_robustness_is_a_share_and_waves_are_labelled():
    rob = robustness(case(), runs=50)
    assert rob["recommendation_holds"].between(0, 1).all()
    assert set(wave(recommend(price_options(case())))) <= {"Wave 1", "Wave 2", "Wave 3"}
