"""F9 calendar (family CAL). Scheduled calendars are known in advance (Spec §7)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import feature

M = {"US", "IN"}

# Diwali (Lakshmi Puja) dates = Muhurat-session dates confirmed from NSE bhavcopies (P02 overrides)
DIWALI = [
    "2007-11-09",
    "2008-10-28",
    "2009-10-17",
    "2010-11-05",
    "2011-10-26",
    "2012-11-13",
    "2013-11-03",
    "2014-10-23",
    "2015-11-11",
    "2016-10-30",
    "2017-10-19",
    "2018-11-07",
    "2019-10-27",
    "2020-11-14",
    "2021-11-04",
    "2022-10-24",
    "2023-11-12",
    "2024-11-01",
    "2025-10-21",
    "2026-11-08",
]
# Union Budget presentation dates [K]; 2012-03-16, 2019-07-05, 2021-02-01, 2023-02-01, 2024-07-23, 2026-02-01 read in P02 speeches
BUDGET = [
    "2007-02-28",
    "2008-02-29",
    "2009-02-16",
    "2009-07-06",
    "2010-02-26",
    "2011-02-28",
    "2012-03-16",
    "2013-02-28",
    "2014-02-17",
    "2014-07-10",
    "2015-02-28",
    "2016-02-29",
    "2017-02-01",
    "2018-02-01",
    "2019-02-01",
    "2019-07-05",
    "2020-02-01",
    "2021-02-01",
    "2022-02-01",
    "2023-02-01",
    "2024-02-01",
    "2024-07-23",
    "2025-02-01",
    "2026-02-01",
]


@feature("f9_dow", "CAL", M, True, 0, "0-4", ["calendar"], "day of week (Mon = 0)")
def f9_dow(ctx):
    return ctx.df["date"].dt.dayofweek.astype(float)


def _pos(ctx):
    days = ctx.calendars[ctx.listing_mic]
    return days, days.searchsorted(ctx.df["date"])


# Unscheduled (ad hoc) closures of the listing market and when they were announced (D-023). Features
# that look ahead in the calendar treat such a day as a normal trading day until τ(t) passes the
# announcement (Spec §7: only scheduled holidays are known at all times). Announcement dates are the
# conservative (latest plausible) public dates: Reagan funeral (died 5 Jun 2004), Ford (died 26 Dec 2006),
# Hurricane Sandy (closures announced 28 and 29 Oct 2012), G.H.W. Bush (1 Dec 2018), Carter (30 Dec 2024).
# NSE closures are taken from bhavcopy presence; NSE has had no unannounced full-day closure in 2007-2026.
ADHOC = {
    "XNYS": [
        ("2004-06-11", "2004-06-07"),
        ("2007-01-02", "2006-12-28"),
        ("2012-10-29", "2012-10-28"),
        ("2012-10-30", "2012-10-29"),
        ("2018-12-05", "2018-12-01"),
        ("2025-01-09", "2024-12-30"),
    ]
}


def _month_end(days: pd.DatetimeIndex, dates: pd.Series) -> np.ndarray:
    ds = pd.Series(days)
    rank_from_end = ds.groupby(ds.dt.to_period("M")).cumcount(ascending=False).to_numpy()
    i = np.clip(days.searchsorted(dates), 0, len(days) - 1)
    return (rank_from_end[i] <= 1).astype(float)


def _to_holiday(days: pd.DatetimeIndex, dates: pd.Series) -> np.ndarray:
    i = days.searchsorted(dates)
    bd = pd.bdate_range(days.min(), days.max())
    hol = bd[~bd.isin(days)]
    out = np.full(len(dates), 10.0)
    if len(hol) == 0:
        return out
    nxt = hol.searchsorted(dates, side="right")
    ok = nxt < len(hol)
    h = hol[np.clip(nxt, 0, len(hol) - 1)]
    dist = days.searchsorted(h) - i
    out[ok] = np.minimum(dist[ok], 10)
    return out


def _known_view(ctx, fn) -> pd.Series:
    """fn(days, dates) on the calendar as known at each row's τ(t)."""
    days = ctx.calendars[ctx.listing_mic]
    d = ctx.df["date"]
    out = pd.Series(fn(days, d), index=ctx.df.index)
    for c, ann in ADHOC.get(ctx.listing_mic, []):
        c, ann = pd.Timestamp(c), pd.Timestamp(ann).tz_localize("UTC")
        m = (d < c) & (d >= c - pd.Timedelta(days=30)) & (ctx.df["tau"] < ann)
        if m.any():
            view = days.union(pd.DatetimeIndex([c]))
            out[m] = fn(view, d[m])
    return out


@feature(
    "f9_month_end_window",
    "CAL",
    M,
    True,
    0,
    "flag",
    ["calendar"],
    "within 2 trading days of month end (calendar as known at τ(t))",
)
def f9_month_end_window(ctx):
    return _known_view(ctx, _month_end)


@feature(
    "f9_days_to_holiday",
    "CAL",
    M,
    True,
    0,
    "days",
    ["calendar"],
    "trading days to the next listing-market weekday holiday (capped 10; ad hoc closures only once announced)",
)
def f9_days_to_holiday(ctx):
    return _known_view(ctx, _to_holiday)


@feature(
    "f9_post_long_break",
    "CAL",
    M,
    True,
    1,
    "flag",
    ["calendar"],
    "first trading day after a closure of 3+ calendar days",
)
def f9_post_long_break(ctx):
    days, i = _pos(ctx)
    prev = days[np.clip(i - 1, 0, len(days) - 1)]
    gap = (pd.DatetimeIndex(ctx.df["date"]) - pd.DatetimeIndex(prev)).days.to_numpy()
    return pd.Series((gap >= 4).astype(float), index=ctx.df.index)


@feature(
    "f9_index_rebalance_window",
    "CAL",
    {"US"},
    False,
    0,
    "flag",
    ["calendar"],
    "within 3 trading days of a quarterly third-Friday (Mar/Jun/Sep/Dec)",
)
def f9_index_rebalance_window(ctx):
    d = ctx.df["date"]
    tf = []
    for y in range(d.dt.year.min(), d.dt.year.max() + 1):
        for m in (3, 6, 9, 12):
            fr = pd.date_range(f"{y}-{m:02d}-01", periods=31, freq="D")
            fr = fr[(fr.month == m) & (fr.dayofweek == 4)]
            tf.append(fr[2])
    days, i = _pos(ctx)
    tfi = days.searchsorted(pd.DatetimeIndex(tf))
    out = np.zeros(len(d))
    for k in tfi:
        out[np.abs(i - k) <= 3] = 1.0
    return pd.Series(out, index=ctx.df.index)


def _near(ctx, dates, w):
    d = ctx.df["date"]
    out = pd.Series(0.0, index=ctx.df.index)
    for x in pd.to_datetime(dates):
        out[(d >= x - pd.Timedelta(days=w)) & (d <= x + pd.Timedelta(days=w))] = 1.0
    return out


@feature(
    "f9_india_festival_window",
    "CAL",
    {"IN"},
    False,
    0,
    "flag",
    ["hand table"],
    "India: within 10 days of Dhanteras/Diwali (Akshaya Tritiya omitted: no verified date table, D-022)",
)
def f9_india_festival_window(ctx):
    return _near(ctx, DIWALI, 10)


@feature(
    "f9_india_budget_window",
    "CAL",
    {"IN"},
    False,
    0,
    "flag",
    ["hand table"],
    "India: within 3 days of a Union Budget",
)
def f9_india_budget_window(ctx):
    return _near(ctx, BUDGET, 3)
