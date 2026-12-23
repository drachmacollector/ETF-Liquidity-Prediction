"""P18 acceptance: every signal explains itself; cause tags checked; appendix drafted or frozen."""

import re

import numpy as np
import pandas as pd
import pytest

from esw.config import find_repo_root, get_settings
from esw.evaluation.prereg import sha256
from esw.evaluation.prereg_expl import CODE, appendix, frozen_text
from esw.explain.build import dev_incidents
from esw.explain.forecasts import full_text
from esw.reporting.wording import has_disclaimer, scan

pytestmark = pytest.mark.acceptance
ROOT, ST = find_repo_root(), get_settings()
DIR = ST.path("derived") / "explain"
RUN = ROOT / "runs" / "20261222-193050_models_dev" / "oof"
END = {"US": pd.Timestamp(ST.params.DEV_END), "IN": pd.Timestamp(ST.params_v2.INDIA_DEV_END)}
FORECASTS = ["rev_IN_core", "rev_IN_other", "rev_US_core", "rev_US_other", "y_IN_all", "y_US_all", "lp_rev_IN_metals", "bas_rev_IN_mcx",
             "bas_rev_US_comex"]  # fmt: skip
OUTPUTS = [
    "rev_IN_core",
    "rev_IN_other",
    "rev_US_core",
    "rev_US_other",
    "y_IN_all",
    "y_US_all",
    "gold",
    "dear",
]
needs = pytest.mark.skipif(
    not (DIR / "waterfall.parquet").exists() or not RUN.exists(), reason="daily tables are not in git"
)


@needs
@pytest.mark.parametrize("name", FORECASTS)
def test_ac_18_1_reasons_for_every_forecast(name):
    x = pd.read_parquet(DIR / f"{name}.parquet")
    kind, market, pool = name.rsplit("_", 2)
    keys = [
        pd.read_parquet(RUN / f"{kind}_h{h}_{market}_{pool}.parquet", columns=["instrument_id", "date"])
        for h in (1, 3, 5)
    ]
    want = pd.concat(keys).drop_duplicates()
    assert len(want.merge(x, on=["instrument_id", "date"])) == len(want) == len(x)
    assert x["reason_1"].str.len().gt(10).all() and not x["reason_1"].str.contains("nan|{").any()
    if "trees" in pd.read_json(RUN.parent / "configs.json", typ="series")[name]:
        assert x["top_tree_signal_1"].notna().all()


@needs
@pytest.mark.parametrize("name", OUTPUTS)
def test_ac_18_1_every_signal_has_record_case_and_risk(name):
    x = pd.read_parquet(DIR / f"{name}.parquet")
    for c in ("headline", "record", "case", "risk"):
        assert x[c].str.len().gt(15).all() and not x[c].str.contains(r"\bnan\b|{").any(), c
    for r in x.sample(min(len(x), 300), random_state=1).itertuples():
        assert not scan(full_text(r))


@needs
def test_ac_18_2_tags_and_incidents_known_at_the_time():
    lib = pd.read_parquet(DIR / "incident_library_dev.parquet").set_index("incident_id")
    for m in ("US", "IN"):
        x = pd.read_parquet(DIR / f"y_{m}_all.parquet")
        assert x["tag"].notna().all()
        y = x[x["incident"].notna()]
        assert len(y) and (y["date"] > y["incident"].map(lib["known"])).all()
    for n in ("rev_IN_core", "rev_US_core"):
        x = pd.read_parquet(DIR / f"{n}.parquet")
        y = x[x["case_date"].notna()]
        assert len(y) > 0.9 * len(x) and (y["date"] - y["case_date"] >= pd.Timedelta(days=26)).all()


@needs
def test_ac_18_3_price_chain_text_for_every_complete_day():
    w = pd.read_parquet(ST.path("derived") / "waterfall" / "waterfall_daily.parquet")
    w = w[w["date"].le(END["IN"]) & w["wf_null_reason"].fillna("").eq("")]
    x = pd.read_parquet(DIR / "waterfall.parquet")
    assert len(w.merge(x[["instrument_id", "date"]], on=["instrument_id", "date"])) == len(w) == len(x)
    moves = x[[f"m_{k}" for k in ("world", "rupee", "duty", "india", "nav", "etf")]].sum(axis=1, skipna=False)
    ok = moves.notna()
    assert np.allclose(moves[ok], x.loc[ok, "m_price"], atol=0.02)


@needs
def test_no_held_out_day_anywhere():
    for f in DIR.glob("*.parquet"):
        x = pd.read_parquet(f)
        if "date" not in x or f.stem in ("gold", "dear"):
            continue
        for m, g in x.groupby(x["instrument_id"].str[:2]):
            assert g["date"].max() <= END.get(m, END["US"] if "US" in f.stem else END["IN"]), f.name
    for n in ("gold", "dear"):
        assert pd.read_parquet(DIR / f"{n}.parquet")["date"].max() <= END["IN"]


def test_ac_18_4_report():
    text = (ROOT / "reports" / "explain" / "explain_dev_report_v2.md").read_text(encoding="utf-8")
    assert has_disclaimer(text) and not scan(text)
    for part in ("always the most common", "by luck", "Five cases read one by one", "Limits"):
        assert part in text
    assert len(dev_incidents(ST)) == 11


def test_ac_18_5_appendix_drafted_or_frozen_with_its_hash():
    dec = (ROOT / "records" / "DECISIONS.md").read_text(encoding="utf-8")
    pre = ROOT / "config" / "pre_registration.md"
    text = pre.read_text(encoding="utf-8")
    frozen = re.search(r"### D-P18-PREREG-EXPL[\s\S]*?SHA-256[^0-9a-f]*([0-9a-f]{64})", dec)
    if frozen:
        signed = re.search(r"MI-11: signed[\s\S]*?SHA-256 after sign-off: ([0-9a-f]{64})", dec)
        assert (signed or frozen).group(1) == sha256(pre), "the pre-registration changed after the freeze"
        assert appendix(ST) in text, "explanation code or rules changed after the freeze"
        assert "⟨P18⟩" not in text
        return
    draft = (ROOT / "config" / "pre_registration_appendix_draft.md").read_text(encoding="utf-8")
    assert appendix(ST) in draft, "the code changed: run `esw prereg-expl` again"
    for two in (True, False):
        whole = frozen_text(ST, two, "test")
        assert "⟨P18⟩" not in whole and whole.count("### E1.") == 1 and all(c in whole for c in CODE)
        assert ("two parts" in whole) == two and whole.count("| H-SIMPLE |") == 1
        assert (
            whole.split("## Part B")[1].split("## Appendix")[0]
            == text.split("## Part B")[1].split("## Appendix")[0]
        )


def test_only_the_signature_was_added_after_the_freeze():
    import hashlib

    dec = (ROOT / "records" / "DECISIONS.md").read_text(encoding="utf-8")
    if "MI-11: signed" not in dec:
        pytest.skip("not signed yet")
    frozen = re.search(r"### D-P18-PREREG-EXPL[\s\S]*?SHA-256[^0-9a-f]*([0-9a-f]{64})", dec).group(1)
    text = (ROOT / "config" / "pre_registration.md").read_text(encoding="utf-8")
    head = text.split("## Sign-off (MI-11)\n\n")[0]
    unsigned = (
        '- User: ⟨name⟩, ⟨date⟩: "I have read this pre-registration (hash ⟨first 12 characters⟩) and authorise opening the US and '
        'India lockboxes."\n'
    )
    before = f"{head}## Sign-off (MI-11)\n\n{unsigned}"
    assert hashlib.sha256(before.encode()).hexdigest() == frozen
