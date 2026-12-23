"""P20 modules on small made-up tables: nothing may look ahead, and sums must add up."""

import numpy as np
import pandas as pd
import pytest

from esw.value import market_alarm as ma
from esw.value import overpaid as op
from esw.value import premium_call as pc
from esw.value import price_chain as ch
from esw.value.metals import ahead, event_id

DAYS = pd.bdate_range("2024-01-01", periods=400)


def test_event_id_counts_trading_days_per_metal():
    d = pd.Series([DAYS[0], DAYS[5], DAYS[11], DAYS[0]])
    e = event_id(d, pd.Series(["gold", "gold", "gold", "silver"]), DAYS)
    assert e.tolist() == ["gold 001", "gold 001", "gold 002", "silver 001"]


def test_ahead_is_per_fund_and_positive_when_the_premium_falls():
    p = pd.DataFrame({"instrument_id": ["a"] * 4 + ["b"] * 2, "prem_bps": [200.0, 50, 10, 0, 5, 7]})
    x = ahead(p, (1, 3))
    assert x["fell_1"].tolist()[:3] == [150, 40, 10]
    assert np.isnan(x["fell_1"][3]) and x["fell_1"][4] == -2 and x["fell_3"][0] == 200


# ---------------------------------------------------------------- premium call
def _cases(n=120, h=5):
    rng = np.random.default_rng(1)
    return pd.DataFrame(
        {
            "date": DAYS[:n],
            "size": rng.uniform(100, 400, n),
            "card_share": 0.5,
            "d_share": rng.normal(0.9, 0.05, n),
        }
    ), h


def test_repair_moves_towards_recent_outcomes_only_when_enough_are_known():
    x, h = _cases()
    s = pc.repaired(x, DAYS, h)
    assert np.allclose(s[: pc.LEAST + h - 1], 0.5)  # fewer than LEAST outcomes known
    assert (s[pc.LEAST + h :] > 0.8).all() and (s <= 1).all()


@pytest.mark.parametrize("t", [70, 100])
def test_repair_ignores_outcomes_not_known_that_evening(t):
    x, h = _cases()
    before = pc.repaired(x, DAYS, h)[t]
    y = x.copy()
    y.loc[t - h + 1 :, "d_share"] = -3.0  # outcomes that end after day t
    assert pc.repaired(y, DAYS, h)[t] == before
    y.loc[: t - h, "d_share"] = -3.0  # outcomes known on day t do count
    assert pc.repaired(y, DAYS, h)[t] != before


def test_missing_outcomes_do_not_enter_the_repair():
    x, h = _cases()
    y = x.copy()
    y.loc[60:, "d_share"] = np.nan
    s = pc.repaired(y, DAYS, h)
    assert np.isfinite(s).all() and s[-1] > 0.8


def test_longer_horizon_never_says_less():
    f = pd.DataFrame({"instrument_id": "a", "date": DAYS[0], "horizon": [1, 3, 5], "d_share": 0.5, "size": 200.0, "card_share": [0.6, 0.4, 0.7], "simple_share": 0.1})  # fmt: skip
    assert pc.forecast(f, DAYS)["said"].tolist() == [120, 120, 140]


def test_shares_have_the_sign_of_the_gap():
    f = pd.DataFrame({"d": [-50.0, 50.0], "card": [-100.0, 100.0]})
    s = pc.shares(f, pd.Series([100.0, -100.0]))
    assert s["d_share"].tolist() == [0.5, 0.5] and s["card_share"].tolist() == [1, 1]


# ---------------------------------------------------------------- market alarm
def test_place_uses_strictly_earlier_days():
    d = pd.Series(np.repeat(DAYS[:200], 2))
    v = pd.Series(np.arange(400.0))
    r = ma.place(v, d, least=10)
    assert np.isnan(r[:10]).all() and np.nanmin(r) == 1.0  # always higher than everything before
    w = v.copy()
    w[300:] = -1  # later values change nothing before them
    assert np.array_equal(ma.place(w, d, least=10)[:300], r[:300], equal_nan=True)


