"""P13 T13.7: monitor rules, forward-log append rules and the live-store helpers, on synthetic data."""

import numpy as np
import pandas as pd
import pytest

from esw.monitors import MonitorParams, triggers
from esw.monitors import log as L
from esw.monitors import rules as R
from esw.monitors.live import _extend, ex_dividend_mismatch, nav_implied_spot, street_spot

P = MonitorParams()


def _basis(n=100, underlying="mcx_gold", **over):
    d = pd.DataFrame({"date": pd.bdate_range("2023-01-02", periods=n), "underlying": underlying})
    base = {"mispr_z": 0.0, "mispr_bps": 5.0, "mispr_b": 5.0, "expiry_excluded": False, "F2": 101.0}
    return d.assign(**(base | {"slope": 4.0, "basis_pct": 0.5} | over))


def _panel(funds=("A", "B", "C"), n=200, group="IN_GOLD", market="IN"):
    d = pd.bdate_range("2023-01-02", periods=n)
    rows = [pd.DataFrame({"instrument_id": f, "date": d}) for f in funds]
    return pd.concat(rows, ignore_index=True).assign(
        market=market, group=group, valid=True, prem_bps=0.0, b_bps=0.0, s_bps=10.0, band_lo_bps=-20.0,
        band_hi_bps=20.0, lp_bps_med5=10.0, traded_value=5e6, close=1.0, nav=1.0, lp_bps=10.0,
    )  # fmt: skip


def _at(df, col, rows, value):
    df.loc[rows, col] = value
    return df


def test_basis_mispricing_needs_two_days_on_one_side():
    b = _basis()
    b = _at(b, "mispr_z", [10], 4.0)  # one day only
    b = _at(b, "mispr_z", [20, 21, 22], [3.5, 3.2, 3.1])
    b = _at(b, "mispr_z", [30, 31], [4.0, -4.0])  # side changes: no run
    b = _at(b, "mispr_z", [40, 41, 42], -5.0)
    b = _at(b, "expiry_excluded", [41], True)  # an expiry day breaks the run
    out = R.basis_mispricing(b, P)
    assert out["asof_date"].tolist() == b["date"].iloc[[21, 22]].tolist()
    assert out["direction"].eq("dear").all() and out["market"].eq("IN").all()


def test_backwardation_only_where_contango_is_normal():
    b = _at(_basis(), "slope", [70, 71, 72, 73], -2.0)
    out = R.backwardation(b, P)
    assert out["asof_date"].tolist() == b["date"].iloc[[72, 73]].tolist() and out["value"].tolist() == [3, 4]
    assert R.backwardation(_basis(slope=-2.0), P).empty  # always inverted: nothing unusual
    assert R.backwardation(_at(_basis(underlying="nymex_wti"), "slope", [70, 71, 72], -2.0), P).empty
    no_next = _basis(underlying="comex_gold", F2=np.nan, slope=np.nan, basis_pct=-0.4)
    assert R.backwardation(no_next, P).empty  # one contract only: not judged


def test_layer1_and_elevated_state():
    p = _panel()
    day = p["date"].unique()[180]
    p["lp_bps_med5"] = 10 + p.groupby("instrument_id").cumcount() % 3
    p.loc[p["date"].eq(day), "lp_bps_med5"] = 200.0
    out = R.layer1_extreme(p, P)
    assert out["asof_date"].tolist() == [day] and out["id"].tolist() == ["gold"]
    p.loc[p["date"].eq(day) & p["instrument_id"].eq("B"), "prem_bps"] = -45.0
    p.loc[p["date"].eq(day) & p["instrument_id"].eq("C"), "prem_bps"] = 25.0  # z 2.5 but below 30 bps
    e = R.etf_elevated(p, P, {"B": "FUNDB"})
    assert e["name"].tolist() == ["FUNDB"] and e["direction"].tolist() == ["below"]


def test_peer_view_ignores_illiquid_funds():
    p = _panel(n=40)
    p["prem_bps"] = p["instrument_id"].map({"A": 80.0, "B": 0.0, "C": -500.0})
    p.loc[p["instrument_id"].eq("C"), "traded_value"] = 1e4
    rich, cheap = R.peer_view(p, P)
    assert set(rich["id"]) == {"A"} and rich["value"].eq(80).all()
    assert set(cheap["name"]) == {"B"} and len(cheap) == 21  # from the 20th day, when liquidity is known


