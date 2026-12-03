"""F4 liquidity (family LIQ)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import FeatureContext, feature
from esw.features.util import own_z, roll, shift

M = {"US", "IN"}
OHLC = ["px_daily.open", "px_daily.high", "px_daily.low", "px_daily.close"]


def _edge(ctx: FeatureContext) -> pd.Series:
    if "_edge21" in ctx.df:
        return ctx.df["_edge21"]
    import warnings

    import bidask

    out = pd.Series(np.nan, index=ctx.df.index)
    for _, idx in ctx.df.groupby("instrument_id", sort=False).indices.items():
        g = ctx.df.iloc[idx][["open", "high", "low", "close"]].reset_index(drop=True)
        ok = g.notna().all(axis=1) & (g > 0).all(axis=1)
        if ok.sum() < 30:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            e = bidask.edge_rolling(g.where(ok), window=21)
        out.iloc[idx] = np.asarray(e, dtype=float) * 1e4
    ctx.df["_edge21"] = out
    return out


@feature(
    "f4_edge_spread21",
    "LIQ",
    M,
    True,
    21,
    "bps",
    OHLC,
    "EDGE bid-ask spread estimate over the last 21 days (bidask.edge_rolling)",
)
def f4_edge_spread21(ctx):
    return _edge(ctx)


@feature(
    "f4_edge_spread21_z", "LIQ", M, True, 271, "z", OHLC, "EDGE spread standardised vs own trailing 250 days"
)
def f4_edge_spread21_z(ctx):
    return own_z(ctx.df, _edge(ctx))


def _tv(ctx):
    d = ctx.df
    tv = d["traded_value"].where(d["traded_value"].notna(), d["close"] * d["volume"])
    return tv


def _amihud(ctx):
    d = ctx.df
    a = d["ret_px"].abs() / _tv(ctx).where(_tv(ctx) > 0)
    return np.log(roll(d, a, 20, "mean", 10))


@feature(
    "f4_amihud20_log",
    "LIQ",
    M,
    True,
    21,
    "log",
    ["px_daily.close", "px_daily.volume", "px_daily.traded_value"],
    "log mean |ret_px| / traded value over 20 days",
)
def f4_amihud20_log(ctx):
    return _amihud(ctx)


@feature(
    "f4_amihud20_z", "LIQ", M, True, 271, "z", ["px_daily"], "Amihud illiquidity standardised vs own 250 days"
)
def f4_amihud20_z(ctx):
    return own_z(ctx.df, _amihud(ctx))


@feature(
    "f4_hl_range5_z",
    "LIQ",
    M,
    True,
    255,
    "z",
    OHLC,
    "mean (high - low)/close over 5 days, standardised vs own 250",
)
def f4_hl_range5_z(ctx):
    d = ctx.df
    r = roll(d, (d["high"] - d["low"]) / d["close"], 5, "mean", 3)
    return own_z(d, r)


@feature(
    "f4_volume_z",
    "LIQ",
    M,
    True,
    61,
    "z",
    ["px_daily.volume"],
    "log volume vs own trailing 60-day mean and std",
)
def f4_volume_z(ctx):
    d = ctx.df
    lv = np.log(d["volume"].where(d["volume"] > 0))
    return own_z(d, lv, 60, 20)


@feature(
    "f4_zero_vol_days20",
    "LIQ",
    M,
    True,
    20,
    "count",
    ["px_daily.volume"],
    "days in the last 20 with zero or missing volume",
)
def f4_zero_vol_days20(ctx):
    d = ctx.df
    return roll(d, ((d["volume"].fillna(0)) == 0).astype(float), 20, "sum", 10)


@feature(
    "f4_stale_close_flag",
    "LIQ",
    M,
    True,
    2,
    "flag",
    ["px_daily.close", "px_daily.volume"],
    "close equals previous close and volume = 0 (or no trade)",
)
def f4_stale_close_flag(ctx):
    d = ctx.df
    return ((d["close"] == shift(d, d["close"], 1)) & (d["volume"].fillna(0) == 0)).astype(float)


@feature(
    "f4_ntrades_z",
    "LIQ",
    {"IN"},
    False,
    61,
    "z",
    ["px_daily.n_trades"],
    "India: log(number of trades) vs own 60 days",
)
def f4_ntrades_z(ctx):
    d = ctx.df
    return own_z(d, np.log(d["n_trades"].where(d["n_trades"] > 0)), 60, 20)
