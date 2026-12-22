"""P13 T13.3: fair NAV and adjusted premium on hand-computed cases."""

import numpy as np
import pandas as pd
import pytest

from esw.waterfall import fairnav as fn


def test_carry_is_removed_and_only_earlier_days_are_used():
    i = pd.bdate_range("2015-01-01", periods=40)
    bench = pd.Series(1000.0, index=i)
    fut = bench * 1.004  # constant carry of 40 bps
    fut.iloc[30] *= 1.02  # the metal rises 2% after the fixing
    m = fn.carry_free_move(fut, bench)
    assert m.iloc[:10].isna().all() and m.iloc[10:30].abs().max() < 1e-12
    assert m.iloc[30] == pytest.approx(0.02)
    changed = fut.copy()
    changed.iloc[31:] *= 5
    assert fn.carry_free_move(changed, bench).iloc[:31].equals(m.iloc[:31])


def test_strike_hour_follows_london_summer_time():
    d = pd.Series(pd.to_datetime(["2023-01-10", "2023-07-10"]))
    assert fn.strike_hour_ist(d, "gold").tolist() == [16.0, 15.0]
    assert fn.strike_hour_ist(d, "silver").tolist() == [17.5, 16.5]


def _polls(rows):
    return pd.DataFrame(
        [
            {"metal": "gold", "date": pd.Timestamp(d), "price_inr": p,
             "polled_at_ist": pd.Timestamp(f"{d} {h}", tz="Asia/Kolkata")}
            for d, h, p in rows
        ]
    )  # fmt: skip


def test_poll_move_is_prorated_and_frozen_polls_are_missing():
    pairs = fn.poll_pairs(
        _polls(
            [
                ("2023-01-10", "13:00", 100.0), ("2023-01-10", "17:00", 104.0),
                ("2023-01-11", "13:00", 104.0), ("2023-01-11", "17:00", 104.0),
                ("2023-01-12", "13:00", 105.0),
            ]
        )
    )  # fmt: skip
    m = fn.poll_move(pairs, np.array([16.0, 16.0, 16.0]))
    # strike 16:00, close 15:15: the metal had 0.75 h less of a 4 h move
    assert m.iloc[0] == pytest.approx(np.exp(-0.75 / 4 * np.log(1.04)) - 1)
    assert pairs["frozen"].tolist() == [False, True, False] and np.isnan(m.iloc[1])
    assert np.isnan(m.iloc[2])  # no late poll
    late_strike = fn.poll_move(pairs.iloc[[0]], np.array([17.5]))
    assert late_strike.iloc[0] == pytest.approx(np.exp(-1.75 / 4 * np.log(1.04)) - 1)


def test_peer_premium_matches_brute_force():
    r = np.random.default_rng(3)
    d = pd.DataFrame({"date": np.repeat(pd.bdate_range("2020-01-01", periods=8), 6)})
    d["p"] = r.normal(0, 50, len(d)).round(1)
    d["fam"] = ["a"] * len(d)
    d["ok"] = r.random(len(d)) > 0.3
    out = fn.peer_premium(d["p"], d["date"], d["fam"], d["ok"], pd.Series(3, index=d.index))
    for i, x in d.iterrows():
        o = d[d["date"].eq(x["date"]) & d["ok"] & (d.index != i)]["p"]
        want = x["p"] - o.median() if x["ok"] and len(o) >= 3 else np.nan
        assert out.loc[i, "prem_peer_bps"] == pytest.approx(want, nan_ok=True)


def test_proxy_choice():
    rows = [
        ("US:GLD", "US_COMM_PHYS", "lbma_pm", "2008-01-02", "comex_vs_lbma"),
        ("US:IAU", "US_COMM_PHYS", "lbma_pm", "2010-11-30", "no_price_after_settlement"),
        ("US:IAU", "US_COMM_PHYS", "lbma_pm", "2010-12-01", "comex_vs_lbma"),
        ("US:USO", "US_COMM_FUT", "futures_settle", "2015-01-02", "no_price_after_settlement"),
        ("US:LQD", "US_BOND", "evaluated_bond", "2015-01-02", "no_same_day_price"),
        ("US:SPY", "US_CTRL", "us_close_16et", "2015-01-02", "same_clock"),
        ("IN:X", "IN_GOLD", "in_import_parity", "2015-01-02", "mcx_polls"),
        ("IN:X", "IN_GOLD", "in_domestic_spot", "2026-04-01", "same_basis"),
    ]
    d = pd.DataFrame(rows, columns=["i", "g", "n", "d", "want"])
    got = fn.proxy_of(d["i"], d["g"], d["n"], pd.to_datetime(d["d"]))
    assert got.tolist() == d["want"].tolist()


def test_episode_verdicts():
    ep = pd.DataFrame({"episode_id": ["a", "b", "c"]})
    day = pd.DataFrame({"episode_id": list("aaabbbccc"), "DD": True, "b_lab_bps": 0.0, "thr_bps": 200.0})
    day["x"] = [10, -20, 300, 250, -260, 5, np.nan, np.nan, 5]
    assert fn.episode_check(ep, day, "x")["verdict"].tolist() == ["disappears", "stays", "not measured"]
