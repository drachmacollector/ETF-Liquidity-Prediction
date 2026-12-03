"""F2 creation activity (family CRE), US only: shares outstanding from issuer files.

Timing (OQ-05 default): SO(t) is taken to reflect creations/redemptions settled for t-1.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import FeatureContext, feature
from esw.features.util import own_z, roll, shift

US = {"US"}
IN = ["nav_daily.shares_out", "pricing_panel.prem_bps", "band_*"]


def _so(ctx: FeatureContext) -> pd.Series:
    return ctx.df["shares_out"].where(ctx.df["shares_out"] > 0)


def _chg(ctx, k):
    so = _so(ctx)
    return so / shift(ctx.df, so, k) - 1


for _k in (1, 5, 20):

    def _f(ctx, k=_k):
        return _chg(ctx, k)

    feature(
        f"f2_so_chg{_k}",
        "CRE",
        US,
        False,
        _k + 1,
        "pct",
        IN,
        f"% change in shares outstanding over {_k} days",
    )(_f)


@feature(
    "f2_so_chg20_z",
    "CRE",
    US,
    False,
    270,
    "z",
    IN,
    "20-day shares change standardised vs own trailing 250 days",
)
def f2_so_chg20_z(ctx):
    return own_z(ctx.df, _chg(ctx, 20))


@feature(
    "f2_so_chg20_pctile",
    "CRE",
    US,
    False,
    9999,
    "pct",
    IN,
    "percentile of the 20-day shares change within own history to date",
)
def f2_so_chg20_pctile(ctx):
    c = _chg(ctx, 20)
    out = pd.Series(np.nan, index=ctx.df.index)
    for _, idx in ctx.df.groupby("instrument_id", sort=False).indices.items():
        s = c.iloc[idx]
        out.iloc[idx] = s.expanding(min_periods=60).rank(pct=True).to_numpy()
    return out


@feature(
    "f2_prem_no_creation5",
    "CRE",
    US,
    False,
    255,
    "count",
    IN,
    "days in last 5 with prem > band_hi and no share growth (pipe not responding)",
)
def f2_prem_no_creation5(ctx):
    d = ctx.df
    c = ((d["prem_bps"] > d["band_hi_bps"]) & (_chg(ctx, 1) <= 0)).astype(float).where(_so(ctx).notna())
    return roll(d, c, 5, "sum", 3)


@feature(
    "f2_disc_no_redemption5",
    "CRE",
    US,
    False,
    255,
    "count",
    IN,
    "days in last 5 with prem < band_lo and no share decline",
)
def f2_disc_no_redemption5(ctx):
    d = ctx.df
    c = ((d["prem_bps"] < d["band_lo_bps"]) & (_chg(ctx, 1) >= 0)).astype(float).where(_so(ctx).notna())
    return roll(d, c, 5, "sum", 3)


@feature(
    "f2_creation_on_prem20",
    "CRE",
    US,
    False,
    270,
    "count",
    IN,
    "days in last 20 with prem > band_hi and share growth",
)
def f2_creation_on_prem20(ctx):
    d = ctx.df
    c = ((d["prem_bps"] > d["band_hi_bps"]) & (_chg(ctx, 1) > 0)).astype(float).where(_so(ctx).notna())
    return roll(d, c, 20, "sum", 10)


@feature(
    "f2_so_flat_days20",
    "CRE",
    US,
    False,
    21,
    "count",
    IN,
    "days in last 20 with no change in shares outstanding",
)
def f2_so_flat_days20(ctx):
    c = (_chg(ctx, 1) == 0).astype(float).where(_so(ctx).notna())
    return roll(ctx.df, c, 20, "sum", 10)
