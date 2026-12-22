"""F6 underlying stress (family UND)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import FeatureContext, feature
from esw.features.util import own_z, roll, shift

M = {"US", "IN"}

# instrument -> underlying series (as-of joined into ctx.series)
UNDERLYING = {
    "gold": "gold_usd_fut", "silver": "silver_usd_fut", "crude": "wti_fut", "natgas": "hh_fut", "broad_commodity": "wti_fut",
    "agri": "wti_fut", "large_cap_us": "idx_spx", "single_country_dm": None, "single_country_em": None, "regional": "idx_spx",
}  # fmt: skip
BY_INSTRUMENT = {
    "US:EWJ": "idx_n225", "US:EWH": "idx_hsi", "US:FXI": "idx_hsi", "US:EWZ": "idx_bvsp", "US:EWW": "idx_mxx",
    "US:INDA": "idx_nifty50", "US:TUR": "idx_xu100", "US:GREK": "idx_athex", "US:BNO": "brent_fut", "US:UGA": "rbob_fut",
    "US:CPER": "copper_usd_fut", "US:QQQ": "idx_ndx", "IN:INF769K01HF4": "idx_nyfang", "IN:INF769K01HP3": "idx_spx",
    "IN:INF247L01AP3": "idx_ndx", "IN:INF247L01AU3": "idx_ndx", "IN:INF769K01HS7": "idx_hsi", "IN:INF204KB19I1": "idx_hsi",
}  # fmt: skip
CURVE = {
    "US:USO": ("wti_c1", "wti_c2"),
    "US:USL": ("wti_c1", "wti_c2"),
    "US:DBO": ("wti_c1", "wti_c2"),
    "US:UNG": ("hh_c1", "hh_c2"),
    "US:UNL": ("hh_c1", "hh_c2"),
}


def _rv(ctx, w):
    return roll(ctx.df, ctx.df["ret_nav"], w, "std", max(3, w // 2)) * np.sqrt(252)


@feature(
    "f6_nav_rv5",
    "UND",
    M,
    True,
    6,
    "ann. vol",
    ["ret_nav"],
    "realised volatility of NAV returns over 5 days (annualised)",
)
def f6_nav_rv5(ctx):
    return _rv(ctx, 5)


@feature(
    "f6_nav_rv20",
    "UND",
    M,
    True,
    21,
    "ann. vol",
    ["ret_nav"],
    "realised volatility of NAV returns over 20 days (annualised)",
)
def f6_nav_rv20(ctx):
    return _rv(ctx, 20)


@feature("f6_nav_rv_ratio", "UND", M, True, 61, "ratio", ["ret_nav"], "rv5 / rv60")
def f6_nav_rv_ratio(ctx):
    return _rv(ctx, 5) / _rv(ctx, 60)


@feature("f6_nav_dd20", "UND", M, True, 20, "pct", ["nav"], "NAV drawdown from its 20-day high")
def f6_nav_dd20(ctx):
    return ctx.df["nav"] / roll(ctx.df, "nav", 20, "max", 5) - 1


@feature("f6_nav_absret_max5", "UND", M, True, 5, "pct", ["ret_nav"], "max |ret_nav| over 5 days")
def f6_nav_absret_max5(ctx):
    return roll(ctx.df, ctx.df["ret_nav"].abs(), 5, "max", 3)


def _und(ctx: FeatureContext) -> pd.Series:
    """Underlying level known at τ(t) for each row."""
    out = pd.Series(np.nan, index=ctx.df.index)
    sub = ctx.df["subgroup"].map(UNDERLYING)
    sid = ctx.df["instrument_id"].map(BY_INSTRUMENT).fillna(sub)
    if ctx.market == "IN":
        sid = sid.where(~ctx.df["group"].isin(["IN_CTRL", "IN_DEBT"]), "idx_nifty50")
    for s in sid.dropna().unique():
        if s in ctx.series:
            m = sid == s
            out[m] = ctx.series.loc[m, s]
    return out


@feature(
    "f6_und_rv20_z",
    "UND",
    M,
    True,
    271,
    "z",
    ["series_daily (mapped underlying)"],
    "20-day realised vol of the mapped underlying, standardised vs own 250",
)
def f6_und_rv20_z(ctx):
    u = _und(ctx)
    r = np.log(u / shift(ctx.df, u, 1))
    return own_z(ctx.df, roll(ctx.df, r, 20, "std", 10))


@feature(
    "f6_und_ret5",
    "UND",
    M,
    True,
    6,
    "pct",
    ["series_daily (mapped underlying)"],
    "5-day return of the mapped underlying",
)
def f6_und_ret5(ctx):
    u = _und(ctx)
    return u / shift(ctx.df, u, 5) - 1


@feature(
    "f6_roll_yield",
    "UND",
    {"US"},
    False,
    1,
    "ann.",
    ["series_daily.wti_c1/c2, hh_c1/c2"],
    "(front - second)/front x 12 for futures funds (EIA curve; null after 2024-04-05, D-017)",
)
def f6_roll_yield(ctx):
    out = pd.Series(np.nan, index=ctx.df.index)
    for iid, (a, b) in CURVE.items():
        m = ctx.df["instrument_id"] == iid
        if m.any() and a in ctx.series and b in ctx.series:
            out[m] = ((ctx.series.loc[m, a] - ctx.series.loc[m, b]) / ctx.series.loc[m, a] * 12).values
    return out


def _lp(ctx):
    d = ctx.df
    if ctx.market == "IN":
        return d["lp_bps_med5"]
    # US gold proxy: COMEX front month vs NAV-implied LBMA price, 5-day median
    return roll(d, d["post_strike_move_bps"], 5, "median", 3)


@feature(
    "f6_lp_med5",
    "UND",
    M,
    True,
    5,
    "bps",
    ["pricing_panel.lp_bps_med5", "post_strike_move_bps"],
    "Layer-1 local premium, 5-day median (India gold/silver; US gold: COMEX vs NAV-implied)",
)
def f6_lp_med5(ctx):
    return _lp(ctx)


@feature("f6_lp_chg20", "UND", M, True, 25, "bps", ["lp"], "change in f6_lp_med5 over 20 days")
def f6_lp_chg20(ctx):
    v = _lp(ctx)
    return v - shift(ctx.df, v, 20)


@feature("f6_lp_z", "UND", M, True, 255, "z", ["lp"], "f6_lp_med5 standardised vs own 250")
def f6_lp_z(ctx):
    return own_z(ctx.df, _lp(ctx))


IN_METAL = ["IN_GOLD", "IN_SILVER"]


@feature(
    "f6_wf_spot_to_future", "UND", {"IN"}, False, 5, "bps", ["basis_daily.basis_pct"],
    "near MCX future against the Indian spot price, 5-day median (gold and silver ETFs)",
)  # fmt: skip
def f6_wf_spot_to_future(ctx):
    v = (100 * ctx.basis["basis_pct"]).where(ctx.df["group"].isin(IN_METAL))
    return roll(ctx.df, v, 5, "median", 3)


@feature(
    "f6_street_gap", "UND", {"IN"}, False, 5, "bps", ["layer1_daily.street_gap_bps"],
    "IBJA street price against the MCX spot, 5-day median (from 2014; patchy 2020 to early 2025)",
)  # fmt: skip
def f6_street_gap(ctx):
    return roll(ctx.df, ctx.layer1["street_gap_bps"], 5, "median", 2)


@feature(
    "f6_duty_change_recent", "UND", {"IN"}, False, 20, "pct points", ["duty_india"],
    "change of the import duty during the last 20 trading days (in force = already announced), else 0",
)  # fmt: skip
def f6_duty_change_recent(ctx):
    d = ctx.df
    now = ctx.layer1["duty_total_pct"]
    # the rupee duties before 2012 move with the price as a percentage: only a change of the table row counts
    out = pd.Series(np.nan, index=d.index)
    for metal, g in ctx.duty.groupby("metal"):
        m = ctx.layer1["metal"].eq(metal)
        row = pd.Series(
            np.searchsorted(np.sort(g["effective_from"].to_numpy()), d.loc[m, "date"].to_numpy(), "right"),
            index=d.index[m],
        )
        prev = row.groupby(d.loc[m, "instrument_id"], sort=False).shift(20)
        chg = now[m] - now[m].groupby(d.loc[m, "instrument_id"], sort=False).shift(20)
        out[m] = chg.where(row.ne(prev), 0.0).where(prev.notna())
    return out
