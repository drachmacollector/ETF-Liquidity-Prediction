"""P17: the daily metal-or-futures rule, its monitor, the dear-ETF trade and the buyer savings, on hand-made data."""

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.evaluation.dataset import LockboxError
from esw.monitors.switch import metal_or_future
from esw.trading import buyers
from esw.trading.dear_etf import DearRule, trades
from esw.trading.gold_switch import (
    Costs,
    Market,
    Rule,
    cost_rule,
    lagged,
    load_market,
    pick_by_past,
    signal,
    simulate,
    spread,
)


def market(cheap, n_contracts=1, days_left=100, future=None):
    """Flat metal; `cheap` in bps per day for every contract."""
    n = len(cheap)
    d = pd.bdate_range("2020-01-01", periods=n)
    left = np.tile((days_left - np.arange(n))[:, None], (1, n_contracts)) + 40 * np.arange(n_contracts)
    lf = np.zeros((n, n_contracts)) if future is None else np.asarray(future, float).reshape(n, -1)
    c = np.tile(np.asarray(cheap, float)[:, None], (1, n_contracts))
    names = [f"MCX:GOLD:2020-{k + 6:02d}-05" for k in range(n_contracts)]
    return Market(
        d, names, lf, np.zeros(n), c, left, np.zeros(n), np.zeros(n), np.full(n, 3.0), np.ones(n), lf
    )


def test_signal_is_known_the_day_before():
    m = market([10, 20, 90, 90, 90])
    s = signal(m, 1)[:, 0]
    assert np.isnan(s[0]) and s[1:].tolist() == [10, 20, 90, 90]
    changed = market([10, 20, 90, 90, -500])
    assert np.array_equal(signal(changed, 1), signal(m, 1), equal_nan=True)


def test_rule_enters_leaves_and_pays_each_change():
    m = market([50, 50, 50, -50, -50, -50])
    x = simulate(m, Rule(1, 40, 0), Costs(half_bps=5, metal_bps=10))
    assert x["action"].tolist() == ["", "enter", "", "", "leave", ""]
    assert x["position"].tolist() == [0, 1, 1, 1, 0, 0]
    assert x["cost"].tolist() == [0, 18, 0, 0, 18, 0]  # 3 charges + 5 half-spread + 10 metal
    assert x["excess"].sum() == pytest.approx(-36e-4)


def test_position_earns_from_the_day_after_the_change():
    f = [0, 0.01, 0.03, 0.03]
    x = simulate(market([50] * 4, future=f), Rule(1, 40, 0), Costs(0, 0))
    # entered at the close of day 2, so only the move from day 2 to day 3 counts
    assert x["excess"].tolist() == pytest.approx([0, -3e-4, 0.02, 0])


def test_contract_change_pays_two_legs_and_never_books_the_price_jump():
    n = 8
    f = np.column_stack([np.zeros(n), np.full(n, 0.05)])  # the next contract is 5% dearer
    m = market([50] * n, 2, days_left=8, future=f)
    x = simulate(m, Rule(1, 40, 0, roll_days=5, fresh_days=5), Costs(5, 10))
    assert x["action"].tolist().count("roll") == 1
    assert x.loc[x["action"].eq("roll"), "cost"].item() == 16
    assert x["excess"].sum() == pytest.approx(-(18 + 16) / 1e4)


def test_goes_back_to_metal_when_the_next_contract_is_dear():
    n = 8
    m = market([50] * n, 2, days_left=8)
    m.cheap[:, 1] = -30
    x = simulate(m, Rule(1, 40, 0, roll_days=5, fresh_days=5))
    assert "roll" not in x["action"].tolist() and x["action"].tolist().count("leave") == 1


def test_spreading_acts_in_equal_parts():
    m = market([50] * 8)
    x = spread(m, Rule(1, 40, 0), Costs(), 4)
    assert x["position"].tolist() == [0, 0.25, 0.5, 0.75, 1, 1, 1, 1]
    assert x["cost"].sum() == pytest.approx(18)
    assert np.isnan(lagged(m, 2).cheap[:2]).all()


def test_cost_rule_has_no_fitted_number():
    r = cost_rule(market([0, 0]), Costs(half_bps=5, metal_bps=10))
    assert (r.enter, r.leave) == (36, 0)


def test_settings_are_picked_on_earlier_years_only():
    y = pd.DataFrame({2015: [1, 2], 2016: [1, -5], 2017: [0, 99]})
    p = pick_by_past(y, 2016)
    assert p["setting"].tolist() == [1, 0] and p["result"].tolist() == [-5, 0]


