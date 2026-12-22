"""F1 gap state and persistence (family GAP)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.features.registry import FeatureContext, feature
from esw.features.util import days_since, prior_median, roll

M = {"US", "IN"}
P = ["pricing_panel.prem_bps", "b_bps", "s_bps", "z", "band_*"]


@feature(
    "f1_z", "GAP", M, True, 250, "z", P, "z(t) = (prem - b) / s, baseline and scale from prior valid days"
)
def f1_z(ctx: FeatureContext) -> pd.Series:
    return ctx.df["z"]


@feature("f1_abs_z", "GAP", M, True, 250, "z", P, "|z(t)|")
def f1_abs_z(ctx):
    return ctx.df["z"].abs()


@feature("f1_excess_bps_rel", "GAP", M, True, 250, "ratio", P, "excess over the empirical band / s")
def f1_excess_bps_rel(ctx):
    return ctx.df["excess_bps"] / ctx.df["s_bps"]


def _mk_roll(name, w, how, col_fn, desc, unit="z"):
    @feature(name, "GAP", M, True, 250 + w, unit, P, desc)
    def f(ctx):
        return roll(ctx.df, col_fn(ctx.df), w, how, max(2, w // 2))

    f.__name__ = name
    return f


_mk_roll("f1_z_mean5", 5, "mean", lambda d: d["z"], "mean z over 5 days")
_mk_roll("f1_z_mean20", 20, "mean", lambda d: d["z"], "mean z over 20 days")
_mk_roll("f1_absz_max5", 5, "max", lambda d: d["z"].abs(), "max |z| over 5 days")
_mk_roll("f1_absz_max20", 20, "max", lambda d: d["z"].abs(), "max |z| over 20 days")
_mk_roll(
    "f1_n_absz_gt2_5",
    5,
    "sum",
    lambda d: (d["z"].abs() > 2).astype(float),
    "days with |z| > 2 in the last 5",
    "count",
)
_mk_roll(
    "f1_n_absz_gt2_20",
    20,
    "sum",
    lambda d: (d["z"].abs() > 2).astype(float),
    "days with |z| > 2 in the last 20",
    "count",
)


@feature(
    "f1_sign_consistency5",
    "GAP",
    M,
    True,
    255,
    "share",
    P,
    "share of the last 5 days with sign(dev) equal to today's",
)
def f1_sign_consistency5(ctx):
    d = ctx.df
    sg = np.sign(d["dev_bps"])
    out = pd.Series(0.0, index=d.index)
    g = sg.groupby(d["instrument_id"], sort=False)
    for k in range(5):
        out += (g.shift(k) == sg).astype(float)
    return (out / 5).where(sg.notna())


@feature("f1_z_slope5", "GAP", M, True, 255, "z/day", P, "OLS slope of z on day index over the last 5 days")
def f1_z_slope5(ctx):
    d = ctx.df
    g = d["z"].groupby(d["instrument_id"], sort=False)
    lags = [g.shift(k) for k in range(5)]  # lag k is at x = 4 - k
    xs = np.array([4, 3, 2, 1, 0], dtype=float)
    xm = xs.mean()
    num = sum((xs[k] - xm) * lags[k] for k in range(5))
    return num / ((xs - xm) ** 2).sum()


@feature(
    "f1_days_since_absz_gt3",
    "GAP",
    M,
    True,
    250,
    "days",
    P,
    "trading days since the last |z| > 3 (capped at 250)",
)
def f1_days_since_absz_gt3(ctx):
    return days_since(ctx.df, ctx.df["z"].abs() > 3, 250)


@feature(
    "f1_rt_dd_count20",
    "GAP",
    M,
    True,
    270,
    "count",
    P,
    "real-time threshold crossings |dev| >= max(ABS_FLOOR, K*s) in the last 20 days (unfrozen)",
)
def f1_rt_dd_count20(ctx):
    d = ctx.df
    prm = get_settings().params
    thr = np.maximum(float(prm.ABS_FLOOR_BPS), float(prm.K_MULT) * d["s_bps"])
    return roll(d, (d["dev_bps"].abs() >= thr).astype(float), 20, "sum", 10)


@feature("f1_prem_std20_rel", "GAP", M, True, 270, "ratio", P, "std of prem over 20 days / s")
def f1_prem_std20_rel(ctx):
    return roll(ctx.df, "prem_bps", 20, "std", 10) / ctx.df["s_bps"]


@feature("f1_band_width_rel", "GAP", M, True, 250, "ratio", P, "band width / s")
def f1_band_width_rel(ctx):
    return ctx.df["band_width_bps"] / ctx.df["s_bps"]


@feature("f1_prem_bps_abs_level", "GAP", M, True, 1, "bps", P, "|prem(t)| in bps")
def f1_prem_bps_abs_level(ctx):
    return ctx.df["prem_bps"].abs()


@feature(
    "f1_prem_adj_z", "GAP", M, False, 250, "z", ["fairnav_daily.adj_z"],
    "z of the premium against the fair NAV, i.e. without the clock effect (P13); null without a same-day proxy",
)  # fmt: skip
def f1_prem_adj_z(ctx):
    return ctx.df["adj_z"]


@feature(
    "f1_local_gap_bps", "GAP", {"IN"}, False, 60, "bps", ["px_daily.close", "domestic_spot_inr"],
    "ETF price against Indian metal at the same hour, relative to its median over the 60 days before",
)  # fmt: skip
def f1_local_gap_bps(ctx):
    d = ctx.df
    r = 1e4 * np.log(d["close"] / d["domestic_spot_inr"].where(d["domestic_spot_inr"] > 0))
    return r - prior_median(d, r, 60, 20)
