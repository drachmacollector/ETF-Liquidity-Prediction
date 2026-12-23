"""One table of all Indian gold and silver ETFs, one row per fund and trading day, shared by the P20 modules."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.labels.reversion import elevated_state

METAL = {"IN_GOLD": "gold", "IN_SILVER": "silver"}
KEY = ["instrument_id", "date"]
EVENT_DAYS = 5  # a new event starts when the signal comes more than 5 trading days after the last one (D-068)
CRORE = 1e7


def nav_not_renewed(p: pd.DataFrame, london_days) -> pd.Series:
    """True on days whose NAV describes an older day: London closed while the NAV was struck on its price (until 31 March 2026),
    or the NAV of most funds of the metal did not move at all. The gap of such a day is no premium (review of P20)."""
    old = p["nav_basis"].eq("in_import_parity") & ~p["date"].isin(london_days)
    still = p["ret_nav"].abs().lt(5e-5).where(p["ret_nav"].notna()).astype(float)
    return old | still.groupby([p["group"], p["date"]]).transform("mean").gt(0.5)


def fund_days(settings: Settings, start: str = "2010-01-01") -> pd.DataFrame:
    """`avg` is the day's average traded price (money traded / units traded). `dev_bps` = premium at the close minus the
    fund's usual premium (known the evening before), `dev_avg` the same with the average price. `dear_call`: the premium is
    unusual for this fund (project definition E: twice its usual swing and outside its one-year range). On days with an old NAV
    (`nav_old`) nothing is unusual, and `gap_bps` and `dev_avg` are missing."""
    p = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=[*KEY, "group", "low", "high", "close", "volume", "traded_value", "nav", "nav_basis", "ret_nav", "valid", "lock_class", "prem_bps", "b_bps", "s_bps", "dev_bps",
                 "z", "band_lo_bps", "band_hi_bps"],
        filters=[("group", "in", list(METAL)), ("date", ">=", pd.Timestamp(start))],
    )  # fmt: skip
    inst = pd.read_parquet(settings.path("curated") / "instrument.parquet").set_index("instrument_id")
    p = p.sort_values(KEY, ignore_index=True)
    p["metal"] = p["group"].map(METAL)
    p["fund"] = p["instrument_id"].map(inst["ticker"])
    p["mirae"] = p["instrument_id"].map(inst["is_mirae"]).eq(True)
    p["crore"] = p["traded_value"].fillna(0) / CRORE
    avg = p["traded_value"] / p["volume"].where(p["volume"] > 0)
    inside = avg.between(0.995 * p["low"], 1.005 * p["high"])  # a wrong unit or value row must not enter
    p["avg"] = avg.where(inside)
    cal = pd.read_parquet(
        settings.path("curated") / "calendar.parquet", columns=["market", "date", "is_trading"]
    )
    p["nav_old"] = nav_not_renewed(p, cal.loc[cal["market"].eq("XLON") & cal["is_trading"], "date"])
    p["gap_bps"] = p["dev_bps"].mask(p["nav_old"])
    p["dev_avg"] = (1e4 * (p["avg"] / p["nav"].where(p["prem_bps"].notna()) - 1) - p["b_bps"]).mask(
        p["nav_old"]
    )
    v2 = settings.params_v2
    e = elevated_state(
        p["prem_bps"], p["b_bps"], p["s_bps"], p["band_lo_bps"], p["band_hi_bps"], v2.ELEV_Z, v2.ELEV_MIN_BPS, p["valid"]
    )  # fmt: skip
    p["unusual"] = e["E"].to_numpy() & ~p["nav_old"].to_numpy()
    return p


def ahead(p: pd.DataFrame, horizons=(1, 3, 5)) -> pd.DataFrame:
    """Adds `fell_h`: by how many bps the premium is lower h trading days later (negative = it rose)."""
    g = p.groupby("instrument_id")["prem_bps"]
    return p.assign(**{f"fell_{h}": p["prem_bps"] - g.shift(-h) for h in horizons})


def event_id(date: pd.Series, metal: pd.Series, days: pd.DatetimeIndex, quiet: int = EVENT_DAYS) -> pd.Series:
    """Name of the market event of each row: metal and running number."""
    out = pd.Series("", index=date.index, dtype=object)
    for m, i in metal.groupby(metal).groups.items():
        u = np.sort(date[i].unique())
        n = np.cumsum(np.r_[True, np.diff(days.searchsorted(u)) > quiet])
        out[i] = m + " " + date[i].map(dict(zip(u, n, strict=True))).astype(str).str.zfill(3)
    return out


def wide(p: pd.DataFrame, metal: str, columns) -> dict[str, pd.DataFrame]:
    x = p[p["metal"].eq(metal)]
    return {c: x.pivot(index="date", columns="fund", values=c) for c in columns}
