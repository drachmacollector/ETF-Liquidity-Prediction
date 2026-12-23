"""P23: afternoon rule, price store, live lines and scorecard, on made-up prices."""

import datetime as dt

import numpy as np
import pandas as pd
import pytest

from esw.afternoon import live as L
from esw.afternoon import score
from esw.afternoon import study as S
from esw.afternoon.rule import FROZEN, day_gaps, metal_in_unit, pick
from esw.afternoon.value_now import nav_time, rupee_price
from esw.ingest import nse_now, yf_hours

DAYS = pd.bdate_range("2026-01-01", periods=90)
FUNDS = {"A": 100.0, "B": 10.0, "C": 57.0, "D": 1.3, "E": 1000.0}


@pytest.fixture
def market():
    rng = np.random.default_rng(0)
    metal = pd.Series(np.exp(np.cumsum(rng.normal(0, 0.01, len(DAYS)))), DAYS)
    nav = pd.DataFrame({f: k * metal for f, k in FUNDS.items()})
    return metal, nav, nav * 1.002


def gaps(nav, close, price):
    busy = pd.Series(True, nav.columns)
    return day_gaps(price, close.iloc[-20:], metal_in_unit(nav).iloc[-1], busy)


def test_unit_size_does_not_matter_and_a_dear_fund_is_found(market):
    _, nav, close = market
    now = close.iloc[-1] * 1.03  # metal rose by 3% since yesterday: nobody is dear
    g = gaps(nav, close, now)
    assert g["dev"].abs().max() < 1e-6
    now["C"] *= 1.02
    g = gaps(nav, close, now)
    assert g.at["C", "dev"] == pytest.approx(1e4 * np.log(1.02), abs=1)
    x = pick(g, pd.Series(5.0, nav.columns))
    assert [r["fund"] for r in x] == ["C"] and x[0]["other"] in "ABDE"


def test_one_wrong_nav_yesterday_makes_nobody_dear(market):
    _, nav, close = market
    nav = nav.copy()
    nav.loc[nav.index[-1], "B"] *= 0.95
    assert gaps(nav, close, close.iloc[-1])["dev"].abs().max() < 1e-6


def test_costs_and_level_decide_about_the_other_fund(market):
    _, nav, close = market
    close = close.copy()
    close["A"] *= 0.99  # always 1% lower: no gain in itself
    now = close.iloc[-1].copy()
    now["C"] *= 1.02
    g = gaps(nav, close, now)
    cost = pd.Series({"A": 5.0, "B": 5.0, "C": 5.0, "D": 90.0, "E": 4.0})
    x = pick(g, cost)[0]
    assert x["other"] == "E"  # the dearest to trade is out, A has no advantage over the others
    assert x["less_dear"] < 1e4 * np.log(1.02) + 3
    assert pick(g, cost + pd.Series({"A": 200, "B": 200, "C": 0, "D": 200, "E": 200.0}))[0]["other"] is None


def test_too_few_funds_give_no_answer(market):
    _, nav, close = market
    now = close.iloc[-1].copy()
    now[["A", "B"]] = np.nan
    assert gaps(nav, close, now) is None and pick(None, pd.Series(dtype=float)) == []


def test_a_price_after_a_unit_split_is_left_out(market):
    _, _, close = market
    now = close.copy()
    now.iloc[-1, 0] /= 10
    assert np.isnan(S.sane(now, close).iloc[-1, 0]) and S.sane(now, close).iloc[-2].notna().all()


def test_signal_and_purchase_use_different_bars():
    t = pd.DataFrame({"metal": "gold", "fund": "A", "date": DAYS[0], "hm": ["12:15", "13:15", "14:15", "15:15"], "high": [1, 2, 6, 9.0], "low": [1, 2, 3, 9.0],
                      "close": [1, 2, 3, 9.0], "volume": [1, 1, 1, 1]})  # fmt: skip
    signal, buy = S.hour_prices(t, "gold")
    assert signal.iloc[0, 0] == 2 and buy.iloc[0, 0] == 4


def test_episodes_are_counted_not_days():
    o = pd.DataFrame({"date": [DAYS[0], DAYS[1], DAYS[30]], "metal": "gold", "now_20": [100.0, 300.0, -50.0]})
    r = S.summary(S.add_events(o, DAYS), "now_20", 1, 200)
    assert (r["purchases"], r["episodes"], r["better"]) == (3, 2, 1) and r["rupees"] == 750


def test_a_running_bar_is_no_price(tmp_path, monkeypatch):
    at = pd.Timestamp("2026-12-24 09:02", tz="UTC").as_unit("us")
    x = pd.DataFrame({"t": pd.to_datetime(["2026-12-24 08:50", "2026-12-24 08:55", "2026-12-24 09:00"], utc=True).as_unit("us"), "open": 1.0, "high": 1.0, "low": 1.0,
                      "close": [1.0, 2.0, 3.0], "volume": 5.0, "symbol": "A", "asked_at": at})  # fmt: skip
    for name, close in (("a", 1.0), ("b", 7.0)):
        (tmp_path / name).mkdir()
        x.assign(close=x["close"] * close, asked_at=at + pd.Timedelta(minutes=close)).iloc[:2].to_parquet(tmp_path / name / "etf_5m.parquet")  # fmt: skip
    x.to_parquet(tmp_path / "b" / "etf_5m.parquet")
    monkeypatch.setattr(yf_hours, "raw_dir", lambda s: tmp_path)
    y = yf_hours._read_all(None, "etf", "5m")
    assert len(y) == 2 and set(y["close"]) == {1.0, 2.0}


