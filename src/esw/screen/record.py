"""How often a level of the frozen card came true in a calm and in a tense market, counting only outcomes known on the evening shown.
A count, not a forecast."""

from __future__ import annotations

import pandas as pd

from esw.brief import records
from esw.config import Settings
from esw.screen import cases

SINCE = pd.Timestamp("2024-01-01")
FEW = 10


def count(d: dict, day: pd.Timestamp, days: pd.DatetimeIndex, metal: str, level: str, s: Settings) -> dict[str, tuple[int, int]]:  # fmt: skip
    """market -> (cases, followed) since 2024. `d`: the desk tables."""
    x = d["exam_risk"]
    x = x[x["group"].eq(records.GROUP[metal]) & x["date"].ge(SINCE)]
    x = x[records.known(x["date"], day, days, records.BREAKDOWN_KNOWN)]
    x = x[cases.level(x["p"], *cases.limits(s)) == level]
    st = d["stages"].loc[d["stages"]["metal"].eq(metal)].set_index("date")["stage"]
    tense = x["date"].map(st).fillna("calm").ne("calm")
    return {k: (int((tense == v).sum()), int(x.loc[tense == v, "y"].sum())) for k, v in (("calm", False), ("tense", True))}  # fmt: skip


def sentence(c: dict[str, tuple[int, int]], metal: str, level: str, now: str) -> str:
    """`now`: "calm" or "tense" on the evening shown."""
    if sum(n for n, _ in c.values()) < FEW:
        return ""
    part = {k: f"{h:,} of {n:,} cases" if n else "no case yet" for k, (n, h) in c.items()}
    return f"It depends on the whole market. {metal.capitalize()} ETFs at {level} since 2024: a breakdown followed in {part['calm']} while the {metal} ETF market was calm, and in {part['tense']} while it was under pressure or in alarm. Tonight it is {'calm' if now == 'calm' else 'under pressure or in alarm'}. Most breakdowns fall into two storms, so this is a count and not a forecast."  # fmt: skip
