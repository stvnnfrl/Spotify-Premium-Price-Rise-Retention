"""Lifecycle Marketing's review lookups, run against reports/offer_list.csv.

Run from the repo root: python -m pytest tests/test_app.py -v
"""
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
OFFERS = pd.read_csv(ROOT / "reports" / "offer_list.csv", dtype={"subscriber_id": str})
NOT_LISTED = "not on this month's offer list"


def start():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception and not at.error
    return at


def search(subscriber_id):
    at = start()
    at.text_input[0].set_value(subscriber_id).run()
    assert not at.exception and not at.error
    return at


def assert_full_row(subscriber_id):
    expected = OFFERS[OFFERS.subscriber_id == subscriber_id].iloc[0]
    shown = search(subscriber_id).table[0].value["Value"]
    for name in ["subscriber_id", "risk_rank", "plan_type", "country", "offer_code"]:
        assert shown[name] == str(expected[name]), name
    assert shown["cancel_risk_score"] == f"{expected.cancel_risk_score:.4f}"
    assert shown["discount_spend_usd"] == f"{expected.discount_spend_usd:.2f}"
    assert shown["risk_tier"] in {"High", "Medium", "Lower"}
    for i in (1, 2, 3):
        assert shown[f"reason_{i}"] and shown[f"reason_{i}"] != expected[f"reason_{i}"]
        assert shown[f"variant_{i}"] != "NOT IN TABLE"


@pytest.mark.parametrize("rank", [1, 5000], ids=["lookup1_rank_1", "lookup2_rank_5000"])
def test_rank(rank):
    match = OFFERS[OFFERS.risk_rank == rank]
    assert len(match) == 1, f"no subscriber at risk_rank {rank}: the list has {len(OFFERS):,} rows"
    assert_full_row(match.subscriber_id.iloc[0])


@pytest.mark.parametrize("subscriber_id", ["SUB-104372", "SUB-187215"], ids=["lookup3", "lookup4"])
def test_flagged_id(subscriber_id):
    if subscriber_id in set(OFFERS.subscriber_id):
        assert_full_row(subscriber_id)
    else:
        assert NOT_LISTED in search(subscriber_id).warning[-1].value


def test_lookup5_id_not_on_list():
    listed = set(OFFERS.subscriber_id)
    absent = next(f"SUB-{n}" for n in range(300000, 100000, -1) if f"SUB-{n}" not in listed)
    assert NOT_LISTED in search(absent).warning[-1].value


@pytest.mark.parametrize("box, column, value", [
    *[(0, "plan_type", v) for v in ["Individual", "Duo", "Family", "Student"]],
    *[(1, "country", v) for v in ["US", "UK", "Germany", "Brazil", "Sweden"]],
])
def test_lookup6_and_7_filters(box, column, value):
    at = start()
    at.multiselect[box].set_value([value]).run()
    shown = at.dataframe[0].value
    assert set(shown.subscriber_id) == set(OFFERS[OFFERS[column] == value].subscriber_id)
    assert shown.risk_rank.is_monotonic_increasing


def test_lookup8_whole_list_in_order():
    shown = start().dataframe[0].value
    assert len(shown) == len(OFFERS)
    assert shown.risk_rank.is_monotonic_increasing
    assert shown.cancel_risk_score.is_monotonic_decreasing


def test_lookup9_totals():
    assert len(OFFERS) == 5000
    assert OFFERS.discount_spend_usd.sum() == 90000
    assert set(OFFERS.offer_code) == {"HALF_PRICE_3M"}
    page = " ".join(m.value for m in start().markdown)
    for value in ["5,000", "$90,000.00", "HALF_PRICE_3M"]:
        assert f'class="kpi-value">{value}<' in page