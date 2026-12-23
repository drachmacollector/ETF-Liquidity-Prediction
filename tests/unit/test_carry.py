"""P14 T14.4: owning metal through the future or through the ETF."""

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.evaluation.dataset import LockboxError
from esw.trading import carry
from esw.trading import carry as carry_module
from esw.trading.carry import advantage_per_roll, choose, futures_route, rule_excess, study_end


def test_futures_route_by_hand():
    d = pd.to_datetime(["2023-01-02", "2023-01-03", "2023-01-06"])
    idx = pd.Series([1.0, 1.01, 1.01], index=d)
    roll = pd.Series([False, False, True], index=d)
    x = futures_route(idx, roll, pd.Series(0.073, index=d), 0.10, np.full(3, 6.0), np.full(3, 5.0))
    assert x["future"].tolist() == pytest.approx([0, 0.01, 0])
    assert x["cash"].tolist() == pytest.approx([0, 0.9 * 0.073 / 365, 0.9 * 0.073 * 3 / 365])
    assert x["roll_cost"].tolist() == pytest.approx(
        [0, 0, 0.0016]
    )  # one sale + one purchase + two half-spreads
    assert x["ret"].iloc[2] == pytest.approx(0.9 * 0.073 * 3 / 365 - 0.0016)


def test_rule_decides_on_roll_days_with_yesterdays_numbers():
    d = pd.bdate_range("2023-01-02", periods=6)
    slope = pd.Series([4.0, 9.0, 9.0, 9.0, 1.0, 1.0], index=d)
    roll = pd.Series([False, False, False, True, False, True], index=d)
    use = choose(slope, pd.Series(0.07, index=d), roll, etf_cost_pa=0.008, roll_cost_pa=0.01, margin=0.0)
    # first decision on the second day, from the first day's 4%; the 9% of day 2 acts at the roll on day 4;
    # the 1% of day 5 acts at the roll on day 6
    assert pd.isna(use.iloc[0])
    assert use.iloc[1:].astype(bool).tolist() == [True, True, False, False, True]
    later = slope.copy()
    later.iloc[5] = 50.0
    assert choose(later, pd.Series(0.07, index=d), roll, 0.008, 0.01, 0.0).iloc[5] == use.iloc[5]


# ---------------------------------------------------------------- held-out guard, rule accounting, holding cost
def test_held_out_days_need_the_frozen_flag():
    s = load_settings()
    assert study_end(s) == pd.Timestamp("2023-12-31")
    assert study_end(s, end="2020-06-30") == pd.Timestamp("2020-06-30")
    with pytest.raises(LockboxError):
        study_end(s, end="2024-01-01")
    with pytest.raises(LockboxError):  # India is open to June 2025 only (D-063); see test_held_out.py
        study_end(s, frozen=True)


def test_compare_stops_before_reading_any_data(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("data were read")

    monkeypatch.setattr(carry, "_inputs", boom)
    for f in (carry.compare, carry.holding_cost_advantage):
        with pytest.raises(LockboxError):
            f(settings=load_settings(), end="2024-01-02")


def test_etf_prices_of_held_out_days_are_refused(monkeypatch):
    d = pd.to_datetime(["2023-12-29", "2024-01-01"])
    p = pd.DataFrame({"instrument_id": "IN:X", "date": d, "close": [1.0, 2.0], "traded_value": 1.0})
    monkeypatch.setattr(carry, "_cur", lambda *a: pd.DataFrame({"ticker": ["X"], "instrument_id": ["IN:X"]}))
    monkeypatch.setattr(carry.pd, "read_parquet", lambda *a, **k: p)
    f = pd.DataFrame({"index": [1.0, 1.0]}, index=d)
    with pytest.raises(LockboxError):
        carry._etf_against_future("X", f, load_settings(), d[-1])
    r = carry._etf_against_future("X", f, load_settings(), d[-1], frozen=True)
    assert r.iloc[-1] == pytest.approx(np.log(2))


def test_a_new_route_earns_from_the_day_after_the_switch():
    d = pd.bdate_range("2023-01-02", periods=5)
    x = pd.DataFrame(
        {"use_future": [True, True, False, False, True], "excess": [0.01, 0.02, 0.03 - 0.001, 0.05, 0.07],
         "roll_cost": [0, 0, 0.001, 0, 0.001], "switch_cost": 0.002},
        index=d,
    )  # fmt: skip
    r = rule_excess(x)
    assert np.isnan(r.iloc[0])
    # day 3: held the future until the close, sold it (switch, no roll); day 4: ETF; day 5: ETF, switch at the close
    assert r.iloc[1:].tolist() == pytest.approx([0.02, 0.03 - 0.002, 0.0, -0.002])


def test_advantage_per_roll_by_hand():
    d = pd.to_datetime(["2023-01-02", "2023-01-12", "2023-01-22", "2023-02-01"])
    interest = pd.Series([0.0, 0.002, 0.002, 0.002], index=d)
    prem = pd.Series([0.001, 0.005], index=d[[0, 2]])
    x = advantage_per_roll(prem, interest, pd.Series(0.0015, index=d), 0.0073)
    assert len(x) == 1 and x["days"].iloc[0] == 20  # the last period is not finished
    assert x["advantage"].iloc[0] == pytest.approx(0.004 + 0.0073 * 20 / 365 - 0.001 - 0.0015)


def test_fund_switches_only_when_the_quote_was_cheaper(monkeypatch):
    """Metal flat; the future costs nothing in the first half and 20% a year in the second."""
    d = pd.bdate_range("2023-01-02", periods=9)
    index = pd.Series([1, 1, 1, 1, 1, 1, 0.99, 0.98, 0.97], index=d, dtype=float)
    roll = np.array([False] * 5 + [True] + [False] * 3)
    slope = pd.Series([0.0] * 4 + [20.0] * 5, index=d)
    n = np.zeros(9)
    fake = {"f": pd.DataFrame({"index": index, "roll": roll}), "bill": pd.Series(0.073, index=d), "turn": n, "half": n,
            "slope": slope, "spot": pd.Series(1.0, index=d), "margin": n}  # fmt: skip
    monkeypatch.setattr(carry_module, "_inputs", lambda *a, **k: fake)
    x = carry_module.fund_switch(metal_cost_bps=10)
    assert x["use_future"].iloc[1:].astype(bool).tolist() == [True] * 4 + [False] * 4
    r = x["rule_excess"]
    assert r.iloc[2:5].tolist() == pytest.approx([0.073 * k / 365 for k in (1, 1, 1)])
    assert r.iloc[5] == pytest.approx(0.073 * 3 / 365 - 0.0010)  # left at this close: one metal purchase
    assert (r.iloc[6:] == 0).all() and x["excess"].iloc[6:].lt(
        0
    ).all()  # the later loss of the future is avoided
