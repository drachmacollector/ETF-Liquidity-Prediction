"""P16 T16.3: backtest engine on toy paths with known P&L (Spec §9.5)."""

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.evaluation.dataset import LockboxError
from esw.trading import backtest as bt
from esw.trading import trades as tr
from esw.trading.costs import CostModel

D = pd.bdate_range("2018-01-01", periods=60)
SCHEDULE = pd.DataFrame(
    {
        "market": "US",
        "item": ["futures_fee", "margin_rate"],
        "instrument_type": "all",
        "effective_from": "2000-01-01",
        "effective_to": None,
        "value": [0.0, 0.0],
        "unit": "bps",
        "side": "both",
    }
)
S = load_settings()
COSTS = CostModel(SCHEDULE, {"US": 5, "IN": 5}, us_borrow_bps=0)  # 4 half-spreads of 5 bps, nothing else


def data(iid="US:X", etf=None, dates=D, gap=None):
    n = len(dates)
    etf = np.full(n, 100.0) if etf is None else np.asarray(etf, float)
    gap = np.full(n, 100.0) if gap is None else gap
    legs = (
        tr.Leg("etf", "etf", "etf_commodity", etf, traded_value=np.full(n, 2e7)),
        tr.Leg("future", "future", "commodity_future", np.full(n, 100.0)),
    )
    return tr.TradeData(iid, iid[:2], "T-RICH", dates, gap, 0.0, legs, 0.0)


def outcomes(td, days, hold=3, lag=0):
    cond = np.zeros(len(td.dates), bool)
    cond[list(days)] = True
    return tr.trade_outcomes(td, cond, COSTS, hold, 1, 0.5, 0.1, lag)


def preds(td, days=None):
    d = td.dates if days is None else td.dates[list(days)]
    return pd.DataFrame({"instrument_id": td.instrument_id, "date": d, "oos": True})


def go(td, out, days=None, rule=bt.rule_always, pred=None, **kw):
    kw = {"settings": S, "n_rep": 200} | kw
    return bt.run(preds(td) if pred is None else pred, rule, out, {td.key: td}, days, **kw)


def falling_path():
    """The ETF falls 1% between rows 1 and 2, and rises 2% between rows 21 and 22."""
    p = np.full(60, 100.0)
    p[2:] *= 0.99
    p[22:] *= 1.02
    return p


def test_known_pnl_and_metrics():
    td = data(etf=falling_path())
    r = go(td, outcomes(td, [0, 20], hold=1), days=D)
    win, loss = r.trades.iloc[0], r.trades.iloc[1]
    assert win.gross_bps == pytest.approx(100) and loss.gross_bps == pytest.approx(-200)
    # each leg pays 5 bps when opened and 5 bps × its value when closed
    assert win.net_bps == pytest.approx(100 - (10 + 5 * 0.99 + 5))
    assert loss.net_bps == pytest.approx(-200 - (10 + 5 * 1.02 + 5))
    m = r.metrics.iloc[0]
    assert (m["n_signals"], m["hit_rate"], m["n_months"]) == (2, 0.5, 1)
    assert m["mean_gross_bps"] == pytest.approx(-50)
    assert m["mean_net_2x_bps"] == pytest.approx(-50 - 2 * m["mean_cost_bps"])
    assert m["max_drawdown_bps"] == pytest.approx(-loss.net_bps)  # from the peak after the first trade
    total = win.net_bps + loss.net_bps
    assert r.daily["equity_bps"].iloc[-1] == pytest.approx(total)
    assert r.daily["equity_ccy"].iloc[-1] == pytest.approx(total / 1e4 * 1e6)
    assert m["total_net_ccy"] == pytest.approx(total * 100)
    assert m["exposure"] == pytest.approx(2 / 60) and m["max_open_positions"] == 1
    assert m["turnover_per_year"] == pytest.approx(8 / (60 / 252))
    x = r.daily["net_bps"]
    assert m["sharpe"] == pytest.approx(x.mean() / x.std(ddof=1) * np.sqrt(252))
    # the second signal has 20 days of traded value: capacity 10% × $20m
    assert loss.capacity == pytest.approx(2e6) and m["n_without_capacity"] == 1
    assert m["total_net_at_capacity_ccy"] == pytest.approx(loss.net_bps / 1e4 * 2e6)


def test_daily_path_adds_up_and_books_costs_on_their_day():
    td = data(etf=falling_path())
    o = outcomes(td, [0], hold=3).iloc[0]
    p = tr.trade_path(td, o)
    assert p["gross_bps"].sum() == pytest.approx(o.gross_bps)
    assert p["net_bps"].sum() == pytest.approx(o.net_bps)
    assert p["net_bps"].iloc[0] == pytest.approx(-o.entry_cost_bps)
    assert p["net_bps"].iloc[2] == pytest.approx(0)


def test_one_open_position():
    td = data()
    r = go(td, outcomes(td, range(10), hold=3), days=D)
    # signal 0 is held from row 1 to row 4; the next signal taken is that of row 4 (entry at row 5)
    assert r.trades["signal_pos"].tolist() == [0, 4, 8]
    assert r.daily["open_positions"].max() == 1
    assert set(r.skipped["skip_reason"]) == {"position_open"} and len(r.skipped) == 7


