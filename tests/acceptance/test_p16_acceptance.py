"""P16 acceptance: evaluation harness v2, baselines on every target and trade, pre-registration Part A v2."""

import json
import re

import pandas as pd
import pytest

from esw.config import find_repo_root, get_settings
from esw.evaluation import tasks
from esw.evaluation.dataset import LockboxError
from esw.evaluation.prereg import sha256, text_sha256
from esw.reporting.wording import has_disclaimer, scan

pytestmark = pytest.mark.acceptance
ROOT = find_repo_root()
ST = get_settings()
END = {"US": pd.Timestamp(ST.params.DEV_END), "IN": pd.Timestamp(ST.params_v2.INDIA_DEV_END)}
PREREG = ROOT / "config" / "pre_registration.md"


@pytest.fixture(scope="module")
def run():
    """The run named in Part A."""
    name = re.search(r"run `(\d{8}-\d{6}_baselines_dev_v2)`", PREREG.read_text(encoding="utf-8"))
    assert name, "Part A names no baseline run"
    reg = pd.read_csv(ROOT / "runs" / "registry.csv").set_index("run_id")
    assert reg.loc[name.group(1), "status"] == "ok"
    return ROOT / "runs" / name.group(1)


@pytest.mark.parametrize("task", [t for t in tasks.all_tasks(ST) if t.horizon == 5], ids=lambda t: t.key)
def test_ac_16_1_held_out_rows_need_the_flag(task):
    for period in ("lockbox", "all"):
        with pytest.raises(LockboxError):
            tasks.load(task, ST, period=period)


def test_ac_16_1_no_run_read_a_held_out_row(run):
    info = json.loads((run / "tasks.json").read_text(encoding="utf-8"))
    assert len(info) == len(tasks.all_tasks(ST))
    for i in info:
        assert pd.Timestamp(i["last_date"]) <= END[i["task"].split("|")[1]], i["task"]


def test_ac_16_2_trades_end_before_the_held_out_years(run):
    b = pd.read_parquet(run / "trade_book.parquet")
    for m, x in b.groupby("market"):
        assert x["exit_date"].max() <= END[m] and x["window_end"].max() <= END[m]
    assert (b["entry_date"] > b["date"]).all()
    k = b[b["trade"].ne("T-BUYER")]
    assert ((k["gross_bps"] - k["cost_bps"] - k["net_bps"]).abs() < 1e-6).all()
    # one open position per fund and trade type
    x = k[
        k["rule"].eq("B-BIG") & k["hold_max"].eq(20) & k["exit_exec_lag"].eq(1) & k["size"].ne("central_10L")
    ]
    x = x.sort_values(["trade", "instrument_id", "date"])
    before = x.groupby(["trade", "instrument_id"])["exit_date"].shift(1)
    assert (before.isna() | (x["date"] >= before)).all()


def test_ac_16_3_every_baseline_on_every_target_and_trade(run):
    s = pd.read_csv(run / "scores.csv")
    s = s[s["slice"].eq("all")]
    got = set(zip(s["target"], s["horizon"], s["market"], s["pool"], s["model"], strict=True))
    for t in tasks.all_tasks(ST):
        for m in ("B0", "B1", "B2", "B3", "B-RULE") if t.binary else ("B-PERS", "B-AR"):
            assert (t.target, t.horizon, t.market, t.pool, m) in got
    t = pd.read_csv(run / "trades.csv")
    assert set(t["rule"]) == {"B-ALWAYS", "B-BIG", "B-RULE", "B-EDGE"}
    assert set(t.loc[t["market"].eq("IN"), "hold_max"]) == {1, 3, 5, 10, 20}
    assert set(t.loc[t["market"].eq("IN"), "family"]) == {
        "ETF against future", "pair of ETFs", "futures mispricing", "buyer waits",
    }  # fmt: skip


def test_ac_16_4_reports_carry_ranges_and_counts(run):
    s = pd.read_csv(run / "scores.csv")
    x = s[s["metric"].isin(["pr_auc", "brier", "pinball"]) & s["value"].notna()]
    assert x["rows"].gt(0).all() and x["low"].notna().mean() > 0.97
    assert (x["low"] <= x["high"]).loc[x["low"].notna()].all()
    for name in ("baselines_dev_v2.md", "baselines_dev_v2_all.md"):
        text = (ROOT / "reports" / "evaluation" / name).read_text(encoding="utf-8")
        assert has_disclaimer(text) and not scan(text) and run.name in text


def test_ac_16_4_gold_study():
    text = (ROOT / "reports" / "trading" / "carry_dev.md").read_text(encoding="utf-8")
    assert has_disclaimer(text) and not scan(text)
    rules = (ROOT / "reports" / "trading" / "futures_route_rules_tax_margin.md").read_text(encoding="utf-8")
    assert has_disclaimer(rules) and not scan(rules)


def test_ac_16_5_part_a_complete_and_hashed():
    text = PREREG.read_text(encoding="utf-8")
    part_a = text.split("## Part B")[0]
    assert "DRAFT" not in text and "⟨" not in part_a and "pending" not in part_a
    for h in (
        "CARRY",
        "FUND",
        "TRADE",
        "REV",
        "SIMPLE",
        "SELECT",
        "DPREM",
        "BRK",
        "WHERE",
        "L1",
        "BASIS",
        "EXPL",
        "CASE",
    ):
        row = re.search(rf"^\| H-{h} \|(.*)$", part_a, re.M)
        assert row and len(row.group(1).split("|")) == 4, h
    assert "What was already seen" in part_a and "MI-14" in part_a
    dec = (ROOT / "records" / "DECISIONS.md").read_text(encoding="utf-8")
    frozen = dict(re.findall(r"### D-P\d+-(PREREG-\w+)[^\n]*\n[\s\S]*?SHA-256[^0-9a-f]*([0-9a-f]{64})", dec))
    newest = next(frozen[k] for k in ("PREREG-EXPL", "PREREG-B", "PREREG-A") if k in frozen)
    signed = re.search(r"MI-11: signed[\s\S]*?SHA-256 after sign-off: ([0-9a-f]{64})", dec)
    assert (signed.group(1) if signed else newest) == sha256(PREREG)


def test_ac_16_5_inputs_pinned_and_first_version_archived():
    text = PREREG.read_text(encoding="utf-8")
    pins = re.findall(r"`reference/([\w.]+)`: `([0-9a-f]{64})`", text)
    assert len(pins) == 5
    for name, h in pins:
        assert text_sha256(ROOT / "reference" / name) == h, f"{name} changed after the freeze"
    assert text_sha256(ROOT / "config" / "b_rule_annex.md") in text
    assert (ROOT / "config" / "archive" / "pre_registration_v1_partA.md").exists()
