"""The plain correction (T25.2): what really followed on earlier evenings like this one.

Evenings like this one = same metal, same level of the frozen card (NORMAL, WATCH, HIGH), same market (calm or tense). Few cases say
little, so the share is pulled towards that of both metals together, and that one towards the share of the level as a whole. How hard it is
pulled depends on the number of different months, not of fund-days: 160 fund-days of one storm are one piece of evidence, not 160.

Only cases whose outcome was known on the evening count. Nothing else is fitted."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from esw.screen.cases import LEVELS


@dataclass(frozen=True)
class Rule:
    states: str = "two"  # "none": level only; "two": calm or tense; "three": calm, PRESSURE, ALARM
    years: float | None = None  # memory: only cases of the last so many years
    pull: float = 5.0  # as strong as so many months of evidence


CANDIDATES = {f"{s}, {'all years' if y is None else f'{y} years'}": Rule(s, y) for s in ("none", "two") for y in (None, 5, 3)}  # fmt: skip


def _state(x: pd.DataFrame, rule: Rule) -> np.ndarray:
    if rule.states == "none":
        return np.full(len(x), "any", object)
    return x["stage"].to_numpy(object) if rule.states == "three" else np.where(x["tense"], "tense", "calm")


def _one(y: np.ndarray, month: np.ndarray, prior: float, pull: float) -> float:
    if not len(y):
        return prior
    n = len(np.unique(month))
    return (n * y.mean() + pull * prior) / (n + pull)


def table(past: pd.DataFrame, rule: Rule, y: str = "y") -> pd.DataFrame:
    """The table in force: chance per metal, level and state from `past`, with the cases behind it."""
    st, v, mo = _state(past, rule), past[y].to_numpy(float), past["date"].to_numpy("datetime64[M]")
    lev, met = past["level"].to_numpy(object), past["metal"].to_numpy(object)
    states = {"none": ["any"], "two": ["calm", "tense"], "three": ["calm", "PRESSURE", "ALARM"]}[rule.states]
    rows = []
    for a in LEVELS:
        i = lev == a
        whole = v[i].mean() if i.any() else np.nan
        for s in states:
            j = i & (st == s)
            both = _one(v[j], mo[j], whole, rule.pull) if rule.states != "none" else whole
            for m in ("gold", "silver"):
                k = j & (met == m)
                rows.append({"metal": m, "level": a, "state": s, "chance": _one(v[k], mo[k], both, rule.pull), "cases": int(k.sum()), "followed": int(v[k].sum()), "months": len(np.unique(mo[k])), "both_metals": both})  # fmt: skip
    return pd.DataFrame(rows)


def apply(x: pd.DataFrame, t: pd.DataFrame, rule: Rule) -> np.ndarray:
    key = pd.MultiIndex.from_arrays([x["metal"], x["level"], _state(x, rule)])
    return t.set_index(["metal", "level", "state"])["chance"].reindex(key).to_numpy(float)


def window(past: pd.DataFrame, end: pd.Timestamp, rule: Rule) -> pd.DataFrame:
    if rule.years is None:
        return past
    return past[past["date"] >= end - pd.Timedelta(days=round(365.25 * rule.years))]


class _Counts:
    """Cases, outcomes and different months per cell in a stretch of rows ordered by date."""

    def __init__(self, cell: np.ndarray, y: np.ndarray, month: np.ndarray):
        self.at = {}
        for c in np.unique(cell):
            i = np.nonzero(cell == c)[0]
            first = np.r_[True, month[i][1:] != month[i][:-1]]
            self.at[c] = (i, np.r_[0, np.cumsum(y[i])], np.r_[0, np.cumsum(first)], np.r_[first, True])

    def between(self, c, lo: np.ndarray, hi: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        if c not in self.at:
            z = np.zeros(len(lo))
            return z, z, z
        i, y, m, first = self.at[c]
        a, b = np.searchsorted(i, lo), np.searchsorted(i, hi)
        n = b - a
        return n, y[b] - y[a], m[b] - m[a] + ((n > 0) & ~first[a])


def known_on_the_day(x: pd.DataFrame, cases: pd.DataFrame, rule: Rule, y: str = "y") -> np.ndarray:
    """Corrected chance of every row of `x` from the cases whose outcome was known on its evening. The same as `table` and `apply` evening
    by evening (tested), computed for all evenings at once."""
    c = cases.sort_values("date", kind="stable")
    days = np.sort(x["date"].unique())
    hi = np.searchsorted(c["known"].to_numpy(), days, side="right")  # `known` rises with `date`
    lo = np.zeros(len(days), int)
    if rule.years is not None:
        lo = np.minimum(np.searchsorted(c["date"].to_numpy(), days - pd.Timedelta(days=round(365.25 * rule.years)).to_timedelta64()), hi)  # fmt: skip

    def pulled(n, s, m, prior):
        return np.where(n > 0, (m * s / np.maximum(n, 1) + rule.pull * prior) / (m + rule.pull), prior)

    v, mo = c[y].to_numpy(float), c["date"].to_numpy("datetime64[M]")
    lev, st, met = c["level"].to_numpy(str), _state(c, rule).astype(str), c["metal"].to_numpy(str)
    join = lambda *p: np.array(["|".join(q) for q in zip(*p, strict=True)])  # noqa: E731
    whole, both, own = (_Counts(k, v, mo) for k in (lev, join(lev, st), join(lev, st, met)))
    day = np.searchsorted(days, x["date"].to_numpy())
    out = np.full(len(x), np.nan)
    keys = pd.Series(join(x["level"].to_numpy(str), _state(x, rule).astype(str), x["metal"].to_numpy(str)))
    for k, i in keys.groupby(keys).indices.items():
        a, s, _ = k.split("|")
        n, h, _ = whole.between(a, lo, hi)
        chance = np.where(n > 0, h / np.maximum(n, 1), np.nan)
        if rule.states != "none":
            chance = pulled(*both.between(f"{a}|{s}", lo, hi), chance)
        out[i] = pulled(*own.between(k, lo, hi), chance)[day[i]]
    return out
