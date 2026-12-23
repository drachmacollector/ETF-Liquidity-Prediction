"""The single point-in-time accessor for feature code (System Specification §7).

`decision_times(dates, market)` gives τ(t): 08:00 local time on the next trading day of the listing
market. `as_of(table, decision_time)` returns rows with `known_at ≤ decision_time`. `asof_series`
aligns each external series to decision times (latest value known by τ(t)).
"""

from __future__ import annotations

import pandas as pd

from esw.config import Settings, get_settings

TZ = {"US": "America/New_York", "IN": "Asia/Kolkata"}
MIC = {"US": "XNYS", "IN": "XNSE"}


def _curated(name: str, settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    return pd.read_parquet(settings.path("curated") / f"{name}.parquet")


def as_of(
    table: str | pd.DataFrame, decision_time: pd.Timestamp, settings: Settings | None = None
) -> pd.DataFrame:
    df = _curated(table, settings) if isinstance(table, str) else table
    return df[df["known_at"] <= decision_time]


def trading_days(market: str, settings: Settings | None = None) -> pd.DatetimeIndex:
    cal = _curated("calendar", settings)
    c = cal[(cal["market"] == MIC[market]) & cal["is_trading"]]
    return pd.DatetimeIndex(sorted(c["date"]))


def decision_times(dates: pd.Series, market: str, days: pd.DatetimeIndex) -> pd.Series:
    """τ(t) = 08:00 local on the next trading day after t."""
    idx = days.searchsorted(pd.to_datetime(dates), side="right")
    idx = idx.clip(max=len(days) - 1)
    nxt = pd.Series(days[idx], index=dates.index)
    local = (nxt + pd.Timedelta(hours=8)).dt.tz_localize(TZ[market])
    return local.dt.tz_convert("UTC")


def asof_series(series: pd.DataFrame, ids: list[str], tau: pd.Series) -> pd.DataFrame:
    """For each τ (aligned to rows), the latest value of each series with known_at ≤ τ. Of several values published at the
    same moment (weekly reports after a shutdown) the one for the latest day counts (I-018)."""
    t = pd.to_datetime(tau, utc=True).astype("datetime64[ns, UTC]").reset_index(drop=True)
    left = pd.DataFrame({"tau": t, "_row": range(len(tau))}).sort_values("tau")
    out = pd.DataFrame(index=range(len(tau)))
    for sid in ids:
        s = series[series["series_id"] == sid]
        s = s.sort_values(["known_at", "date"] if "date" in s else "known_at", kind="stable")[
            ["known_at", "value"]
        ]
        s = s.assign(known_at=pd.to_datetime(s["known_at"], utc=True).astype("datetime64[ns, UTC]"))
        if s.empty:
            out[sid] = float("nan")
            continue
        m = pd.merge_asof(
            left,
            s.rename(columns={"known_at": "tau_k"}),
            left_on="tau",
            right_on="tau_k",
            direction="backward",
        )
        out.loc[m["_row"].values, sid] = m["value"].values
    out.index = tau.index
    return out
