"""One table of all judged evenings of the risk screen: Indian gold and silver ETFs, 2014 to 3 November 2026.

A case is one fund on one evening. `p` is the chance the frozen card gave (each year fitted on earlier years), `y` what followed: did a
lasting breakdown of this fund begin within 5 trading days? `known` is the first evening on which that answer was certain."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.value.metals import KEY, fund_days

LEVELS = ("NORMAL", "WATCH", "HIGH")
KNOWN_AFTER = 10  # trading days; the outcome needs 5 + 3 + 1 days (Spec 4.7), one day is added
STORMS = {"October 2025": ("2025-10-01", "2025-10-31"), "January and February 2026": ("2026-01-01", "2026-02-28")}  # fmt: skip


def in_storm(date: pd.Series) -> pd.Series:
    out = pd.Series(False, index=date.index)
    for a, b in STORMS.values():
        out |= date.between(a, b)
    return out


def level(p, watch: float, high: float) -> np.ndarray:
    return np.select([np.asarray(p) >= high, np.asarray(p) >= watch], ["HIGH", "WATCH"], "NORMAL")


def limits(settings: Settings) -> tuple[float, float]:
    v = settings.params_v2
    return v.THR_WATCH["IN"][5], v.THR_HIGH["IN"][5]


def store(settings: Settings) -> Settings:
    """The opened Indian store, to 16 November 2026."""
    from esw.evaluation import held_out
    from esw.value.study import STORE

    return held_out.settings_for(STORE, settings)


def breakdowns(s: Settings) -> pd.DataFrame:
    """Every lasting breakdown since 2014. `real_days`: days beyond the limit without days on which the NAV was an old one (D-073).
    `real`: at least three such days, so the breakdown also exists without the old NAV."""
    e = pd.read_parquet(s.path("derived") / "labels" / "episodes.parquet")
    e = e[e["group"].isin(["IN_GOLD", "IN_SILVER"]) & pd.to_datetime(e["onset"]).ge("2014-01-01")]
    lab = pd.read_parquet(s.path("derived") / "labels" / "daily_labels.parquet", columns=[*KEY, "DD"])
    p = fund_days(s, "2014-01-01")[[*KEY, "nav_old", "fund", "metal"]]
    x = lab[lab["DD"]].merge(p, on=KEY)
    rows = []
    for r in e.itertuples():
        d = x[x["instrument_id"].eq(r.instrument_id) & x["date"].between(r.onset, r.end)]
        rows.append({"instrument_id": r.instrument_id, "fund": d["fund"].iloc[0], "metal": d["metal"].iloc[0], "onset": pd.Timestamp(r.onset), "end": pd.Timestamp(r.end), "direction": r.direction,
                     "peak_dev_bps": r.peak_dev_bps, "days_beyond": len(d), "real_days": int((~d["nav_old"]).sum())})  # fmt: skip
    b = pd.DataFrame(rows).sort_values(["onset", "fund"], ignore_index=True)
    return b.assign(real=b["real_days"].ge(s.params.PERSIST_MIN))


def market_state(settings: Settings) -> pd.DataFrame:
    """Per metal and evening the state of the live alarm: calm, PRESSURE or ALARM. `tense`: not calm."""
    d = pd.read_parquet(settings.path("derived") / "value" / "stages.parquet")
    return d[["metal", "date", "stage"]].assign(tense=d["stage"].ne("calm"))


def add_state(x: pd.DataFrame, state: pd.DataFrame) -> pd.DataFrame:
    x = x.merge(state, on=["metal", "date"], how="left", validate="m:1")
    x["stage"] = x["stage"].fillna("calm")  # five cases on evenings without enough funds
    return x.assign(tense=x["stage"].ne("calm"))


def every_evening(settings: Settings, days: pd.DatetimeIndex) -> pd.DataFrame:
    """The chance on every evening, also while a breakdown is running or has just ended: what a reader of the screen saw."""
    s = store(settings)
    c = pd.read_parquet(settings.path("derived") / "value" / "chances.parquet").rename(columns={"chance": "p"})  # fmt: skip
    p = fund_days(s, "2014-01-01")
    x = c.merge(p[[*KEY, "metal", "fund", "mirae"]], on=KEY)
    x["level"] = level(x["p"], *limits(settings))
    return add_state(x, market_state(settings)).sort_values(["date", "instrument_id"], ignore_index=True)


def load(settings: Settings, days: pd.DatetimeIndex) -> pd.DataFrame:
    """The cases with a known outcome. `y_real`: the same outcome, counting only breakdowns that exist without an old NAV."""
    e = pd.read_parquet(settings.root / "data" / "desk" / "base_exam_risk.parquet", columns=[*KEY, "y"])
    x = every_evening(settings, days).merge(e, on=KEY, validate="1:1")
    x["known"] = days[np.minimum(days.searchsorted(x["date"]) + KNOWN_AFTER, len(days) - 1)]
    b = breakdowns(store(settings))
    x["y_real"] = follows(x, b[b["real"]], days).where(x["y"].eq(1), 0).astype(int)
    x["storm"] = in_storm(x["date"])
    return x


def follows(x: pd.DataFrame, b: pd.DataFrame, days: pd.DatetimeIndex, h: int = 5) -> pd.Series:
    """1 if a breakdown of the fund in `b` begins within `h` trading days after the evening."""
    out = np.zeros(len(x), int)
    at = {i: days.searchsorted(np.sort(g["onset"].to_numpy())) for i, g in b.groupby("instrument_id")}
    pos = days.searchsorted(x["date"])
    for i, k in x.groupby("instrument_id").indices.items():
        if i in at:
            j = np.searchsorted(at[i], pos[k], side="right")
            nxt = np.where(j < len(at[i]), at[i][np.minimum(j, len(at[i]) - 1)], 10**9)
            out[k] = nxt - pos[k] <= h
    return pd.Series(out, index=x.index)
