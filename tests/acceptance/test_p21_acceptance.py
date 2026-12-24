"""P21 acceptance: the brief knows only its evening, its record is the one page's, every dashboard page opens, and nothing banned is
written. Needs the desk tables (`esw desk`); without them the tests are skipped."""

import re

import numpy as np
import pandas as pd
import pytest

from esw.brief import desk, render, scorecard
from esw.brief import evening as ev
from esw.config import load_settings
from esw.reporting.wording import directional_without_candidate, has_disclaimer, scan
from esw.value import report

ST = load_settings()
pytestmark = pytest.mark.skipif(
    not (desk.folder(ST) / "meta.json").exists(), reason="desk tables not on this machine"
)
EVENINGS = ["2024-07-22", "2025-10-08", "2026-01-21", "2026-01-30", "2026-11-26", None]
PAGES = [
    "now",
    "contra",
    "units",
    "oilgas",
    "mirae",
    "funds",
    "risk",
    "future",
    "chain",
    "alarm",
    "money",
    "record",
    "us",
    "about",
]


@pytest.fixture(scope="module")
def d() -> dict:
    return desk.load(ST)


def as_known(d: dict, day: pd.Timestamp) -> dict:
    """The desk as it would have been that evening: later rows gone, later outcomes unknown."""
    days = pd.DatetimeIndex(d["days"]["date"])
    i = days.searchsorted(day)
    out = {k: v[v["date"] <= day].copy() if isinstance(v, pd.DataFrame) and "date" in v and k != "days" else v for k, v in d.items()}  # fmt: skip
    c = out["calls"]
    c.loc[days.searchsorted(c["date"]) + c["horizon"] > i, ["d", "d_share", "fell"]] = np.nan
    o = out["other"]
    o.loc[days.searchsorted(o["date"]) + 21 > i, ["gross", "buyer", "holder"]] = np.nan
    r = out["exam_risk"]
    out["exam_risk"] = r[days.searchsorted(r["date"]) + 9 <= i]
    return out


@pytest.mark.parametrize("day", [x for x in EVENINGS if x])
def test_ac_21_2_a_brief_knows_nothing_of_the_days_after(d, day):
    t = pd.Timestamp(day)
    a, b = (ev.evening(x, t, None, ST) for x in (d, as_known(d, t)))
    assert render.brief_html(d, a, ST) == render.brief_html(as_known(d, t), b, ST)
    assert render.sheet_html(d, a, ST) == render.sheet_html(as_known(d, t), b, ST)


def test_ac_21_2_the_record_is_that_of_the_one_page(d):
    f, e = report.facts(d["value"]), ev.evening(d, None, None, ST)
    c, a, o = e["records"]["calls"]["exam"], e["records"]["alarm"]["exam"], e["records"]["other"]["gold"]["exam"]  # fmt: skip
    assert (c["calls"], c["mirae"], c["mirae_right"]) == (f["calls"], f["mirae_calls"], round(f["mirae_right"] * f["mirae_calls"]))  # fmt: skip
    assert np.isclose(c["right"] / c["calls"], f["right"]) and np.isclose(c["before"], f["dear"])
    assert (a["times"], a["right"], a["false"]) == (f["ours"]["times on"], f["ours"]["right"], f["ours"]["false"])  # fmt: skip
    assert (o["episodes"], o["better"], o["purchases_better"]) == (f["buyer"]["events"], f["buyer"]["better"], f["buyer"]["single purchases better"])  # fmt: skip
    assert np.isclose(o["rupees"], f["buyer"]["rupees on 1 lakh"])


def test_ac_21_2_chances_are_those_of_the_exam(d):
    p = ST.path("runs") / desk.EXAM_RUN / "oof"
    if not p.exists():
        pytest.skip("exam forecasts not on this machine")
    for name, tab in (("y", "risk"), ("rev", "closing")):
        for h in (1, 3, 5):
            x = pd.read_parquet(p / f"{name}_h{h}_IN_{'all' if name == 'y' else 'core'}.parquet")
            m = d[tab].merge(x[["instrument_id", "date", "p_card"]], on=["instrument_id", "date"])
            assert len(m) > 1000 and (m[f"p_{h}"] - m["p_card"]).abs().max() < 1e-9


@pytest.mark.parametrize("day", EVENINGS)
def test_ac_21_5_texts_keep_the_wording_rules(d, day, tmp_path):
    files = render.write(d, day, None, ST, tmp_path)
    for k in ("brief", "text", "sheet"):
        t = files[k].read_text(encoding="utf-8")
        assert not scan(t) and has_disclaimer(t), k
        assert not re.search(r"\bnan\b", re.sub(r"<[^>]+>", " ", t).lower()) and "-0.0%" not in t
    s = pd.read_csv(files["signals"])
    assert (
        len(s) or day is None
    )  # a calm last evening can have no signal until the MCX file comes in the morning (I-043)
    assert s["disclaimer"].notna().all() and s["horizon"].notna().all() and s["risk"].notna().all()
    main = s[s["signal"].ne("breakdown_level")]
    assert main["record"].notna().all() and main["reasons"].notna().all()
    assert not [t for t in s["text"] if directional_without_candidate(t)]


