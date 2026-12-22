"""P10: build the point-in-time feature panels `data/derived/features/features_{us,in}.parquet`.

Inputs: the pricing panel (everything in it for date t is known by τ(t), except Indian NAVs uploaded
after τ(t) — those rows get their NAV-dependent features nulled), curated operational events, capacity
and calendars, and external series joined as of τ(t) through `esw.features.pit`.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.features import (  # noqa: F401  (register features)
    f1_gap,
    f2_creation,
    f3_capacity,
    f4_liquidity,
    f5_staleness,
    f6_underlying,
    f7_demand,
    f8_market,
    f9_calendar,
    f10_context,
    f11_basis,
    f12_macro,
    f13_positioning,
)
from esw.features.pit import MIC, asof_series, decision_times, trading_days
from esw.features.registry import REGISTRY, FeatureContext

SERIES_IDS = [
    "vix", "india_vix", "baa10y", "usd_broad", "usdinr", "usdinr_yf", "usdjpy", "usdhkd", "usdbrl", "usdmxn", "usdtry",
    "eurusd", "gold_usd_fut", "silver_usd_fut", "wti_fut", "hh_fut", "brent_fut", "rbob_fut", "copper_usd_fut",
    "wti_c1", "wti_c2", "hh_c1", "hh_c2", "idx_spx", "idx_ndx", "idx_nyfang", "idx_n225", "idx_hsi", "idx_bvsp",
    "idx_mxx", "idx_xu100", "idx_athex", "idx_nifty50",
    "tips10y", "breakeven10y", "ust3m", "in_tbill91", "gvz", "ovx",
    "cot_gold_mm_net_pct_oi", "cot_silver_mm_net_pct_oi", "cot_wti_mm_net_pct_oi", "cot_natgas_mm_net_pct_oi",
    "flow20_gold", "flow20_silver",
]  # fmt: skip
NAV_DEPENDENT_FAMILIES = {"GAP"}
NAV_DEPENDENT = {
    "f2_so_chg1",
    "f2_prem_no_creation5",
    "f2_disc_no_redemption5",
    "f2_creation_on_prem20",
    "f5_div_bps",
    "f5_absdiv_mean5_z",
    "f5_nav_unchanged_run",
    "f5_corr_px_nav20",
    "f5_lead_corr60",
    "f6_nav_rv5",
    "f6_nav_rv20",
    "f6_nav_rv_ratio",
    "f6_nav_dd20",
    "f6_nav_absret_max5",
    "f7_peer_z_median",
    "f7_own_minus_peer_z",
    "f7_peer_z_dispersion",
    "f7_peer_share_absz_gt2",
    "f8_breadth_absz_gt2",
    "f7_peer_gap_bps",
    "f7_prem_peer_bps",
}
FLOW_FUNDS = {"gold": ["US:GLD", "US:IAU"], "silver": ["US:SLV"]}  # GLDM left out: it starts in 2018
FLOW_MIN_AGE = 250
FAIRNAV_COLS = ["prem_adj_bps", "adj_z", "prem_peer_bps"]  # fmt: skip


def _read(settings: Settings, name: str) -> pd.DataFrame:
    return pd.read_parquet(settings.path("curated") / f"{name}.parquet")


def _band_code(df: pd.DataFrame, bands: pd.DataFrame) -> pd.Series:
    from esw.pricing.locks import GROUP_MAP

    out = pd.Series("unknown", index=df.index, dtype="object")
    b = bands[bands["exchange"] == "NSE"]
    for r in b.itertuples(index=False):
        end = r.effective_to if pd.notna(r.effective_to) else pd.Timestamp("2100-01-01")
        m = df["group"].map(GROUP_MAP).eq(r.group) & (df["date"] >= r.effective_from) & (df["date"] <= end)
        out[m] = f"{r.base_rule}_{int(r.band_init_pct)}{'' if r.verified == 'y' else '_unverified'}"
    return out


def _pit_gap(df: pd.DataFrame) -> pd.DataFrame:
    """The pricing panel masks NAV-spike days (`valid = False`), and a spike is recognised by the NAV
    reversing on t+1 (P07). At τ(t) that reversal is unknown, so for features the gap on those days is
    recomputed from data of t alone; the baseline, scale and band (built from earlier rows, whose
    spike flags are known by τ(t)) are kept."""
    df = df.copy()
    m = (
        df["nav_spike"].fillna(False).astype(bool)
        & (df["close"] > 0)
        & (df["nav"] > 0)
        & (df["lock_class"] != "confirmed_locked")
    )
    if m.any():
        prem = 1e4 * (df.loc[m, "close"] / df.loc[m, "nav"] - 1)
        df.loc[m, "prem_bps"] = prem
        df.loc[m, "dev_bps"] = prem - df.loc[m, "b_bps"]
        df.loc[m, "z"] = df.loc[m, "dev_bps"] / df.loc[m, "s_bps"]
        hi, lo = df.loc[m, "band_hi_bps"], df.loc[m, "band_lo_bps"]
        ex = np.where(prem > hi, prem - hi, np.where(prem < lo, prem - lo, 0.0))
        df.loc[m, "excess_bps"] = pd.Series(ex, index=prem.index).where(hi.notna() & lo.notna())
    return df


def flow_series(nav: pd.DataFrame) -> pd.DataFrame:
    """20-day change of the metal held by US physical funds, in % (units outstanding, weighted by fund size), as
    `series_daily` rows that become known when the last fund has published."""
    out = []
    for metal, ids in FLOW_FUNDS.items():
        x = nav[nav["instrument_id"].isin(ids) & nav["shares_out"].gt(0)]
        so = x.pivot(index="date", columns="instrument_id", values="shares_out").sort_index().ffill(limit=5)
        px = x.pivot(index="date", columns="instrument_id", values="nav").reindex(so.index).ffill(limit=5)
        old = so.notna().cumsum() > FLOW_MIN_AGE  # a fund's first year is its launch, not a flow
        base = (so.shift(20) * px).where(so.shift(20).notna() & so.notna() & old)
        flow = (
            100 * ((so - so.shift(20)) * px).where(base.notna()).sum(axis=1, min_count=1) / base.sum(axis=1)
        )
        known = x.groupby("date")["known_at"].max().reindex(so.index)
        out.append(pd.DataFrame({"series_id": f"flow20_{metal}", "value": flow, "known_at": known}).dropna())
    return pd.concat(out, ignore_index=True)


def _asof_rows(df: pd.DataFrame, key: pd.Series, table: pd.DataFrame, by: str, max_age: str) -> pd.DataFrame:
    """For every row of `df`, the latest row of `table` (same `by`) known by its decision time."""
    left = pd.DataFrame({"tau": df["tau"], by: key.astype("object"), "_row": np.arange(len(df))})
    left = left[left[by].notna()].sort_values("tau")
    t = table.assign(**{by: table[by].astype("object")}).sort_values(["known_at", "date"])
    m = pd.merge_asof(
        left, t, left_on="tau", right_on="known_at", by=by, tolerance=pd.Timedelta(max_age)
    ).set_index("_row")
    return m.reindex(np.arange(len(df))).set_axis(df.index).drop(columns=["tau"])


def context(
    market: str,
    settings: Settings,
    panel: pd.DataFrame | None = None,
    cutoff_tau: pd.Timestamp | None = None,
    overrides: dict[str, pd.DataFrame] | None = None,
) -> FeatureContext:
    """Build the context for one market. Tests: `cutoff_tau` drops every input row not known by then;
    `overrides` replaces curated tables (series_daily, operational_event, capacity, nav_daily) by name."""
    overrides = overrides or {}

    def _cur(settings: Settings, name: str) -> pd.DataFrame:  # overridable reader (tests)
        return overrides[name] if name in overrides else _read(settings, name)

    def _der(name: str) -> pd.DataFrame:
        key = name.split("/")[-1]
        return (
            overrides[key]
            if key in overrides
            else pd.read_parquet(settings.path("derived") / f"{name}.parquet")
        )

    if panel is None:
        panel = pd.read_parquet(settings.path("derived") / "pricing" / "pricing_panel.parquet")
    df = panel[panel["market"] == market].sort_values(["instrument_id", "date"]).reset_index(drop=True)
    inst = _cur(settings, "instrument")[["instrument_id", "subgroup", "legal_form"]]
    df = df.merge(inst, on="instrument_id", how="left")
    days = trading_days(market, settings)
    df["tau"] = decision_times(df["date"], market, days).astype("datetime64[ns, UTC]")
    raw_nav = _cur(settings, "nav_daily")
    nav = raw_nav[["instrument_id", "date", "known_at"]].rename(columns={"known_at": "nav_known_at"})
    df = df.merge(nav, on=["instrument_id", "date"], how="left")
    df["nav_late"] = df["nav_known_at"] > df["tau"]
    fair = _der("waterfall/fairnav_daily")[
        ["instrument_id", "date", *FAIRNAV_COLS]
    ]  # null if not known by tau
    df = df.merge(fair, on=["instrument_id", "date"], how="left")
    df = _pit_gap(df)
    if market == "IN":
        df["band_regime_code"] = _band_code(df, _cur(settings, "band_regime"))
    series = pd.concat(
        [_cur(settings, "series_daily")[["series_id", "value", "known_at"]], flow_series(raw_nav)],
        ignore_index=True,
    )
    basis, l1 = _der("basis/basis_daily"), _der("waterfall/layer1_daily")
    ev = _cur(settings, "operational_event")
    cap = _cur(settings, "capacity")
    if cutoff_tau is not None:
        series = series[series["known_at"] <= cutoff_tau]
        basis, l1 = basis[basis["known_at"] <= cutoff_tau], l1[l1["known_at"] <= cutoff_tau]
        ev = ev[ev["known_at"] <= cutoff_tau]
        ev = ev.assign(ended_known_at=ev["ended_known_at"].where(ev["ended_known_at"] <= cutoff_tau))
        cap = cap[cap["known_at"] <= cutoff_tau]
    sx = asof_series(series, SERIES_IDS, df["tau"])
    cal = _cur(settings, "calendar")
    cals = {m: pd.DatetimeIndex(sorted(g.loc[g["is_trading"], "date"])) for m, g in cal.groupby("market")}
    metal = df["group"].map({"IN_GOLD": "gold", "IN_SILVER": "silver"})
    return FeatureContext(
        market, df, sx, ev, cap, cals, inst, listing_mic=MIC[market],
        basis=_asof_rows(df, f11_basis.underlying_of(df), basis, "underlying", "16D"),
        layer1=_asof_rows(df, metal, l1, "metal", "8D"), duty=_cur(settings, "duty"),
    )  # fmt: skip


def compute(ctx: FeatureContext) -> pd.DataFrame:
    df = ctx.df
    out = pd.DataFrame({"instrument_id": df["instrument_id"], "date": df["date"], "market": ctx.market})
    for fid, spec in REGISTRY.items():
        if ctx.market not in spec.markets:
            continue
        v = spec.fn(ctx)
        v = v.reindex(df.index) if isinstance(v, pd.Series) else pd.Series(v, index=df.index)
        if not spec.categorical:
            v = pd.to_numeric(v, errors="coerce").replace([np.inf, -np.inf], np.nan)
        out[fid] = v
    late = df["nav_late"].fillna(False).to_numpy()
    if late.any():
        for fid, spec in REGISTRY.items():
            if fid in out and (spec.family in NAV_DEPENDENT_FAMILIES or fid in NAV_DEPENDENT):
                out.loc[late, fid] = np.nan
    out["asset_class"] = out["f10_asset_class"]
    # scorable at τ(t): gap and scale defined from data known by then (else INSUFFICIENT_DATA, Spec §4.12)
    out["scorable"] = (df["prem_bps"].notna() & df["s_bps"].notna() & ~df["nav_late"].fillna(False)).astype(
        bool
    )
    for fam in sorted({s.family for s in REGISTRY.values()}):
        cols = [f for f, s in REGISTRY.items() if s.family == fam and f in out and not s.categorical]
        if cols:
            out[f"{fam}_missing"] = out[cols].isna().all(axis=1).astype(float)
    return out


def _build_market(m: str, settings: Settings) -> pd.DataFrame:
    f = compute(context(m, settings))
    p = settings.path("derived") / "features" / f"features_{m.lower()}.parquet"
    p.parent.mkdir(parents=True, exist_ok=True)
    f.sort_values(["instrument_id", "date"]).reset_index(drop=True).to_parquet(p, index=False)
    return f


def build_features(settings: Settings | None = None, markets=("US", "IN")) -> dict[str, pd.DataFrame]:
    """The markets share no rows, so they are built side by side."""
    settings = settings or get_settings()
    if len(markets) == 1:
        return {markets[0]: _build_market(markets[0], settings)}
    with ProcessPoolExecutor(max_workers=len(markets)) as pool:
        jobs = {m: pool.submit(_build_market, m, settings) for m in markets}
        return {m: j.result() for m, j in jobs.items()}
