"""P27: the state of the first page, the block of the brief and the scorecard over all five logs, on made-up logs."""

import datetime as dt

import numpy as np
import pandas as pd
import pytest

from esw.brief import afternoon_note as an
from esw.brief import logs, now
from esw.oilgas import now as og
from esw.oilgas import split

DAYS = pd.DatetimeIndex(["2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01"])  # fmt: skip


def afternoon(day: str, kind=("nothing dear", "nothing dear"), in_time="True") -> pd.DataFrame:
    rows = []
    for m, f, k in (("gold", "GOLDETF", kind[0]), ("silver", "SILVERAG", kind[1])):
        rows.append({"date": day, "written_at": f"{day} 02:32:52 PM", "in_time": in_time, "metal": m, "kind": k, "fund": "GOLDBEES" if k == "dear" else "", "dearer_pct": "2.13" if k == "dear" else "", "other": f if k == "dear" else "", "less_dear_pct": "1.9" if k == "dear" else "",
                     "price_at": "2:15 PM", "mirae_fund": f, "mirae_dearer_pct": "0.01", "mirae_price": "121.44", "mirae_price_nse": "121.46", "mirae_inav": "121.48", "mirae_value_est": "", "text": "x"})  # fmt: skip
    return pd.DataFrame(rows)


@pytest.mark.parametrize("clock,today,kind", [
    ("2026-12-24 14:40", True, "act"), ("2026-12-24 15:31", True, "closed"), ("2026-12-28 10:00", False, "waiting"), ("2026-12-28 14:35", False, "due"),
    ("2026-12-28 14:46", False, "missed"), ("2026-12-25 12:00", False, "no trading"), ("2026-12-26 12:00", False, "no trading"),
])  # fmt: skip
def test_the_first_page_knows_what_holds(clock, today, kind):
    s = now.state(afternoon("2026-12-24"), DAYS, dt.datetime.fromisoformat(clock))
    assert s["kind"] == kind and s["today"] == today
    assert ("This afternoon" in now.headline(s)) == today


def test_age_of_the_prices_in_minutes():
    s = now.state(afternoon("2026-12-24"), DAYS, dt.datetime(2026, 12, 24, 14, 40))
    assert s["minutes"] == 25 and now.age(25) == "25 minutes old"
    assert now.age(125) == "125 minutes old (2 hours 5 minutes)" and now.age(1441).startswith("1,441 minutes old (1 day 1 minute")  # fmt: skip


def test_an_empty_log_is_no_problem():
    s = now.state(
        pd.DataFrame(columns=afternoon("2026-12-24").columns), DAYS, dt.datetime(2026, 12, 24, 10, 0)
    )
    assert now.headline(s) == "No afternoon signal yet." and s["minutes"] is None


def test_a_dear_fund_makes_the_headline():
    s = now.state(afternoon("2026-12-24", ("dear", "nothing dear")), DAYS, dt.datetime(2026, 12, 24, 14, 40))
    assert now.headline(s) == "This afternoon 1 ETF was dear against the others: GOLDBEES 2.1%."


# ---------------------------------------------------------------- the block of the brief
def evening_funds(calls=()) -> pd.DataFrame:
    f = pd.DataFrame({"fund": ["GOLDETF", "GOLDBEES", "SILVERAG"], "metal": ["gold", "gold", "silver"], "nav": [120.0, 100.0, 144.42], "gap_bps": [3.0, 140.0, -50.0]})  # fmt: skip
    return f.assign(call=f["fund"].isin(calls))


def note(day, log, funds, tmp_path=None):
    class S:
        def path(self, _):
            return tmp_path

    if tmp_path is None:
        import pathlib

        tmp_path = pathlib.Path("does_not_exist")
    return an.note(pd.Timestamp(day), funds, S(), log)


def test_older_evenings_have_no_block():
    assert note("2026-12-23", afternoon("2026-12-24"), evening_funds()) == []


