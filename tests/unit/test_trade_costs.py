"""P14 T14.4: cost model and single-trade outcomes against hand-worked examples (Spec §4.19).

The cost rates are round test values, not a statement of the actual schedule."""

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.trading import trades as tr
from esw.trading.costs import CostModel, CostScheduleError

NAN = np.nan


def row(market, item, itype, value, unit, side="both", start="2010-01-01", end=None):
    return {
        "market": market,
        "item": item,
        "instrument_type": itype,
        "effective_from": start,
        "effective_to": end,
        "value": value,
        "unit": unit,
        "side": side,
    }


SCHEDULE = pd.DataFrame(
    [
        row("IN", "brokerage", "etf_commodity", 2, "bps"),
        row("IN", "exchange_txn", "etf_commodity", 0.3, "bps"),
        row("IN", "stamp_duty", "etf_commodity", 0.015, "pct", "buy"),
        row("IN", "brokerage", "commodity_future", 1, "bps"),
        row("IN", "exchange_txn", "commodity_future", 2.1, "per_lakh"),
        row("IN", "stamp_duty", "commodity_future", 0.002, "pct", "buy"),
        row("IN", "ctt", "commodity_future", 0.01, "pct", "sell"),
        row("IN", "sebi_fee", "all", 10, "per_crore"),
        row("IN", "gst", "all", 18, "pct", None),
        row("IN", "margin_rate", "commodity_future", 10, "pct", None),
        row("US", "commission", "etf_commodity", 0, "bps"),
        row("US", "futures_fee", "commodity_future", 2.5, "per_contract"),
        row("US", "margin_rate", "commodity_future", 5, "pct", None),
    ]
)


@pytest.fixture
def costs():
    return CostModel.from_settings(SCHEDULE, load_settings())


def make(trade, market, dates, gap, etf, fut, base=0.0, rate=0.073, etf_spread=None, **fut_kw):
    if market == "US":
        fut_kw.setdefault("contract_value", 250_000)
    return tr.TradeData(
        f"{market}:X",
        market,
        trade,
        pd.DatetimeIndex(dates),
        gap,
        base,
        (
            tr.Leg("etf", "etf", "etf_commodity", etf, etf_spread),
            tr.Leg("future", "future", "commodity_future", fut, **fut_kw),
        ),
        rate,
    )


def outcome(td, costs, t=0, hold=5, lag=0, **kw):
    cond = np.zeros(len(td.dates), bool)
    cond[t] = True
    return tr.trade_outcomes(td, cond, costs, hold, 1, 0.5, 0.10, lag, **kw).iloc[0]


def test_indian_t_rich_by_hand(costs):
    """Signal Mon, entry Tue at 100 / 200, premium halves on Thu, exit Thu at 99 / 201."""
    d = pd.bdate_range("2023-06-05", periods=8)
    td = make(
        "T-RICH", "IN", d,
        gap=[200, 190, 150, 90, 90, 90, 90, 90],
        etf=[101, 100, 99.5, 99, 99, 99, 99, 99],
        fut=[200, 200, 200, 201, 201, 201, 201, 201],
        etf_spread=16,
    )  # fmt: skip
    o = outcome(td, costs)
    assert (o.entry_date, o.exit_date, o.exit_reason) == (d[1], d[3], "target")
    # ETF sold at 100, bought back at 99: +100 bps; future bought at 200, sold at 201: +50 bps
    assert o.gross_bps == pytest.approx(150)
    assert o.conv_bps == pytest.approx(190 - 90)
    # ETF charges per side: (2 + 0.3 + 0.01) × 1.18 = 2.7258; half-spread 16/2 = 8
    # future charges per side: (1 + 0.21 + 0.01) × 1.18 = 1.4396; half-spread floor 5
    entry = (2.7258 + 8) + (1.4396 + 0.2 + 5)  # future bought: stamp duty 0.2
    exit_ = (2.7258 + 1.5 + 8) * 0.99 + (
        1.4396 + 1.0 + 5
    ) * 1.005  # ETF bought: stamp 1.5; future sold: CTT 1.0
    assert o.entry_cost_bps == pytest.approx(entry)
    assert o.exit_cost_bps == pytest.approx(exit_)
    assert o.borrow_bps == 0  # a holder sells units already owned
    assert o.financing_bps == pytest.approx(0.10 * 0.073 * 2 / 365 * 1e4)  # margin only = 0.4 bps
    assert o.net_bps == pytest.approx(150 - 37.34574)
    assert o.net_2x_bps == pytest.approx(150 - 2 * 37.34574)


