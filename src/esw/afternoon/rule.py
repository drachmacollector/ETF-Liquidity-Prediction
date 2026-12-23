"""The afternoon rule (config/afternoon_rule.md), one code for the tests and for the live run.

Funds of one metal are compared per gram: the price is divided by the metal in the unit. That is read from the NAVs of the last
60 days, so that a single late or odd NAV does not make a fund look dear. All figures in bps, 100 bps = 1%."""

from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Rule:
    dear: float = 150.0  # so much dearer than usual, against the middle fund
    gain: float = 150.0  # so much must the other fund be better, after its higher or lower trading costs
    floor: float = 1e7  # rupees a day, middle of the last 20 days
    funds: int = 4  # so many funds must have a price
    usual_days: int = 20
    usual_least: int = 10
    nav_days: int = 60
    nav_least: int = 20


FROZEN = Rule()


def metal_in_unit(nav: pd.DataFrame, r: Rule = FROZEN) -> pd.DataFrame:
    """Log of the metal in one unit, up to a constant that is the same for all funds: NAV less the common move of all NAVs,
    middle of the last 60 days. Row of day t uses NAVs up to t."""
    x = np.log(nav.where(nav > 0))
    step = x.diff()
    move = step.median(axis=1).where(step.notna().sum(axis=1).ge(3)).fillna(0).cumsum()
    return x.sub(move, axis=0).rolling(r.nav_days, min_periods=r.nav_least).median()


def _med(a: np.ndarray, axis: int | None = None) -> np.ndarray:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # a column without any price
        return np.nanmedian(a, axis=axis)


def day_gaps(price: pd.Series, closes: pd.DataFrame, unit: pd.Series, busy: pd.Series, r: Rule = FROZEN) -> pd.DataFrame | None:  # fmt: skip
    """`price`: now, by fund. `closes`: the last 20 trading days before today. `unit`: `metal_in_unit` of the day before.
    `busy`: enough trading, known the day before. Returns gap (per gram, against the middle fund), usual and dev = gap - usual."""
    f = busy.index[busy & unit.notna() & price.notna() & (price > 0)]
    if len(f) < r.funds:
        return None
    c = np.log(closes[f].to_numpy(float)) - unit[f].to_numpy(float)
    c = c - _med(c, 1)[:, None]
    usual = np.where(np.isfinite(c).sum(0) >= r.usual_least, _med(c, 0), np.nan)
    x = np.log(price[f].to_numpy(float)) - unit[f].to_numpy(float)
    ok = np.isfinite(usual)
    if ok.sum() < r.funds:
        return None
    f, usual, x = f[ok], usual[ok], x[ok]
    gap = x - np.median(x)
    dev = gap - usual
    dev = dev - np.median(dev)
    return pd.DataFrame({"gap": 1e4 * gap, "usual": 1e4 * usual, "dev": 1e4 * dev}, index=f)


def pick(g: pd.DataFrame | None, cost: pd.Series, r: Rule = FROZEN) -> list[dict]:
    """Every dear fund with the fund to take instead. `cost`: one way in bps, known the day before. The advantage is the smaller of
    two figures, the gap per gram and the distance from usual, less the difference in trading costs."""
    if g is None:
        return []
    out, c = [], cost.reindex(g.index)
    for f in g.index[g["dev"] >= r.dear]:
        adv = np.minimum(g.at[f, "gap"] - g["gap"], g.at[f, "dev"] - g["dev"]) - 2 * (c - c[f])
        adv = adv.drop(f).dropna()
        row = {"fund": f, "dear": g.at[f, "dev"], "gap": g.at[f, "gap"], "other": None, "less_dear": np.nan}
        if len(adv) and adv.max() >= r.gain:
            row |= {"other": adv.idxmax(), "less_dear": adv.max()}
        out.append(row)
    return out