def test_the_block_says_what_was_said_and_what_became_of_it():
    t = note("2026-12-24", afternoon("2026-12-24"), evening_funds())
    assert t[0] == "At 2:32 PM no gold ETF and no silver ETF was dear against the others. At the close no gold ETF and no silver ETF stood unusually far above its own usual premium either."  # fmt: skip
    assert "GOLDETF Rs 121.48, NAV tonight Rs 120.00, 1.2% lower" in t[1] and "SILVERAG Rs 121.48, NAV tonight Rs 144.42, 15.9% higher" in t[1]  # fmt: skip
    t = note("2026-12-24", afternoon("2026-12-24"), evening_funds(["GOLDBEES"]))
    assert (
        "At the close 1 gold ETF stood unusually far above its own usual premium" in t[0]
        and "no silver ETF stood" in t[0]
    )
    t = note("2026-12-24", afternoon("2026-12-24", ("dear", "not possible")), evening_funds())
    assert "GOLDBEES was 2.1% dearer" in t[0] and "candidate instead: GOLDETF" in t[0] and "GOLDBEES stood 1.4% above" in t[0]  # fmt: skip
    assert t[1] == "At 2:32 PM no answer was possible for silver."
    t = note("2026-12-24", afternoon("2026-12-24", ("nothing dear", "dear")), evening_funds(["SILVERAG"]))
    assert "no gold ETF stood" in t[0] and "silver" not in t[0]  # the silver call is told where silver is
    assert "information only, not proven in silver" in t[1] and "candidate" not in t[1]
    blind = evening_funds().assign(gap_bps=np.nan)
    assert note("2026-12-24", afternoon("2026-12-24"), blind)[0].endswith("was dear against the others.")
    assert note("2026-12-28", afternoon("2026-12-24"), evening_funds()) == ["No signal was written this afternoon."]  # fmt: skip


def test_finished_signals_count_only_when_they_were_known(tmp_path):
    (tmp_path / "forward").mkdir()
    pd.DataFrame({"date": ["2026-12-24"] * 2, "until": ["2027-01-22", "2027-01-25"], "in_time": [True, True], "event": ["gold 001"] * 2, "gain": [100.0, 40.0], "metal": ["gold"] * 2}).to_csv(tmp_path / "forward" / an.RESULTS, index=False)  # fmt: skip
    log, f = afternoon("2027-01-22"), evening_funds()
    assert not any("finished" in x for x in note("2027-01-22", log, f, tmp_path))
    x = note("2027-01-26", afternoon("2027-01-26"), f, tmp_path)[-1]
    assert "1 episode, the other fund did better in 1, on average +Rs 700 on Rs 1 lakh" in x


# ---------------------------------------------------------------- the scorecard over all logs
def test_every_log_has_its_own_deadline():
    d = pd.Timestamp("2026-12-24")
    assert logs.deadline("afternoon", d, DAYS) == pd.Timestamp("2026-12-24 14:45")
    assert (
        logs.deadline("evening", d, DAYS)
        == logs.deadline("screen", d, DAYS)
        == pd.Timestamp("2026-12-28 08:00")
    )
    assert logs.deadline("paper", d, DAYS) == pd.Timestamp("2026-12-28 15:30")
    assert logs.deadline("oilgas", d, DAYS) == pd.Timestamp("2026-12-28 20:00")  # 9:30 AM New York


def test_missing_and_open_days():
    got = {pd.Timestamp("2026-12-24"): "in time", pd.Timestamp("2026-12-29"): "late"}
    t = logs.day_states("afternoon", got, DAYS, dt.datetime(2026, 12, 30, 12, 0)).set_index("date")["state"]
    assert t.tolist() == ["in time", "missing", "late", "open"]
    text = logs.gaps({"afternoon": t.rename_axis("date").reset_index()})
    assert text == "Afternoon signal: 28 Dec 2026 (missing), 29 Dec 2026 (late)."


def test_days_in_a_row():
    t = lambda *s: pd.DataFrame({"state": s})  # noqa: E731
    assert logs.in_a_row(t("in time", "in time", "missing", "in time", "open")) == 2
    assert logs.in_a_row(t(*["in time"] * 5, "open")) == 5 and logs.in_a_row(t("open")) == 0


