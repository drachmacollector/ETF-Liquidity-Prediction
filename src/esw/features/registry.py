"""Feature registry (P10 T10.1). Each feature is a function of a `FeatureContext` returning a Series
aligned to `ctx.df` (one row per instrument-date of one market)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

import pandas as pd

FAMILY_CODES = {
    1: "GAP",
    2: "CRE",
    3: "CRE",
    4: "LIQ",
    5: "STL",
    6: "UND",
    7: "DEM",
    8: "MKT",
    9: "CAL",
    10: "CTX",
}


@dataclass
class FeatureSpec:
    id: str
    family: str
    markets: set[str]
    core: bool
    lookback: int
    unit: str
    inputs: list[str]
    description: str
    fn: Callable = field(repr=False, default=None)
    missing: str = "null+flag"
    categorical: bool = False

    @property
    def family_no(self) -> int:
        return int(self.id[1:].split("_")[0])


REGISTRY: dict[str, FeatureSpec] = {}

# Features listed in P10 T10.2 that are not built, with the reason (AC-10.1).
OMITTED: dict[str, str] = {
    "f6_roll_window": "USCF/Teucrium roll calendars are not published as dated tables; an approximate window would be invented (D-022)",
}


def feature(
    id: str,
    family: str,
    markets: set[str],
    core: bool,
    lookback: int,
    unit: str,
    inputs: list[str],
    description: str,
    categorical: bool = False,
):
    def deco(fn):
        REGISTRY[id] = FeatureSpec(
            id, family, set(markets), core, lookback, unit, inputs, description, fn, categorical=categorical
        )
        return fn

    return deco


@dataclass
class FeatureContext:
    """Inputs for one market, already restricted to what is known at each row's decision time."""

    market: str
    df: pd.DataFrame  # one row per (instrument_id, date); pricing + px + nav columns
    series: pd.DataFrame  # as-of joined external series, aligned to df rows (columns = series_id)
    events: pd.DataFrame  # operational events
    capacity: pd.DataFrame
    calendars: dict[str, pd.DatetimeIndex]
    instruments: pd.DataFrame
    listing_mic: str = "XNYS"

    def grp(self, col: str):
        return self.df.groupby("instrument_id", sort=False)[col]
