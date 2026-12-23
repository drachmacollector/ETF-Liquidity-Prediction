"""P11 T11.2: time-ordered folds with embargo and purge, and the calibration block.

Positions are instrument trading-day positions (`pos` from the dataset); the embargo is counted on the
listing-market calendar."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings

DEV_TEST_YEARS = list(range(2010, 2020))
TUNING_YEARS = list(range(2010, 2017))
CONFIRMATION_YEARS = [2017, 2018, 2019]
CALIB_FRACTION = 0.20
# P16 T16.2: market -> (exchange calendar, development test years, tuning years, first lockbox year)
MARKET_FOLDS = {
    "US": ("XNYS", DEV_TEST_YEARS, TUNING_YEARS, 2020),
    "IN": ("XNSE", list(range(2014, 2024)), list(range(2014, 2021)), 2024),
}
HELD_OUT = "held-out"


@dataclass(frozen=True)
class Fold:
    year: int
    train_end: pd.Timestamp  # last training date (first trading day of the year minus EMBARGO)
    test_start: pd.Timestamp
    test_end: pd.Timestamp
    role: str  # tuning | confirmation | lockbox | held-out


def trading_days(settings: Settings, mic: str = "XNYS") -> pd.DatetimeIndex:
    cal = pd.read_parquet(settings.path("curated") / "calendar.parquet")
    c = cal[(cal["market"] == mic) & cal["is_trading"]]
    return pd.DatetimeIndex(sorted(c["date"]))


def make_fold(year: int, days: pd.DatetimeIndex, embargo: int, role: str) -> Fold:
    i0 = days.searchsorted(pd.Timestamp(f"{year}-01-01"))
    i1 = days.searchsorted(pd.Timestamp(f"{year + 1}-01-01")) - 1
    return Fold(year, days[i0 - embargo], days[i0], days[i1], role)


def market_days(market: str, settings: Settings | None = None) -> pd.DatetimeIndex:
    return trading_days(settings or get_settings(), MARKET_FOLDS[market][0])


def opened_years(market: str, settings: Settings) -> list[int]:
    """Test years of a capped store; empty for the normal store."""
    o = settings.sources.get("held_out") or {}
    return list(range(o["first_year"], pd.Timestamp(o["end"]).year + 1)) if o.get("market") == market else []


def first_test_day(market: str, settings: Settings) -> pd.Timestamp:
    years = opened_years(market, settings) or MARKET_FOLDS[market][1]
    return pd.Timestamp(f"{years[0]}-01-01")


def folds_for(market: str, period: str = "dev", settings: Settings | None = None) -> list[Fold]:
    """Annual walk-forward folds of a market: `dev` (tuning and confirmation years) or `lockbox`. The lockbox folds are
    only dates; their rows need `frozen=True` in `esw.evaluation.dataset`.

    With the settings of an opened, capped store (`esw.evaluation.held_out`) the test years are the opened ones, so that
    the frozen code of Part B, which asks for `dev`, runs on them unchanged."""
    settings = settings or get_settings()
    days, e = market_days(market, settings), settings.params.EMBARGO
    _, dev, tuning, first = MARKET_FOLDS[market]
    opened = opened_years(market, settings)
    if period == "dev" and opened:
        return [make_fold(y, days, e, HELD_OUT) for y in opened]
    if period == "dev":
        return [make_fold(y, days, e, "tuning" if y in tuning else "confirmation") for y in dev]
    if period != "lockbox":
        raise ValueError("period must be dev or lockbox")
    last = pd.Timestamp(settings.params.DATA_CUTOFF).year
    return [make_fold(y, days, e, "lockbox") for y in range(first, last + 1)]


def dev_folds(settings: Settings | None = None, days: pd.DatetimeIndex | None = None) -> list[Fold]:
    settings = settings or get_settings()
    days = days if days is not None else trading_days(settings)
    e = settings.params.EMBARGO
    return [make_fold(y, days, e, "tuning" if y in TUNING_YEARS else "confirmation") for y in DEV_TEST_YEARS]


def lockbox_folds(settings: Settings | None = None, days: pd.DatetimeIndex | None = None) -> list[Fold]:
    settings = settings or get_settings()
    days = days if days is not None else trading_days(settings)
    last = pd.Timestamp(settings.params.DATA_CUTOFF).year
    return [make_fold(y, days, settings.params.EMBARGO, "lockbox") for y in range(2020, last + 1)]


def purge(train: pd.DataFrame, fold: Fold, days: pd.DatetimeIndex, window: int) -> pd.DataFrame:
    """Drop training rows whose label window [t+1, t+window] (trading days) reaches the test period."""
    i = days.searchsorted(train["date"].to_numpy())
    reach = days[np.clip(i + window, 0, len(days) - 1)]
    return train[reach < fold.test_start]


def split(
    df: pd.DataFrame,
    fold: Fold,
    settings: Settings | None = None,
    days: pd.DatetimeIndex | None = None,
    window: int | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """`window`: how many trading days the target of a row looks ahead (default: the onset label). Training rows that
    reach the test period are dropped, so a window longer than the embargo (trades held 20 days) is covered too."""
    settings = settings or get_settings()
    s = settings.params
    days = days if days is not None else trading_days(settings)
    train = df[df["date"] <= fold.train_end]
    window = s.HORIZON + s.PERSIST_MIN + s.GAP_BRIDGE if window is None else window
    train = purge(train, fold, days, window)
    test = df[(df["date"] >= fold.test_start) & (df["date"] <= fold.test_end)]
    return train, test


def calibration_split(train: pd.DataFrame, frac: float = CALIB_FRACTION) -> tuple[pd.DataFrame, pd.DataFrame]:
    """First 80% of training *dates* for fitting, last 20% (time-ordered) for calibration."""
    dates = np.sort(train["date"].unique())
    cut = dates[int(np.floor(len(dates) * (1 - frac)))]
    return train[train["date"] < cut], train[train["date"] >= cut]
