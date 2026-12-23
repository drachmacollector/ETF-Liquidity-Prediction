"""P21 on small made-up tables: nothing may look ahead, late lines are no evidence, texts keep the wording rules."""

import numpy as np
import pandas as pd
import pytest

from esw.brief import dates, look, records, scorecard
from esw.brief import evening as ev
from esw.config import load_settings

ST = load_settings()
DAYS = pd.bdate_range("2024-01-01", periods=400)
END = pd.Timestamp("2026-11-16")


# ---------------------------------------------------------------- records
def _calls(n=30):
    return pd.DataFrame({"horizon": 5, "date": DAYS[:n], "dev_bps": 200.0, "fell": 150.0, "metal": "gold", "mirae": [i % 10 == 0 for i in range(n)]})  # fmt: skip


def test_a_call_counts_only_once_its_five_days_are_over():
    r = records.calls({"calls": _calls()}, DAYS[12], DAYS, END)["exam"]
    assert r["calls"] == 8  # days 0 to 7: day 7 + 5 = day 12
    assert r["mirae"] == 1 and r["right"] == 8 and r["after"] == 50


def test_exam_and_later_days_are_never_mixed():
    c = _calls().assign(date=pd.bdate_range("2026-11-05", periods=30))
    days = pd.bdate_range("2026-10-01", periods=120)
    r = records.calls({"calls": c}, days[-1], days, END)
    assert r["exam"]["calls"] == 8 and r["new"]["calls"] == 22


def _stages(on, breaks, n=60):
    s = pd.DataFrame({"metal": "gold", "date": DAYS[:n], "stage": "calm", "gap": 10.0, "break_": False})
    s.loc[on, "stage"] = "PRESSURE"
    s.loc[breaks, ["break_", "gap"]] = [True, 250.0]
    return s


def test_a_young_alarm_is_open_not_false():
    s = _stages([20, 21], [])
    assert records.spells(s, DAYS[30], DAYS)["outcome"].tolist() == ["open"]
    assert records.spells(s, DAYS[31], DAYS)["outcome"].tolist() == ["false"]


def test_an_alarm_is_right_only_from_the_day_of_the_break():
    s = _stages([20, 21], [25])
    assert records.spells(s, DAYS[24], DAYS)["outcome"].tolist() == ["open"]
    assert records.spells(s, DAYS[25], DAYS)["outcome"].tolist() == ["right"]


def test_another_fund_counts_after_the_next_close_plus_twenty_days():
    o = pd.DataFrame({"metal": "gold", "date": DAYS[:3], "buyer": [50.0, 70.0, -20.0], "event": "gold 001"})
    assert records.other({"other": o}, DAYS[21], DAYS, END)["exam"]["purchases"] == 1
    r = records.other({"other": o}, DAYS[23], DAYS, END)["exam"]
    assert r["purchases"] == 3 and r["episodes"] == 1 and r["purchases_better"] == 2


# ---------------------------------------------------------------- live log
def _log(rows):
    base = {"market": "IN", "text": "Expected to be gone: 1.0 points in 1 day, 1.5 in 3, 2.0 in 5 trading days.", "value": 200.0, "name": "X", "direction": "dear", "revision": 0}  # fmt: skip
    return pd.DataFrame([base | r for r in rows])


def test_only_the_last_line_written_in_time_counts():
    k = {"asof_date": "2024-01-10", "monitor": "premium_call", "id": "a"}
    x = scorecard.judged_lines(_log([k | {"backfilled": "False", "value": 100.0}, k | {"backfilled": "False", "revision": 1, "value": 150.0}, k | {"backfilled": "True", "revision": 2, "value": 900.0}]))  # fmt: skip
    assert len(x) == 1 and x["value"][0] == 150 and x["on_time"][0]


def test_a_signal_withdrawn_in_time_is_no_signal_and_a_late_withdrawal_changes_nothing():
    k = {"asof_date": "2024-01-10", "monitor": "premium_call", "id": "a"}
    gone = {"text": "Withdrawn: with today's data this monitor no longer fires for that day.", "revision": 1}
    assert scorecard.judged_lines(_log([k | {"backfilled": "False"}, k | gone | {"backfilled": "False"}])).empty  # fmt: skip
    late = scorecard.judged_lines(_log([k | {"backfilled": "False"}, k | gone | {"backfilled": "True"}]))
    assert len(late) == 1 and late["on_time"][0]


