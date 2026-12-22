"""P15 acceptance: macro, basis, positioning, calendar features and the evidence report."""

import pandas as pd
import pytest

import esw.features.build  # noqa: F401  (registers every feature)
from esw.config import find_repo_root, get_settings
from esw.features.f11_basis import BY_FUND
from esw.features.registry import OMITTED, REGISTRY
from esw.reporting.wording import has_disclaimer, scan

pytestmark = pytest.mark.acceptance
ROOT = find_repo_root()
ST = get_settings()
F = ST.path("derived") / "features"
if not (F / "features_in.parquet").exists():
    pytest.skip("features not built", allow_module_level=True)

MACRO = {
    "f12_real_yield_chg20", "f12_breakeven_chg20", "f12_usd_ret20", "f12_policy_spread", "f12_gvz_z", "f12_ovx_z",
    "f12_gold_silver_ratio_z", "f12_copper_gold_ratio_z", "f12_inr_ret20",
}  # fmt: skip
BASIS = {
    "f11_mispr_z", "f11_carry_spr", "f11_carry_spr_z", "f11_slope", "f11_backw_run", "f11_days_to_expiry",
    "f11_gap_in_us", "f11_basis_vol20",
}  # fmt: skip
DRIVERS = {
    "f13_cot_mm_net_z", "f13_cot_mm_net_chg", "f13_etf_flow_agg20", "f6_wf_parity_to_spot", "f6_wf_spot_to_future",
    "f6_street_gap", "f6_duty_change_recent", "f1_prem_adj_z", "f7_peer_gap_bps",
}  # fmt: skip


@pytest.fixture(scope="module")
def panels():
    g = pd.read_parquet(
        ST.path("derived") / "pricing" / "pricing_panel.parquet", columns=["instrument_id", "date", "group"]
    )
    out = {}
    for m, end in (("us", "2019-12-31"), ("in", "2023-12-31")):
        f = pd.read_parquet(F / f"features_{m}.parquet")
        out[m] = f[f["date"] <= end].merge(g, on=["instrument_id", "date"])
    return out


@pytest.mark.parametrize("names", [MACRO, BASIS, DRIVERS])
def test_ac_15_1_to_3_registered_or_omitted_with_a_reason(names):
    assert all(n in REGISTRY or OMITTED.get(n) for n in names)


def test_ac_15_1_macro_filled(panels):
    for m, f in panels.items():
        core = f[f["date"] >= "2010-01-01"]
        cols = [c for c in MACRO if c in f]
        assert (core[cols].notna().mean() > 0.85).all(), m


def test_ac_15_2_basis_reaches_every_mapped_fund(panels):
    us, ind = panels["us"], panels["in"]
    x = us[us["instrument_id"].isin(BY_FUND) & us["date"].ge("2010-01-01")]
    share = x.groupby("instrument_id")["f11_mispr_z"].apply(lambda s: s.notna().mean())
    assert (share.drop("US:GLDM", errors="ignore") > 0.8).all()
    y = ind[ind["group"].isin(["IN_GOLD", "IN_SILVER"]) & ind["date"].ge("2015-06-01")]
    assert y["f11_slope"].notna().mean() > 0.85 and y["f11_carry_spr"].notna().mean() > 0.9


def test_ac_15_2_carry_spread_by_hand():
    """MCX gold on 1 Aug 2022: 5-day median of the yield implied by future and spot minus the T-bill."""
    f = pd.read_parquet(F / "features_in.parquet", columns=["instrument_id", "date", "f11_carry_spr"])
    b = pd.read_parquet(ST.path("derived") / "basis" / "basis_daily.parquet")
    b = b[b["underlying"].eq("mcx_gold")].set_index("date").sort_index()
    got = f[f["instrument_id"].eq("IN:INF204KB17I5") & f["date"].eq("2022-08-01")]["f11_carry_spr"].iloc[0]
    last5 = b.loc[:"2022-08-01"].tail(5)
    want = (100 * (last5["F1"] / last5["S"] - 1) * 365 / last5["d1"] - last5["r"]).median()
    assert got == pytest.approx(want)


def test_ac_15_3_positions_use_the_release_time():
    """CFTC numbers of Tuesday must not appear before Friday afternoon."""
    s = pd.read_parquet(ST.path("curated") / "series_daily.parquet")
    s = s[s["series_id"].eq("cot_gold_mm_net_pct_oi") & s["date"].between("2018-05-01", "2018-05-31")]
    f = pd.read_parquet(F / "features_us.parquet", columns=["instrument_id", "date", "f13_cot_mm_net_z"])
    f = f[f["instrument_id"].eq("US:GLD")].set_index("date")["f13_cot_mm_net_z"]["2018-05-01":"2018-06-08"]
    change = set(f.index[f.diff().abs() > 1e-3].strftime("%Y-%m-%d"))
    for r in s.itertuples():
        day = r.known_at.tz_convert("America/New_York").normalize().tz_localize(None)
        assert f"{day:%Y-%m-%d}" in change


def test_ac_15_3_calendar_tables():
    c = pd.read_csv(ROOT / "reference" / "calendar_events_in.csv")
    assert len(c) >= 60 and (ROOT / "reports" / "data" / "india_calendar_sources.md").exists()
    assert len(pd.read_csv(ROOT / "reference" / "wedding_season_in.csv")) >= 60


def test_ac_15_5_evidence_report():
    e = pd.read_csv(ROOT / "reports" / "features" / "feature_evidence.csv")
    assert e["question"].nunique() == 3 and e.groupby("question").size().min() > 60
    t = (ROOT / "reports" / "features" / "feature_evidence.md").read_text(encoding="utf-8")
    assert has_disclaimer(t) and not scan(t)
    d = pd.read_csv(ROOT / "reports" / "features" / "feature_dictionary.csv")
    assert set(REGISTRY) <= set(d["id"])
