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


def _others(values: np.ndarray, group: np.ndarray, stat: str) -> tuple[np.ndarray, np.ndarray]:
    """For each element the statistic of the OTHER non-missing values of its group, and how many there are.
    `stat`: median, iqr or share_gt2. Works on sorted groups at once: taking one value out of a sorted list only
    shifts the ranks above it."""
    n = len(values)
    has = ~np.isnan(values)
    order = np.lexsort((values, ~has, group))  # by group, missing values last
    v, g = values[order], group[order]
    start = np.r_[0, np.flatnonzero(np.diff(g)) + 1] if n else np.zeros(0, int)
    size = np.diff(np.r_[start, n])
    first = np.repeat(start, size)
    known = np.repeat(np.add.reduceat(has[order].astype(int), start), size) if n else np.zeros(0, int)
    rank = np.arange(n) - first
    mine = has[order]
    m = known - mine  # number of others with a value

    def other(j: np.ndarray) -> np.ndarray:
        j = np.clip(j, 0, np.maximum(m - 1, 0))
        return v[np.minimum(first + j + (mine & (j >= rank)), n - 1)]

    def quantile(q: float) -> np.ndarray:
        pos = (m - 1) * q
        lo = np.floor(pos).astype(int)
        t, x, y = pos - lo, other(lo), other(lo + 1)
        return np.where(t >= 0.5, y - (y - x) * (1 - t), x + (y - x) * t)

    if stat == "median":
        res = (other((m - 1) // 2) + other(m // 2)) / 2
    elif stat == "iqr":
        res = quantile(0.75) - quantile(0.25)
    else:
        big = (np.abs(np.nan_to_num(v)) > 2) & mine
        total = np.repeat(np.add.reduceat(big.astype(int), start), size) if n else np.zeros(0, int)
        with np.errstate(divide="ignore", invalid="ignore"):
            res = (total - big) / m
    out, count = np.empty(n), np.empty(n, int)
    out[order], count[order] = np.where(m >= 2, res, np.nan), m
    return out, count


def _peer(ctx: FeatureContext, col: pd.Series, stat: str, nav_dep: bool = False) -> pd.Series:
    """Peers (T10.3): same market and subgroup, eligible on t (s defined), self excluded, >= 2 needed.
    Where the subgroup has fewer than 2 such peers, fall back to the same asset class within the market
    (P10 §9; D-022). For a NAV-dependent column (z) a peer whose NAV for t is published after τ(t)
    contributes nothing: its value is not known at decision time (I-008)."""
    from esw.features.f10_context import ASSET_CLASS

    if nav_dep:
        col = col.where(~ctx.df["nav_late"].fillna(False).astype(bool))
    d = ctx.df
    keep = d["s_bps"].notna()
    out = pd.Series(np.nan, index=d.index)
    for level in (d["subgroup"], d["group"].map(ASSET_CLASS)):
        ok = keep & level.notna()
        ids = pd.MultiIndex.from_arrays([level[ok], d.loc[ok, "date"]])
        v, _ = _others(col[ok].to_numpy(float), pd.factorize(ids)[0], stat)
        out = out.fillna(pd.Series(v, index=d.index[ok]))
    return out


def _peer_cache(ctx, key, col, stat, nav_dep=False):
    name = f"_peer_{key}"
    if name not in ctx.df:
        ctx.df[name] = _peer(ctx, col, stat, nav_dep)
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
    return _peer_cache(ctx, "turn", _turn5(ctx), "median")


@feature("f7_peer_z_median", "DEM", M, True, 250, "z", ["peers"], "median z across peers")
def f7_peer_z_median(ctx):
    return _peer_cache(ctx, "zmed", ctx.df["z"], "median", nav_dep=True)


@feature("f7_own_minus_peer_z", "DEM", M, True, 250, "z", ["peers"], "z - peer median z")
def f7_own_minus_peer_z(ctx):
    return ctx.df["z"] - f7_peer_z_median(ctx)


@feature("f7_peer_z_dispersion", "DEM", M, True, 250, "z", ["peers"], "interquartile range of peers' z")
def f7_peer_z_dispersion(ctx):
    return _peer_cache(ctx, "ziqr", ctx.df["z"], "iqr", nav_dep=True)


@feature("f7_peer_share_absz_gt2", "DEM", M, True, 250, "share", ["peers"], "share of peers with |z| > 2")
def f7_peer_share_absz_gt2(ctx):
    return _peer_cache(ctx, "zgt2", ctx.df["z"], "share_gt2", nav_dep=True)


LIQUID_INR = 1e6  # Rs 10 lakh median traded value over 20 days


@feature(
    "f7_peer_gap_bps", "DEM", {"IN"}, False, 20, "bps", ["pricing_panel.prem_bps", "px_daily.traded_value"],
    "premium minus the lowest premium among liquid ETFs of the same metal: what a buyer saves by switching funds",
)  # fmt: skip
def f7_peer_gap_bps(ctx):
    d = ctx.df
    liquid = roll(d, d["traded_value"].fillna(0), 20, "median", 20).ge(LIQUID_INR)
    late = d["nav_late"].fillna(False).astype(bool)
    ok = d["group"].isin(["IN_GOLD", "IN_SILVER"]) & liquid & ~late & d["prem_bps"].notna()
    low = d["prem_bps"].where(ok).groupby([d["group"], d["date"]]).transform("min")
    return (d["prem_bps"] - low).where(d["group"].isin(["IN_GOLD", "IN_SILVER"]))


@feature(
    "f7_prem_peer_bps", "DEM", M, False, 1, "bps", ["fairnav_daily.prem_peer_bps"],
    "premium minus the median premium of the other funds on the same commodity (US gold and oil, Indian gold and silver)",
)  # fmt: skip
def f7_prem_peer_bps(ctx):
    return ctx.df["prem_peer_bps"]
