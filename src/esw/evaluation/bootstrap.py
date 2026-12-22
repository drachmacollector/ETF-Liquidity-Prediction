"""P11 T11.4: block bootstrap by calendar month (BOOT_BLOCK), paired across models.

Resampling months with replacement is done as multinomial month counts; every row of a month gets
its month's count as a weight. All models are evaluated on the same replicate (paired differences)."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd


def month_counts(months: pd.Series, n_rep: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Resampled month counts (n_rep, n_months) and each row's month code; the row weights of replicate
    r are `counts[r][codes]`."""
    codes, uniq = pd.factorize(pd.Series(months).to_numpy())
    rng = np.random.default_rng(seed)
    k = len(uniq)
    return rng.multinomial(k, np.full(k, 1.0 / k), size=n_rep).astype(float), codes


def month_weights(months: pd.Series, n_rep: int, seed: int) -> np.ndarray:
    """(n_rep, n_rows) row weights (small inputs only; large ones use month_counts)."""
    counts, codes = month_counts(months, n_rep, seed)
    return counts[:, codes]


def bootstrap(stat: Callable[[np.ndarray], float], months: pd.Series, n_rep: int, seed: int) -> np.ndarray:
    """stat(row weights) -> value, for each replicate."""
    counts, codes = month_counts(months, n_rep, seed)
    return np.array([stat(counts[r][codes]) for r in range(n_rep)])


def ci(values: np.ndarray, level: float = 0.95) -> tuple[float, float]:
    v = values[np.isfinite(values)]
    if not len(v):
        return float("nan"), float("nan")
    a = (1 - level) / 2
    return float(np.quantile(v, a)), float(np.quantile(v, 1 - a))


MAX_LEVELS = 3000


def ranking_boot(y, p, months, n_rep: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Replicates of (PR-AUC, ROC-AUC). Rows are first counted per month and forecast level, so that a replicate is one
    matrix product. More than MAX_LEVELS different forecasts are grouped into as many equal-count levels; this only
    affects the interval, by far less than its width."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    counts, codes = month_counts(pd.Series(np.asarray(months)), n_rep, seed)
    levels, at = np.unique(p, return_inverse=True)
    if len(levels) > MAX_LEVELS:
        cuts = np.unique(np.quantile(p, np.linspace(0, 1, MAX_LEVELS + 1)[1:-1]))
        at = np.searchsorted(cuts, p, side="right")
        levels = np.arange(len(cuts) + 1)
    k, m = len(levels), counts.shape[1]
    down = k - 1 - at  # highest forecast first
    cell = down * m + codes
    pos = np.bincount(cell, y, k * m).reshape(k, m)
    neg = np.bincount(cell, 1 - y, k * m).reshape(k, m)
    ap, auc = np.empty(n_rep), np.empty(n_rep)
    for a in range(0, n_rep, 200):  # in slices, to keep memory small
        c = counts[a : a + 200]
        tp, fp = c @ pos.T, c @ neg.T
        ctp, cfp = np.cumsum(tp, 1), np.cumsum(fp, 1)
        n1, n0 = ctp[:, -1], cfp[:, -1]
        with np.errstate(divide="ignore", invalid="ignore"):
            ap[a : a + 200] = (tp * ctp / np.maximum(ctp + cfp, 1e-300)).sum(1) / n1
            auc[a : a + 200] = (fp * (ctp - tp / 2)).sum(1) / (n1 * n0)
    return ap, auc


def mean_boot(rows: np.ndarray, months, n_rep: int, seed: int) -> np.ndarray:
    """Replicates of the mean of each column of `rows`; paired with every other call on the same months and seed."""
    rows = np.asarray(rows, float).reshape(len(rows), -1)
    counts, codes = month_counts(pd.Series(np.asarray(months)), n_rep, seed)
    m = counts.shape[1]
    sums = np.column_stack([np.bincount(codes, c, m) for c in rows.T])
    n = counts @ np.bincount(codes, minlength=m)
    return (counts @ sums) / n[:, None]
