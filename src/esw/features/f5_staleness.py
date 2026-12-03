"""F5 NAV staleness and timing (family STL)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import FeatureContext, feature
from esw.features.util import own_z, roll, roll_corr, run_length, shift

M = {"US", "IN"}

# home market (calendar code) of instruments whose NAV uses a foreign close
HOME = {
    "US:EWJ": "XTKS", "US:EWH": "XHKG", "US:FXI": "XHKG", "US:EWZ": "BVMF", "US:EWW": "XMEX", "US:INDA": "XNSE",
    "US:TUR": "XIST", "US:GREK": "XATH", "IN:INF769K01HF4": "XNYS", "IN:INF769K01HP3": "XNYS", "IN:INF247L01AP3": "XNYS",
    "IN:INF247L01AU3": "XNYS", "IN:INF769K01HS7": "XHKG", "IN:INF204KB19I1": "XHKG",
}  # fmt: skip


@feature(
    "f5_div_bps",
    "STL",
    M,
    True,
    2,
    "bps",
    ["pricing_panel.ret_px", "ret_nav"],
    "ret_px - ret_nav today (bps)",
)
def f5_div_bps(ctx):
    return ctx.df["div_bps"]


@feature(
    "f5_absdiv_mean5_z",
    "STL",
    M,
    True,
    255,
    "z",
    ["pricing_panel.div_bps"],
    "mean |div| over 5 days, standardised vs own 250",
)
def f5_absdiv_mean5_z(ctx):
    d = ctx.df
    return own_z(d, roll(d, d["div_bps"].abs(), 5, "mean", 3))


@feature(
    "f5_nav_unchanged_run",
    "STL",
    M,
    True,
    20,
    "days",
    ["nav_daily.nav"],
    "consecutive days NAV unchanged (capped 20)",
)
def f5_nav_unchanged_run(ctx):
    d = ctx.df
    return run_length(d, d["nav"] == shift(d, d["nav"], 1), 20)


@feature(
    "f5_corr_px_nav20",
    "STL",
    M,
    True,
    21,
    "corr",
    ["ret_px", "ret_nav"],
    "rolling 20-day correlation of price and NAV returns",
)
def f5_corr_px_nav20(ctx):
    return roll_corr(ctx.df, ctx.df["ret_px"], ctx.df["ret_nav"], 20, 15)


@feature(
    "f5_lead_corr60",
    "STL",
    M,
    True,
    61,
    "corr",
    ["ret_px", "ret_nav"],
    "rolling 60-day correlation of ret_px(t-1) with ret_nav(t) (NAV lagging the price)",
)
def f5_lead_corr60(ctx):
    d = ctx.df
    return roll_corr(d, shift(d, d["ret_px"], 1), d["ret_nav"], 60, 40)


def _closed(ctx: FeatureContext, offset: int) -> pd.Series:
    out = pd.Series(np.nan, index=ctx.df.index)
    for iid, mic in HOME.items():
        rows = ctx.df.index[ctx.df["instrument_id"] == iid]
        if len(rows) == 0 or mic not in ctx.calendars:
            continue
        open_days = ctx.calendars[mic]
        dates = ctx.df.loc[rows, "date"]
        if offset == 0:
            target = dates
        else:  # the listing market's next trading day (scheduled calendars are known in advance)
            lst = ctx.calendars[ctx.listing_mic]
            idx = lst.searchsorted(dates, side="right").clip(max=len(lst) - 1)
            target = pd.Series(lst[idx], index=rows)
        lo, hi = open_days.min(), open_days.max()
        val = (~target.isin(open_days)).astype(float).where((target >= lo) & (target <= hi))
        out.loc[rows] = val.values
    return out.fillna(0.0)


@feature(
    "f5_home_closed_today",
    "STL",
    M,
    True,
    1,
    "flag",
    ["calendar"],
    "home market of the underlying closed on t (scheduled calendar); 0 for domestic funds",
)
def f5_home_closed_today(ctx):
    return _closed(ctx, 0)


@feature(
    "f5_home_closed_next",
    "STL",
    M,
    True,
    1,
    "flag",
    ["calendar"],
    "home market scheduled closed on the next listing-market trading day",
)
def f5_home_closed_next(ctx):
    return _closed(ctx, 1)


@feature(
    "f5_unsched_closure_active",
    "STL",
    M,
    True,
    1,
    "flag",
    ["operational_event"],
    "active unscheduled market closure known by τ(t)",
)
def f5_unsched_closure_active(ctx):
    ev = ctx.events[ctx.events["type"] == "market_closure_unscheduled"]
    out = pd.Series(0.0, index=ctx.df.index)
    for r in ev.itertuples(index=False):
        m = ctx.df["instrument_id"].isin(r.instrument_ids.split(";")) & (ctx.df["tau"] >= r.known_at)
        if pd.notna(r.ended_known_at):
            m &= ctx.df["tau"] < r.ended_known_at
        out[m] = 1.0
    return out


@feature(
    "f5_post_strike_move_abs",
    "STL",
    {"US"},
    False,
    1,
    "bps",
    ["pricing_panel.post_strike_move_bps"],
    "|underlying move between NAV strike and ETF close| (gold funds)",
)
def f5_post_strike_move_abs(ctx):
    return ctx.df["post_strike_move_bps"].abs()
