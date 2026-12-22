"""Half-spread estimator from published impact cost (offline, synthetic data)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.trading import spread as sp

DAYS = pd.bdate_range("2012-01-02", "2015-12-31")
VALUE = {"IN:A": 1e8, "IN:B": 1e7, "IN:C": 1e6, "IN:D": 3e6}
VOL = {"IN:A": 0.006, "IN:B": 0.008, "IN:C": 0.012, "IN:D": 0.009}


def true_cost(iid):
    return np.exp(8.0 - 0.45 * np.log(VALUE[iid]) + 0.6 * np.log(VOL[iid] * 1e4))


def prices(until=DAYS[-1], tick=0.01):
    frames = []
    for k, iid in enumerate(VALUE):
        # alternating returns: the trailing volatility is constant and known
        ret = np.where(np.arange(len(DAYS)) % 2, 1, -1) * VOL[iid]
        close = 2000 * (1 + 0.1 * k) * np.exp(np.cumsum(ret))
        g = pd.DataFrame({"instrument_id": iid, "date": DAYS, "close": close, "traded_value": VALUE[iid]})
        g["open"] = g["high"] = g["low"] = (close / tick).round() * tick
        frames.append(g[g["date"] <= until])
    return pd.concat(frames, ignore_index=True)


def official(funds=("IN:A", "IN:B", "IN:C"), months=None):
    months = pd.date_range("2012-09-01", "2015-12-01", freq="MS") if months is None else months
    rows = [(i, m, true_cost(i)) for m in months for i in funds]
    return sp.official_table(*zip(*rows, strict=True))


@pytest.fixture(scope="module")
def model():
    return sp.SpreadModel(official(), prices())


def test_recovers_the_relation(model):
    last = model.coef.iloc[-1]
    assert last["b_v"] == pytest.approx(-0.45, abs=0.03)
    assert last["b_s"] == pytest.approx(0.6, abs=0.1)


def test_published_fund_and_unpublished_fund(model):
    r = model.estimate(["IN:A", "IN:D"], ["2015-10-15"] * 2)
    assert r["basis"].tolist() == ["published", "formula"]
    assert r["central"].tolist() == pytest.approx([true_cost("IN:A"), true_cost("IN:D")], rel=0.03)


def test_order_of_rows_and_cases(model):
    d = pd.to_datetime(["2015-06-01", "2013-06-03", "2014-06-02"])
    r = model.estimate(["IN:C", "IN:A", "IN:B"], d)
    assert r["central"].tolist() == pytest.approx([true_cost(k) for k in ("IN:C", "IN:A", "IN:B")], rel=0.03)
    assert (r["low"] < r["central"]).all() and (r["central"] < r["high"]).all()


def test_future_files_and_prices_do_not_change_an_estimate(model):
    day = pd.Timestamp("2014-03-20")
    off = official()
    off.loc[off["known_from"] > day, "bps"] *= 10
    px = prices()
    px.loc[px["date"] > day, "traded_value"] *= 50
    other = sp.SpreadModel(off, px).estimate(["IN:B", "IN:D"], [day, day])
    pd.testing.assert_frame_equal(other, model.estimate(["IN:B", "IN:D"], [day, day]))


def test_file_is_used_only_after_the_month_in_its_name():
    m = sp.SpreadModel(official(months=[pd.Timestamp("2013-05-01")]), prices())
    r = m.estimate(["IN:A"] * 2, ["2013-05-31", "2013-06-03"])
    assert r["basis"].tolist() == ["backcast", "published"]


def test_cost_moves_with_traded_value():
    px = prices()
    px.loc[px["date"] > "2013-12-31", "traded_value"] /= 16
    m = sp.SpreadModel(official(months=pd.date_range("2012-09-01", "2013-10-01", freq="MS")), px)
    before, after = m.estimate(["IN:B"] * 2, ["2013-12-02", "2015-06-01"])["central"]
    assert after / before == pytest.approx(16**0.45, rel=0.05)


def test_size(model):
    q = (["IN:B"] * 4, ["2015-06-01"] * 4)
    c = model.estimate(*q, size_inr=[1e4, 1e5, 1e6, 1e7])
    assert c["central"][0] == c["central"][1]
    assert c["central"][2] / c["central"][1] == pytest.approx(10**0.45, rel=0.05)
    assert c["high"].is_monotonic_increasing
    with pytest.raises(ValueError):
        model.estimate(*q, size_inr=0)


def test_half_tick_is_a_floor():
    px = prices(tick=0.05)
    px[["open", "high", "low"]] /= 1000  # about 2 rupees, ticks far below a paisa: not a multiple of 0.05
    px["close"] /= 1000
    r = sp.SpreadModel(official(), px).estimate(["IN:A"], ["2015-06-01"])
    raw = px[(px["instrument_id"] == "IN:A") & (px["date"] == "2015-06-01")]["close"].iloc[0]
    assert r["low"][0] == pytest.approx(0.005 / raw * 1e4)


def test_tick_size_and_split_factor():
    g = prices(tick=0.05).query("instrument_id == 'IN:A'").set_index("date")
    assert (sp._tick(g) == 0.05).all()
    assert (sp._tick(g.assign(open=g["open"] + 0.01)) == 0.01).all()
    scaled = g.assign(split_factor_applied=0.01)
    scaled[["open", "high", "low"]] *= 0.01
    assert (sp._tick(scaled) == 0.05).all()


def test_stress_widens_only_the_high_case():
    px = prices()
    base = sp.SpreadModel(official(), px)
    day = pd.Timestamp("2015-11-30")
    tail = px["date"].between("2015-11-02", day)
    px.loc[tail, "close"] *= np.where(np.arange(tail.sum()) % 2, 1.02, 0.98)
    r, b = (m.estimate(["IN:A"], [day]) for m in (sp.SpreadModel(official(), px), base))
    assert r["high"][0] / r["central"][0] > 1.2 * b["high"][0] / b["central"][0]


def test_unknown_fund_and_bad_case(model):
    r = model.estimate(["IN:NONE"], ["2015-06-01"])
    assert r["central"].isna().all() and r["basis"][0] == ""
    assert np.isnan(sp.half_spread_bps(["IN:NONE"], ["2015-06-01"], model=model))[0]
    with pytest.raises(ValueError):
        sp.half_spread_bps(["IN:A"], ["2015-06-01"], case="typical", model=model)


def test_evidence_file():
    settings = load_settings()
    raw = pd.read_csv(settings.path("reference") / "spread_evidence.csv")
    assert {"fund", "date", "measure", "value_bps", "size_inr", "source_url", "verified"} <= set(raw)
    assert not raw.duplicated(["instrument_id", "date", "measure"]).any()
    assert raw["source_url"].str.startswith("http").all()
    off = sp.load_official(settings=settings)
    assert off["month"].max() <= pd.Timestamp("2023-12-01")  # no published value from the held-out period
    bees = off[off["instrument_id"].eq("IN:INF204KB17I5")]
    assert len(bees) >= 40 and bees["bps"].between(1, 10).all()