def test_calls_are_judged_from_prices_and_only_when_known():
    t = DAYS[10]
    f = pd.DataFrame({"instrument_id": "a", "fund": "X", "metal": "gold", "date": DAYS[8:20], "prem_bps": 300.0, "dev_bps": 250.0})  # fmt: skip
    f.loc[f["date"].eq(DAYS[15]), "prem_bps"] = 80.0
    x = scorecard.judged_lines(_log([{"asof_date": f"{t:%Y-%m-%d}", "monitor": "premium_call", "id": "a", "backfilled": "False"}]))  # fmt: skip
    c = scorecard.calls(x, f, DAYS, DAYS[15]).iloc[0]
    assert (c["said_1"], c["said_3"], c["said_5"], c["fell_5"], c["fell_1"]) == (100, 150, 200, 220, 0)
    assert np.isnan(scorecard.calls(x, f, DAYS, DAYS[14]).iloc[0]["fell_5"])


def test_missing_evenings_are_shown():
    days = pd.bdate_range("2026-12-21", periods=8)
    x = scorecard.judged_lines(_log([{"asof_date": "2026-12-23", "monitor": "market_alarm", "id": "gold", "backfilled": "False"}, {"asof_date": "2026-12-25", "monitor": "market_alarm", "id": "gold", "backfilled": "True"}]))  # fmt: skip
    e = scorecard.evenings(x, days, pd.Timestamp("2026-12-25"))
    assert e["log"].tolist() == ["in time", "missing", "late"]


# ---------------------------------------------------------------- dates
def test_the_budget_is_named_before_it_and_only_when_known():
    days = pd.bdate_range("2024-01-01", "2024-12-31")
    c = dates.coming(pd.Timestamp("2024-07-22"), days, ST)
    b = c[c["event"].eq("union_budget")].iloc[0]
    assert b["date"] == pd.Timestamp("2024-07-23") and b["trading_days"] == 1
    early = dates.coming(pd.Timestamp("2024-07-01"), days, ST)  # announced on 6 July
    assert not early["event"].eq("union_budget").any()


def test_the_next_budget_is_expected_not_announced():
    days = pd.bdate_range("2026-12-01", "2027-06-30")
    c = dates.coming(pd.Timestamp("2026-12-22"), days, ST).set_index("event")
    assert c.at["union_budget", "date"] == pd.Timestamp("2027-02-01")
    assert c.at["union_budget", "status"] in ("expected", "announced")


def test_duty_changes_and_todays_rate():
    g = dates.duty_changes(ST).set_index("from")
    assert g.at[pd.Timestamp("2024-07-24"), "budget"] and not g.at[pd.Timestamp("2026-05-13"), "budget"]
    assert dates.duty_now(pd.Timestamp("2026-05-12"), ST) == 6 and dates.duty_now(pd.Timestamp("2026-05-13"), ST) == 15  # fmt: skip


# ---------------------------------------------------------------- words and pictures
@pytest.mark.parametrize("bps,text", [(4, "at its usual level"), (270, "2.7% dearer than usual"), (-130, "1.3% below its usual level"), (np.nan, "no new NAV")])  # fmt: skip
def test_words_for_a_distance(bps, text):
    assert ev.dearer(bps) == text


def test_small_charts_survive_missing_values():
    f = pd.DataFrame({"fund": ["GOLDETF", "A"], "gap_bps": [np.nan, np.nan]})
    assert "No new NAV" in look.strip_svg(f, "GOLDETF")
    assert "GOLDETF" in look.strip_svg(f.assign(gap_bps=[120.0, np.nan]), "GOLDETF")
    h = pd.DataFrame({"date": DAYS[:20], "prem_bps": 10.0, "band_lo_bps": np.nan, "band_hi_bps": np.nan})
    assert "<polyline" in look.band_svg(h) and "not known" in look.meter_svg(np.nan, 0.9)


# ---------------------------------------------------------------- the duty table is kept by hand
def _chain(jump_gold: float, jump_silver: float, last="2026-06-10"):
    d = pd.bdate_range(end=last, periods=5)
    rows = [{"instrument_id": i, "date": t, "parity_inr": 100.0, "domestic_spot_inr": 100.0 * (1 + (j if t == d[-1] else 0) / 100)} for i, j in (("g", jump_gold), ("s", jump_silver)) for t in d]  # fmt: skip
    return pd.DataFrame(rows), pd.Series({"g": "gold", "s": "silver"}), d[-1]


