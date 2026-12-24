"""Versions of the market alarm (T25.4). Today's rule stays in the live log; these only count beside it."""

from __future__ import annotations

import pandas as pd

from esw.value import market_alarm as ma

PERIODS = (("2014 to 2023", "2014-01-01", "2023-12-31"), ("2024 to 2026", "2024-01-01", "2026-11-16"))


def two_evenings(on: pd.Series, metal: pd.Series) -> pd.Series:
    """On only when it was on the evening before as well."""
    return on & on.groupby(metal).shift(1, fill_value=False)


def versions(d: pd.DataFrame) -> dict[str, pd.Series]:
    """`d`: the stages table, sorted by metal and date."""
    a, p, m = d["alarm"].astype(bool), d["pressure"].astype(bool), d["metal"]
    today = a | p
    other = d[["metal", "date"]].assign(on=today)
    other["metal"] = other["metal"].map({"gold": "silver", "silver": "gold"})
    o = d[["metal", "date"]].merge(other, on=["metal", "date"], how="left")["on"].eq(True).set_axis(d.index)
    return {
        "today's rule": today,
        "ALARM two evenings": two_evenings(a, m) | p,
        "PRESSURE two evenings": a | two_evenings(p, m),
        "both two evenings": two_evenings(today, m),
        "both metals at once": today & o,
    }


def count(d: pd.DataFrame) -> pd.DataFrame:
    d = d.sort_values(["metal", "date"], ignore_index=True)
    d = d.assign(break_soon=ma.break_soon(d))
    return pd.DataFrame([{"version": n, "years": y} | ma.score(d, on, lo, hi) for n, on in versions(d).items() for y, lo, hi in PERIODS])  # fmt: skip