def test_ac_21_2_mirae_comes_first(d):
    t = render.brief_html(d, ev.evening(d, None, None, ST), ST)
    own = [t.index(f'<span class="own-name">{x}</span> (Mirae)') for x in ("GOLDETF", "SILVERAG")]
    assert own == sorted(own) and own[1] < t.index("market alarm*") < t.index("What to do")


def test_ac_21_3_and_5_every_page_opens_with_its_disclaimer(monkeypatch):
    from streamlit.testing.v1 import AppTest

    monkeypatch.chdir(ST.root)
    for page in PAGES:
        for day in ("last", "2025-10-08", "2024-01-02"):
            a = AppTest.from_string(f"import sys; sys.path.insert(0, 'app')\nimport ui\nfrom views import {page}\nui.side_bar()\n{page}.page()\n", default_timeout=60)  # fmt: skip
            if day != "last":
                a.query_params["day"] = day
            a.run()
            assert not a.exception, (page, day, a.exception[0].value)
            text = " ".join(m.value for m in a.markdown)
            assert has_disclaimer(text) and not scan(text), (page, day)


def _app(page: str, day: str | None = None):
    from streamlit.testing.v1 import AppTest

    a = AppTest.from_string(f"import sys; sys.path.insert(0, 'app')\nimport ui\nfrom views import {page}\nui.side_bar()\n{page}.page()\n", default_timeout=60)  # fmt: skip
    if day:
        a.query_params["day"] = day
    return a.run()


def _big(a) -> str:
    return next(m.value for m in a.markdown if 'class="big"' in m.value)


def test_ac_21_3_every_choice_of_a_fund_counts(monkeypatch):
    """Second review: every second choice on the risk screen was ignored."""
    monkeypatch.chdir(ST.root)
    a = _app("risk", "2025-10-14")
    for fund in ("GOLDETF", "SILVERBEES", "TATSILV", "GOLDBEES", "SILVERAG"):
        a.selectbox(key="risk_fund").select(fund).run()
        assert not a.exception and f">{fund}: " in _big(a), fund
    assert not {"MAFANG", "MAHKTECH", "MASPTOP50"} & set(a.selectbox(key="risk_fund").options)


def test_ac_21_6_every_button_of_the_price_chain_works(monkeypatch):
    monkeypatch.chdir(ST.root)
    a = _app("chain", "2025-10-08")
    assert a.session_state["chain_to"] == pd.Timestamp("2025-10-08").date()  # follows the chosen evening
    for label in [b.label for b in a.main.button]:
        next(b for b in a.main.button if b.label == label).click().run()
        assert not a.exception and not a.warning and "in the world" in _big(a), label
        if label.startswith("Silver"):
            assert "SILVERAG" in _big(a)


def test_ac_21_3_the_evening_buttons_change_the_page(monkeypatch):
    monkeypatch.chdir(ST.root)
    a = _app("mirae")
    for label in [b.label for b in a.sidebar.button if not b.label.startswith("Last evening")]:
        next(b for b in a.sidebar.button if b.label == label).click().run()
        assert not a.exception and any("A past evening" in m.value for m in a.markdown), label


def test_ac_21_2_missing_navs_and_an_empty_evening_are_no_problem(d, tmp_path):
    """First review: a missing NAV was printed as "Rs nan"; an evening without any signal broke the table for desks."""
    f = d["funds"].copy()
    last = pd.Timestamp(d["meta"]["last_evening"])
    hole = f["date"].eq(last) & f["fund"].isin(["GOLDETF", "GOLDBEES", "SILVERBEES"])
    f.loc[hole, ["nav", "prem_bps", "dev_bps", "gap_bps", "dev_avg", "z"]] = np.nan
    f.loc[hole, ["valid", "unusual"]] = False
    x = d | {"funds": f, "gold": d["gold"][d["gold"]["date"] < last], "calls": d["calls"][d["calls"]["date"] < last], "other": d["other"][d["other"]["date"] < last]}  # fmt: skip
    for tab, day in ((x, None), (d, "2024-01-20")):
        files = render.write(tab, day, None, ST, tmp_path)
        for k in ("brief", "text", "sheet"):
            t = re.sub(r"<[^>]+>", " ", files[k].read_text(encoding="utf-8")).lower()
            assert not re.search(r"\bnan\b", t), (k, day)
        t = files["text"].read_text(encoding="utf-8")
        assert (
            "have no NAV for this evening" in t
            and "A quiet evening" not in t
            and "No NAV for this evening" in t
        )
        assert list(pd.read_csv(files["signals"]).columns) == render.SIGNAL_COLUMNS