def test_held_out_days_need_the_frozen_flag():
    with pytest.raises(LockboxError):
        load_market(settings=load_settings(), end="2024-01-02")


def test_monitor_states_reading_and_action():
    x = metal_or_future(market([60] * 12))
    assert x["direction"].iloc[-1] == "futures" and x["value"].iloc[-1] == pytest.approx(60)
    assert "Rs 30 lakh per Rs 100 crore" in x["text"].iloc[-1]
    assert metal_or_future(market([-9] * 12))["direction"].iloc[-1] == "metal"
    assert metal_or_future(market([20] * 12))["direction"].iloc[-1] == "no change"


# ---------------------------------------------------------------- dear ETF
def fund(gap, etf, future=None, one_way=10.0, bill=0.0):
    n = len(gap)
    etf = np.asarray(etf, float)
    return {
        "fund": "X", "group": "IN_GOLD", "date": pd.bdate_range("2020-01-01", periods=n).to_numpy(),
        "gap": np.asarray(gap, float), "liquid": np.ones(n, bool), "etf": etf, "etf_last": pd.Series(etf).ffill().to_numpy(),
        "future": np.zeros(n) if future is None else np.asarray(future, float), "rolls": np.zeros(n),
        "one_way": np.full(n, one_way), "etf_fee": np.full(n, 14.0), "future_turn": np.full(n, 16.0),
        "bill": np.full(n, bill),
    }  # fmt: skip


def test_dear_etf_trade_is_entered_a_day_later_and_pays_all_costs():
    gap = [250] + [0] * 7
    etf = [0.03, 0.02, 0.01, 0, 0, 0, 0, 0]  # the first fall, before the entry, is not earned
    b = trades([fund(gap, etf)], DearRule(200, 30, 3))
    assert len(b) == 1
    assert b["price_gain"].iloc[0] == pytest.approx(-1e4 * np.expm1(-0.02))
    assert b["cost"].iloc[0] == 14 + 20 + 16
    assert b["net"].iloc[0] == pytest.approx(b["price_gain"].iloc[0] - 50)


def test_dear_etf_filters_and_one_trade_at_a_time():
    assert trades([fund([250] * 9, [0] * 9, one_way=31)], DearRule(200, 30, 3)).empty
    assert trades([fund([-250] * 9, [0] * 9)], DearRule(200, 30, 3)).empty
    b = trades([fund([250] * 12, [0] * 12)], DearRule(200, 30, 3))
    assert (pd.DatetimeIndex(b["date"][1:]) >= pd.DatetimeIndex(b["exit"][:-1])).all()


def test_interest_is_earned_when_selling_and_paid_when_buying():
    f = fund([250] + [0] * 7, [0] * 8, bill=0.0365)
    assert trades([f], DearRule(200, 30, 3))["interest"].iloc[0] > 0
    g = fund([-250] + [0] * 7, [0] * 8, bill=0.0365)
    assert trades([g], DearRule(200, 30, 3, side=-1))["interest"].iloc[0] < 0


# ---------------------------------------------------------------- buyers
def test_cheapest_fund_counts_trading_cost_and_real_prices():
    d = pd.bdate_range("2020-01-01", periods=6)
    cols = ["GOLDBEES", "B", "C"]

    def t(*v):
        return pd.DataFrame(np.tile(v, (6, 1)), index=d, columns=cols, dtype=float)

    w = {
        "close": t(100, 100, 100),
        "prem_bps": t(100, 0, -20),
        "one_way": t(4, 10, 40),
        "adv": t(1e8, 1e8, 1e8),
    }
    w["close"].iloc[3:, 1] = 101.0
    x = buyers.cheapest(w, 2)
    assert set(x["fund"]) == {"B"}  # C is quoted lower but costs more to trade
    assert x["quoted"].iloc[0] == pytest.approx(108 - 20)
    assert x["net"].iloc[0] == pytest.approx(100 - 2 * (10 - 4))


def test_waiting_leaves_out_the_move_of_gold():
    d = pd.bdate_range("2020-01-01", periods=5)
    gold = pd.Series(np.exp([0, 0, 0.05, 0.05, 0.05]), index=d)
    px = pd.DataFrame({"A": np.exp([0.03, 0.03, 0.05, 0.05, 0.05])}, index=d)  # premium of 3% gone on day 3
    one = pd.DataFrame({"A": [300.0, 0, 0, 0, 0]}, index=d)
    w = {"close": px, "dev_bps": one, "prem_bps": one, "adv": px * 1e9}
    x = buyers.waiting(w, gold, 200, 1)
    assert x["net"].tolist() == pytest.approx([300]) and x["with_gold"].tolist() == pytest.approx([-200])
