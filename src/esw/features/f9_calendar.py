"""F9 calendar (family CAL). Scheduled calendars are known in advance (Spec §7)."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from esw.features.registry import feature
from esw.reference import load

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
CAP_DAYS = 30.0  # calendar days; a date further away has no effect on the feature


@lru_cache(maxsize=2)
def _table(name: str) -> pd.DataFrame:
    """`calendar_events_in` or `wedding_season_in` (sources: reports/data/india_calendar_sources.md)."""
    return load(name)


def _events(event: str) -> pd.DataFrame:
    t = _table("calendar_events_in")
    return t[t["event"].eq(event)].sort_values("date")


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
    "India: within 10 days of Dhanteras/Diwali (Akshaya Tritiya: see f9_india_days_to_akshaya)",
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
    return _near(ctx, _events("union_budget")["date"], 3)


def _known(ctx, known_at) -> pd.Series:
    """True on rows whose decision time is at or after the publication day (Indian midnight)."""
    return ctx.df["tau"] >= pd.Timestamp(known_at).tz_localize("Asia/Kolkata")


def _distance(ctx, event: str, ahead: bool) -> pd.Series:
    """Calendar days to the next (0 on the day) or since the last event, capped; only dates known by τ(t)."""
    d = ctx.df["date"]
    out = pd.Series(CAP_DAYS, index=ctx.df.index)
    for r in _events(event).itertuples():
        k = (r.date - d).dt.days if ahead else (d - r.date).dt.days
        hit = k.between(0, CAP_DAYS) & _known(ctx, r.known_at)
        out[hit] = np.minimum(out[hit], k[hit])
    return out


@feature(
    "f9_india_days_to_akshaya",
    "CAL",
    {"IN"},
    False,
    0,
    "days",
    ["reference table"],
    "India: calendar days to the next Akshaya Tritiya, a gold-buying day (0 on the day, capped 30)",
)
def f9_india_days_to_akshaya(ctx):
    return _distance(ctx, "akshaya_tritiya", True)


@feature(
    "f9_india_days_to_dhanteras",
    "CAL",
    {"IN"},
    False,
    0,
    "days",
    ["reference table"],
    "India: calendar days to the next Dhanteras, a gold-buying day (0 on the day, capped 30)",
)
def f9_india_days_to_dhanteras(ctx):
    return _distance(ctx, "dhanteras", True)


@feature(
    "f9_india_wedding_season",
    "CAL",
    {"IN"},
    False,
    0,
    "flag",
    ["reference table"],
    "India: in the Hindu wedding season (approximate, North Indian almanac rule)",
)
def f9_india_wedding_season(ctx):
    d = ctx.df["date"]
    out = pd.Series(0.0, index=ctx.df.index)
    for r in _table("wedding_season_in").itertuples():
        out[d.between(r.start, r.end) & _known(ctx, r.known_at)] = 1.0
    return out


@feature(
    "f9_india_days_to_budget",
    "CAL",
    {"IN"},
    False,
    0,
    "days",
    ["reference table"],
    "India: calendar days to the next Union Budget once its date is known (0 on the day, capped 30)",
)
def f9_india_days_to_budget(ctx):
    return _distance(ctx, "union_budget", True)


@feature(
    "f9_india_days_since_budget",
    "CAL",
    {"IN"},
    False,
    0,
    "days",
    ["reference table"],
    "India: calendar days since the last Union Budget, when duty changes take effect (capped 30)",
)
def f9_india_days_since_budget(ctx):
    return _distance(ctx, "union_budget", False)