def test_ac_21_2_the_headline_names_the_dearest_fund(d):
    """8 October 2025: a fund that hardly trades stood further out than the one named. 23 July 2024: Mirae's own was the dearest."""
    for day in pd.to_datetime(["2024-07-23", "2025-10-08", "2026-01-21", "2026-11-25"]):
        e = ev.evening(d, day)
        calls = {c["fund"]: c["value"] for c in e["signals"] if c["kind"] == "premium_call"}
        named = re.search(r"most of all (\w+) with", ev.headline(e)).group(1)
        assert ("busier ones" in ev.headline(e)) == (max(calls.values()) > calls[named])
        assert all(calls[c["fund"]] <= calls[named] for c in e["signals"] if c["kind"] == "premium_call" and c["mirae"])  # fmt: skip


def test_ac_21_2_the_gold_signal_uses_every_auction(d):
    """I-028: the research store stops at the auction of 23 September 2026 (5.39%); the one of 4 November gave 5.90%."""
    g = d["gold"].set_index("date")
    assert g.index.is_unique and g.at[pd.Timestamp("2026-11-16"), "reason_1"].startswith("T-bills pay 5.9%")
    old = pd.read_parquet(desk.folder(ST) / "base_gold.parquet").set_index("date")
    assert g.loc[old.index, "signal"].equals(old["signal"])


def test_ac_21_2_points_of_the_price_chain_add_up_as_printed(d):
    for day in EVENINGS:
        for c in ev.evening(d, day, None, ST)["chain"]:
            v, total = ev.rounded(c)
            assert round(sum(v.values()), 1) == total == round(c["etf"], 1)
            assert max(abs(v[k] - c["points"][k]) for k in v) < 0.1 + 1e-9


def test_ac_21_4_scorecard_counts_only_lines_in_time(d):
    r = scorecard.build(d, ST)
    x = r["lines"]
    log = pd.read_csv(ST.path("outputs") / "forward_log" / "monitors.csv")
    late = pd.to_datetime(log["logged_at_utc"]) > pd.to_datetime(log["decision_time_utc"])
    assert (log["backfilled"].astype(bool) == late).all()
    assert x.loc[x["on_time"], "date"].min() >= pd.Timestamp("2026-12-22") or not x["on_time"].any()
    assert scan(scorecard.markdown(r)) == [] and has_disclaimer(scorecard.markdown(r))


def test_ac_21_4_scorecard_agrees_with_the_study_on_the_late_days(d):
    """The calls from 17 November to 22 December, judged from the log and from the tables of `esw value build`."""
    c = scorecard.build(d, ST)["calls"]
    c = c[c["date"] <= "2026-12-22"]
    n = d["value"]["new_calls"].dropna(subset=["fell"])
    m = c.merge(n, left_on=["date", "name"], right_on=["date", "fund"])
    assert len(m) == len(n) and np.allclose(m["fell_5"], m["fell"], atol=0.01)


def test_ac_21_6_price_chain_for_any_dates_adds_up(d):
    rng, x = np.random.default_rng(1), d["chain"]
    for i in rng.choice(x["instrument_id"].unique(), 8, replace=False):
        y = x[x["instrument_id"].eq(i)].sort_values("date")
        a, b = sorted(rng.choice(len(y), 2, replace=False))
        c = ev.chain_of(d, i, y["date"].iloc[a], y["date"].iloc[b])
        assert np.isclose(sum(c["points"].values()), 100 * (y["close"].iloc[b] / y["close"].iloc[a] - 1), atol=1e-6)  # fmt: skip


def test_ac_21_2_samples_are_there():
    for day in ("2024-07-22", "2025-10-08", "2026-01-30"):
        for kind in ("brief", "sheet"):
            t = (ST.path("outputs") / "samples" / f"{kind}_IN_{day}.html").read_text(encoding="utf-8")
            assert has_disclaimer(t) and "Drawn up afterwards" in t


def test_ac_21_3_the_dashboard_picks_up_new_tables_without_a_restart(monkeypatch):
    """Streamlit leaves arguments that begin with an underscore out of its memory key; the time stamp must not be one."""
    import inspect
    import os

    monkeypatch.chdir(ST.root)
    monkeypatch.syspath_prepend(str(ST.root / "app"))
    import ui

    for f in (ui._desk, ui._facts, ui._evening):
        assert not [p for p in inspect.signature(f).parameters if p.startswith("_")], f
    a = _app("mirae")
    meta = desk.folder(ST) / "meta.json"
    seen = lambda: next(c.value for c in a.sidebar.caption if c.value.startswith("Tables made"))  # noqa: E731
    before, old, times = seen(), meta.read_text(encoding="utf-8"), meta.stat()
    try:
        meta.write_text(old.replace(re.search(r'"built_utc": "[^"]+"', old)[0], '"built_utc": "2030-01-01T00:00:00Z"'), encoding="utf-8")  # fmt: skip
        os.utime(meta, (times.st_atime, times.st_mtime + 60))
        a.run()
        assert not a.exception and "2030" in seen() and seen() != before
    finally:
        meta.write_text(old, encoding="utf-8")
        os.utime(meta, (times.st_atime, times.st_mtime))
