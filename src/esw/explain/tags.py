"""P18: which part of the price chain is under strain? One cause per fund and day, or "no single cause stands out".

**Rule.** Every cause has one or two indicators (`EVIDENCE`), chosen by reasoning before any comparison with the incident
list. For each indicator: on what share of all earlier fund-days of the market was it at least as high as today? That
share, times the number of indicators of the cause, is the cause's rarity; the smaller, the stronger the evidence. A
documented stop of new units or an unplanned closing of the home market is a fact, not a statistic, and counts as rare as
1 in 1,000 (`FACT`). The rarest cause is the tag if it is as rare as 1 day in 20 (`LIMIT`), otherwise there is no tag. A
second cause is named if it passes the same limit.

"Earlier" = all days of the market before 1 January of the day's year, so a tag never uses later data.

**Why not the card's points (the first plan)?** The breakdown cards hold 6 to 8 signals, none about new units and none
about an outdated NAV. Points can therefore never name the two causes behind most listed incidents. The points rule is
kept as `points_tag` and reported beside this one.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

LIMIT = 0.05
FACT = 0.001
FACTS = {"f3_constraint_active", "f5_unsched_closure_active"}
# cause -> indicator -> +1 (high values are the evidence) or 0 (either side)
EVIDENCE: dict[str, dict[str, int]] = {
    "CRE": {"f3_constraint_active": 1, "f2_prem_no_creation5": 1},
    "STL": {"f5_unsched_closure_active": 1, "f5_absdiv_mean5_z": 1},
    "UND": {"f6_lp_z": 0, "f6_und_rv20_z": 1},
    "LIQ": {"f4_edge_spread21_z": 1, "f4_amihud20_z": 1},
    "DEM": {"f7_turnover_surge5": 1, "f13_cot_mm_net_z": 0},
    "MKT": {"f8_global_vix_z": 1, "f8_local_vol_z": 1},
    "BAS": {"f11_mispr_z": 0, "f11_backw_run": 1},
}
FAMILIES = list(EVIDENCE)
NONE = "NONE"
# card signal -> cause, for the points rule (own-gap signals and gold volatility name no cause)
SIGNAL_FAMILY = {
    "f4_edge_spread21_z": "LIQ", "f8_us_credit_chg20": "MKT", "f8_global_vix_z": "MKT", "f12_gvz_z": "MAC",
    "s_lp_z": "UND", "s_ret_px5": "DEM",
}  # fmt: skip
MIN_REFERENCE = 1000


def rarity(d: pd.DataFrame) -> pd.DataFrame:
    """`d`: all fund-days of one market with `date` and the indicators. Returns one column per cause: how rare today's
    evidence was in earlier years (1 = nothing unusual or unknown)."""
    year = d["date"].dt.year.to_numpy()
    out = pd.DataFrame(1.0, index=d.index, columns=FAMILIES)
    for fam, inds in EVIDENCE.items():
        have = [k for k in inds if k in d]
        for k in have:
            v = d[k].to_numpy(float)
            v = np.abs(v) if inds[k] == 0 else v
            r = np.ones(len(v))
            if k in FACTS:
                r[v >= 1] = FACT
            else:
                for y in np.unique(year):
                    ref = np.sort(v[(year < y) & np.isfinite(v)])
                    now = (year == y) & np.isfinite(v) & (v > 0)
                    if len(ref) >= MIN_REFERENCE:
                        above = len(ref) - np.searchsorted(ref, v[now], side="left")
                        r[now] = np.minimum(len(have) * (above + 1) / (len(ref) + 1), 1.0)
            out[fam] = np.minimum(out[fam], r)
    return out


def pick(r: pd.DataFrame) -> pd.DataFrame:
    """Tag, second cause and the rarity of the tag, from a table with one rarity per cause."""
    v = r[FAMILIES].to_numpy(float)
    order = np.argsort(v, axis=1, kind="stable")
    rows = np.arange(len(v))
    names = np.array(FAMILIES, object)
    a, b = v[rows, order[:, 0]], v[rows, order[:, 1]]
    return pd.DataFrame(
        {"tag": np.where(a <= LIMIT, names[order[:, 0]], NONE), "tag_rarity": a,
         "second": np.where(b <= LIMIT, names[order[:, 1]], NONE)}, index=r.index
    )  # fmt: skip


def points_tag(pts: pd.DataFrame) -> pd.Series:
    """The first plan: the cause whose card signals added the most points (columns `pts_<signal>`)."""
    fam = pd.DataFrame(index=pts.index)
    for c in pts:
        f = SIGNAL_FAMILY.get(c.removeprefix("pts_"))
        if f:
            fam[f] = fam.get(f, 0.0) + pts[c]
    best = fam.max(axis=1)
    return fam.fillna(-np.inf).idxmax(axis=1).where(best > 0, NONE)


def largest_z(d: pd.DataFrame) -> pd.Series:
    """The simple rule of the archived plan: the cause whose key indicator is highest in units of its usual swing."""
    key = {"CRE": "f2_so_chg20_z", "STL": "f5_absdiv_mean5_z", "UND": "f6_und_rv20_z", "LIQ": "f4_edge_spread21_z",
           "DEM": "f4_volume_z", "MKT": "f8_global_vix_z"}  # fmt: skip
    x = pd.DataFrame({f: d[k] if k in d else np.nan for f, k in key.items()}, index=d.index)
    x["CRE"] = x["CRE"].where(~d["f3_constraint_active"].eq(1), np.inf)
    return x.fillna(-np.inf).idxmax(axis=1).where(x.max(axis=1) > 0, NONE)


def pooled(r: pd.DataFrame) -> pd.Series:
    """One rarity per cause for several funds and days together: the middle one on the log scale."""
    return np.exp(np.log(r[FAMILIES]).mean())