def test_rows_never_use_later_days():
    r = np.random.default_rng(0)
    p, b = _panel(), _basis(200)
    p["prem_bps"], p["lp_bps_med5"] = r.normal(0, 30, len(p)), r.normal(0, 30, len(p))
    b["mispr_z"], b["slope"] = r.normal(0, 3, len(b)), r.normal(1, 2, len(b))
    cut = p["date"].unique()[150]
    full = triggers(p, b, P)
    part = triggers(p[p["date"] <= cut], b[b["date"] <= cut], P)
    pd.testing.assert_frame_equal(full[full["asof_date"] <= cut].reset_index(drop=True), part)


def _rows(value, day="2026-12-01", ids=("x",), name="n"):
    d = pd.DataFrame({"asof_date": day, "monitor": "m", "id": list(ids), "market": "IN", "name": name})
    return d.assign(value=value, text="t", direction="", logged_at_utc="now")


def test_log_is_append_only_with_revisions(tmp_path):
    f = tmp_path / "log.csv"
    assert L.append(f, _rows([1.0, 2.0], ids=("x", "y"))) == 2
    first = f.read_bytes()
    assert L.append(f, _rows([1.001, 2.0], ids=("x", "y"))) == 0  # same after rounding
    assert L.append(f, _rows([1.5, 2.0], ids=("x", "y"))) == 1
    assert f.read_bytes().startswith(first)  # old lines untouched
    assert L.append(f, _rows([1.5], ids=("x",))) == 1  # y no longer fires
    log = L.read_log(f)
    assert log["revision"].tolist() == [0, 0, 1, 1] and log["text"].iloc[-1].startswith("Withdrawn")
    assert L.append(f, _rows([1.5], ids=("x",))) == 0  # withdrawn once only


def test_quiet_day_is_logged_and_backfill_is_marked():
    from esw.config import get_settings

    st = get_settings()
    p = _panel()
    p["date"] += pd.Timestamp("2026-12-01") - p["date"].max()
    days = pd.date_range("2026-01-01", "2030-12-31", freq="B")
    cal = pd.DataFrame({"market": "XNSE", "date": days, "is_trading": True})
    b = _basis(50).assign(date=lambda d: d["date"] + pd.Timedelta(days=1300))
    tab = {"panel": p, "basis": b, "ticker": {}, "calendar": cal}
    r = L.rows_for({"IN": [p["date"].max()]}, st, tab)
    s = r[r["monitor"].eq("run_summary")].iloc[0]
    assert s["value"] == 0 and "nothing unusual" in s["text"]
    assert s["decision_time_utc"] == "2026-12-02T02:30:00Z"  # 08:00 IST on the next trading day
    assert r["disclaimer"].eq("Model estimate for internal research. Not investment advice.").all()
    assert set(r["monitor"]) == {"run_summary", "cheapest_fund"}
    assert r["backfilled"].all()  # written long after 2 December 2026, 08:00 IST


def test_log_refuses_days_inside_the_frozen_data():
    with pytest.raises(ValueError, match="after DATA_CUTOFF"):
        L.run_monitors("2026-11-16")


def test_extend_keeps_old_history_and_handles_a_split():
    d = pd.date_range("2026-11-10", periods=10)
    old = pd.DataFrame({"instrument_id": ["a"] * 5 + ["b"] * 5, "date": [*d[:5]] * 2, "close": 100.0})
    new = pd.DataFrame(
        {"instrument_id": ["a"] * 10 + ["b"] * 10, "date": [*d] * 2, "close": [100.5] * 10 + [10.0] * 10}
    )
    out, rescaled = _extend(old, new, "close")
    assert rescaled == ["b"] and len(out) == 20
    a = out[out["instrument_id"].eq("a")].sort_values("date")
    assert a["close"].tolist() == [100.0] * 5 + [100.5] * 5
    assert out[out["instrument_id"].eq("b")]["close"].eq(10.0).all()


def test_nav_implied_spot_recovers_the_price():
    d = pd.bdate_range("2026-10-01", periods=40)
    spot = pd.Series(np.linspace(100, 140, 40), index=d)
    polls = pd.DataFrame({"metal": "gold", "date": d[:30], "price_inr": spot.values[:30]})
    nav = pd.concat(
        [
            pd.DataFrame({"instrument_id": f, "date": d, "nav": spot.values * k})
            for f, k in zip("abcd", (1, 2, 0.5, 3), strict=True)
        ]
    )
    out = nav_implied_spot(polls, nav, dict.fromkeys("abcd", "gold"))
    assert out["date"].tolist() == list(d[30:])
    assert out["price_inr"].to_numpy() == pytest.approx(spot.values[30:]) and out["n_funds"].eq(4).all()