def test_us_t_cheap_by_hand(costs):
    """Entry Fri, exit Mon (3 calendar days). No ETF is sold short, so there is no borrow fee."""
    d = pd.to_datetime(["2019-06-06", "2019-06-07", "2019-06-10", "2019-06-11"])
    td = make("T-CHEAP", "US", d, [-100, -90, -20, 0], [50, 50, 50.5, 51], [100, 100, 100.2, 101], rate=0.0365,
              etf_spread=2)  # fmt: skip
    o = outcome(td, costs, hold=1)
    assert o.gross_bps == pytest.approx(100 - 20)
    assert o.entry_cost_bps == pytest.approx(2 + (2 + 0.1))  # floors of 2; $2.5 per $250,000 = 0.1 bps
    assert o.exit_cost_bps == pytest.approx(2 * 1.01 + 2.1 * 1.002)
    assert o.borrow_bps == 0
    assert o.financing_bps == pytest.approx(3.0 + 0.05 * 3.0)  # ETF bought for cash, plus margin
    assert o.net_bps == pytest.approx(80 - 11.3742)


def test_us_t_rich_pays_the_borrow_fee(costs):
    d = pd.to_datetime(["2019-06-06", "2019-06-07", "2019-06-10", "2019-06-11"])
    td = make("T-RICH", "US", d, [100, 90, 20, 0], 50, 100, rate=0.0365)
    o = outcome(td, costs, hold=1)
    assert o.borrow_bps == pytest.approx(50 * 3 / 365)
    assert o.financing_bps == pytest.approx(0.05 * 3.0)
    assert o.credit_bps == 0
    credited = CostModel.from_settings(SCHEDULE, load_settings(), short_credit_frac=1.0)
    c = outcome(td, credited, hold=1)
    assert c.credit_bps == pytest.approx(3.0) and c.net_bps == pytest.approx(o.net_bps + 3.0)
    assert c.net_2x_bps == pytest.approx(c.gross_bps + 3.0 - 2 * c.cost_bps)


def test_charges_once_per_leg_and_side(costs):
    b = costs.turnover_breakdown("IN", "future", "commodity_future", "buy", ["2020-01-01"]).iloc[0]
    s = costs.turnover_breakdown("IN", "future", "commodity_future", "sell", ["2020-01-01"]).iloc[0]
    assert (b["stamp_duty"], b["ctt"]) == (pytest.approx(0.2), 0)
    assert (s["stamp_duty"], s["ctt"]) == (0, pytest.approx(1.0))
    assert b["gst"] == s["gst"] == pytest.approx(0.18 * 1.22)  # not on stamp duty or CTT
    e = costs.turnover_breakdown("IN", "etf", "etf_commodity", "sell", ["2020-01-01"]).iloc[0]
    assert e["ctt"] == 0


