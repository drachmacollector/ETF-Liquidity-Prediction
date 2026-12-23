"""P24: price of the future at 3:15 PM, the contra trade and the unit rules, on made-up data with known answers."""

import lzma
import struct
import zipfile

import numpy as np
import pandas as pd
import pytest

from esw.contra import trade as T
from esw.contra import units as U
from esw.contra.clock import World, close_minute, factor, hm, open_minute, ratios
from esw.ingest.dukascopy import decode
from esw.ingest.histdata import read_zip

DAYS = pd.DatetimeIndex(["2023-01-10", "2023-01-11", "2023-07-11"])


def world(fn=lambda m: 100.0):
    """Minutes of three days, 3:30 to 18:30 UTC (9:00 AM to midnight in India); price = fn(minute after midnight in India)."""
    rows = []
    for d in DAYS:
        for m in range(hm("09:00"), 1440):
            rows.append(
                {"t": (d + pd.Timedelta(minutes=m - 330)).tz_localize("UTC"), "close": fn(m), "metal": "gold"}
            )
    return World(pd.DataFrame(rows), "gold")


def futures(open_, settle):
    return pd.DataFrame({"contract_id": "MCX:GOLDM:X", "symbol": "GOLDM", "source": "in_mcx_fut_samco", "date": DAYS, "open": open_, "high": 1.0,
                         "low": 1.0, "settle": settle, "volume": 10.0})  # fmt: skip


def test_mean_is_the_mean_of_the_log_price_in_the_window():
    w = world(lambda m: np.exp(m / 1000))
    a = w.mean(DAYS, hm("15:00"), hm("15:30"))
    assert a == pytest.approx([np.mean(np.arange(900, 930)) / 1000] * 3)
    assert np.isnan(w.mean(pd.DatetimeIndex(["2023-01-12"]), 900, 930)).all()  # no price that day


def test_mcx_closes_later_in_new_york_winter():
    assert list(close_minute(DAYS)) == [hm("23:55"), hm("23:55"), hm("23:30")]


def test_mcx_hours_of_the_lockdown_and_before_2019():
    d = pd.DatetimeIndex(["2018-12-28", "2020-03-27", "2020-03-30", "2020-04-22", "2020-04-23"])
    assert list(close_minute(d)) == [hm("23:55"), hm("23:30"), hm("17:00"), hm("17:00"), hm("23:30")]
    assert list(open_minute(d)) == [hm("10:00")] + [hm("09:00")] * 4


def test_the_nav_is_moved_from_its_own_day():
    """MCX traded on a day on which the fund did not: the move must start at the fund's last NAV, not at MCX's last day."""
    w = world()
    r = ratios(futures([200.0, 210.0, 220.0], [200.0, 210.0, 220.0]), w, "gold")
    fut = futures([200.0, 210.0, 220.0], [200.0, 210.0, 220.0])
    day, base = (
        pd.Series([DAYS[2], DAYS[2], DAYS[2]]),
        pd.Series([DAYS[1], DAYS[0], pd.Timestamp("2023-01-12")]),
    )
    x = np.exp(T.fund_value_move(fut, w, r, "gold", day, base))
    assert x[:2] == pytest.approx([220 / 210, 220 / 200]) and np.isnan(x[2])


def test_future_follows_world_metal_and_the_line_between_opening_and_settlement():
    w = world(lambda m: 100.0 if m < 1000 else 110.0)
    r = ratios(futures(200.0, 220.0), w, "gold")  # ratio 2 in the morning and at night
    assert np.exp(factor(r, w)).to_numpy() == pytest.approx([200 / 220] * 3)
    r = ratios(futures(200.0, 242.0), w, "gold")  # ratio 2.0 in the morning, 2.2 at night
    f = 242 * np.exp(factor(r, w)).iloc[0]
    assert 200 < f < 220 and f == pytest.approx(200 * 1.1 ** ((915 - 541) / (1420 - 541)), rel=1e-6)
    assert 242 * np.exp(factor(r, w, how="open")).iloc[0] == pytest.approx(200)
    assert 242 * np.exp(factor(r, w, how="night")).iloc[0] == pytest.approx(220)


def test_a_missing_night_falls_back_to_the_opening():
    w = world()
    r = ratios(futures(200.0, 200.0), w, "gold")
    r["k1"] = np.nan
    assert np.isfinite(factor(r, w)).all()


def fund(n=60, **kw):
    f = {"fund": "X", "group": "IN_GOLD", "metal": "gold", "date": pd.bdate_range("2020-01-01", periods=n).to_numpy(), "gap": np.zeros(n), "early": np.zeros(n),
         "dev": np.full(n, 300.0), "prem": np.zeros(n), "liquid": np.ones(n, bool), "known_liquid": np.ones(n, bool), "one_way": np.full(n, 5.0),
         "known_cost": np.full(n, 5.0), "etf": np.zeros(n), "etf_last": np.zeros(n), "between": np.zeros(n), "true_night": np.zeros(n), "rolls": np.zeros(n),
         "etf_fee": np.full(n, 10.0), "future_turn": np.full(n, 20.0), "bill": np.zeros(n), "trades": np.full(n, 99.0), "adv": np.full(n, 1e8)}  # fmt: skip
    return f | kw


def on(n, *days):
    x = np.zeros(n)
    x[list(days)] = 250.0
    return x


