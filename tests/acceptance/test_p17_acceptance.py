"""P17 acceptance: forecast cards, money rules, alert levels, Part B draft or freeze."""

import re

import pandas as pd
import pytest
import yaml

from esw.config import find_repo_root, get_settings
from esw.evaluation.prereg import sha256, write_part_a
from esw.evaluation.prereg_b import CODE, frozen_text, part_b
from esw.reporting.wording import has_disclaimer, scan

pytestmark = pytest.mark.acceptance
ROOT = find_repo_root()
ST = get_settings()
RUN = ROOT / "runs" / "20261222-193050_models_dev"
END = {"US": pd.Timestamp(ST.params.DEV_END), "IN": pd.Timestamp(ST.params_v2.INDIA_DEV_END)}
YES_NO = [f"rev_h{h}_{m}_{p}" for h in (1, 3, 5) for m in ("IN", "US") for p in ("core", "other")]
YES_NO += [f"y_h{h}_{m}_all" for h in (1, 3, 5) for m in ("IN", "US")]
needs_oof = pytest.mark.skipif(not (RUN / "oof").exists(), reason="daily forecasts are not in git")


@needs_oof
@pytest.mark.parametrize("name", YES_NO)
def test_ac_17_1_every_question_has_points_and_reasons(name):
    x = pd.read_parquet(RUN / "oof" / f"{name}.parquet")
    assert {"p_card", "p_final", "points", "reason_1", "reason_2", "reason_3"} <= set(x)
    assert x["p_final"].between(0, 1).all() and x["points"].notna().all()


@needs_oof
@pytest.mark.parametrize("name", ["rev_h{}_IN_core", "rev_h{}_US_core", "y_h{}_IN_all", "y_h{}_US_all"])
def test_ac_17_1_longer_horizon_never_less_likely(name):
    key = ["instrument_id", "date"]
    p = [
        pd.read_parquet(RUN / "oof" / f"{name.format(h)}.parquet").set_index(key)["p_final"]
        for h in (1, 3, 5)
    ]
    x = pd.concat(p, axis=1, join="inner")
    assert (
        len(x) and (x.iloc[:, 0] <= x.iloc[:, 1] + 1e-9).all() and (x.iloc[:, 1] <= x.iloc[:, 2] + 1e-9).all()
    )


def test_ac_17_2_trials_and_adoption_recorded():
    f = pd.read_csv(ROOT / "reports" / "models" / "trials_forecasts.csv")
    assert f["trial"].nunique() > 1000 and f["kept"].notna().all()
    assert len(pd.read_csv(ROOT / "reports" / "models" / "trials_money.csv")) >= 13
    text = (ROOT / "reports" / "models" / "model_dev_report_v2.md").read_text(encoding="utf-8")
    assert "LightGBM" in text or "trees" in text.lower()


def test_ac_17_3_alert_levels_agree_and_rise():
    y = yaml.safe_load((ROOT / "config" / "model_configs" / "thresholds.yaml").read_text(encoding="utf-8"))
    for m in ("IN", "US"):
        for h in (1, 3, 5):
            lev = y["alert_levels"][m][f"h{h}"]
            assert ST.params_v2.THR_WATCH[m][h] == lev["WATCH"] < lev["HIGH"] == ST.params_v2.THR_HIGH[m][h]


def test_ac_17_3_part_b_is_drafted_or_frozen_with_its_hash():
    dec = (ROOT / "records" / "DECISIONS.md").read_text(encoding="utf-8")
    frozen = re.search(r"### D-P17-PREREG-B[\s\S]*?SHA-256[^0-9a-f]*([0-9a-f]{64})", dec)
    pre = ROOT / "config" / "pre_registration.md"
    if frozen:
        text = pre.read_text(encoding="utf-8")
        if "### D-P18-PREREG-EXPL" not in dec:
            assert frozen.group(1) == sha256(pre)
        assert "⟨P17⟩" not in text and text.count("## Part B") == 1
        assert part_b(ST, RUN) in text, "frozen code, settings or alert levels changed after the freeze"
        return
    draft = (ROOT / "config" / "pre_registration_part_b_draft.md").read_text(encoding="utf-8")
    assert part_b(ST, RUN) in draft, "the code or a configuration changed: run `esw prereg-b` again"
    assert all(c in draft for c in CODE)
    whole = frozen_text(ST, RUN, "test")
    assert "⟨P17⟩" not in whole and whole.count("## Part B") == 1 and "daily metal-or-future rule" in whole


def test_ac_17_3_frozen_file_cannot_be_overwritten(tmp_path):
    copy = tmp_path / "pre_registration.md"
    copy.write_bytes((ROOT / "config" / "pre_registration.md").read_bytes())
    before = sha256(copy)
    with pytest.raises(ValueError):
        write_part_a(ST, ROOT / "runs" / "20261222-165043_baselines_dev_v2", copy, "again", False)
    assert sha256(copy) == before


def test_ac_17_4_reports():
    for name in (
        "models/model_dev_report_v2.md", "features/feature_evidence.md", "trading/gold_switch_dev.md",
        "trading/money_rules_dev.md", "trading/gold_switch_costs_evidence.md",
    ):  # fmt: skip
        text = (ROOT / "reports" / name).read_text(encoding="utf-8")
        assert has_disclaimer(text) and not scan(text), name


@needs_oof
def test_ac_17_5_no_held_out_row():
    for f in (RUN / "oof").glob("*.parquet"):
        x = pd.read_parquet(f, columns=["instrument_id", "date"])
        for m, g in x.groupby(x["instrument_id"].str[:2]):
            assert g["date"].max() <= END[m], f.name


def test_ac_17_5_money_runs_end_in_time():
    reg = pd.read_csv(ROOT / "runs" / "registry.csv")
    ok = reg[reg["status"].eq("ok") & reg["run_id"].str.contains("study_money_rules")]["run_id"]
    b = pd.read_csv(ROOT / "runs" / ok.iloc[-1] / "book.csv", parse_dates=["date", "exit"])
    assert b["exit"].max() <= END["IN"] and (b["exit"] > b["date"]).all()
    assert ((b["price_gain"] + b["interest"] - b["cost"] - b["net"]).abs() < 1e-6).all()
