"""I-025: the Indian calendar must not end with the library, and the log must notice a missing daily signal."""

import datetime as dt

import pandas as pd

from esw.config import load_settings
from esw.monitors import log as L
from esw.monitors.live import live_settings
from esw.reference import calendars as C

ST = load_settings()


def test_indian_days_after_the_library_ends_follow_the_exchange_notice():
    c = C.india_calendar(ST.path("reference"), pd.Timestamp("2027-12-31")).set_index("date")
    assert c.index.is_unique and c.index.max() == pd.Timestamp("2027-12-31")
    on = c["is_trading"].astype(bool)
    assert on["2027-01-01"] and on["2027-02-01"]  # the first trading day and the expected Budget day
    assert not on["2027-01-26"] and not on["2027-03-22"] and not on["2027-01-02"]
    assert on["2027"].sum() == 251


def test_live_store_looks_past_the_expiry_of_its_futures_and_the_frozen_store_stays_as_it_is():
    live = live_settings(ST, "x", dt.date(2026, 12, 22))
    c = C.build_calendar_frame(live)
    x = c[c["market"].eq("XNSE") & c["is_trading"]]["date"]
    left = ((x > "2026-12-22") & (x <= "2027-02-05")).sum()
    assert left > 25, "the February gold contract must not look nearly expired"
    assert C.build_calendar_frame(ST)["date"].max() == pd.Timestamp("2026-12-16")


def test_a_day_without_a_daily_signal_is_reported():
    r = pd.DataFrame({"market": "IN", "asof_date": ["2027-01-04"] * 3 + ["2027-01-05"] * 2,
                      "monitor": ["market_alarm", "cheapest_fund", "metal_or_future", "market_alarm", "cheapest_fund"]})  # fmt: skip
    assert L.missing_daily(r) == ["metal_or_future 2027-01-05"]
    assert L.missing_daily(r.iloc[:0]) == []
