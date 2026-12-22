"""P17: by how many bps will an unusual premium change? 10%, 50% and 90% points (Spec §4.17.3, §8.1).

The change is written as a share of today's gap: 1 = the whole gap closes, 0 = nothing happens, -1 = the gap doubles.
Minimising the pinball loss in bps then means minimising it for the share with the size of the gap as weight, so every
estimate below is a weighted quantile.

* `ShareTable`: funds and days are grouped by one score (e.g. the chance of closing from the scorecard); per group the
  three weighted quantiles of the share. A binned quantile regression with one signal, readable as a table.
* `ShareTrees`: LightGBM quantile model of the same share on many signals.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from esw.models.challenger import Trees

TAUS = (0.1, 0.5, 0.9)
CAP = 10.0  # shares beyond this are capped in the fit only


def weighted_quantile(v: np.ndarray, w: np.ndarray, taus) -> np.ndarray:
    """Smallest value at which the share of the weight reaches tau."""
    o = np.argsort(v, kind="stable")
    c = np.cumsum(np.asarray(w, float)[o])
    i = np.searchsorted(c, np.asarray(taus) * c[-1], side="left")
    return np.asarray(v, float)[o][np.minimum(i, len(v) - 1)]


def share_closed(d: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """(share of the gap that closed, size of the gap in bps)."""
    size = d["dev_bps"].abs().to_numpy(float)
    return -d["d"].to_numpy(float) * np.sign(d["dev_bps"].to_numpy(float)) / np.maximum(size, 1e-9), size


def to_bps(share_q: np.ndarray, d: pd.DataFrame) -> np.ndarray:
    """Quantiles of the share -> 10/50/90% points of the change in bps (a dear ETF falls: the order turns round)."""
    dev = d["dev_bps"].to_numpy(float)[:, None]
    return np.sort(-share_q * dev, axis=1)


@dataclass
class ShareTable:
    """`score`: column with the grouping score; `bins`: number of groups; `smooth`: rows of the overall sample mixed
    into each group; `trend`: the shares may only rise with the score."""

    score: str
    bins: int = 6
    smooth: float = 50.0
    trend: bool = True

    def fit(self, d: pd.DataFrame) -> ShareTable:
        v, size = share_closed(d)
        v = np.clip(v, -CAP, CAP)
        s = d[self.score].to_numpy(float)
        self.edges = np.unique(np.nanquantile(s, np.linspace(0, 1, self.bins + 1)[1:-1]))
        b = np.searchsorted(self.edges, s, side="right")
        n = len(self.edges) + 1
        q = np.empty((n, 3))
        for j in range(n):
            m = b == j
            w = size * m + size * self.smooth / len(d) * (size[m].mean() / size.mean() if m.any() else 1)
            q[j] = weighted_quantile(v, w, TAUS)
        self.raw = q.copy()
        if self.trend and n > 1:
            from sklearn.isotonic import IsotonicRegression

            cnt = np.bincount(b, minlength=n) + 1e-9
            q = np.column_stack(
                [IsotonicRegression().fit(np.arange(n), q[:, k], cnt).predict(np.arange(n)) for k in range(3)]
            )
        self.q = q
        return self

    def predict(self, d: pd.DataFrame) -> np.ndarray:
        b = np.searchsorted(self.edges, d[self.score].to_numpy(float), side="right")
        return to_bps(self.q[b], d)


@dataclass
class ShareTrees(Trees):
    """Directions refer to the share that closes."""

    taus: tuple = field(default=TAUS)

    def fit(self, d: pd.DataFrame) -> ShareTrees:
        self.stacked = False
        v, size = share_closed(d)
        v, w = np.clip(v, -CAP, CAP), size / size.mean()
        self.models = [self._fit(d, v, w, {"objective": "quantile", "alpha": a}) for a in self.taus]
        return self

    def predict(self, d: pd.DataFrame) -> np.ndarray:
        x = self._x(d)
        return to_bps(np.column_stack([np.mean([m.predict(x) for m in ms], axis=0) for ms in self.models]), d)
