"""P18: the closest past incident of the catalogue.

**Signature** of a fund and day: how rare the evidence for each cause was (`tags.rarity`, on a log scale, 0 = nothing), average
of the last 5 trading days. **Signature of an incident:** the same average over its funds and its first 5 trading days.
**Distance:** cosine distance of the signatures, +0.5 if one is dear and the other cheap, +0.25 if the kind of fund
differs (numbers from the archived plan, not tuned). An incident counts only if the public knew of it before the day and its
first 5 days were over.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from esw.explain.tags import FAMILIES, pick

DAYS = 5
KIND = {
    "US_COMM_PHYS": "metal", "IN_GOLD": "metal", "IN_SILVER": "metal", "US_COMM_FUT": "commodity future", "US_BOND": "bond",
    "IN_DEBT": "bond", "US_INTL": "equity", "US_CTRL": "equity", "IN_INTL": "equity", "IN_CTRL": "equity",
}  # fmt: skip
SIDE = {"PREMIUM": 1, "DISCOUNT": -1, "BOTH": 0}
OTHER_SIDE, OTHER_KIND = 0.5, 0.25


def strength(r: pd.DataFrame) -> pd.DataFrame:
    """Rarity on a scale where 1 day in 10 = 1, 1 day in 100 = 2."""
    return -np.log10(r[FAMILIES])


def smooth(r: pd.DataFrame, days: int = DAYS) -> pd.DataFrame:
    """Average signature of the last `days` rows of each fund. `r`: instrument_id, date and one rarity per cause."""
    r = r.sort_values(["instrument_id", "date"])
    s = (
        strength(r)
        .groupby(r["instrument_id"])
        .rolling(days, min_periods=1)
        .mean()
        .reset_index(level=0, drop=True)
    )
    return pd.concat([r[["instrument_id", "date", "group"]], s.reindex(r.index)], axis=1)


def incident_window(r: pd.DataFrame, inc, days: pd.DatetimeIndex, window: str = "start") -> pd.DataFrame:
    """Rows of the incident's funds in its first 5 trading days (`start`) or in the 5 days up to its anchor (`before`)."""
    if window == "start":
        i = days.searchsorted(pd.Timestamp(inc.approx_onset))
        span = days[i : i + DAYS]
    else:
        i = days.searchsorted(pd.Timestamp(inc.analogue_anchor_date), side="right")
        span = days[max(0, i - DAYS) : i]
    return r[r["instrument_id"].isin(str(inc.instrument_ids).split(";")) & r["date"].isin(span)]


def library(r: dict[str, pd.DataFrame], incidents: pd.DataFrame, days: dict[str, pd.DatetimeIndex], window: str = "start") -> pd.DataFrame:  # fmt: skip
    """One row per incident with data: signature, tag, and `known` = first day on which it may be used."""
    rows = []
    for inc in incidents.itertuples(index=False):
        w = incident_window(r[inc.market], inc, days[inc.market], window)
        if w.empty:
            continue
        s = strength(w).mean()
        t = pick((10.0**-s).to_frame().T).iloc[0]
        public = pd.Timestamp(inc.first_public_known_at).tz_localize(None).normalize()
        rows.append(
            {"incident_id": inc.incident_id, "name": re.sub(r" \((near-miss|candidate)\)$", "", inc.name), "market": inc.market, "group": inc.group,
             "cause": inc.primary_family, "direction": SIDE[inc.direction], "onset": pd.Timestamp(inc.approx_onset),
             "known": max(public, w["date"].max()), "rows": len(w), "funds": w["instrument_id"].nunique(),
             **s.to_dict(), "tag": t["tag"], "tag_rarity": t["tag_rarity"], "second": t["second"]}
        )  # fmt: skip
    return pd.DataFrame(rows)


def distances(sig: np.ndarray, side: np.ndarray, kind: np.ndarray, lib: pd.DataFrame) -> np.ndarray:
    b = lib[FAMILIES].to_numpy(float)
    norm = np.linalg.norm(sig, axis=1)[:, None] * np.linalg.norm(b, axis=1)[None, :]
    cos = np.where(norm > 0, sig @ b.T / np.where(norm > 0, norm, 1), 0.0)
    other = np.asarray(side)[:, None] * lib["direction"].to_numpy()[None, :] < 0
    kinds = np.asarray(kind)[:, None] != lib["group"].map(KIND).to_numpy()[None, :]
    return 1 - cos + OTHER_SIDE * other + OTHER_KIND * kinds


def closest(d: pd.DataFrame, lib: pd.DataFrame) -> pd.DataFrame:
    """`d`: date, group, `side` and the smoothed signature. Closest incident known before each day, and the second one."""
    x = distances(
        d[FAMILIES].to_numpy(float), d["side"].to_numpy(float), d["group"].map(KIND).to_numpy(), lib
    )
    x = np.where(d["date"].to_numpy()[:, None] > lib["known"].to_numpy()[None, :], x, np.inf)
    order = np.argsort(x, axis=1, kind="stable")
    rows, out = np.arange(len(d)), pd.DataFrame(index=d.index)
    for j, n in enumerate(("incident", "incident_2")):
        if j >= len(lib):
            out[n] = None
            continue
        k = order[:, j]
        out[n] = np.where(np.isfinite(x[rows, k]), lib["incident_id"].to_numpy(object)[k], None)
        out[f"{n}_distance"] = np.where(np.isfinite(x[rows, k]), x[rows, k], np.nan)
    return out
