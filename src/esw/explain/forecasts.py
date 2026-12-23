"""P18: the full explanation of the two forecasts: will the gap close, and is a lasting breakdown coming.

Records use only earlier forecasts whose 5 days were over before the day in question.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.explain.reasons import money, percent, templates

BANDS = (
    (0.0, 0.3, "below 30%"),
    (0.3, 0.5, "30 to 50%"),
    (0.5, 0.7, "50 to 70%"),
    (0.7, 1.01, "70% or more"),
)
LEVELS = ("normal", "WATCH", "HIGH")
MIN_CASES = 20
THREE_YEARS = 750  # trading days
LOOSE = 0.5  # distance above which a past incident is called not really similar
MAIN = 5
BRK_KNOWN = 9  # 5 days ahead plus the 4 days it takes to see that a breakdown lasts


def known_record(
    key: np.ndarray, y: pd.Series, day: np.ndarray, horizon: int, back: int | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """For every row: number of earlier rows with the same key whose window is over and whose outcome is known, and how
    many of them were yes. `back`: only rows of the last `back` trading days."""
    k = y.notna().to_numpy()
    n, hits = np.zeros(len(y), int), np.zeros(len(y), int)
    for v in np.unique(key):
        i, j = np.nonzero(key == v)[0], np.nonzero((key == v) & k)[0]
        j = j[np.argsort(day[j], kind="stable")]
        total = np.r_[0, np.cumsum(y.to_numpy(float)[j])].astype(int)
        at = np.searchsorted(day[j] + horizon, day[i], side="left")
        first = np.searchsorted(day[j], day[i] - back, side="left") if back else np.zeros(len(i), int)
        first = np.minimum(first, at)
        n[i], hits[i] = at - first, total[at] - total[first]
    return n, hits


def _late(n: np.ndarray, hits: np.ndarray) -> list[str]:
    t = templates()["record"]
    return [
        t["late"].format(hits=h, n=f"{m:,}") if m else t["late_none"] for m, h in zip(n, hits, strict=True)
    ]


def band(p: np.ndarray) -> np.ndarray:
    return np.select([(p >= a) & (p < b) for a, b, _ in BANDS], range(len(BANDS)), len(BANDS) - 1)


def levels(p: np.ndarray, watch: float, high: float) -> np.ndarray:
    return np.where(p >= high, 2, np.where(p >= watch, 1, 0))


def _date(d) -> str:
    return f"{pd.Timestamp(d):%d %b %Y}"


def explain_rev(d: pd.DataFrame, names: pd.Series, market: str) -> pd.DataFrame:
    """`d`: points table with reasons, `y` (closed within 5 days) and `day` (trading-day number). Adds the texts."""
    t = templates()
    b = band(d["p_h5"].to_numpy())
    n, hits = known_record(b, d["y"], d["day"].to_numpy(), MAIN)
    late = _late(*known_record(b, d["y"], d["day"].to_numpy(), MAIN, THREE_YEARS))
    rows = []
    for r, k, m, h, u in zip(d.itertuples(index=False), b, n, hits, late, strict=True):
        side = "higher" if r.gap_bps > 0 else "lower"
        case, risk = t["case"]["none"], t["risk"]["rev"] if r.p_h5 >= 0.5 else t["risk"]["rev_low"]
        if isinstance(r.case_fund, str):
            case = t["case"]["rev"].format(
                fund=names.get(r.case_fund, r.case_fund), date=_date(r.case_date), gap=money(r.case_gap_bps, market),
                side="higher" if r.case_gap_bps > 0 else "lower", similar=int(r.similar_closed),
                closed="closed by half" if r.case_closed else "did not close by half",
            )  # fmt: skip
        rec = t["record"]["rev"].format(band=BANDS[k][2], hits=h, n=m, rate=h / m, late=u) if m >= MIN_CASES else t["record"]["few"].format(n=m)  # fmt: skip
        head = t["headline"]["rev"].format(
            fund=names.get(r.instrument_id, r.instrument_id), gap=money(r.gap_bps, market), side=side, p1=percent(r.p_h1),
            p3=percent(r.p_h3), p5=percent(r.p_h5),
        )  # fmt: skip
        rows.append((head, rec, case, risk))
    return d.join(pd.DataFrame(rows, columns=["headline", "record", "case", "risk"], index=d.index))


def explain_brk(d: pd.DataFrame, names: pd.Series, thr: tuple[float, float], incidents: pd.Series, onset: pd.Series) -> pd.DataFrame:  # fmt: skip
    """`d` as above with `y` = a breakdown starts within 5 days, `incident`, `tag`, and for India `p_simple`."""
    t = templates()
    lev = levels(d["p_h5"].to_numpy(), *thr)
    day = d["day"].to_numpy()
    n, hits = known_record(lev, d["y"], day, BRK_KNOWN)
    late = _late(*known_record(lev, d["y"], day, BRK_KNOWN, THREE_YEARS))
    n0, h0 = known_record(np.zeros(len(d)), d["y"], day, BRK_KNOWN)
    rows = []
    for i, r in enumerate(d.itertuples(index=False)):
        head = t["headline"]["y"].format(
            fund=names.get(r.instrument_id, r.instrument_id), level=LEVELS[lev[i]], p1=percent(r.p_h1), p3=percent(r.p_h3),
            p5=percent(r.p_h5),
        )  # fmt: skip
        if n[i] >= MIN_CASES:
            rec = t["record"]["y"].format(
                n=f"{n[i]:,}", level=LEVELS[lev[i]], hits=hits[i], rate=hits[i] / n[i], late=late[i]
            )
            rec += " " + t["record"]["y_all"].format(base=h0[i] / n0[i])
        else:
            rec = t["record"]["few"].format(n=n[i])
        if np.isfinite(getattr(r, "p_simple", np.nan)):
            rec += " " + t["record"]["y_simple"].format(p5=percent(r.p_simple))
        case = t["case"]["none"]
        if isinstance(r.incident, str):
            case = t["case"]["y" if r.incident_distance <= LOOSE else "y_loose"].format(
                name=incidents[r.incident], date=f"{onset[r.incident]:%b %Y}"
            )
        rows.append((LEVELS[lev[i]], head, rec, case, t["risk"]["y"]))
    return d.join(pd.DataFrame(rows, columns=["level", "headline", "record", "case", "risk"], index=d.index))


def _low(x: str) -> str:
    return x[0].lower() + x[1:]


def full_text(r) -> str:
    """The whole explanation of one row, as shown to a reader."""
    out = [r.headline]
    why = [x for x in (r.reason_1, r.reason_2, r.reason_3) if x]
    out += ["Why:"] + [f"- {x}" for x in why]
    tag = getattr(r, "tag", None)
    if isinstance(tag, str):
        say, also = templates()["tags"], getattr(r, "second", None)
        out.append(f"{'Likely cause' if tag != 'NONE' else 'Cause'}: {_low(say[tag])}"
                   + (f"; also {_low(say[also])}." if isinstance(also, str) and also != "NONE" else "."))  # fmt: skip
    return "\n".join([*out, f"Before: {r.record}", f"Compare: {r.case}", f"Risk: {r.risk}"])
