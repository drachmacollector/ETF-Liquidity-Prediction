"""F8 market-wide stress (family MKT). External series enter only as-of τ(t)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import FeatureContext, feature
from esw.features.util import own_z, roll, shift

M = {"US", "IN"}
HOME_FX = {
    "US:EWJ": ("usdjpy", 1), "US:EWH": ("usdhkd", 1), "US:FXI": ("usdhkd", 1), "US:EWZ": ("usdbrl", 1), "US:EWW": ("usdmxn", 1),
    "US:INDA": ("usdinr", 1), "US:TUR": ("usdtry", 1), "US:GREK": ("eurusd", -1),
}  # fmt: skip


def _s(ctx: FeatureContext, sid: str) -> pd.Series:
    return ctx.series[sid] if sid in ctx.series else pd.Series(np.nan, index=ctx.df.index)


@feature(
    "f8_global_vix_z",
    "MKT",
    M,
    True,
    250,
    "z",
    ["series_daily.vix"],
    "US VIX standardised vs trailing 250 days (as of τ(t))",
)
def f8_global_vix_z(ctx):
    return own_z(ctx.df, _s(ctx, "vix"))


@feature("f8_global_vix_chg5", "MKT", M, True, 6, "pts", ["series_daily.vix"], "5-day change in VIX")
def f8_global_vix_chg5(ctx):
    v = _s(ctx, "vix")
    return v - shift(ctx.df, v, 5)


@feature(
    "f8_local_vol_z",
    "MKT",
    M,
    True,
    250,
    "z",
    ["series_daily.vix / india_vix"],
    "local implied volatility (VIX in the US, India VIX in India) vs 250 days",
)
def f8_local_vol_z(ctx):
    return own_z(ctx.df, _s(ctx, "vix" if ctx.market == "US" else "india_vix"))


@feature(
    "f8_us_credit_chg20",
    "MKT",
    M,
    True,
    21,
    "pct pts",
    ["series_daily.baa10y"],
    "20-day change in Baa-10y spread",
)
def f8_us_credit_chg20(ctx):
    v = _s(ctx, "baa10y")
    return v - shift(ctx.df, v, 20)


def _fx(ctx):
    d = ctx.df
    if ctx.market == "IN":
        base = _s(ctx, "usdinr_yf")
        out = base.copy()
        hk = d["instrument_id"].isin(["IN:INF769K01HS7", "IN:INF204KB19I1"])
        out[hk] = (base / _s(ctx, "usdhkd"))[hk]  # INR per HKD
        return out
    out = 1 / _s(
        ctx, "usd_broad"
    )  # domestic US funds: USD index (inverted so + = foreign currencies strengthen)
    for iid, (sid, sgn) in HOME_FX.items():
        m = d["instrument_id"] == iid
        if m.any():
            v = _s(ctx, sid)[m]
            out[m] = (1 / v if sgn > 0 else v).values  # USD value of one unit of home currency
    return out


@feature(
    "f8_home_fx_ret5",
    "MKT",
    M,
    True,
    6,
    "pct",
    ["series_daily FX"],
    "5-day move of the home currency vs the listing currency",
)
def f8_home_fx_ret5(ctx):
    fx = _fx(ctx)
    return fx / shift(ctx.df, fx, 5) - 1


@feature(
    "f8_home_fx_rv20_z",
    "MKT",
    M,
    True,
    271,
    "z",
    ["series_daily FX"],
    "20-day FX volatility standardised vs own 250",
)
def f8_home_fx_rv20_z(ctx):
    fx = _fx(ctx)
    r = np.log(fx / shift(ctx.df, fx, 1))
    return own_z(ctx.df, roll(ctx.df, r, 20, "std", 10))


@feature(
    "f8_local_equity_dd20",
    "MKT",
    M,
    True,
    20,
    "pct",
    ["idx_spx / idx_nifty50"],
    "drawdown of the local broad market from its 20-day high",
)
def f8_local_equity_dd20(ctx):
    v = _s(ctx, "idx_spx" if ctx.market == "US" else "idx_nifty50")
    return v / roll(ctx.df, v, 20, "max", 5) - 1


@feature(
    "f8_breadth_absz_gt2",
    "MKT",
    M,
    True,
    250,
    "share",
    ["pricing_panel.z"],
    "share of eligible instruments in the market with |z| > 2 today",
)
def f8_breadth_absz_gt2(ctx):
    d = ctx.df
    # an instrument whose NAV for t is published after τ(t) has no known z at decision time (I-008)
    elig = d["z"].notna() & ~d["nav_late"].fillna(False).astype(bool)
    big = (d["z"].abs() > 2) & elig
    return big.groupby(d["date"]).transform("sum") / elig.groupby(d["date"]).transform("sum").replace(
        0, np.nan
    )
