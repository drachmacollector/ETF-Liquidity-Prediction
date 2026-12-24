"""P24 acceptance: the rule was committed before the tests ran, the copy of the frozen trade gives its trades exactly, signals share no price
with the sale, the cases are made again the same, the page holds the figures of the tables, and nothing old was touched."""

import subprocess

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.contra import report, tables
from esw.contra import run as R
from esw.contra import trade as T
from esw.evaluation.prereg import text_sha256
from esw.reporting.wording import has_disclaimer, scan
from esw.trading.dear_etf import DearRule, fund_days
from esw.trading.dear_etf import trades as frozen_trades

ST = load_settings()
D = ST.path("derived") / "contra"
pytestmark = pytest.mark.skipif(
    not (D / "cases_second.parquet").exists(), reason="tables of P24 not on this machine"
)
TAG = "fallback-2026-12-23"


def git(*a: str) -> str:
    return subprocess.run(
        ["git", *a], cwd=ST.root, capture_output=True, text=True, encoding="utf-8", check=True
    ).stdout


@pytest.fixture(scope="module")
def choice():
    s, fut, tab = R.store("choice")
    return s, T.markets("Rs 1 lakh", s, tab, fut)


def test_error_of_the_estimate_is_reported():  # AC-24.1
    e = pd.read_csv(D / "clock_errors.csv")
    old = e[e["years"].eq("2015 to 2023") & e["test"].eq("both sides")].set_index("metal")["middle error %"]
    assert (old < 0.3).all()
    page = (ST.path("reports") / "contra" / "contra_tests.md").read_text(encoding="utf-8")
    assert f"{old['gold']:.2f}%" in page and f"{old['silver']:.2f}%" in page


def test_stored_world_prices_are_what_the_code_reads_today():
    """I-046: the first table had been written by an older version of the clock."""
    from esw.ingest.dukascopy import read
    from esw.ingest.histdata import raw_dir, read_zip

    x = pd.read_parquet(ST.root / "data" / "curated_hours" / "world_filled.parquet")
    x = x[x["metal"].eq("silver")].set_index("t")["close"]
    for name in ("2016", "2021", "202604"):
        z = (
            read_zip(raw_dir(ST) / "XAGUSD" / f"HISTDATA_COM_ASCII_XAGUSD_M1{name}.zip")
            .drop_duplicates("t")
            .set_index("t")["close"]
        )
        assert (x.reindex(z.index) == z).all()
    d = np.log(
        read(ST, "silver").set_index("t")["close"]
    )  # the other source has the same clock in every season

    def apart(hours: int) -> pd.Series:
        e = (np.log(x.reindex(d.index + pd.Timedelta(hours=hours)).to_numpy()) - d).abs()
        return e.groupby(d.index.month).median()

    assert (apart(0) < 0.5 * apart(1)).all() and (apart(0) < 0.5 * apart(-1)).all()


def test_the_rule_was_committed_before_the_first_test_run():  # AC-24.2
    assert text_sha256(ST.root / R.RULE_FILE) == R.RULE_HASH
    assert R.RULE_HASH in (ST.path("records") / "DECISIONS.md").read_text(encoding="utf-8")
    commits = git("log", "--format=%ct", "--", R.RULE_FILE).split()
    first = sorted((ST.root / "runs").glob("*_contra_*"))[0]
    began = pd.to_datetime(first.name[:15], format="%Y%m%d-%H%M%S").tz_localize("UTC")
    assert len(commits) == 1 and pd.Timestamp(int(commits[0]), unit="s", tz="UTC") < began


def test_with_night_prices_the_copy_is_the_frozen_trade(choice):
    s, funds = choice
    new = T.trades(funds, T.RULES["A"], clock="true_night")
    old = frozen_trades(fund_days("Rs 1 lakh", ("IN_GOLD", "IN_SILVER"), s), DearRule())
    m = new.merge(old, on=["fund", "date"], suffixes=("", "_old"), validate="1:1")
    assert len(m) == len(old) == len(new)
    assert np.abs(m["net"] - m["net_old"]).max() < 1e-9


def test_cases_are_made_again_the_same(choice):
    _, funds = choice
    old = pd.read_parquet(D / "cases_choice.parquet")
    old = old[old["kind"].eq("main") & old["size"].eq("Rs 1 lakh")]
    for name, rule in T.RULES.items():
        a, b = T.trades(funds, rule), old[old["rule"].eq(name)]
        assert len(a[a["date"].ge("2015-05-01")]) == len(b)
        assert a.loc[a["date"].ge("2015-05-01"), "net"].sum() == pytest.approx(b["net"].sum())


def test_nothing_after_2023_in_the_choice_and_no_shared_price():
    c = pd.read_parquet(D / "cases_choice.parquet")
    assert c["exit"].max() <= pd.Timestamp("2023-12-31")
    o = tables.load_cases()
    a, b = o[o["rule"].eq("A")], o[o["rule"].ne("A")]
    assert (a["entry"] > a["date"]).all() and (b["entry"] == b["date"]).all()
    assert (o["exit"] > o["entry"]).all()


def test_only_indian_gold_and_silver_etfs():
    i = pd.read_parquet(ST.path("curated") / "instrument.parquet")
    allowed = set(i.loc[i["group"].isin(["IN_GOLD", "IN_SILVER"]) & i["market"].eq("IN"), "ticker"])
    assert set(tables.load_cases()["fund"]) <= allowed


def test_page_and_tables_agree():  # AC-24.3
    built = report.build()
    t = pd.read_csv(D / "trade_table.csv")
    x = t[
        t["size"].eq("Rs 1 lakh")
        & t["what"].isin(["all", "gold", "silver", "without the three storm months"])
    ]
    assert len(x) == 21
    for v in x["rupees"]:
        assert f"{v:+,.0f}" in built
    assert has_disclaimer(built) and not scan(built)


def test_creation_rules_have_sources():  # AC-24.4
    c = pd.read_csv(ST.path("reference") / "creation_rules_in.csv")
    assert {"GOLDETF", "SILVERAG"} <= set(c["fund"])
    assert c["source_url"].str.startswith("https://").all() and c["document_date"].notna().all()
    sid = c[c["document"].eq("SID")]
    assert sid["page"].notna().all()


def test_days_without_proof_are_never_counted():
    u = pd.read_csv(D / "unit_table.csv")
    p = pd.read_parquet(D / "units_days.parquet")
    days = p[p["metal"].eq("silver") & p["date"].between("2025-10-09", "2025-10-27")]
    assert days["no_proof"].all()
    assert u["years"].str.contains("no proof").any()


def test_old_files_and_logs_are_untouched():
    changed = git(
        "diff",
        "--name-only",
        TAG,
        "--",
        "config",
        "src/esw/trading",
        "src/esw/value",
        "src/esw/monitors",
        "src/esw/models",
    ).split()
    assert set(changed) == {
        "config/afternoon_rule.md",
        "config/contra_rule.md",
        "config/oilgas_rule.md",
        "config/screen_rule.md",
    }  # P26
    old = git("show", f"{TAG}:outputs/forward_log/monitors.csv").splitlines()
    now = (ST.root / "outputs/forward_log/monitors.csv").read_text(encoding="utf-8").splitlines()
    assert now[: len(old)] == old
