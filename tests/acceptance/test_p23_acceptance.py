"""P23 acceptance: the price store rebuilds the same, the rule was committed before the tests ran, the old log and the frozen files are
untouched, the page holds the figures of the tables, and nothing banned is written."""

import subprocess

import pandas as pd
import pytest

from esw.afternoon import report, study
from esw.afternoon.run import RULE_FILE
from esw.config import load_settings
from esw.ingest import yf_hours
from esw.monitors.live import live_settings
from esw.reporting.wording import directional_without_candidate, has_disclaimer, scan

ST = load_settings()
CASES = ST.path("derived") / "afternoon" / "cases.parquet"
pytestmark = pytest.mark.skipif(not CASES.exists(), reason="tables of P23 not on this machine")
TAG = "fallback-2026-12-23"


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=ST.root, capture_output=True, text=True, encoding="utf-8", check=True).stdout  # fmt: skip


def test_the_price_store_is_rebuilt_the_same():  # AC-23.1
    new = yf_hours.build(ST, live_settings(ST), write=False)
    for name in ("in_hours", "in_minutes"):
        old = pd.read_parquet(yf_hours.store_dir(ST) / f"{name}.parquet")
        k = new[name].merge(old, on=["instrument_id", "t"], suffixes=("", "_old"))
        assert len(k) == len(old)
        pd.testing.assert_series_equal(k["close"], k["close_old"], check_names=False)


def test_the_rule_was_committed_before_the_first_test_run():  # AC-23.2
    first = git("log", "--diff-filter=A", "--format=%ct", "--", RULE_FILE).split()[-1]
    runs = sorted((ST.root / "runs").glob("*_afternoon"))
    began = pd.to_datetime(runs[0].name[:15], format="%Y%m%d-%H%M%S").tz_localize("UTC")
    assert pd.Timestamp(int(first), unit="s", tz="UTC") < began
    assert len(git("log", "--format=%h", "--", RULE_FILE).split()) == 1  # never changed since


def test_frozen_files_and_the_evening_log_are_untouched():  # AC-23.5
    changed = git("diff", "--name-only", TAG, "--", "config", "src/esw/trading", "src/esw/value", "src/esw/monitors", "src/esw/models").split()  # fmt: skip
    assert set(changed) <= {
        RULE_FILE,
        "config/contra_rule.md",
        "config/oilgas_rule.md",
        "config/screen_rule.md",
    }  # new in P24, P26, P25
    assert RULE_FILE in changed
    old = git("show", f"{TAG}:outputs/forward_log/monitors.csv").splitlines()
    now = (ST.root / "outputs/forward_log/monitors.csv").read_text(encoding="utf-8").splitlines()
    assert now[: len(old)] == old


def test_signal_and_purchase_never_share_a_price_in_the_hourly_years():
    assert study.SIGNAL_BAR != study.BUY_BAR
    o = pd.read_parquet(CASES)
    assert not o.duplicated(["test", "date", "fund"]).any()
    assert o.loc[o["test"].str.startswith("E1"), "date"].max() <= pd.Timestamp("2023-12-31")


def test_page_and_tables_agree():  # AC-23.3
    built = report.build()  # also writes table.csv
    t = pd.read_csv(CASES.with_name("table.csv"))
    text = (ST.path("reports") / "afternoon" / "afternoon_tests.md").read_text(encoding="utf-8")
    x = t[t["metal"].eq("both") & t["cases"].eq("all")].set_index(["test", "result"])
    for test in ("E1", "E1 opening price", "hours", "hours first look"):
        for r in ("now_20", "next_20"):
            assert f"{x.loc[(test, r), 'rupees']:+,.0f}" in text
    assert text == built
    assert has_disclaimer(text) and not scan(text) and not directional_without_candidate(text)
