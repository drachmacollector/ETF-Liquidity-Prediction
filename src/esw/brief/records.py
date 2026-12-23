"""How the signals had done up to a given evening. Every count holds only outcomes that were known that evening, so a brief
of October 2025 shows the record as it stood in October 2025.

Two blocks, never mixed: `exam` = January 2024 to 16 November 2026 (the years of the one page; for the last evening the figures equal
`esw.value.report.facts`), `new` = the days after it, used for no rule. Lines of the live log are judged in `esw.brief.scorecard`."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.brief.desk import FIRST
from esw.value import market_alarm as ma
from esw.value import overpaid as op
from esw.value import premium_call as pc
from esw.value.metals import event_id

THREE_YEARS = 750  # trading days
BREAKDOWN_KNOWN = 9  # 5 days ahead plus the 4 days it takes to see that a breakdown lasts


def known(date: pd.Series, day: pd.Timestamp, days: pd.DatetimeIndex, ahead: int) -> np.ndarray:
    """True where the outcome `ahead` trading days after `date` was known on the evening of `day`."""
    return days.searchsorted(date) + ahead <= days.searchsorted(day)


def _blocks(date: pd.Series, end: pd.Timestamp) -> dict[str, pd.Series]:
    return {"exam": date.ge(FIRST) & date.le(end), "new": date.gt(end)}


def dear_calls(calls: pd.DataFrame, horizon: int = 5) -> pd.DataFrame:
    return calls[calls["horizon"].eq(horizon) & calls["dev_bps"].ge(pc.CALL_BPS)]


def calls(d: dict, day: pd.Timestamp, days: pd.DatetimeIndex, end: pd.Timestamp, horizon: int = 5) -> dict:
    """block -> number of calls, how many came down, average distance before and after; the same for Mirae's two funds."""
    x = dear_calls(d["calls"], horizon)
    x = x[x["fell"].notna() & known(x["date"], day, days, horizon)]
    out = {}
    for name, on in _blocks(x["date"], end).items():
        y = x[on]
        m = y[y["mirae"]]
        out[name] = {
            "calls": len(y), "right": int((y["fell"] > 0).sum()), "before": y["dev_bps"].mean(), "after": (y["dev_bps"] - y["fell"]).mean(),
            "mirae": len(m), "mirae_right": int((m["fell"] > 0).sum()), "evenings": y["date"].nunique(),
            "events": event_id(y["date"], y["metal"], days).nunique() if len(y) else 0,
        }  # fmt: skip
    return out


def spells(stages: pd.DataFrame, day: pd.Timestamp, days: pd.DatetimeIndex) -> pd.DataFrame:
    """Every time the alarm was on since 2024, as known on `day`. A spell without a break is "false" only once the ten trading
    days after its last evening are over; until then it is "open"."""
    x = stages[stages["date"] <= day]
    s = ma.spells(x, x["stage"].ne("calm"), str(FIRST.date()), str(day.date()))
    if s.empty:
        return s
    young = s["outcome"].eq("false") & ~known(s["last evening"], day, days, ma.AHEAD)
    return s.assign(outcome=s["outcome"].mask(young, "open")).sort_values(
        ["first evening", "metal"], ignore_index=True
    )


def alarm(d: dict, day: pd.Timestamp, days: pd.DatetimeIndex, end: pd.Timestamp) -> dict:
    s = spells(d["stages"], day, days)
    out = {}
    for name, on in _blocks(s["first evening"], end).items() if len(s) else ():
        n = s.loc[on, "outcome"].value_counts()
        g = lambda *k, n=n: int(sum(n.get(j, 0) for j in k))  # noqa: E731
        out[name] = {"times": int(on.sum()), "right": g("right"), "false": g("false"), "with": g("same day", "after a break"), "open": g("open")}  # fmt: skip
    none = {"times": 0, "right": 0, "false": 0, "with": 0, "open": 0}
    return {"exam": out.get("exam", none), "new": out.get("new", none), "spells": s}


def other(d: dict, day: pd.Timestamp, days: pd.DatetimeIndex, end: pd.Timestamp, metal: str = "gold") -> dict:  # fmt: skip
    """Buy another fund: episodes and single purchases, in rupees on Rs 1 lakh."""
    x = d["other"]
    x = x[x["metal"].eq(metal) & x["buyer"].notna() & known(x["date"], day, days, 1 + op.SWITCH_HOLD)]
    out = {}
    for name, on in _blocks(x["date"], end).items():
        y = x[on]
        e = y.groupby("event")["buyer"].mean()
        out[name] = {"episodes": len(e), "better": int((e > 0).sum()), "rupees": 10 * e.mean() if len(e) else np.nan,
                     "purchases": len(y), "purchases_better": int((y["buyer"] > 0).sum())}  # fmt: skip
    return out


GROUP = {"gold": "IN_GOLD", "silver": "IN_SILVER"}


def breakdown(d: dict, day: pd.Timestamp, days: pd.DatetimeIndex, level: str, thr: tuple[float, float], metal: str) -> dict:  # fmt: skip
    """How often a lasting breakdown followed within 5 days after evenings of this level, funds of this metal since 2014. Gold and
    silver are never added up: at HIGH the card is about right for silver and far too high for gold (review of P21)."""
    x = d["exam_risk"]
    x = x[x["group"].eq(GROUP[metal])]
    lev = np.where(x["p"] >= thr[1], "HIGH", np.where(x["p"] >= thr[0], "WATCH", "NORMAL"))
    ok = days.searchsorted(x["date"]) + BREAKDOWN_KNOWN <= days.searchsorted(day)
    y, all_ = x.loc[ok & (lev == level), "y"], x.loc[ok, "y"]
    late = x.loc[
        ok & (lev == level) & (days.searchsorted(x["date"]) >= days.searchsorted(day) - THREE_YEARS), "y"
    ]
    return {"n": len(y), "hits": int(y.sum()), "all_n": len(all_), "all_hits": int(all_.sum()), "late_n": len(late), "late_hits": int(late.sum())}  # fmt: skip
