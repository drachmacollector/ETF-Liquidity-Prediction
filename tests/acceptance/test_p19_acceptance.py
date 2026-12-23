"""P19 acceptance: held-out years opened once per market with frozen settings, verdicts, replays, nothing changed afterwards."""

import re

import pandas as pd
import pytest

from esw.config import load_settings
from esw.evaluation import held_out

ST = load_settings()
RUNS, REP = ST.path("runs"), ST.path("reports")
FORECASTS = {"US": ["H-BRK", "H-BASIS"],
             "IN": ["H-CARRY", "H-TRADE", "H-REV", "H-SIMPLE", "H-FUND", "H-SELECT", "H-DPREM", "H-BRK", "H-WHERE", "H-L1", "H-BASIS"]}  # fmt: skip


def _run(name: str):
    r = pd.read_csv(RUNS / "registry.csv")
    r = r[r["run_id"].isin(held_out.earlier_runs(ST, f"lockbox_{name}"))]
    if r.empty:
        pytest.skip("not opened yet")
    return r


@pytest.mark.parametrize("name", ["us", "in_part1", "in_all"])
def test_ac_19_1_and_2_opened_once_with_the_signed_hash(name):
    r = _run(name)
    ok = r[r["status"].eq("ok")]
    assert len(ok) >= 1
    log = (ST.path("records") / "ISSUES.md").read_text(encoding="utf-8")
    for later in r["run_id"].iloc[1:]:
        note = (RUNS / later / "README.md").read_text(encoding="utf-8")
        reason = re.search(r"Run again: (I-\d{3})", note)
        assert reason and reason.group(1) in log, "a second run needs a logged reason"
    signed = held_out.check_sign_off(ST, need_clean=False)
    note = (RUNS / ok["run_id"].iloc[-1] / "README.md").read_text(encoding="utf-8")
    assert signed in note
    assert held_out.OPENINGS[name].end in note


@pytest.mark.parametrize("name,market", [("us", "US"), ("in_part1", "IN"), ("in_all", "IN")])
def test_ac_19_3_every_test_has_a_line(name, market):
    d = RUNS / _run(name)["run_id"].iloc[-1]
    v = pd.read_csv(d / "verdicts.csv")
    assert set(FORECASTS[market]) <= set(v["test"])
    assert v["value"].notna().all() and v["rows"].gt(0).all()
    x = v[~v["test"].str.startswith("H-EXPL")]
    both = pd.read_csv(REP / "evaluation" / "lockbox_verdicts.csv")
    assert both["test"].eq("H-EXPL").sum() == 1
    assert x["lo"].notna().all() and (x["lo"] <= x["diff"]).all() and (x["diff"] <= x["hi"]).all()


def test_ac_19_4_where_it_works_is_answered():
    _run("in_part1")
    text = (REP / "evaluation" / "lockbox_report_v2.md").read_text(encoding="utf-8")
    assert "H-WHERE" in text and "Where does it work" in text


def test_ac_19_5_replays():
    _run("in_part1")
    for i in ("INC-US-2020-USO", "INC-US-2020-BOND", "INC-US-2020-GOLD-EFP", "INC-IN-2024-INTL"):
        assert (REP / "replays" / f"{i}.md").exists()
    later = [
        (REP / "replays" / f"{i}.md").exists()
        for i in ("INC-IN-2025-SILVER", "INC-IN-2026-CRASH", "INC-IN-2026-INTL")
    ]
    opened = held_out.earlier_runs(ST, "lockbox_in_all")
    assert all(later) if opened else not any(later)


def test_ac_19_6_robustness_and_no_change_afterwards():
    for name in ("us", "in_all" if held_out.earlier_runs(ST, "lockbox_in_all") else "in_part1"):
        d = RUNS / _run(name)["run_id"].iloc[-1]
        s = pd.read_csv(d / "slices.csv")
        assert {"rev", "rev_adj", "y"} <= set(s["target"]) and set(s["horizon"]) == {1, 3, 5}
        assert len(pd.read_csv(d / "label_versions.csv")) == 27
        assert (pd.read_csv(d / "label_versions.csv")["rows"] > 0).all()
    assert "without March 2020" in set(
        pd.read_csv(RUNS / _run("us")["run_id"].iloc[-1] / "slices.csv")["slice"]
    )


def test_part_2_is_in_no_table_of_the_run_of_part_1():
    d = RUNS / _run("in_part1")["run_id"].iloc[-1]
    end = pd.Timestamp(held_out.OPENINGS["in_part1"].end)
    for p in [*d.rglob("*.parquet")]:
        x = pd.read_parquet(p)
        if "market" in x:  # the incident library also holds US incidents of the US run
            x = x[x["market"].ne("US")]
        for c in held_out.date_columns(x):
            last = held_out._naive(x[c]).max()
            assert pd.isna(last) or last <= end + pd.Timedelta(days=1), (p.name, c, last)
    for f in ("trade_rows.csv", "carry_periods.csv", "gold_months.csv"):
        x = pd.read_csv(d / f)
        for c in ("date", "exit", "from", "until", "month"):
            if c in x:
                assert pd.to_datetime(x[c]).max() <= end


def test_added_rules_were_frozen_before_part_2_was_opened():
    r = _run("in_all")
    d = RUNS / r["run_id"].iloc[-1]
    assert held_out.check_added_rules(ST) in (d / "README.md").read_text(encoding="utf-8")
    x = pd.read_csv(d / "added_rules.csv")
    assert x["judged"].sum() == 2 and set(x["since"]) == {"2025-07-01"}
    assert set(x.loc[x["judged"], "test"]) == {"H-FUND-2", "H-TRADE-2"}
    b = pd.read_csv(d / "added_trade_rows.csv", parse_dates=["date"])
    assert (b["date"] >= "2025-07-01").all() and b["group"].eq("IN_GOLD").all()
