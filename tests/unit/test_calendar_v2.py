"""P15 T15.4: Indian festival, wedding and Budget calendar."""

import numpy as np
import pandas as pd
import pytest

import esw.features.f9_calendar as f9
from esw.features.registry import REGISTRY, FeatureContext
from esw.reference import load


def _ctx(*days):
    d = pd.Series(pd.to_datetime(days))
    tau = (d + pd.Timedelta(days=1, hours=8)).dt.tz_localize("Asia/Kolkata").dt.tz_convert("UTC")
    df = pd.DataFrame({"instrument_id": "IN:X", "date": d, "tau": tau})
    return FeatureContext("IN", df, None, None, None, {"XNSE": pd.DatetimeIndex(d)}, None, "XNSE")


def _val(fid, *days):
    return REGISTRY[fid].fn(_ctx(*days)).tolist()


def test_tables_are_complete():
    e = load("calendar_events_in")
    for event in ("akshaya_tritiya", "dhanteras"):
        x = e[e["event"].eq(event)]
        assert x["date"].dt.year.tolist() == list(range(2007, 2028))
        assert x["second_source"].notna().all()
    assert set(e[e["event"].eq("union_budget")]["date"].dt.year) == set(range(2007, 2027))
    w = load("wedding_season_in").sort_values("start")
    assert (w["start"].iloc[1:].to_numpy() > w["end"].iloc[:-1].to_numpy()).all()
    days = (w["end"] - w["start"]).dt.days.add(1).groupby(w["start"].dt.year).sum()
    assert days.between(150, 190).all() and len(days) == 21


def test_dhanteras_is_one_to_three_days_before_diwali_trading():
    e = load("calendar_events_in")
    dh = {d.year: d for d in e[e["event"].eq("dhanteras")]["date"]}
    for d in pd.to_datetime(f9.DIWALI):
        assert 1 <= (d - dh[d.year]).days <= 3


def test_days_to_festivals():
    days = ("2013-05-10", "2013-05-13", "2013-05-14", "2013-01-15")
    assert _val("f9_india_days_to_akshaya", *days) == [3, 0, 30, 30]
    assert _val("f9_india_days_to_dhanteras", "2022-10-12", "2022-10-24") == [10, 30]


@pytest.mark.parametrize(
    "day,flag",
    [
        ("2022-12-05", 1),  # November to mid-December season
        ("2022-12-27", 0),  # Kharmas
        ("2023-02-01", 1),
        ("2023-03-27", 0),  # sun in Pisces
        ("2023-05-15", 1),
        ("2023-08-15", 0),  # Chaturmas
        ("2018-05-25", 0),  # leap month
    ],
)
def test_wedding_season(day, flag):
    assert _val("f9_india_wedding_season", day) == [flag]


def test_budget_date_counts_only_once_announced():
    # 23 Jul 2024 was announced on Saturday 6 Jul: unknown at 08:00 on Friday 5 Jul (row of 4 Jul)
    assert _val("f9_india_days_to_budget", "2024-07-04", "2024-07-08") == [30, 15]
    assert _val("f9_india_days_since_budget", "2024-07-22", "2024-07-25") == [30, 2]
    assert _val("f9_india_budget_window", "2024-07-22", "2024-08-01") == [1, 0]


def test_all_rows_defined():
    ctx = _ctx(*pd.bdate_range("2007-01-01", "2026-11-16"))
    for fid in REGISTRY:
        if fid.startswith("f9_india"):
            v = REGISTRY[fid].fn(ctx)
            assert np.isfinite(v).all() and v.between(0, 30).all() and v.nunique() > 1, fid
