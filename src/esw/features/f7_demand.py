"""F7 demand pressure (family DEM), including peer features (P10 T10.3)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import FeatureContext, feature
from esw.features.util import prior_median, roll, shift

M = {"US", "IN"}


def _tv(ctx):
    d = ctx.df
    return d["traded_value"].where(d["traded_value"].notna(), d["close"] * d["volume"])


def _turn5(ctx):
    d = ctx.df
    tv = _tv(ctx)
    return roll(d, tv, 5, "mean", 3) / prior_median(d, tv, 60, 20).where(lambda x: x > 0)


@feature(
    "f7_turnover_surge5",
    "DEM",
    M,
    True,
    65,
    "ratio",
    ["px_daily"],
    "mean traded value over 5 days / median over the prior 60 days",
)
def f7_turnover_surge5(ctx):
    return _turn5(ctx)


@feature(
    "f7_volume_surge1",
    "DEM",
    M,
    True,
    61,
    "ratio",
    ["px_daily.volume"],
    "today's volume / median over the prior 60 days",
)
def f7_volume_surge1(ctx):
    d = ctx.df
    return d["volume"] / prior_median(d, d["volume"], 60, 20).where(lambda x: x > 0)


@feature("f7_ret_px5", "DEM", M, True, 6, "pct", ["px_daily.close"], "5-day price return")
def f7_ret_px5(ctx):
    return ctx.df["close"] / shift(ctx.df, ctx.df["close"], 5) - 1


@feature("f7_ret_px20", "DEM", M, True, 21, "pct", ["px_daily.close"], "20-day price return")
def f7_ret_px20(ctx):
    return ctx.df["close"] / shift(ctx.df, ctx.df["close"], 20) - 1


@feature(
    "f7_flow_lastmonth_pct",
    "DEM",
    {"US"},
    False,
    45,
    "pct",
    ["nav_daily.shares_out"],
    "net flow % in the last published month (month-end shares outstanding, available from the 10th of the next month); India AUM unavailable (D-018)",
)
def f7_flow_lastmonth_pct(ctx):
    d = ctx.df
    so = d["shares_out"].where(d["shares_out"] > 0)
    month = d["date"].dt.to_period("M")
    me = (
        pd.DataFrame({"id": d["instrument_id"], "m": month, "so": so})
        .dropna()
        .groupby(["id", "m"])["so"]
        .last()
    )
    flow = me.groupby(level=0).pct_change()
    # published on the 10th calendar day of the following month
    pub_month = d["date"] - pd.Timedelta(days=9)
    last_pub = pub_month.dt.to_period("M") - 1
    key = pd.MultiIndex.from_arrays([d["instrument_id"], last_pub])
    return pd.Series(flow.reindex(key).to_numpy(), index=d.index)


def _peer(ctx: FeatureContext, col: pd.Series, fn, nav_dep: bool = False) -> pd.Series:
    """Peers (T10.3): same market and subgroup, eligible on t (s defined), self excluded, >= 2 needed.
    Where the subgroup has fewer than 2 such peers, fall back to the same asset class within the market
    (P10 §9; D-022). For a NAV-dependent column (z) a peer whose NAV for t is published after τ(t)
    contributes nothing: its value is not known at decision time (I-008)."""
    from esw.features.f10_context import ASSET_CLASS

    if nav_dep:
        col = col.where(~ctx.df["nav_late"].fillna(False).astype(bool))
    d = ctx.df.assign(_v=col, _elig=ctx.df["s_bps"].notna(), _ac=ctx.df["group"].map(ASSET_CLASS))
    out = pd.Series(np.nan, index=d.index)
    e = d[d["_elig"]]
    for level in ("subgroup", "_ac"):
        for _, g in e.groupby([level, "date"]):
            if len(g) < 3:  # self excluded -> need >= 2 peers
                continue
            v = g["_v"].to_numpy()
            for j, ix in enumerate(g.index):
                if not np.isnan(out[ix]):
                    continue  # already set at the subgroup level
                peers = np.delete(v, j)
                peers = peers[~np.isnan(peers)]
                if len(peers) >= 2:
                    out[ix] = fn(peers)
    return out


def _peer_cache(ctx, key, col, fn, nav_dep=False):
    name = f"_peer_{key}"
    if name not in ctx.df:
        ctx.df[name] = _peer(ctx, col, fn, nav_dep)
    return ctx.df[name]


@feature(
    "f7_peer_turnover_surge",
    "DEM",
    M,
    True,
    65,
    "ratio",
    ["peers"],
    "median turnover surge across same-market, same-subgroup peers (self excluded)",
)
def f7_peer_turnover_surge(ctx):
    return _peer_cache(ctx, "turn", _turn5(ctx), np.median)


@feature("f7_peer_z_median", "DEM", M, True, 250, "z", ["peers"], "median z across peers")
def f7_peer_z_median(ctx):
    return _peer_cache(ctx, "zmed", ctx.df["z"], np.median, nav_dep=True)


@feature("f7_own_minus_peer_z", "DEM", M, True, 250, "z", ["peers"], "z - peer median z")
def f7_own_minus_peer_z(ctx):
    return ctx.df["z"] - f7_peer_z_median(ctx)


@feature("f7_peer_z_dispersion", "DEM", M, True, 250, "z", ["peers"], "interquartile range of peers' z")
def f7_peer_z_dispersion(ctx):
    return _peer_cache(
        ctx, "ziqr", ctx.df["z"], lambda v: np.percentile(v, 75) - np.percentile(v, 25), nav_dep=True
    )


@feature("f7_peer_share_absz_gt2", "DEM", M, True, 250, "share", ["peers"], "share of peers with |z| > 2")
def f7_peer_share_absz_gt2(ctx):
    return _peer_cache(ctx, "zgt2", ctx.df["z"], lambda v: float(np.mean(np.abs(v) > 2)), nav_dep=True)