def test_rule_a_enters_the_next_day_and_leaves_after_20():
    f = fund(gap=on(60, 5))
    o = T.trades([f], T.RULES["A"]).iloc[0]
    assert (o["date"], o["entry"], o["exit"]) == tuple(f["date"][[5, 6, 26]])
    assert o["cost"] == 10 + 2 * 5 + 20 and o["net"] == -40


def test_rule_b_enters_the_same_day_with_what_was_known_the_day_before():
    f = fund(early=on(60, 5))
    o = T.trades([f], T.RULES["B"]).iloc[0]
    assert (o["entry"], o["exit"]) == tuple(f["date"][[5, 25]])
    liquid = np.ones(60, bool)
    liquid[5] = False
    assert T.trades([f | {"known_liquid": liquid}], T.RULES["B"]).empty


def test_rule_c_leaves_the_day_after_half_of_the_gap_is_gone():
    dev = np.full(60, 300.0)
    dev[9] = 125.0  # evening of day 9
    f = fund(early=on(60, 5), dev=dev)
    assert T.trades([f], T.RULES["C"]).iloc[0]["exit"] == f["date"][10]
    assert T.trades([f | {"dev": np.full(60, 300.0)}], T.RULES["C"]).iloc[0]["exit"] == f["date"][25]


def test_gain_is_the_future_less_the_etf_and_stress_makes_it_worse():
    etf, fut = np.zeros(60), np.zeros(60)
    etf[26:], fut[26:] = np.log(0.98), np.log(1.01)
    f = fund(gap=on(60, 5), etf=etf, etf_last=etf, between=fut)
    o = T.trades([f], T.RULES["A"]).iloc[0]
    assert o["price_gain"] == pytest.approx(300) and o["net"] == pytest.approx(260)
    assert T.trades([f], T.RULES["A"], dearer_future=30).iloc[0]["net"] == pytest.approx(200)
    assert o["net_night"] == pytest.approx(o["net"] - 100)


def test_other_fund_pays_the_costs_of_both():
    a, b = fund(gap=on(60, 5)), fund(fund="Y", one_way=np.full(60, 2.0))
    o = T.add_other_fund(T.trades([a, b], T.RULES["A"]), [a, b]).iloc[0]
    assert o["net_other"] == pytest.approx(-(10 + 4 + 10 + 10))


def test_early_signal_shares_no_price_with_the_sale():
    """A dearer closing half hour must lower the signal, never raise it."""
    d = pd.bdate_range("2020-01-01", periods=30)
    p = pd.DataFrame(
        {
            "instrument_id": "X",
            "date": d,
            "avg": 102.0,
            "close": 100.0,
            "nav": 100.0,
            "nav_old": False,
            "b_bps": 0.0,
            "traded_value": 1e8,
        }
    )
    move = lambda day, base: np.zeros(len(day))  # noqa: E731
    low = T.early_signal(p, move)["gap_early"].iloc[-1]
    high = T.early_signal(p.assign(close=[100.0] * 29 + [103.0]), move)["gap_early"].iloc[-1]
    assert low == pytest.approx(1e4 * ((102 - 35) / 0.65 / 100 - 1)) and high < low
    assert np.isnan(T.early_signal(p.assign(nav_old=True), move)["gap_early"].iloc[-1])


def test_units_needed_comes_in_whole_blocks():
    n = 40
    d = pd.bdate_range("2026-05-01", periods=n)
    c = 100 * np.exp(np.r_[np.tile([0, 0.01], n // 2)])
    p = pd.DataFrame({"instrument_id": "X", "fund": "GOLDETF", "metal": "gold", "mirae": True, "date": d, "close": c, "nav": c / 1.02, "value": c / 1.02, "nav_old": False,
                      "traded_value": 1e8, "spot": 150000.0, "cost_1L": 5.0, "cost_10L": 15.0, "crore": 10.0, "no_proof": False})  # fmt: skip
    x = U.units_needed(p).iloc[20:]  # the first weeks have no swing yet
    assert len(x) and (x["gap"].round() == 200).all()
    assert (x["blocks_day"] % 1 == 0).all() and (x["kg_day"] == x["blocks_day"]).all()
    y = p["traded_value"].iloc[0] * (150 / x["swing"]) ** 2 / (100 * 150000)
    assert (x["blocks_day"] == np.ceil(y)).all()


def test_histdata_clock(tmp_path):
    """New York's wall clock until 2018, London's less 5 hours from 2019: 25 March 2016 and 22 March 2019 differ."""
    p = tmp_path / "a.zip"
    with zipfile.ZipFile(p, "w") as z:
        z.writestr(
            "a.csv", "20160325 100000;1;1;1;1;0\n20190322 100000;1;1;1;1;0\n20190722 100000;1;1;1;1;0\n"
        )
    assert [f"{t:%H}" for t in read_zip(p)["t"]] == ["14", "15", "14"]


def test_dukascopy_rows():
    raw = lzma.compress(
        struct.pack(">5if", 60, 1000, 2000, 500, 3000, 1.0) + struct.pack(">5if", 120, 1, 1, 1, 1, 0.0),
        format=lzma.FORMAT_ALONE,
    )
    x = decode(raw, pd.Timestamp("2023-04-03"))
    assert len(x) == 1 and x.iloc[0][["open", "high", "low", "close"]].tolist() == [1.0, 3.0, 0.5, 2.0]
    assert x["t"].iloc[0] == pd.Timestamp("2023-04-03 00:01", tz="UTC")
