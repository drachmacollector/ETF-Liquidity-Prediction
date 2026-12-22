"""P10 acceptance: registry vs the T10.2 table (AC-10.1), reports (AC-10.5), core coverage (AC-10.4),
panel coverage of every included instrument to DATA_CUTOFF, and no label access."""

import pandas as pd
import pytest

import esw.features.build  # noqa: F401  (registers every feature)
from esw.config import find_repo_root, get_settings
from esw.features.registry import OMITTED, REGISTRY

pytestmark = pytest.mark.acceptance
ROOT = find_repo_root()
ST = get_settings()

# P10 T10.2: feature id -> core flag
SPEC = {
    **dict.fromkeys(
        [
            "f1_z",
            "f1_abs_z",
            "f1_excess_bps_rel",
            "f1_z_mean5",
            "f1_z_mean20",
            "f1_absz_max5",
            "f1_absz_max20",
            "f1_n_absz_gt2_5",
            "f1_n_absz_gt2_20",
            "f1_sign_consistency5",
            "f1_z_slope5",
            "f1_days_since_absz_gt3",
            "f1_rt_dd_count20",
            "f1_prem_std20_rel",
            "f1_band_width_rel",
            "f1_prem_bps_abs_level",
        ],
        True,
    ),
    **dict.fromkeys(
        [
            "f2_so_chg1",
            "f2_so_chg5",
            "f2_so_chg20",
            "f2_so_chg20_z",
            "f2_so_chg20_pctile",
            "f2_prem_no_creation5",
            "f2_disc_no_redemption5",
            "f2_creation_on_prem20",
            "f2_so_flat_days20",
        ],
        False,
    ),
    "f3_reg_headroom_pct": False,
    "f3_headroom_days": False,
    "f3_constraint_active": True,
    "f3_constraint_age": True,
    "f3_peer_constraint_active": True,
    **dict.fromkeys(
        [
            "f4_edge_spread21",
            "f4_edge_spread21_z",
            "f4_amihud20_log",
            "f4_amihud20_z",
            "f4_hl_range5_z",
            "f4_volume_z",
            "f4_zero_vol_days20",
            "f4_stale_close_flag",
        ],
        True,
    ),
    "f4_ntrades_z": False,
    **dict.fromkeys(
        [
            "f5_div_bps",
            "f5_absdiv_mean5_z",
            "f5_nav_unchanged_run",
            "f5_corr_px_nav20",
            "f5_lead_corr60",
            "f5_home_closed_today",
            "f5_home_closed_next",
            "f5_unsched_closure_active",
        ],
        True,
    ),
    "f5_post_strike_move_abs": False,
    **dict.fromkeys(
        [
            "f6_nav_rv5",
            "f6_nav_rv20",
            "f6_nav_rv_ratio",
            "f6_nav_dd20",
            "f6_nav_absret_max5",
            "f6_und_rv20_z",
            "f6_und_ret5",
            "f6_lp_med5",
            "f6_lp_chg20",
            "f6_lp_z",
        ],
        True,
    ),
    "f6_roll_yield": False,
    "f6_roll_window": False,
    **dict.fromkeys(
        [
            "f7_turnover_surge5",
            "f7_volume_surge1",
            "f7_ret_px5",
            "f7_ret_px20",
            "f7_flow_lastmonth_pct",
            "f7_peer_turnover_surge",
            "f7_peer_z_median",
            "f7_own_minus_peer_z",
            "f7_peer_z_dispersion",
            "f7_peer_share_absz_gt2",
        ],
        True,
    ),
    **dict.fromkeys(
        [
            "f8_global_vix_z",
            "f8_global_vix_chg5",
            "f8_local_vol_z",
            "f8_us_credit_chg20",
            "f8_home_fx_ret5",
            "f8_home_fx_rv20_z",
            "f8_local_equity_dd20",
            "f8_breadth_absz_gt2",
        ],
        True,
    ),
    **dict.fromkeys(["f9_dow", "f9_month_end_window", "f9_days_to_holiday", "f9_post_long_break"], True),
    **dict.fromkeys(
        ["f9_index_rebalance_window", "f9_india_festival_window", "f9_india_budget_window"], False
    ),
    **dict.fromkeys(["f10_asset_class", "f10_physical", "f10_age_log", "f10_log_aum"], True),
    **dict.fromkeys(
        ["f10_group", "f10_subgroup", "f10_legal_form", "f10_nav_basis", "f10_in_band_regime"], False
    ),
}
# Logged deviations (D-022): Indian monthly AUM is not acquired (D-018), so these two are US-only, non-core.
CORE_DEVIATIONS = {"f7_flow_lastmonth_pct", "f10_log_aum"}


