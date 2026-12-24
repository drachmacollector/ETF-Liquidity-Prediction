"""How the versions are judged: said against true, false alarms, breakdowns warned. Counts events beside fund-evenings."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.evaluation.bootstrap import ci, mean_boot
from esw.value.metals import KEY, event_id

QUIET, AHEAD = 5, 5  # trading days
REPS = 4000


def said_true(x: pd.DataFrame, said: str, by: list[str], days: pd.DatetimeIndex, seed: int, y: str = "y") -> pd.DataFrame:  # fmt: skip
    """Average chance said and share that followed per cell. `low`, `high`: 95% range of the share, whole months drawn again."""
    rows = []
    for k, g in x.groupby(by, sort=True, observed=True):
        m = g["date"].dt.to_period("M").astype(str)
        lo, hi = ci(mean_boot(g[[y]].to_numpy(float), m, REPS, seed)[:, 0]) if m.nunique() > 1 else (np.nan, np.nan)  # fmt: skip
        ev = event_id(g["date"], g["metal"], days)
        rows.append(dict(zip(by, k, strict=True)) | {"evenings": len(g), "events": ev.nunique(), "events_with": ev[g[y].eq(1)].nunique(), "followed": int(g[y].sum()),
                                                      "said": 100 * g[said].mean(), "true": 100 * g[y].mean(), "low": 100 * lo, "high": 100 * hi, "off_by": 100 * (g[said].mean() - g[y].mean())})  # fmt: skip
    return pd.DataFrame(rows)


def spells(x: pd.DataFrame, on: pd.Series, days: pd.DatetimeIndex, y: str = "y") -> pd.DataFrame:
    """Warnings of single funds: evenings on with at most five trading days between them. Right if a breakdown followed any of them."""
    d = x[on].sort_values(KEY)
    if d.empty:
        return pd.DataFrame(columns=["instrument_id", "metal", "first", "evenings", "right"])
    pos = pd.Series(days.searchsorted(d["date"]), index=d.index)
    new = d["instrument_id"].ne(d["instrument_id"].shift()) | pos.diff().gt(QUIET)
    g = d.assign(k=new.cumsum()).groupby("k")
    return g.agg(instrument_id=("instrument_id", "first"), metal=("metal", "first"), first=("date", "first"), evenings=("date", "size"), right=(y, "max"))  # fmt: skip


def false_alarms(x: pd.DataFrame, on: pd.Series, days: pd.DatetimeIndex, y: str = "y") -> dict:
    """`false`: fund-evenings at HIGH that no breakdown of the fund followed; `false_spells`: whole warnings without one."""
    s, d = spells(x, on, days, y), x[on]
    return {"evenings": len(d), "right": int(d[y].sum()), "false": int((d[y] == 0).sum()), "spells": len(s), "false_spells": int((s["right"] == 0).sum()) if len(s) else 0,
            "events": event_id(d["date"], d["metal"], days).nunique() if len(d) else 0}  # fmt: skip


def warned(b: pd.DataFrame, every: pd.DataFrame, on: str, days: pd.DatetimeIndex) -> pd.Series:
    """Per breakdown: how many trading days before its first day the first HIGH evening stood (within five), 0 = none."""
    hit = every[every[on]]
    at = {i: days.searchsorted(np.sort(g["date"].to_numpy())) for i, g in hit.groupby("instrument_id")}
    out = []
    for r in b.itertuples():
        k = days.searchsorted(r.onset) - at.get(r.instrument_id, np.empty(0, int))
        k = k[(k >= 1) & (k <= AHEAD)]
        out.append(int(k.max()) if len(k) else 0)
    return pd.Series(out, index=b.index)


def losses(x: pd.DataFrame, col: str, y: str = "y") -> tuple[pd.Series, pd.Series]:
    """Squared error and log error per case."""
    p = x[col].clip(1e-4, 1 - 1e-4)
    return (x[col] - x[y]) ** 2, -(x[y] * np.log(p) + (1 - x[y]) * np.log(1 - p))


def difference(x: pd.DataFrame, a: str, b: str, seed: int, y: str = "y") -> tuple[float, float, float]:
    """Mean squared error of `a` less that of `b` (below 0: `a` is better), with its 95% range over months, times 1,000."""
    d = 1000 * (losses(x, a, y)[0] - losses(x, b, y)[0])
    lo, hi = ci(mean_boot(d.to_numpy(), x["date"].dt.to_period("M").astype(str), REPS, seed)[:, 0])
    return float(d.mean()), lo, hi