def test_dated_rows_and_schedule_errors(costs):
    base = SCHEDULE[~(SCHEDULE["item"] == "ctt")]
    dated = pd.concat(
        [
            base,
            pd.DataFrame(
                [
                    row("IN", "ctt", "commodity_future", 1, "bps", "sell", "2013-07-01", "2026-03-31"),
                    row("IN", "ctt", "commodity_future", 2, "bps", "sell", "2026-04-01"),
                ]
            ),
        ],
        ignore_index=True,
    )
    m = CostModel.from_settings(dated, load_settings())
    days = ["2013-06-30", "2013-07-01", "2026-03-31", "2026-04-01"]
    got = m.turnover_breakdown("IN", "future", "commodity_future", "sell", days)["ctt"]
    assert got.tolist() == [0, 1, 1, 2]
    assert m.missing("IN", "commodity_future", ["ctt"], days) == {"ctt": 1}
    with pytest.raises(CostScheduleError, match="brokerage"):
        m.turnover_bps("IN", "future", "commodity_future", "buy", ["2005-01-03"])
    with pytest.raises(CostScheduleError, match="contract_value"):
        m.turnover_bps("US", "future", "commodity_future", "buy", ["2015-01-05"])
    twice = pd.concat([dated, dated.tail(1)], ignore_index=True)
    with pytest.raises(CostScheduleError, match="overlapping"):
        CostModel.from_settings(twice, load_settings()).turnover_bps(
            "IN", "future", "commodity_future", "sell", ["2026-05-04"]
        )
    with pytest.raises(CostScheduleError, match="unknown cost items"):
        CostModel.from_settings(SCHEDULE.replace({"item": {"ctt": "cct"}}), load_settings())


def test_exact_type_overrides_all():
    s = pd.concat([SCHEDULE, pd.DataFrame([row("IN", "sebi_fee", "etf_commodity", 1, "bps")])])
    m = CostModel.from_settings(s, load_settings())
    b = m.turnover_breakdown("IN", "etf", "etf_commodity", "buy", ["2020-01-01"])
    assert b["sebi_fee"].iloc[0] == 1


def test_half_spread_floor(costs):
    np.testing.assert_allclose(costs.half_spread_bps("IN", [4, 10, 30, NAN]), [5, 5, 15, 5])
    np.testing.assert_allclose(costs.half_spread_bps("US", [2, 10]), [2, 5])


D = pd.bdate_range("2019-01-07", periods=12)


def flat(trade="T-RICH", gap=None, etf=None, **kw):
    gap = [100.0] * 12 if gap is None else gap + [gap[-1]] * (12 - len(gap))
    return make(trade, "US", D, gap, np.full(12, 100.0) if etf is None else etf, np.full(12, 100.0), **kw)


def test_exit_timing_same_or_next_close(costs):
    td = flat(gap=[100, 100, 90, 40, 40])
    same, nxt = outcome(td, costs, lag=0), outcome(td, costs, lag=1)
    assert (same.exit_pos, nxt.exit_pos) == (3, 4)  # observed at the close of row 3
    assert same.exit_reason == nxt.exit_reason == "target"
    # target already met at the entry close: neither can exit before entry + 1
    td = flat(gap=[100, 40, 90, 90])
    assert outcome(td, costs, lag=1).exit_pos == 2
    assert outcome(td, costs, lag=0).exit_reason == "time"


def test_time_exit_at_hold_max(costs):
    for lag in (0, 1):
        for hold in (1, 3, 5):
            o = outcome(flat(), costs, hold=hold, lag=lag)
            assert (o.entry_pos, o.exit_pos, o.exit_reason) == (1, 1 + hold, "time")
    o = outcome(flat(), costs, hold=3)
    assert o.gross_bps == 0 and o.net_bps < 0  # costs only


def test_baseline_is_frozen_at_the_signal(costs):
    base = np.array([0.0] + [100.0] * 11)
    assert outcome(flat(base=base), costs).exit_reason == "time"


def test_nothing_after_the_window_matters(costs):
    a = outcome(flat(), costs, hold=3)
    etf = np.full(12, 100.0)
    etf[5:] = 1.0
    gap = [100.0] * 5 + [0.0] * 7
    pd.testing.assert_series_equal(a, outcome(flat(gap=gap, etf=etf), costs, hold=3))