def test_ac_10_1_registry_matches_spec():
    for fid, core in SPEC.items():
        assert fid in REGISTRY or fid in OMITTED, f"{fid} neither registered nor logged as omitted"
        if fid in REGISTRY and fid not in CORE_DEVIATIONS:
            assert REGISTRY[fid].core == core, fid
    for fid in CORE_DEVIATIONS:
        assert not REGISTRY[fid].core and REGISTRY[fid].markets == {"US"}
    for fid, s in REGISTRY.items():
        assert (
            s.family
            == {
                1: "GAP",
                2: "CRE",
                3: "CRE",
                4: "LIQ",
                5: "STL",
                6: "UND",
                7: "DEM",
                8: "MKT",
                9: "CAL",
                10: "CTX",
                11: "BAS",
                12: "MAC",
                13: "POS",
            }[s.family_no]
        )
        if s.core:
            assert s.markets == {"US", "IN"}, fid
    d = pd.read_csv(ROOT / "reports" / "features" / "feature_dictionary.csv")
    assert set(REGISTRY) <= set(d["id"])


def test_panels_cover_included_instruments():
    inst = pd.read_parquet(ST.path("curated") / "instrument.parquet")
    panel = pd.read_parquet(
        ST.path("derived") / "pricing" / "pricing_panel.parquet", columns=["instrument_id", "date", "market"]
    )
    cut = pd.Timestamp(ST.params.DATA_CUTOFF)
    for m in ("US", "IN"):
        f = pd.read_parquet(ST.path("derived") / "features" / f"features_{m.lower()}.parquet")
        p = panel[panel["market"] == m]
        assert set(f["instrument_id"]) == set(p["instrument_id"])
        assert len(f) == len(p) and f["date"].max() <= cut
        assert not f.duplicated(["instrument_id", "date"]).any()
        assert {"instrument_id", "date", "market", "asset_class"} <= set(f.columns)
        assert any(c.endswith("_missing") for c in f.columns)
    included = set(
        inst.loc[inst["include"].astype(str).str.lower().isin(["true", "y", "1"]), "instrument_id"]
    )
    assert included and included <= set(panel["instrument_id"])


def test_ac_10_4_core_coverage_reported():
    cov = pd.read_csv(ROOT / "reports" / "features" / "core_coverage.csv")
    assert set(cov["feature"]) == {f for f, s in REGISTRY.items() if s.core}
    exceptions = cov[~cov["meets_80pct"]]["feature"].tolist()
    reports = [ROOT / "records" / "acceptance" / f"{p}_acceptance.md" for p in ("P10", "P15")]
    text = "".join(p.read_text(encoding="utf-8") for p in reports)
    for f in exceptions:  # every exception is listed in the acceptance report of its phase
        assert f in text, f


def test_ac_10_5_reports():
    for f in ("feature_dictionary.md", "availability_matrix.md", "feature_eda.md", "scale_free_check.csv"):
        assert (ROOT / "reports" / "features" / f).exists()


def test_features_never_read_labels():
    """No feature module refers to the label data (imports are covered by test_import_guards)."""
    src = ROOT / "src" / "esw" / "features"
    for p in src.rglob("*.py"):
        t = p.read_text(encoding="utf-8")
        assert (
            '"labels"' not in t
            and "labels/" not in t
            and "daily_labels" not in t
            and "episodes.parquet" not in t
        ), p
