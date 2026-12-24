"""P27 acceptance: the new pages open and say each result with its limits, the brief of older evenings is unchanged, one scorecard covers all
five logs, and the live logs are only read. Needs the desk tables; without them the tests are skipped."""

import datetime as dt
import hashlib
import re

import numpy as np
import pandas as pd
import pytest

from esw.brief import added, desk, logs, now, render
from esw.brief import evening as ev
from esw.config import load_settings
from esw.oilgas import now as og
from esw.oilgas import split
from esw.reporting.wording import has_disclaimer, scan

ST = load_settings()
pytestmark = pytest.mark.skipif(not (desk.folder(ST) / "meta.json").exists() or bool(added.missing(ST)), reason="tables not on this machine")  # fmt: skip
NEW = ["now", "contra", "units", "oilgas", "risk", "record"]
# never to be said (D-087, D-091, D-094, D-096)
NEVER = [r"1,980", r"2,183", r"2,180", r"twice as much", r"\+?Rs 1,163", r"said 29%", r"true 29%"]


@pytest.fixture(scope="module")
def d() -> dict:
    return desk.load(ST)


def app(page: str, day: str | None = None):
    from streamlit.testing.v1 import AppTest

    a = AppTest.from_string(f"import sys; sys.path.insert(0, 'app')\nimport ui\nfrom views import {page}\nui.side_bar()\n{page}.page()\n", default_timeout=60)  # fmt: skip
    if day:
        a.query_params["day"] = day
    return a.run()


def words(a) -> str:
    return re.sub(r"<[^>]+>", " ", " ".join(m.value for m in a.markdown))


@pytest.mark.parametrize("page", NEW)
@pytest.mark.parametrize("day", [None, "2025-10-14"])
def test_t27_1_the_pages_open(page, day, monkeypatch):
    monkeypatch.chdir(ST.root)
    a = app(page, day)
    t = words(a)
    assert not a.exception and not a.error and has_disclaimer(t) and not scan(t)
    assert not re.search(r"\bnan\b|-0\.0%|\bNone\b", t)
    assert not [n for n in NEVER if re.search(n, t)]


def test_t27_1_now_shows_the_age_of_the_prices(monkeypatch):
    monkeypatch.chdir(ST.root)
    t = words(app("now"))
    assert re.search(r"Compared at prices of \d+:\d\d [AP]M, \d+ \w+ \d{4}: [\d,]+ minutes? old", t)
    assert "GOLDETF" in t and "SILVERAG" in t


def test_t27_1_the_contra_page_says_no_first(monkeypatch):
    monkeypatch.chdir(ST.root)
    a = app("contra")
    lead = next(m.value for m in a.markdown if 'class="lead"' in m.value)
    r = added.contra(ST)[("A", "choice", "all")]
    assert "Not when the trade comes a day after" in lead and added.rs(r["rupees"]) in lead
    t = words(a)
    assert "we do not recommend it" in t and "after all costs" not in t


def test_t27_1_a_past_evening_does_not_know_the_reading(monkeypatch):
    """It was found on 24 December 2026."""
    monkeypatch.chdir(ST.root)
    a = app("risk", "2025-10-14")
    assert "How to read it" not in words(a)
    assert any("not known on that evening" in e.label for e in a.expander)


def test_t27_1_screen_figures_are_those_of_the_review():
    """D-096, recomputed by the reviewer of P25."""
    f = added.screen(ST)
    c = {k: v[:2] for k, v in f["cells"].items()}
    assert c[("silver", "HIGH", "calm")] == (76, 1) and c[("silver", "HIGH", "tense")] == (171, 49)
    assert f["outside"][("silver", "HIGH", "tense")][:2] == (60, 2)
    gold = np.sum([f["cells"][("gold", "HIGH", k)] for k in ("calm", "tense")], axis=0)
    assert gold.tolist() == [236, 9, 3]
    t = added.reading_price(f)
    for x in ("from 213 to 88", "from 111 to 77", "all 29 warnings", "3 of 4 other", "16 of 67", "found after the result"):  # fmt: skip
        assert x in t


def test_t27_1_fixed_words_still_fit_the_tables():
    """Words on the pages that hold no figure of their own."""
    n = added.units(ST)
    for fund in ("GOLDETF", "SILVERAG"):
        f = added.units_facts(n, fund)
        assert f["late_one"] == 0 and f["one"] > f["quiet"] / 2 and f["thin"] > f["one"] / 2
    x = pd.read_parquet(ST.path("derived") / "oilgas" / "forecasts.parquet")
    x = x[x["fund"].eq("UNG") & x["source"].eq("E1") & x["said"].ge(1)]["behind"]
    u = added.oilgas(ST)[("UNG", "E1")]
    assert u["smallest"] <= x.min() and u["one_or_more"] == (x >= 1).sum() == 29 and len(x) == 31