def test_splits_are_taken_from_nse():
    x = pd.DataFrame({"instrument_id": "i", "date": DAYS[0], "t": [1, 2], "volume": [10.0, 10.0], **{c: [99.0, 101.0] for c in yf_hours.PRICES}})  # fmt: skip
    px = pd.DataFrame({"instrument_id": ["i"], "date": DAYS[0], "close": [10.0]})
    y = yf_hours.to_nse_units(x, px)
    assert y["close"].tolist() == pytest.approx([9.9, 10.1]) and y["volume"].tolist() == [100, 100]


def test_nse_page_is_read():
    a = nse_now.parse_all({"timestamp": "24-Dec-2026 14:33:10", "data": [{"symbol": "GOLDETF", "ltP": "1,119.8", "trdVal": "5", "nav": "119.5"}, {"symbol": "X", "ltP": "-"}]})  # fmt: skip
    assert a["last"].iloc[0] == 1119.8 and np.isnan(a["last"].iloc[1]) and a["at"].iloc[0].hour == 14
    f = nse_now.parse_fund({"equityResponse": [{"orderBook": {"buyPrice1": 0, "sellPrice1": 120.1, "lastPrice": 120}, "priceInfo": {"inav": 120.46}, "tradeInfo": {"issuedSize": 9}}]})  # fmt: skip
    assert f["inav"] == 120.46 and np.isnan(f["bid"]) and f["ask"] == 120.1


def test_nav_hours_and_value():
    d = pd.DatetimeIndex(["2025-07-01", "2026-05-04"])
    assert nav_time(d, "gold")[0] == pd.Timestamp("2025-07-01 09:30", tz="UTC")
    assert nav_time(d, "silver")[1] == pd.Timestamp("2026-05-04 10:30", tz="UTC")
    t = pd.date_range("2026-05-04", periods=24, freq="h", tz="UTC").as_unit("us")
    w = pd.concat([pd.DataFrame({"name": "gold", "t": t, "close": 100.0}), pd.DataFrame({"name": "usdinr", "t": t, "close": 2.0})])  # fmt: skip
    at = pd.DatetimeIndex([pd.Timestamp("2026-05-04 10:30", tz="UTC"), pd.Timestamp("2026-05-06", tz="UTC")])
    v = rupee_price(w, "gold", at)
    assert v[0] == pytest.approx(200) and np.isnan(v[1])


class FakeStore:
    cost = pd.Series(5.0, [*"ABCD", "GOLDETF", "SILVERAG"])

    def gaps(self, metal, price):
        if metal == "silver":
            return None
        f = ["A", "B", "C", "GOLDETF"]
        return pd.DataFrame({"gap": [200, 0, 1, 180.0], "usual": 0, "dev": [200, 0, 1, 180.0]}, index=f)


def test_live_lines_put_mirae_first_and_name_every_metal():
    now = dt.datetime(2026, 12, 24, 14, 37)
    price = {"A": 1.0, "B": 2.0, "C": 3.0, "GOLDETF": 4.0}
    r = L.lines(FakeStore(), price, "2:15 PM", "x", pd.Timestamp("2026-12-24"), now, {"thin": {"B": 2e5}}, {"gold": "Record.", "silver": ""}, "c")  # fmt: skip
    assert r["fund"].tolist()[:2] == ["GOLDETF", "A"] and r["kind"].tolist() == [
        "dear",
        "dear",
        "not possible",
    ]
    assert r["in_time"].all() and "Buy candidate instead: B, 1.8% less dear after costs. Record. Careful: only Rs 2.0 lakh of B traded" in r["text"].iloc[0]  # fmt: skip


def test_the_first_run_of_a_day_counts(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "log_file", lambda s: tmp_path / "afternoon.csv")
    r = L.not_possible(pd.Timestamp("2026-12-24"), dt.datetime(2026, 12, 24, 14, 50), "x", "c")
    assert L.write(None, r) == 2 and L.write(None, r) == 0
    assert L.read_log(None)["in_time"].tolist() == ["False", "False"]


def test_scorecard_counts_missed_days_and_judges_after_twenty(market):
    _, _, close = market
    days = DAYS
    log = pd.DataFrame([{"date": str(days[10].date()), "in_time": "True", "metal": "gold", "kind": "dear", "fund": "A", "other": "B"}])  # fmt: skip
    bars = pd.concat([pd.DataFrame({"date": days[10], "fund": f, "hm": ["14:40", "14:45"], "high": p, "low": p, "close": p, "volume": 1.0}) for f, p in (("A", [1.0, 100.0]), ("B", [1.0, 10.0]))])  # fmt: skip
    px = close.copy()
    px.loc[days[30]] = [100.0, 11.0, 1, 1, 1]
    px = px.stack().rename_axis(["date", "fund"]).rename("close").reset_index()
    j = score.judge(log, bars, px, lambda f, d: 10.0 if f == "B" else 5.0, days)
    assert j["gain"].iloc[0] == pytest.approx(1000 - 10)
    assert np.isnan(score.judge(log, bars, px[px["date"] < days[30]], lambda f, d: 5.0, days)["gain"].iloc[0])
    v = score.days_table(log.assign(date="2026-12-28"), pd.DatetimeIndex(["2026-12-24", "2026-12-28"]), pd.Timestamp("2026-12-28"))  # fmt: skip
    assert v["state"].tolist() == ["missing", "in time"]
    assert "1 afternoons written in time, 1 not" in score.markdown(v, j)


def test_the_rule_is_the_frozen_one():
    from esw.afternoon.run import RULE_FILE, RULE_HASH
    from esw.config import get_settings
    from esw.runlog import sha256_file

    assert sha256_file(get_settings().root / RULE_FILE) == RULE_HASH
    assert (FROZEN.dear, FROZEN.gain, FROZEN.floor, FROZEN.funds) == (150, 150, 1e7, 4)
