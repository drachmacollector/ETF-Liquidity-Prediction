"""P26: sell the near fund, buy the 12-month fund of the same oil or gas (config/oilgas_rule.md, part C)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.oilgas import curve as C

PAIRS = {"oil": ("USO", "USL", "CL"), "gas": ("UNG", "UNL", "NG")}
HALF_SPREAD = {"USO": 2.0, "USL": 20.0, "UNG": 5.0, "UNL": 30.0}  # bps of a trade
BORROW = {"USO": 5.0, "UNG": 2.0}  # % a year
BETA_DAYS, BETA_STEP = 60, 3


@dataclass(frozen=True)
class Rule:
    name: str
    min_distance: float | None  # % between the first two contracts; None = always
    short: bool = True  # False: a holder of the near fund changes into the far one


RULES = {"A": Rule("A", 1.0), "B": Rule("B", None), "C": Rule("C", 1.0, short=False)}


def decisions(
    settings: Settings, root: str, end: pd.Timestamp, distance: pd.Series, days: pd.DatetimeIndex
) -> pd.DataFrame:
    """One row per change of contracts: first trading day on or after two weeks before the last trading day, and the distance
    between the first two contracts at that day's settlement (at most three trading days old)."""
    out = []
    for x in C.expiries(root, settings):
        i = int(days.searchsorted(x - pd.Timedelta(days=14)))
        if i < 1 or i >= len(days) - 1 or x < days[0]:
            continue
        d = distance.dropna().loc[days[max(0, i - 3)] : days[i]]
        out.append({"expiry": x, "i": i, "date": days[i], "distance": d.iloc[-1] if len(d) else np.nan})
    return pd.DataFrame(out).drop_duplicates("i", keep="last")


def beta(px: pd.DataFrame, i: int, near: str, far: str) -> float:
    r = np.log(px[[near, far]].iloc[max(0, i - BETA_DAYS) : i + 1]).diff(BETA_STEP).dropna()
    return float(np.polyfit(r[far], r[near], 1)[0]) if len(r) >= 40 else np.nan


def months(settings: Settings, which: str, rule: Rule, end: pd.Timestamp, distance: pd.Series, cost: float = 1.0, fee: float = 1.0, at: str = "price") -> pd.DataFrame:  # fmt: skip
    """One row per month in which the position is open. Decision after the settlement of day i, trade at the closing price of the next
    day, held to the close after the next decision. All in % of the near leg. `at="nav"`: as if traded at the value."""
    near, far, root = PAIRS[which]
    px = C.prices(settings, end)[[near, far]].dropna()
    val = C.navs(settings, end)[[near, far]].drop(C.faulty_nav_days(settings, end), errors="ignore").reindex(px.index) if at == "nav" else px  # fmt: skip
    vol = C.prices(settings, end, "volume")[far].reindex(px.index) * px[far]
    bill = C.series(settings, ["ust3m"])["ust3m"]
    d = decisions(settings, root, end, distance, px.index)
    rows = []
    for (_, a), (_, b) in zip(d.iloc[:-1].iterrows(), d.iloc[1:].iterrows(), strict=True):
        i, j = int(a["i"]) + 1, int(b["i"]) + 1
        if j >= len(px):
            continue
        be = beta(px, i - 1, near, far) if rule.short else 1.0
        on = rule.min_distance is None or a["distance"] >= rule.min_distance
        rn, rf = (float(val[f].iloc[j] / val[f].iloc[i] - 1) * 100 for f in (near, far))
        span = (px.index[j] - px.index[i]).days
        tb = float(bill.dropna().asof(px.index[i])) * span / 360
        rows.append({"date": a["date"], "enter": px.index[i], "leave": px.index[j], "distance": a["distance"], "beta": be, "on": bool(on and np.isfinite(be)), "near": rn, "far": rf, "days": span, "bill": tb, "traded_far": float(min(vol.iloc[i], vol.iloc[j]))})  # fmt: skip
    t = pd.DataFrame(rows)
    on = t["on"].to_numpy()
    first = on & ~np.r_[False, on[:-1]]
    last = on & ~np.r_[on[1:], False]
    t["gross"] = (
        -(t["near"] - t["bill"]) + t["beta"] * (t["far"] - t["bill"]) if rule.short else t["far"] - t["near"]
    )
    trade = HALF_SPREAD[near] / 100 + t["beta"] * HALF_SPREAD[far] / 100
    drift = (t["beta"].shift(-1) - t["beta"]).abs().fillna(0) + (t["far"] - t["near"]).abs() / 100
    keep = np.where(last, 0.0, drift * HALF_SPREAD[far] / 100) if rule.short else 0.0
    t["cost"] = cost * (trade * (first.astype(int) + last.astype(int)) + keep)
    t["fee"] = fee * BORROW[near] * t["days"] / 365 if rule.short else 0.0
    t["net"] = t["gross"] - t["cost"] - t["fee"]
    t["episode"] = np.cumsum(first)
    return t[on].reset_index(drop=True)


def distance_from_eia(settings: Settings, root: str, end: pd.Timestamp) -> pd.Series:
    a, b = C.EIA[root]
    s = C.series(settings, [a, b]).loc[: min(end, C.EIA_END)].dropna()
    return 100 * np.log(s[b] / s[a].where(s[a] > 0))