def _market(n=80, breaks=(), on=()):
    b = np.isin(np.arange(n), list(breaks))
    d = pd.DataFrame({"metal": "gold", "date": DAYS[:n], "gap": np.where(b, 300.0, 20.0), "break_": b})
    return d, pd.Series(np.isin(np.arange(n), list(on)))


@pytest.mark.parametrize(
    "breaks,on,outcome,days",
    [
        ([30], [25, 26], "right", 5),
        ([36], [25, 26], "right", 11),  # 10 days after the last evening of the signal
        ([37], [25, 26], "false", np.nan),
        ([25], [25, 26], "same day", np.nan),
        ([20], [25], "after a break", np.nan),
        ([], [25], "false", np.nan),
    ],
)
def test_outcome_of_a_signal(breaks, on, outcome, days):
    d, s = _market(breaks=breaks, on=on)
    r = ma.spells(d, s, "2024", "2027").iloc[0]
    assert r["outcome"] == outcome
    assert r["days to the break"] == days or np.isnan(days) and np.isnan(r["days to the break"])


def test_break_counts_only_evenings_before_it():
    d, s = _market(breaks=[30, 32], on=[24, 28, 30, 31])
    b = ma.breaks(d, s, "2024", "2027")
    assert len(b) == 1 and b.loc[0, "days at 2% or more"] == 2
    assert b.loc[0, "evenings on before"] == 2 and b.loc[0, "warned days before"] == 6


def test_break_soon_is_missing_while_unknown():
    d, _ = _market(n=30, breaks=[12])
    s = ma.break_soon(d, 10)
    assert s[2] == 1 and s[1] == 0 and s[12] == 0 and s[20:].isna().all()


def test_fold_of_a_year_after_the_calendar():
    f = ma.year_fold(2030, DAYS, 10)
    assert f.train_end == DAYS[-10] and f.test_start == pd.Timestamp("2030-01-01")


# ---------------------------------------------------------------- rupees
def _funds():
    d = list(DAYS[:3])
    return pd.DataFrame(
        {"instrument_id": ["a"] * 3 + ["b"] * 3, "date": d * 2, "metal": "gold", "crore": 100.0, "gap_bps": [150.0, 20, 0, 0, 0, 0],
         "dev_avg": [100.0, 200, 10, -100, 0, -40], "nav": 10.0, "avg": 10.0}
    )  # fmt: skip


def test_overpaid_is_counted_on_the_units_bought_not_on_the_money_spent():
    """Rs 1,00,000 at a premium of 10% (usual: none) buys units worth Rs 90,909: overpaid Rs 9,091 (D-076)."""
    p = pd.DataFrame(
        {"crore": [0.01, 0.01], "nav": [100.0, 100.0], "avg": [110.0, 90.0], "dev_avg": [1000.0, -1000.0]}
    )
    v = 1e7 * op.paid_off_usual(p, p["dev_avg"])
    assert v.round().tolist() == [9091, -11111]


def test_overpaid_sums_and_what_was_known_the_evening_before():
    stage = pd.DataFrame({"metal": "gold", "date": DAYS[:3], "stage": ["calm", "PRESSURE", "calm"]})
    p = op.evening_before(_funds(), stage)
    assert p.loc[p["instrument_id"].eq("a"), "stage_before"].tolist()[1:] == ["calm", "PRESSURE"]
    s = op.sums(p, "metal").loc["gold"]
    assert s["overpaid"] == pytest.approx(1 + 2) and s["given_away"] == pytest.approx(1)
    assert s["overpaid_known"] == pytest.approx(2)  # only the second day: 1.5% dear the evening before
    assert s["overpaid_alarm"] == 0 and s["per_100_rupees"] == pytest.approx(0.5)