def test_every_metal_and_fund_counts():
    """Second review: one metal without an answer was hidden, one late extra fund made a whole evening late."""
    none = ("not possible",) * 2
    x = pd.concat([afternoon("2026-12-24"), afternoon("2026-12-28", none), afternoon("2026-12-29", in_time="False"), afternoon("2026-12-30", ("nothing dear", "not possible")), afternoon("2026-12-31", none, "False")])  # fmt: skip
    assert list(logs.written("afternoon", x).values()) == ["in time", "not possible", "late", "partly", "not possible"]  # fmt: skip
    s = pd.DataFrame({"date": "2026-12-24", "fund": ["GOLDETF", "SILVERAG", "TATSILV"], "in_time": ["True", "True", "False"], "text": "x"})  # fmt: skip
    assert list(logs.written("screen", s).values()) == ["in time"]
    assert list(logs.written("screen", s.iloc[1:]).values()) == ["partly"]
    o = pd.DataFrame({"date": "2026-12-24", "fund": ["USO", "BNO", "UNG"], "in_time": "True", "text": ["x", "BNO: not possible, no settlements of the contracts.", "x"]})  # fmt: skip
    assert list(logs.written("oilgas", o).values()) == ["partly"]


def test_the_hour_of_the_prices_is_found_when_one_metal_has_no_answer():
    x = afternoon("2026-12-24", ("not possible", "nothing dear"))
    x.loc[0, "price_at"] = ""
    s = now.state(x, DAYS, dt.datetime(2026, 12, 24, 14, 40))
    assert s["minutes"] == 25 and "No answer was possible for gold" in now.headline(s)


def test_a_missed_afternoon_leads_the_page():
    s = now.state(afternoon("2026-12-24"), DAYS, dt.datetime(2026, 12, 28, 15, 0))
    assert now.headline(s) == "No signal today: this afternoon was missed."


def test_live_value_against_the_nav():
    f = pd.DataFrame({"fund": ["GOLDETF"], "date": [pd.Timestamp("2026-12-24")], "nav": [121.0]})
    v = now.value_check(afternoon("2026-12-24"), f)
    assert len(v) == 2 and np.isclose(v.loc[0, "live_off"], 100 * (121.48 / 121 - 1)) and v["estimate"].isna().all()  # fmt: skip
    t = logs.value_sentence(v)
    assert "GOLDETF: 1 afternoon, NSE's live value 0.40% away" in t and "empty in 2 of 2" in t
    blind = v.assign(live=np.nan, live_off=np.nan, nav=121.0)
    assert "no live value yet" in logs.value_sentence(blind) and "not out yet" not in logs.value_sentence(
        blind
    )
    assert logs.value_sentence(v.iloc[:0]) == "No afternoon yet."


# ---------------------------------------------------------------- oil and gas up to yesterday
def test_only_settled_prices_are_used():
    d = pd.Timestamp("2026-12-23")
    assert not og.settled(pd.Timestamp("2026-12-23 14:32", tz="America/New_York"), d)
    assert og.settled(pd.Timestamp("2026-12-24 07:15", tz="Asia/Kolkata"), d) == (pd.Timestamp("2026-12-24 07:15", tz="Asia/Kolkata") >= pd.Timestamp("2026-12-23 18:00", tz="America/New_York"))  # fmt: skip


def test_printed_steps_add_up():
    rng = np.random.default_rng(1)
    for _ in range(200):
        m = rng.normal(0, 20, 6)
        m[4] = 0
        t = pd.DataFrame({"step": split.STEPS, "money": m, "after": 100 + np.cumsum(m)})
        v, end = split.printed(t)
        assert round(sum(v.values()), 1) == end == round(100 + m.sum() - 100, 1) + 0.0 and v["rest"] == 0
        assert max(abs(v[k] - x) for k, x in zip(split.STEPS, m, strict=True)) < 0.2
