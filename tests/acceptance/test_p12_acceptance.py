"""P12 acceptance: probes, futures, rates, reference tables, street prices, excluded funds, PIT stamps."""

import pandas as pd
import pytest

from esw.config import find_repo_root, get_settings
from esw.curate.schemas import validate_curated

pytestmark = pytest.mark.acceptance
ROOT = find_repo_root()
ST = get_settings()
CUR = ST.path("curated")
if not (CUR / "series_daily.parquet").exists():
    pytest.skip("curated data not present", allow_module_level=True)


def _cur(name):
    return pd.read_parquet(CUR / f"{name}.parquet")


def _late_hours(df):
    """Hours from 00:00 UTC of the row's date to `known_at`."""
    return (df["known_at"] - df["date"].dt.tz_localize("UTC")).dt.total_seconds() / 3600


def test_ac_12_1_probe_matrix():
    m = pd.read_csv(ROOT / "reports" / "data" / "source_probe_matrix_v2.csv")
    assert m["status"].notna().all() and m["route"].notna().all() and len(m) >= 12
    ok = m[m["status"].eq("OK")]
    assert ok["history_start"].notna().all() and ok["rows"].gt(0).all()


def test_ac_12_2_mcx_gold_futures():
    f = _cur("futures_daily")
    g = f[f["symbol"].eq("GOLD")]
    assert g["contract_id"].nunique() >= 80 and g["date"].min() <= pd.Timestamp("2013-07-31")
    assert (g["settle"] > 0).all() and (g["date"] <= g["expiry"]).all()
    t = g[g["volume"].gt(0) & g["high"].notna()]
    inside = t["settle"].between(t["low"] * 0.98, t["high"] * 1.02)
    assert inside.mean() > 0.995
    dev = g[g["date"] < "2024-01-01"]
    days = dev[dev["volume"].gt(0)].groupby(dev["date"].dt.year)["date"].nunique()
    assert (days.loc[2014:2023] >= 235).all()


def test_ac_12_2_mcx_silver_futures():
    f = _cur("futures_daily")
    s = f[f["symbol"].eq("SILVER") & f["date"].lt("2024-01-01")]
    days = s.groupby(s["date"].dt.year)["date"].nunique()
    assert (days.loc[2014:2023] >= 235).all()
    full = s[s["source"].eq("in_mcx_fut_samco")]
    assert full["date"].min() <= pd.Timestamp("2015-05-04") and full["contract_id"].nunique() >= 40
    per_day = full[full["volume"].gt(0) & full["date"].ge("2022-01-01")].groupby("date").size()
    assert (per_day >= 2).mean() > 0.95  # the next contract trades too, so the term slope exists


def test_ac_12_2_official_export_confirms_the_public_sources():
    from esw.ingest import mcx

    files = [p for p in (ST.path("manual_drop") / "in_mcx_fut").glob("*.xls")]
    files = [p for p in files if mcx.is_activity(p.read_bytes()[:5000])]
    if not files:
        pytest.skip("no official MCX activity report present")
    f = _cur("futures_daily")
    f = f[f["source"].eq("in_mcx_fut_samco")]
    for sym in ("GOLD", "GOLDM"):
        c = mcx.check_activity(f, mcx.parse_activity(files[0].read_bytes()), sym)
        c = c[c["lots_ours"].notna()]
        assert len(c) > 240 and (c["lots_ratio"] == 1).all()


def test_ac_12_2_expiry_calendar_matches_last_prices():
    f = _cur("futures_daily")
    e = pd.read_csv(ROOT / "reference" / "expiry_calendar.csv", parse_dates=["expiry_date"])
    for sym in ("GOLD", "SILVER"):
        cal = set(e[e["exchange"].eq("MCX") & e["symbol"].eq(sym)]["expiry_date"])
        assert f[f["symbol"].eq(sym)]["expiry"].drop_duplicates().isin(cal).all()


def test_ac_12_2_basis_converges_at_expiry():
    b = pd.read_parquet(ST.path("derived") / "basis" / "basis_daily.parquet")
    for u, lim in (("mcx_gold", 1.0), ("mcx_silver", 1.5)):
        x = b[b["underlying"].eq(u) & b["date"].between("2015-06-01", "2023-12-31")]
        assert len(x) > 1800 and x["basis_pct"].abs().median() < lim


def test_ac_12_3_rates_macro_and_cot_with_known_at():
    s = _cur("series_daily")
    need = {"ust3m", "sofr", "fedfunds", "tips10y", "breakeven10y", "wti_spot", "hh_spot", "in_tbill91"}
    need |= {f"cot_{m}_mm_net" for m in ("gold", "silver", "wti", "natgas")}
    assert need <= set(s["series_id"])
    assert s["known_at"].notna().all()
    cot = _late_hours(s[s["series_id"].eq("cot_gold_mm_net")]) / 24
    assert cot.min() >= 3  # Tuesday data, never known before Friday
    assert _late_hours(s[s["series_id"].eq("in_tbill91")]).eq(13.5).all()  # 19:00 IST


def test_ac_12_4_reference_tables():
    from esw.reference import load
    from esw.trading.costs import CostModel

    for name in ("contract_spec", "expiry_calendar", "settlement_method", "cost_schedule"):
        assert len(load(name, ST)) > 0
    cm = CostModel.from_settings(pd.read_csv(ROOT / "reference" / "cost_schedule.csv", dtype=str), ST)
    x = cm.turnover_bps("IN", "etf", "etf_commodity", "buy", pd.DatetimeIndex(["2015-06-01", "2023-06-01"]))
    assert ((x > 5) & (x < 10)).all()
    assert "C1, C2" in (ROOT / "records" / "MANUAL_ACTIONS.md").read_text(encoding="utf-8")


def test_ac_12_5_street_prices():
    s = _cur("spot_street")
    assert {"gold", "silver"} <= set(s["metal"]) and s["date"].min() < pd.Timestamp("2016-01-01")
    h = _late_hours(s)
    assert h[s["session"].eq("AM")].eq(7).all() and h[s["session"].eq("PM")].eq(12).all()


def test_ac_12_6_excluded_funds():
    i = pd.read_csv(ROOT / "reference" / "instruments_us.csv", dtype=str, keep_default_na=False)
    i = i.set_index("ticker")
    assert (i.loc[["CORN", "WEAT", "SOYB"], "include"] == "true").all()
    out = i.loc[["SIVR", "PPLT", "PALL"]]
    assert (out["include"] == "false").all() and out["exclude_reason"].str.contains("P12").all()
    n = _cur("nav_daily")
    assert (
        n[n["instrument_id"].isin(["US:CORN", "US:WEAT", "US:SOYB"])].groupby("instrument_id").size().min()
        > 500
    )


def test_ac_12_7_curated_schemas():
    counts = validate_curated(CUR)
    assert {"futures_daily", "spot_street"} <= set(counts)


def test_goldbees_history_recovered():
    p = pd.read_parquet(
        ST.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=["instrument_id", "date", "prem_bps"],
        filters=[("instrument_id", "==", "IN:INF204KB17I5")],
    )
    assert p.dropna()["date"].min() < pd.Timestamp("2007-06-01")