class _FreeTrading:
    def estimate(self, ids, dates, size):
        return pd.DataFrame({"central": np.full(len(ids), 5.0)})


def test_other_fund_buys_at_the_next_close_and_charges_the_holder_one_more_round_trip():
    n = 60
    base = {"metal": "gold", "lock_class": "unconstrained", "traded_value": 2e7}
    a = pd.DataFrame(
        {"instrument_id": "a", "fund": "A", "date": DAYS[:n], "close": 100.0, "prem_bps": 0.0, "dev_bps": 0.0}
        | base
    )
    b = a.assign(instrument_id="b", fund="B")
    a.loc[30, ["prem_bps", "dev_bps"]] = 300.0
    a.loc[31, "close"] = 102.0  # the price paid is that of the next day
    o = op.other_fund(pd.concat([a, b], ignore_index=True), None, DAYS, model=_FreeTrading())
    assert len(o) == 1 and o.loc[0, "other"] == "B"
    gain = 1e4 * (1 - 100 / 102)
    assert o.loc[0, "gross"] == pytest.approx(gain) and o.loc[0, "buyer"] == pytest.approx(gain)
    assert o.loc[0, "holder"] == pytest.approx(gain - 10)
    late = op.other_fund(pd.concat([a, b], ignore_index=True), None, DAYS, model=_FreeTrading(), delay=2)
    assert late.loc[0, "gross"] == pytest.approx(0)  # a day later the price is back
    assert op.other_fund(
        pd.concat([a, b], ignore_index=True), None, DAYS, model=_FreeTrading(), floor=5e7
    ).empty


def test_mirae_comparison_shows_both_sides():
    n, d = 6, list(DAYS[:6])
    own = pd.DataFrame(
        {
            "instrument_id": "m",
            "fund": "M",
            "mirae": True,
            "date": d,
            "avg": 100.0,
            "nav": 100.0,
            "gap_bps": 0.0,
            "dev_avg": 0.0,
        }
    )
    own.loc[3, "gap_bps"] = 150.0
    rival = own.assign(
        instrument_id="r",
        fund="R",
        mirae=False,
        avg=[100.0, 100, 102, 100, 99, 100],
        gap_bps=[0, 150.0, 0, 0, 0, 0],
    )
    r = op.mirae_against(
        pd.concat([own, rival], ignore_index=True).assign(metal="gold"), {"gold": ["R"]}
    ).iloc[0]
    assert r["rival dear: days"] == 1 and r["rival dear: middle"] == pytest.approx(1e5 * (1 - 1 / 1.02))
    assert r["Mirae dear: days"] == 1 and r["Mirae dear: middle"] == pytest.approx(1e5 * (1 - 1 / 0.99))
    assert r["all days: days"] == n


# ---------------------------------------------------------------- old NAV
def test_old_nav_days_are_found():
    from esw.value.metals import nav_not_renewed

    p = pd.DataFrame({"group": "IN_GOLD", "date": np.repeat(DAYS[:4], 3), "nav_basis": ["in_import_parity"] * 9 + ["in_domestic_spot"] * 3, "ret_nav": [0.01] * 6 + [0.0, 0.0, 0.01] + [0.01, np.nan, 0.0]})  # fmt: skip
    old = nav_not_renewed(p, [DAYS[0], DAYS[2]])  # London closed on days 2 and 4
    assert old.tolist() == [False] * 3 + [True] * 3 + [True] * 3 + [False] * 3


def test_a_day_with_an_old_nav_is_no_break():
    f = pd.DataFrame({"instrument_id": ["a", "b", "c"], "date": DAYS[0], "f6_lp_z": 1.0})
    p = pd.DataFrame(
        {
            "instrument_id": ["a", "b", "c"],
            "date": DAYS[0],
            "metal": "gold",
            "traded_value": 1e8,
            "dev_bps": 900.0,
            "gap_bps": np.nan,
        }
    )
    d = ma.stages(
        ma.pressure(ma.pressure_inputs(p, f)),
        pd.DataFrame({"metal": ["gold"], "date": [DAYS[0]], "share_high": [0.2]}),
    )
    assert len(d) == 1 and not d["break_"].any()


