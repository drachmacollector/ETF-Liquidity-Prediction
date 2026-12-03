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


@dataclass(frozen=True)
class Fold:
    year: int
    train_end: pd.Timestamp  # last training date (first trading day of the year minus EMBARGO)
    test_start: pd.Timestamp
    test_end: pd.Timestamp
    role: str  # tuning | confirmation | lockbox


def trading_days(settings: Settings, mic: str = "XNYS") -> pd.DatetimeIndex:
    cal = pd.read_parquet(settings.path("curated") / "calendar.parquet")
    c = cal[(cal["market"] == mic) & cal["is_trading"]]
    return pd.DatetimeIndex(sorted(c["date"]))


def make_fold(year: int, days: pd.DatetimeIndex, embargo: int, role: str) -> Fold:
    i0 = days.searchsorted(pd.Timestamp(f"{year}-01-01"))
    i1 = days.searchsorted(pd.Timestamp(f"{year + 1}-01-01")) - 1
    return Fold(year, days[i0 - embargo], days[i0], days[i1], role)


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
    df: pd.DataFrame, fold: Fold, settings: Settings | None = None, days: pd.DatetimeIndex | None = None
) -> tuple[pd.DataFrame, pd.DataFrame]:
    settings = settings or get_settings()
    s = settings.params
    days = days if days is not None else trading_days(settings)
    train = df[df["date"] <= fold.train_end]
    train = purge(train, fold, days, s.HORIZON + s.PERSIST_MIN + s.GAP_BRIDGE)
    test = df[(df["date"] >= fold.test_start) & (df["date"] <= fold.test_end)]
    return train, test


def calibration_split(train: pd.DataFrame, frac: float = CALIB_FRACTION) -> tuple[pd.DataFrame, pd.DataFrame]:
    """First 80% of training *dates* for fitting, last 20% (time-ordered) for calibration."""
    dates = np.sort(train["date"].unique())
    cut = dates[int(np.floor(len(dates) * (1 - frac)))]
    return train[train["date"] < cut], train[train["date"] >= cut]
