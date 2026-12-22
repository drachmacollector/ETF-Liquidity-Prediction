"""P12 T12.4 and T12.7: contract, expiry, settlement and cost tables (offline)."""

from __future__ import annotations

import pandas as pd
import pandera.errors as pe
import pytest

from esw.config import get_settings, load_settings
from esw.reference import load
from esw.reference import schemas as sc
from esw.reference.expiry import MCX_SOURCED, build_expiry_calendar, us_expiry
from esw.reference.loaders import read_raw, table_path, validate_frame
from esw.trading import costs as tc

TABLES = ["cost_schedule", "contract_spec", "expiry_calendar", "settlement_method"]
DATES = pd.to_datetime(["2008-06-02", "2015-06-15", "2021-06-15", "2026-12-15"])
PERIOD_KEYS = {
    "cost_schedule": ["market", "item", "instrument_type", "side"],
    "contract_spec": ["exchange", "symbol"],
    "settlement_method": ["exchange", "segment"],
}


@pytest.fixture(scope="module")
def costs():
    return tc.CostModel.from_settings(load("cost_schedule"), load_settings())


@pytest.mark.parametrize("name", TABLES)
def test_tables_validate(name):
    assert len(load(name)) > 0


@pytest.mark.parametrize("name", PERIOD_KEYS)
def test_periods_do_not_overlap(name):
    df = load(name)
    for key, g in df.groupby(PERIOD_KEYS[name], dropna=False):
        g = g.sort_values("effective_from")
        previous_end = g["effective_to"].shift().iloc[1:]
        assert previous_end.notna().all(), f"{key}: an open period is followed by another"
        assert (g["effective_from"].iloc[1:] > previous_end).all(), f"{key}: overlap"


def test_bad_cost_rows_are_rejected():
    for column, bad in {"item": "sst", "unit": "percent", "side": "", "value": "-1"}.items():
        df = read_raw("cost_schedule")
        df.loc[df.index[df["item"] == "stamp_duty"][0], column] = bad
        with pytest.raises(pe.SchemaErrors):
            validate_frame("cost_schedule", df)


def test_unverified_costs_are_labelled():
    df = load("cost_schedule")
    assert df.loc[df["verified"] == "n", "notes"].str.contains(r"MI-09 C\d+").all()


def test_cost_vocabulary_matches_the_cost_model():
    assert set(sc.COST_ITEMS) == set(tc.TURNOVER_ITEMS + tc.RATE_ITEMS + tc.UNUSED_ITEMS)
    assert set(sc.COST_ITEMS_WITHOUT_SIDE) == set(tc.RATE_ITEMS)
    assert set(sc.COST_UNITS) == set(tc._UNIT_TO_BPS) | {"per_contract"}


@pytest.mark.parametrize("action", ["buy", "sell"])
def test_cost_model_prices_every_leg(costs, action):
    for itype in ("etf_commodity", "etf_equity", "etf_debt"):
        for market in ("IN", "US"):
            assert len(costs.turnover_bps(market, "etf", itype, action, DATES)) == len(DATES)
    assert (costs.turnover_bps("IN", "future", "commodity_future", action, DATES) > 0).all()
    us = costs.turnover_bps("US", "future", "commodity_future", action, DATES, contract_value=250_000)
    assert us == pytest.approx([0.1] * len(DATES))
    for market in ("IN", "US"):
        assert (costs.margin_frac(market, "commodity_future", DATES) > 0).all()


def test_required_costs_have_no_gaps(costs):
    days = pd.date_range("2007-01-01", "2026-12-31")
    for itype in ("etf_commodity", "etf_equity", "etf_debt"):
        items = ["brokerage", "exchange_txn", "sebi_fee", "stamp_duty", "stt", "gst"]
        assert set(costs.missing("IN", itype, items, days).values()) == {0}
        assert costs.missing("US", itype, ["sec_fee"], days) == {"sec_fee": 0}
    items = ["brokerage", "exchange_txn", "stamp_duty", "gst", "margin_rate"]
    assert set(costs.missing("IN", "commodity_future", items, days).values()) == {0}
    items = ["futures_fee", "margin_rate"]
    assert set(costs.missing("US", "commodity_future", items, days).values()) == {0}


def test_statutory_costs_by_hand(costs):
    """Mid-December 2026, without the brokerage assumption and GST."""
    day = DATES[-1:]
    etf = costs.turnover_breakdown("IN", "etf", "etf_commodity", "buy", day).iloc[0]
    assert etf["exchange_txn"] == pytest.approx(0.30699)
    assert etf["stamp_duty"] == pytest.approx(1.5)
    assert etf["stt"] == 0
    fut = costs.turnover_breakdown("IN", "future", "commodity_future", "sell", day).iloc[0]
    assert fut["exchange_txn"] == pytest.approx(0.21)
    assert fut["ctt"] == pytest.approx(1.0)
    assert fut["stamp_duty"] == 0
    assert costs.turnover_breakdown("IN", "future", "commodity_future", "sell", DATES[:1])["ctt"].iloc[0] == 0


@pytest.mark.parametrize(
    ("symbol", "month", "expiry"),
    [
        ("CL", "2020-05", "2020-04-21"),
        ("CL", "2020-06", "2020-05-19"),
        ("CL", "2020-01", "2019-12-19"),  # the 25th is Christmas
        ("CL", "2011-05", "2011-04-19"),  # Good Friday inside the count
        ("NG", "2014-03", "2014-02-26"),
        ("NG", "2012-11", "2012-10-29"),  # Hurricane Sandy: NYSE shut, NYMEX open
        ("GC", "2019-12", "2019-12-27"),
        ("GC", "2014-04", "2014-04-28"),
    ],
)
def test_us_expiry_examples(symbol, month, expiry):
    assert us_expiry(symbol, month) == pd.Timestamp(expiry)


def test_expiry_calendar_is_reproducible():
    expected = build_expiry_calendar(table_path("expiry_calendar").parent)
    pd.testing.assert_frame_equal(read_raw("expiry_calendar"), expected, check_dtype=False)


def test_mcx_expiry_rule():
    df = load("expiry_calendar").query("exchange == 'MCX'")
    rule = df["expiry_date"].dt.strftime("%Y-%m") == df["contract_month"]
    assert rule.all() and (df["expiry_date"].dt.day <= 5).all()
    assert (df["delivery_start"] < df["expiry_date"]).all()
    assert (df["delivery_end"] > df["expiry_date"]).all()
    # only dates printed in a circular or in the exchange's daily files are marked verified
    raw = df.set_index(["symbol", "contract_month"])
    assert raw.loc[("SILVER", "2019-05"), "expiry_date"] == pd.Timestamp("2019-05-03")
    p = pd.read_csv(get_settings().path("reference") / "mcx_printed_expiries.csv", dtype=str)
    printed = set(zip(p["symbol"], p["contract_month"], strict=True)) | set(MCX_SOURCED)
    assert set(raw.index[raw["verified"] == "y"]) == printed


def test_mcx_contracts_have_specs():
    spec = load("contract_spec")
    keys = set(zip(spec["exchange"], spec["symbol"], strict=True))
    cal = load("expiry_calendar")
    assert set(zip(cal["exchange"], cal["symbol"], strict=True)) <= keys