def test_incomplete_window_is_null_even_after_a_hit(costs):
    o = outcome(flat(gap=[100] * 8 + [10] * 4), costs, t=7, hold=5)
    assert o.status == "window_incomplete" and np.isnan(o.net_bps)


def test_missing_prices(costs):
    etf = np.full(12, 100.0)
    etf[1] = NAN
    o = outcome(flat(etf=etf), costs)
    assert o.status == "no_entry_price" and np.isnan(o.net_bps)
    etf = np.full(12, 100.0)
    etf[4:6] = NAN  # locked at the band on the exit day and the day after
    etf[6:] = 110
    o = outcome(flat(etf=etf), costs, hold=3)
    assert (o.exit_pos, o.exit_delay) == (6, 2)
    assert o.gross_bps == pytest.approx(-1000)  # the loss of being stuck is kept
    etf[4:] = NAN
    assert outcome(flat(etf=etf), costs, hold=3).status == "no_exit_price"


def test_direction_rules_and_carry_reversal(costs):
    assert outcome(flat("T-CHEAP"), costs).status == "wrong_direction"
    etf = np.full(12, 100.0)
    etf[2:] = 101.0
    rich = outcome(flat("T-CARRY", etf=etf), costs, hold=1)
    cheap = outcome(flat("T-CARRY", gap=[-100.0], etf=etf), costs, hold=1)
    assert rich.gross_bps == pytest.approx(100) and cheap.gross_bps == pytest.approx(-100)
    assert rich.borrow_bps == 0 and cheap.borrow_bps > 0


def test_peer_switch_is_self_financed(costs):
    rich, cheap = np.full(12, 100.0), np.full(12, 100.0)
    rich[2:], cheap[2:] = 99.0, 100.5
    legs = tuple(tr.Leg(n, "etf", "etf_commodity", p) for n, p in (("rich", rich), ("cheap", cheap)))
    td = tr.TradeData("IN:A", "IN", "T-PEER", D, [80.0] * 12, 0.0, legs, 0.07, peer_id="IN:B")
    o = outcome(td, costs, hold=1)
    assert o.gross_bps == pytest.approx(150)
    assert o.financing_bps == o.borrow_bps == o.credit_bps == 0
    side = 2.7258 + 5
    assert o.entry_cost_bps == pytest.approx(2 * side + 1.5)
    assert o.exit_cost_bps == pytest.approx((side + 1.5) * 0.99 + side * 1.005)


def test_peer_condition():
    d = D[:3]
    prem = pd.DataFrame({"A": [100, 20, NAN], "B": [10, 0, 5.0], "C": [-50, 0, NAN]}, index=d)
    liquid = pd.DataFrame({"A": True, "B": True, "C": [False, True, True]}, index=d)
    out = tr.peer_condition(prem, liquid, 50)
    assert out[["date", "instrument_id", "peer_id", "gap_bps"]].values.tolist() == [[d[0], "A", "B", 90.0]]


def test_buyer_routes(costs):
    gap = [200.0, 180, 150, 120, 60, 60]
    # futures route: only the futures leg is charged
    fut = outcome(flat("T-BUYER", gap=gap), costs, hold=1)
    assert fut.entry_cost_bps == pytest.approx(2.1) and fut.borrow_bps == 0
    cond = np.zeros(12, bool)
    cond[0] = True
    prem = np.array(gap + [60] * 6)
    wait = tr.buyer_outcomes("IN:X", "IN", D, prem, cond, 3, 1).iloc[0]
    assert wait.gross_bps == wait.net_bps == 180 - 60
    fof = tr.buyer_outcomes("IN:X", "IN", D, prem, cond, 3, 1, "fof", expense_diff_bps_pa=36.5).iloc[0]
    assert fof.net_bps == pytest.approx(120 - 0.1 * (D[4] - D[1]).days)
    halted = np.ones(12, bool)
    assert (
        tr.buyer_outcomes("IN:X", "IN", D, prem, cond, 3, 1, "fof", halted=halted)["status"].iloc[0]
        == "fof_halted"
    )


