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