@pytest.mark.parametrize("g,s,asks", [(8.0, 8.5, 1), (8.0, 0.5, 0), (6.0, -6.0, 0), (1.0, 1.0, 0)])
def test_a_common_jump_against_import_cost_asks_for_the_duty(g, s, asks):
    assert len(dates.duty_check(*_chain(g, s), ST)) == asks


def test_after_a_budget_the_duty_is_asked_for_until_the_table_holds_it():
    c, m, day = _chain(0.0, 0.0, "2025-02-03")
    assert "Budget of 01 Feb 2025" in dates.duty_check(c, m, day, ST)[0]
    c, m, day = _chain(0.0, 0.0, "2024-07-24")  # the change of that Budget is in the table
    assert dates.duty_check(c, m, day, ST) == []


# ---------------------------------------------------------------- after the two reviews
def test_rupees_of_metal_and_printed_signs():
    assert round(ev.metal_for(1000)) == 90909 and ev.metal_for(0) == 1e5
    assert ev.signed(-4) == "0.0%" and ev.signed(-60) == "-0.6%" and ev.signed(4680, 0) == "+47%"


def test_printed_points_add_up_and_the_world_price_stays():
    c = {"etf": -8.04, "points": {"global_price": -17.13, "rupee": 2.24, "duty": 7.17, "domestic_premium": 0.37, "nav_vs_spot": 0.04, "etf_premium": -0.73}}  # fmt: skip
    v, total = ev.rounded(c)
    assert total == -8.0 and round(sum(v.values()), 1) == -8.0 and v["global_price"] == -17.1


def test_holidays_are_named_only_when_their_notice_is_known():
    days = pd.bdate_range("2025-12-01", "2027-06-30").drop(pd.to_datetime(["2026-01-15", "2027-01-26"]))
    assert not dates.coming(pd.Timestamp("2026-01-06"), days, ST)["event"].eq("holiday").any()
    assert dates.coming(pd.Timestamp("2027-01-20"), days, ST)["event"].eq("holiday").any()


def test_the_surcharge_of_2018_to_2021_moves_points_from_india_to_the_duty():
    from esw.brief.desk import true_duty

    d = pd.DataFrame({"date": pd.to_datetime(["2018-02-01", "2018-03-01", "2020-01-01", "2021-03-01"]), "duty_total_pct": [10.3, 10.0, 12.5, 10.75], "parity_inr": [110.3, 110.0, 112.5, 110.75]})  # fmt: skip
    x = true_duty(d)
    assert x["duty_total_pct"].tolist() == [10.3, 10.3, 12.875, 10.75]
    assert np.allclose(x["parity_inr"], [110.3, 110.3, 112.875, 110.75])
    g = dates.duty_changes(ST)
    assert pd.Timestamp("2018-02-02") not in set(g["from"]) and pd.Timestamp("2012-01-17") in set(g["from"])


def test_metal_or_future_is_judged_by_the_evening_before_the_contract_change():
    x = pd.DataFrame({"monitor": "metal_or_future", "date": [DAYS[9], DAYS[10]], "direction": ["metal", "futures"], "on_time": [True, True]})  # fmt: skip
    book = pd.DataFrame({"start": [DAYS[10]], "future": [-50.0]})
    r = scorecard.gold(x, book, DAYS)
    assert r["said"].tolist() == ["metal"] and r["right"].tolist() == [1]


def test_records_are_kept_apart_by_metal():
    x = pd.DataFrame({"date": list(DAYS[:40]) * 2, "p": 0.2, "y": [1.0] * 40 + [0.0] * 40, "group": ["IN_SILVER"] * 40 + ["IN_GOLD"] * 40})  # fmt: skip
    r = {m: records.breakdown({"exam_risk": x}, DAYS[60], DAYS, "HIGH", (0.05, 0.15), m) for m in ("gold", "silver")}  # fmt: skip
    assert (r["gold"]["hits"], r["silver"]["hits"]) == (0, 40)


def test_words_after_the_frozen_templates():
    assert ev.month_names("the MCX gold future 2027-02 was") == "the MCX gold future Feb 2027 was"
    assert ev.month_names("by Rs -71 lakh") == "by minus Rs 71 lakh"
