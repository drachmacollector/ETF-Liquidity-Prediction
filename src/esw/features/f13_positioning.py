"""F13 positioning and flows (family POS, P15 T15.3; requirement R06).

CFTC positions are Tuesday data known on Friday 15:30 New York (`known_at`), so they are up to ten days old. Flows are
the change of units outstanding of GLD and IAU (gold) and SLV (silver).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.f11_basis import underlying_of
from esw.features.registry import feature
from esw.features.util import own_z, shift

M = {"US", "IN"}


def _pick(ctx, pattern: str, names: dict[str, str]) -> pd.Series:
    """The series of each row's commodity."""
    u = underlying_of(ctx.df).str.split("_").str[1]
    out = pd.Series(np.nan, index=ctx.df.index)
    for k, name in names.items():
        m = u.eq(k)
        out[m] = ctx.series.loc[m, pattern.format(name)].astype(float)
    return out


COT = {"gold": "gold", "silver": "silver", "wti": "wti", "natgas": "natgas"}


@feature(
    "f13_cot_mm_net_z",
    "POS",
    M,
    True,
    250,
    "z",
    ["series.cot_*_mm_net_pct_oi"],
    "net position of money managers (% of open interest) against its last 250 days",
)
def f13_cot_mm_net_z(ctx):
    return own_z(ctx.df, _pick(ctx, "cot_{}_mm_net_pct_oi", COT))


@feature(
    "f13_cot_mm_net_chg",
    "POS",
    M,
    True,
    21,
    "% of open interest",
    ["series.cot_*_mm_net_pct_oi"],
    "change of that position over 20 trading days",
)
def f13_cot_mm_net_chg(ctx):
    v = _pick(ctx, "cot_{}_mm_net_pct_oi", COT)
    return v - shift(ctx.df, v, 20)


@feature(
    "f13_etf_flow_agg20",
    "POS",
    M,
    False,
    21,
    "%",
    ["nav_daily.shares_out (GLD, IAU, SLV)"],
    "20-day change of the metal held by the large US funds",
)
def f13_etf_flow_agg20(ctx):
    return _pick(ctx, "flow20_{}", {"gold": "gold", "silver": "silver"})