def test_t27_1_the_reading_never_calms_a_running_breakdown():
    for metal in ("gold", "silver"):
        for market in ("calm", "tense"):
            assert added.reading(metal, "RUNNING", market) == "" and "ound after the result" in added.reading(metal, "HIGH", market)  # fmt: skip
    assert "little" in added.reading("gold", "HIGH", "tense")


def test_t27_1_afternoon_is_told_as_decided():
    t = added.afternoon_sentence(ST)
    for x in ("about Rs 1,100 (bought a day later) to Rs 2,000 (same day)", "53 of 56", "2010 to 2023", "54 of the 56 are gold"):  # fmt: skip
        assert x in t


def test_t27_1_the_old_pages_stay():
    t = (ST.root / "app" / "streamlit_app.py").read_text(encoding="utf-8")
    for p in ("mirae", "funds", "risk", "future", "chain", "alarm", "money", "record", "us", "about"):
        assert f"{p}.page" in t


def test_t27_1_oil_and_gas_up_to_yesterday_keeps_the_tested_rows():
    x, old = og.load(ST), pd.read_parquet(ST.path("derived") / "oilgas" / "split_daily.parquet")
    k = ["fund", "date"]
    m = old.sort_values(k, ignore_index=True)
    n = x[x["date"] <= old["date"].max()].sort_values(k, ignore_index=True)
    pd.testing.assert_frame_equal(n[m.columns], m)
    rng = np.random.default_rng(2)
    for f, g in x.groupby("fund"):
        g = g.set_index("date").sort_index()
        assert g.index.is_unique and g.index.to_series().diff().dt.days.max() <= 14
        for _ in range(20):
            a, b = sorted(rng.choice(len(g), 2, replace=False))
            t = split.split(g, g.index[a], g.index[b])
            assert np.isclose(
                t["after"].iloc[-1], 100 * g["price"].iloc[b] / g["price"].iloc[a], atol=0.01
            ), f


@pytest.mark.parametrize("day", ["2024-07-22", "2025-10-08", "2026-01-30", "2026-12-22"])
def test_t27_2_older_briefs_have_no_new_block(d, day):
    e = ev.evening(d, day, None, ST)
    assert e["afternoon"] == [] and "What the afternoon said" not in render.brief_html(d, e, ST) + render.brief_md(e, ST)  # fmt: skip


def test_t27_2_the_block_stands_in_the_brief(d):
    e = ev.evening(d, None, None, ST) | {"afternoon": ["At 2:32 PM no gold ETF was dear."]}
    for t in (render.brief_html(d, e, ST), render.brief_md(e, ST)):
        assert t.index("What to do") < t.index("What the afternoon said") < t.index("At 2:32 PM no gold") < t.index("Why the price moved")  # fmt: skip


def test_t27_3_one_scorecard_over_five_logs(d):
    folder = ST.root / "outputs" / "forward_log"
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.glob("*.csv")}
    r = logs.build(d, ST, now.clock_now())
    t = logs.markdown(r)
    assert all(n in t for n in logs.NAMES.values()) and set(r["states"]) == set(logs.NAMES)
    assert has_disclaimer(t) and not scan(t) and "nan" not in t
    assert before == {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.glob("*.csv")}


def test_t27_3_the_scorecard_agrees_with_the_single_ones(d):
    """Evenings and afternoons in time, counted here and by the scorecard of each log."""
    from esw.brief import scorecard

    r = logs.build(d, ST, dt.datetime.combine(pd.Timestamp(d["meta"]["last_evening"]).date(), dt.time(23, 59)))  # fmt: skip
    v = scorecard.build(d, ST)["evenings"]["log"].value_counts()
    assert "corrected chance " not in " ".join(r["outcomes"]["result"])  # D-096: not shown as a chance
    assert int(r["states"]["evening"]["state"].eq("in time").sum()) == int(v.get("in time", 0))
    p = ST.path("reports") / "forward" / "afternoon_scorecard.md"
    if p.exists():
        n = int(re.search(r"(\d+) afternoons? written in time", p.read_text(encoding="utf-8"))[1])
        x = logs.build(d, ST)["states"]["afternoon"]["state"].isin(["in time", "partly"]).sum()
        assert x in (n, n + 1)  # the last line may be newer than the scorecard