def test_same_close_reentry_needs_unavailable_knowledge():
    """The position closes on a target at the close of row 3; the signal of row 2 had to be decided on the
    morning of row 3, when it was still open, so it is not taken."""
    td = data(gap=np.array([100.0, 100, 100, 40] + [100] * 56))
    r = go(td, outcomes(td, [0, 2, 3], hold=5), days=D)
    assert r.trades["exit_pos"].iloc[0] == 3
    assert r.trades["signal_pos"].tolist() == [0, 3]


def test_positions_are_separate_per_instrument():
    a, b = data("US:A"), data("US:B")
    out = pd.concat([outcomes(a, [0]), outcomes(b, [0])], ignore_index=True)
    r = bt.run(pd.concat([preds(a), preds(b)]), bt.rule_always, out, {a.key: a, b.key: b}, D, S, n_rep=100)
    assert len(r.trades) == 2 and r.daily["open_positions"].max() == 2


def test_entry_after_signal_and_no_use_of_later_data():
    etf = falling_path()
    td = data(etf=etf)
    r = go(td, outcomes(td, [0], hold=1), days=D)
    assert (r.trades["entry_date"] > r.trades["date"]).all()
    # a move between the signal close and the entry close is not earned
    jump = np.full(60, 100.0)
    jump[1:] = 90.0
    td = data(etf=jump)
    assert go(td, outcomes(td, [0], hold=1)).trades["gross_bps"].iloc[0] == 0
    # the rule never sees outcomes
    seen = []

    def spy(p):
        seen.extend(p.columns)
        return pd.Series(True, index=p.index)

    go(td, outcomes(td, [0]), rule=spy)
    assert set(seen) == {"instrument_id", "date", "oos"}


def test_threshold_rule():
    td = data()
    p = preds(td, [0, 10, 20, 30]).assign(p=[0.9, 0.9, 0.4, np.nan], edge=[5.0, -1.0, 5.0, 5.0])
    r = go(td, outcomes(td, [0, 10, 20, 30]), rule=bt.rule_threshold("p", 0.5, "edge", 0), pred=p)
    assert r.trades["signal_pos"].tolist() == [0]


def test_out_of_sample_and_lockbox_guards():
    td = data()
    out = outcomes(td, [0])
    with pytest.raises(ValueError, match="oos"):
        go(td, out, pred=preds(td).drop(columns="oos"))
    with pytest.raises(ValueError, match="oos"):
        go(td, out, pred=preds(td).assign(oos=lambda d: d.index > 0))
    d = pd.bdate_range("2019-12-02", periods=60)
    late = data(dates=d)
    days = [d.get_loc(pd.Timestamp(x)) for x in ("2019-12-24", "2019-12-30")]
    out = outcomes(late, days, hold=1)
    with pytest.raises(LockboxError):
        go(late, out)
    # development predictions, but one holding window would use a 2020 price
    r = go(late, out, pred=preds(late, days))
    assert r.trades["date"].tolist() == [pd.Timestamp("2019-12-24")]
    assert r.skipped["skip_reason"].tolist() == ["crosses_development_end"]
    assert len(go(late, out, frozen=True).trades) == 2


def test_early_exit_does_not_rescue_a_window_crossing_the_boundary():
    d = pd.bdate_range("2019-12-02", periods=60)
    t = d.get_loc(pd.Timestamp("2019-12-24"))
    gap = np.full(60, 100.0)
    gap[t + 2 :] = 0.0  # target met at once, exit still in 2019
    td = data(dates=d, gap=gap)
    out = outcomes(td, [t], hold=10)
    assert out["exit_date"].iloc[0] < pd.Timestamp("2020-01-01")
    assert go(td, out, pred=preds(td, [t])).trades.empty


def test_bootstrap_interval_is_reproducible_and_contains_the_mean():
    rng = np.random.default_rng(0)
    x = pd.Series(rng.normal(10, 20, 200))
    dates = pd.Series(pd.bdate_range("2015-01-01", periods=200))
    lo, hi = bt.mean_ci(x, dates, 500, 7)
    assert lo < x.mean() < hi and (lo, hi) == bt.mean_ci(x, dates, 500, 7)
    assert np.isnan(bt.mean_ci(x[:0], dates[:0], 100, 7)[0])


def test_drawdown_and_sharpe_helpers():
    assert bt.max_drawdown(np.array([5.0, -3, -4, 10])) == 7
    assert bt.max_drawdown(np.array([-2.0, 1])) == 2
    assert np.isnan(bt.sharpe(np.zeros(5)))


def test_no_signals_gives_an_empty_result():
    td = data()
    r = go(td, outcomes(td, [0]), rule=lambda p: pd.Series(False, index=p.index), days=D)
    assert r.trades.empty and r.metrics["n_signals"].iloc[0] == 0 and len(r.daily) == len(D)
