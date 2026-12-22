"""P11 acceptance: baseline run on development folds only, best baselines recorded, pre-registration Part A
complete and its hash recorded (AC-11.2 to AC-11.4). Part A v1 is superseded and archived (D-031)."""

import json
import re

import pandas as pd
import pytest

from esw.config import find_repo_root, get_settings
from esw.evaluation.prereg import sha256

pytestmark = pytest.mark.acceptance
ROOT = find_repo_root()
ST = get_settings()


def _baseline_run():
    reg = pd.read_csv(ROOT / "runs" / "registry.csv")
    ok = reg[(reg["phase"] == "P11") & reg["run_id"].str.endswith("baselines_dev") & (reg["status"] == "ok")]
    assert len(ok), "no successful P11 baseline run"
    return ROOT / "runs" / ok["run_id"].iloc[-1]


def test_ac_11_2_baselines_dev_only_with_cis():
    run = _baseline_run()
    oof = pd.read_parquet(run / "oof_baselines_dev.parquet")
    assert oof["date"].max() <= pd.Timestamp(ST.params.DEV_END)  # no lockbox row
    assert oof["instrument_id"].str.startswith("US:").all()  # no Indian row
    assert set(oof["fold"]) == set(range(2010, 2020))
    for b in ("B0", "B1", "B2", "B3"):
        assert oof[f"p_{b}"].between(0, 1).all()
    prob = pd.read_csv(run / "metrics_prob.csv")
    ci = prob[prob["metric"] == "pr_auc"]
    assert (
        ci["ci_lo"].notna().all()
        and (ci["ci_lo"] <= ci["value"]).all()
        and (ci["value"] <= ci["ci_hi"]).all()
    )
    assert (ROOT / "reports" / "evaluation" / "baselines_dev.md").exists()


def test_ac_11_3_best_baselines_recorded():
    best = json.loads((_baseline_run() / "best_baselines.json").read_text(encoding="utf-8"))["best"]
    assert set(best) >= {"pr_auc", "brier", "event_recall_high_budget"}
    text = (ROOT / "config" / "archive" / "pre_registration_v1_partA.md").read_text(encoding="utf-8")
    for v in best.values():
        assert v in text


def test_ac_11_4_part_a_complete_and_hash_recorded():
    p = ROOT / "config" / "archive" / "pre_registration_v1_partA.md"
    text = p.read_text(encoding="utf-8")
    part_a = text.split("## Part B")[0]
    assert "⟨" not in part_a  # every placeholder of Part A filled
    for h in [f"H{i}" for i in range(1, 10)]:
        assert f"| {h} |" in part_a
    dec = (ROOT / "records" / "DECISIONS.md").read_text(encoding="utf-8")
    m = re.search(r"### D-P11-PREREG-A[\s\S]*?SHA-256[^0-9a-f]*([0-9a-f]{64})", dec)
    assert m and m.group(1) == sha256(p)
