"""F12 macro drivers of gold, silver and energy (family MAC, P15 T15.1; requirement R15). Series are as of the decision time."""

from __future__ import annotations

import numpy as np

from esw.features.registry import feature
from esw.features.util import own_z, shift

M = {"US", "IN"}


def _chg(ctx, sid: str, k: int = 20):
    return ctx.series[sid] - shift(ctx.df, ctx.series[sid], k)


def _ret(ctx, sid: str, k: int = 20):
    return ctx.series[sid] / shift(ctx.df, ctx.series[sid], k) - 1


@feature(
    "f12_real_yield_chg20",
    "MAC",
    M,
    True,
    21,
    "pct points",
    ["series.tips10y"],
    "20-day change of the US 10-year real yield",
)
def f12_real_yield_chg20(ctx):
    return _chg(ctx, "tips10y")


@feature(
    "f12_breakeven_chg20",
    "MAC",
    M,
    True,
    21,
    "pct points",
    ["series.breakeven10y"],
    "20-day change of US 10-year expected inflation",
)
def f12_breakeven_chg20(ctx):
    return _chg(ctx, "breakeven10y")


@feature(
    "f12_usd_ret20", "MAC", M, True, 21, "pct", ["series.usd_broad"], "20-day change of the broad dollar"
)
def f12_usd_ret20(ctx):
    return _ret(ctx, "usd_broad")


@feature(
    "f12_policy_spread",
    "MAC",
    M,
    True,
    1,
    "pct points",
    ["series.ust3m", "series.in_tbill91"],
    "US 3-month minus Indian 91-day T-bill yield",
)
def f12_policy_spread(ctx):
    return ctx.series["ust3m"] - ctx.series["in_tbill91"]


@feature("f12_us_bill", "MAC", M, False, 1, "%", ["series.ust3m"], "US 3-month T-bill yield")
def f12_us_bill(ctx):
    return ctx.series["ust3m"]


@feature("f12_in_bill", "MAC", M, False, 1, "%", ["series.in_tbill91"], "Indian 91-day T-bill yield")
def f12_in_bill(ctx):
    return ctx.series["in_tbill91"]


@feature(
    "f12_gvz_z",
    "MAC",
    M,
    True,
    250,
    "z",
    ["series.gvz"],
    "expected gold volatility (GVZ) against its last 250 days",
)
def f12_gvz_z(ctx):
    return own_z(ctx.df, ctx.series["gvz"])


@feature(
    "f12_ovx_z",
    "MAC",
    M,
    True,
    250,
    "z",
    ["series.ovx"],
    "expected oil volatility (OVX) against its last 250 days",
)
def f12_ovx_z(ctx):
    return own_z(ctx.df, ctx.series["ovx"])


def _ratio_z(ctx, a: str, b: str):
    return own_z(ctx.df, np.log(ctx.series[a] / ctx.series[b]))


@feature(
    "f12_gold_silver_ratio_z",
    "MAC",
    M,
    True,
    250,
    "z",
    ["series.gold_usd_fut", "series.silver_usd_fut"],
    "gold/silver price ratio against its last 250 days",
)
def f12_gold_silver_ratio_z(ctx):
    return _ratio_z(ctx, "gold_usd_fut", "silver_usd_fut")


@feature(
    "f12_copper_gold_ratio_z",
    "MAC",
    M,
    True,
    250,
    "z",
    ["series.copper_usd_fut", "series.gold_usd_fut"],
    "copper/gold price ratio against its last 250 days",
)
def f12_copper_gold_ratio_z(ctx):
    return _ratio_z(ctx, "copper_usd_fut", "gold_usd_fut")


@feature(
    "f12_inr_ret20",
    "MAC",
    {"IN"},
    False,
    21,
    "pct",
    ["series.usdinr_yf"],
    "20-day change of USD/INR (above 0 = weaker rupee)",
)
def f12_inr_ret20(ctx):
    return _ret(ctx, "usdinr_yf")