def test_held_contract_never_books_the_roll_jump(costs):
    settle = pd.DataFrame(
        {"A": [100, 101, 102, NAN, NAN], "B": [110, 110, 112.2, 112.2, 114.444]}, index=D[:5]
    )
    near = pd.Series(["A", "A", "B", "B", "B"], index=D[:5])
    h = tr.held_contract_index(near, settle)
    np.testing.assert_allclose(h["index"], [1, 1.01, 1.02, 1.02, 1.02 * 1.02])
    assert h["roll"].tolist() == [False, False, True, False, False]
    with pytest.raises(ValueError, match="roll day"):
        tr.held_contract_index(near, settle.assign(A=[100, 101, NAN, NAN, NAN]))


def test_roll_cost_only_while_the_position_is_open(costs):
    for day, expected in ((1, 0.0), (2, 1.0), (3, 1.0), (4, 0.0)):  # entry at row 1, exit at row 4
        roll = np.zeros(12, bool)
        roll[day] = True
        o = outcome(flat(roll=roll), costs, hold=3)
        assert o.roll_cost_bps == pytest.approx(expected * 2 * (2 + 0.1))


def test_capacity_and_lots(costs):
    n = 25
    d = pd.bdate_range("2019-01-07", periods=n)
    td = make("T-RICH", "US", d, np.full(n, 100.0), 100.0, 100.0, traded_value=5e6)
    assert np.isnan(tr.capacity(td, 0.1)[18]) and tr.capacity(td, 0.1)[19] == pytest.approx(5e5)
    np.testing.assert_allclose(tr.lot_rounded([1e7, 9e5], 4e6), [8e6, 0])


def test_cached_charges_equal_the_itemised_ones():
    from esw.config import get_settings

    st = get_settings()
    cm = CostModel.from_settings(pd.read_csv(st.path("reference") / "cost_schedule.csv", dtype=str), st)
    d = pd.date_range("2008-01-01", "2026-12-01", freq="13D")
    for kind, itype in (("etf", "etf_commodity"), ("future", "commodity_future")):
        for side in ("buy", "sell"):
            slow = cm.turnover_breakdown("IN", kind, itype, side, d).sum(axis=1).to_numpy()
            assert cm.turnover_bps("IN", kind, itype, side, d[::-1]).tolist() == pytest.approx(
                slow[::-1].tolist()
            )


def test_known_cost_uses_nothing_after_the_signal(costs):
    """P16: gain minus trading cost is the net result, and the cost stated on day t ignores later spreads and prices."""
    d = pd.bdate_range("2023-06-05", periods=12)
    roll = np.zeros(12, bool)
    roll[3] = True  # scheduled inside the longest window (entry day 1, exit day 6 at the latest)
    spread = np.full(12, 16.0)
    etf = np.full(12, 100.0)
    a = outcome(make("T-RICH", "IN", d, np.full(12, 200.0), etf, 200.0, etf_spread=spread, roll=roll), costs)
    trading = a.entry_cost_bps + a.exit_cost_bps + a.roll_cost_bps
    assert a.gain_bps - trading == pytest.approx(a.net_bps)
    assert a.known_cost_bps == pytest.approx(trading)  # prices unchanged, held to the end: exact
    later_etf, later_spread = etf.copy(), spread.copy()
    later_etf[1:] *= 1.3
    later_spread[1:] = 400
    b = outcome(
        make("T-RICH", "IN", d, np.full(12, 200.0), later_etf, 200.0, etf_spread=later_spread, roll=roll),
        costs,
    )
    assert b.known_cost_bps == pytest.approx(a.known_cost_bps)
    c = outcome(make("T-RICH", "IN", d, np.full(12, 200.0), etf, 200.0, etf_spread=spread), costs)
    assert c.known_cost_bps < a.known_cost_bps  # no roll scheduled