# ---------------------------------------------------------------- price chain
def test_chain_adds_up_and_starts_with_the_world():
    d = pd.DataFrame(
        {"date": DAYS[:2], "g_usd": [100.0, 80], "fx": [80.0, 84], "duty_total_pct": [6.0, 15], "k": 1.0}
    )
    d["parity_inr"] = d["g_usd"] * d["fx"] * (1 + d["duty_total_pct"] / 100)
    d["domestic_spot_inr"] = d["parity_inr"] * [1.02, 0.99]
    d["nav"] = d["domestic_spot_inr"] * 0.9
    d["close"] = d["nav"] * [1.0, 1.01]
    c = ch.between(d, DAYS[0], DAYS[1])
    assert c["points"]["global_price"] == pytest.approx(-20) == pytest.approx(c["world"])
    assert (
        sum(c["points"].values())
        == pytest.approx(100 * (d["close"][1] / d["close"][0] - 1))
        == pytest.approx(c["etf"])
    )


# ---------------------------------------------------------------- log
def test_a_failing_signal_is_reported_and_does_not_stop_the_log(monkeypatch):
    from esw.monitors import log
    from esw.value import live

    def boom(*a):
        raise FileNotFoundError("run `esw value build` first")

    monkeypatch.setattr(live, "value_rows", boom)
    rows, note = log._value_lines(None, None)
    assert rows is None and note.startswith("NOT LOGGED") and "value build" in note


def test_record_in_the_log_counts_only_outcomes_known_that_evening():
    from esw.value.live import _record

    done = pd.DataFrame({"known": DAYS[[5, 6, 7]], "fell": [10.0, -5.0, 20.0]})
    assert _record(done, DAYS[6]) == "Of the last 2 such calls 1 came down within 5 days."


def _line(monitor, value=1.0):
    return {
        "asof_date": "2026-11-26",
        "market": "IN",
        "direction": "",
        "monitor": monitor,
        "id": "x",
        "name": "X",
        "value": value,
        "text": "t",
        "revision": 0,
    }


def test_lines_of_a_signal_that_could_not_run_are_not_withdrawn():
    from esw.monitors.log import VALUE_MONITORS, new_lines

    old = pd.DataFrame([_line("run_summary"), _line("premium_call"), _line("etf_elevated")])
    rows = pd.DataFrame([_line("run_summary")])
    assert set(new_lines(old, rows)["monitor"]) == {"premium_call", "etf_elevated"}
    assert set(new_lines(old, rows, VALUE_MONITORS)["monitor"]) == {"etf_elevated"}


def test_live_signals_refuse_any_store_but_the_live_one():
    from esw.config import load_settings
    from esw.value import live

    with pytest.raises(ValueError, match="live store"):
        live.build_signals(load_settings())


def test_the_loss_is_measured_against_the_price_of_metal():
    """D-081: bought 10% too dear, then price and metal move together: the buyer stays exactly that 10% behind, whatever the NAV does."""
    n = 30
    metal = 100 * np.exp(np.cumsum(np.random.default_rng(3).normal(0, 0.02, n)))
    p = pd.DataFrame({"instrument_id": "a", "date": DAYS[:n], "close": metal, "avg": metal, "crore": 10.0})
    p.loc[0, "avg"] = 1.1 * metal[0]
    chain = pd.DataFrame({"instrument_id": "a", "date": DAYS[:n], "domestic_spot_inr": 7 * metal})
    lost = op.lost_to_metal(p, chain, 20)
    assert (
        np.isclose(lost[0], 10 * np.log(1.1)) and np.allclose(lost[1:10], 0) and lost[n - 20 :].isna().all()
    )