def test_discount_caused_by_a_distribution_is_recognised():
    d = pd.Timestamp("2026-12-21")
    p = pd.DataFrame({"instrument_id": ["a", "b", "c"], "date": d, "nav": 100.0, "b_bps": 0.0})
    p["prem_bps"] = [-310.0, -310.0, 5.0]  # a: 3.0 paid out; b: nothing paid; c: NAV already adjusted
    div = pd.DataFrame({"instrument_id": ["a", "c"], "date": d, "vendor_div_cash": 3.0})
    assert ex_dividend_mismatch(p, div).tolist() == [True, False, False]


def test_street_spot_blends_midday_and_afternoon_at_mcx_level():
    d = pd.bdate_range("2026-10-01", periods=40)
    day = pd.DataFrame({"metal": "silver", "date": d[:35], "price_inr": 100.0})
    st = pd.concat(
        [
            pd.DataFrame({"metal": "silver", "purity": 999, "session": x, "date": d, "price_inr": 102.0})
            for x in ("AM", "PM")
        ],
        ignore_index=True,
    )
    st.loc[st["session"].eq("PM") & st["date"].eq(d[36]), "price_inr"] = 112.2  # +10% after midday
    st = st[~(st["session"].eq("AM") & st["date"].eq(d[37]))]  # no midday rate: the afternoon one is used
    st = st[~(st["session"].eq("PM") & st["date"].eq(d[38]))]  # no afternoon rate yet: no price
    out = street_spot(day, st).set_index("date")["price_inr"]
    assert out.index.tolist() == [d[35], d[36], d[37], d[39]]
    assert out[d[35]] == pytest.approx(100.0)
    assert out[d[36]] == pytest.approx(100 * 1.1**0.65)


def test_ibja_charts_of_the_current_page():
    from esw.ingest.ibja import parse_current_charts

    g = '{"labels":["21/12/2026","22/12/2026"],"purity999":[124890,null]}'.replace('"', "&quot;")
    s = '{"labels":["22/12/2026"],"silverRate":[143500]}'.replace('"', "&quot;")
    page = f'<html><input id="HdnGold" value="{g}"/><input id="HdnSilver" value="{s}"/></html>'.encode()
    got = parse_current_charts(page)
    assert [(r[0], str(r[1].date()), r[3]) for r in got] == [
        ("gold", "2026-12-21", 124890.0),
        ("silver", "2026-12-22", 143500.0),
    ]


def _line(monitor, value, direction, text="x", name="N", id_="i"):
    return {"asof_date": "2026-12-23", "market": "IN", "monitor": monitor, "id": id_, "name": name, "direction": direction, "value": value, "text": text}  # fmt: skip


def test_a_changed_stage_fund_or_forecast_is_logged_although_the_number_is_the_same():
    """I-027: the evening run says calm, the morning run PRESSURE, both with 0% of the funds at HIGH."""
    call = "A is 1.8% dearer than usual. Expected to be gone: {} points in 1 day, 1.4 in 3, 1.6 in 5 trading days. Of the last 200 such calls {} came down within 5 days."
    old = pd.DataFrame([_line("market_alarm", 0.0, "calm"), _line("buy_other_fund", 90.0, "GOLD1"), _line("premium_call", 160.0, "dear", call.format("1.1", 190)), _line("run_summary", 0.0, "")]).assign(revision=0)  # fmt: skip
    new = pd.DataFrame([_line("market_alarm", 0.0, "PRESSURE"), _line("buy_other_fund", 90.0, "GOLDIETF"), _line("premium_call", 160.0, "dear", call.format("0.9", 190)), _line("run_summary", 0.0, "")])  # fmt: skip
    r = L.new_lines(old, new)
    assert (
        set(r["monitor"]) == {"market_alarm", "buy_other_fund", "premium_call"} and (r["revision"] == 1).all()
    )
    assert r.set_index("monitor").at["market_alarm", "direction"] == "PRESSURE"
    no_share = pd.DataFrame(
        [_line("market_alarm", np.nan, "PRESSURE")]
    )  # no fund with a NAV: no share to give
    assert L.new_lines(no_share.assign(revision=0), no_share).empty
    drawn = no_share.assign(
        revision=1, text="Withdrawn: with today's data this monitor no longer fires for that day."
    )
    assert L.new_lines(drawn, no_share)["revision"].tolist() == [2]
    again = old.drop(columns="revision")
    again.loc[2, "text"] = call.format("1.1", 189)  # only the record sentence differs: no new line
    assert L.new_lines(old, again).empty
