"""P17 T17.1: the interpretable scorecard (Spec §8.1).

Each signal is cut into at most six bins. The share of "yes" outcomes must rise (or fall) from bin to bin where a
direction is given; missing values are a bin of their own. A bin's weight of evidence says how much more often "yes"
happened there than on average. A logistic model with a penalty weighs the signals; weights cannot turn negative, so a
bin never counts against its own evidence. Points: `POINTS_PER_DOUBLING` points double the odds, 0 points = the
average day of the training years.

One card can serve several horizons (column `horizon`): the points are the same, each horizon has its own base level.
Longer horizons then never get a lower probability, because their base level is higher.

Everything is deterministic: the same rows give the same card.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.isotonic import IsotonicRegression

POINTS_PER_DOUBLING = 20.0
FACTOR = POINTS_PER_DOUBLING / np.log(2)
FINE_BINS = 20


@dataclass
class Binning:
    """Bins of one signal: value v is in bin j if edges[j-1] <= v < edges[j]; the last entry of `woe` is "missing"."""

    feature: str
    edges: np.ndarray
    woe: np.ndarray
    share: np.ndarray
    rate: np.ndarray
    direction: int
    iv: float

    def index(self, v: np.ndarray) -> np.ndarray:
        v = np.asarray(v, float)
        return np.where(np.isfinite(v), np.searchsorted(self.edges, v, side="right"), len(self.edges) + 1)

    def transform(self, v: np.ndarray) -> np.ndarray:
        return self.woe[self.index(v)]

    def label(self, j: int) -> str:
        e = [f"{x:.4g}" for x in self.edges]
        if j == len(e) + 1:
            return "missing"
        if not e:
            return "any value"
        if j == 0:
            return f"below {e[0]}"
        return f"{e[-1]} or more" if j == len(e) else f"{e[j - 1]} to {e[j]}"


def _sums(b: np.ndarray, y: np.ndarray, w: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    return np.bincount(b, w * y, n), np.bincount(b, w * (1 - y), n)


def fit_bins(
    feature: str,
    v: np.ndarray,
    y: np.ndarray,
    w: np.ndarray | None = None,
    direction: int = 0,
    max_bins: int = 6,
    min_share: float = 0.05,
    smooth: float = 20.0,
) -> Binning:
    """Monotone bins. `direction`: +1 (more = more often yes), -1, or 0 = the side the training rows point to."""
    v, y = np.asarray(v, float), np.asarray(y, float)
    w = np.ones(len(v)) if w is None else np.asarray(w, float)
    ok = np.isfinite(v)
    base = np.average(y, weights=w)
    edges = np.array([])
    if ok.sum() and np.unique(v[ok]).size > 1:
        cuts = np.unique(np.quantile(v[ok], np.linspace(0, 1, FINE_BINS + 1)[1:-1]))
        cuts = cuts[cuts > v[ok].min()]
        b = np.searchsorted(cuts, v[ok], side="right")
        n = len(cuts) + 1
        size, up = np.bincount(b, w[ok], n), np.bincount(b, w[ok] * y[ok], n)
        rate = np.where(size > 0, up / np.maximum(size, 1e-12), base)
        if direction == 0:
            mid = np.arange(n) - np.average(np.arange(n), weights=size)
            direction = 1 if np.sum(size * mid * rate) >= 0 else -1
        iso = IsotonicRegression(increasing=direction > 0).fit(np.arange(n), rate, sample_weight=size + 1e-9)
        level = iso.predict(np.arange(n))
        starts = [0] + [j for j in range(1, n) if abs(level[j] - level[j - 1]) > 1e-12]
        groups = [list(range(a, z)) for a, z in zip(starts, [*starts[1:], n], strict=True)]
        total = w.sum()

        def stat(g):
            return size[g].sum(), up[g].sum() / max(size[g].sum(), 1e-12)

        while len(groups) > 1:
            s = [stat(g) for g in groups]
            small = [j for j, (m, _) in enumerate(s) if m < min_share * total]
            gaps = [abs(s[j + 1][1] - s[j][1]) for j in range(len(s) - 1)]
            if small:
                j = min(small, key=lambda k: s[k][0])
                left = gaps[j - 1] if j > 0 else np.inf
                right = gaps[j] if j < len(gaps) else np.inf
                k = j - 1 if left <= right else j
            elif len(groups) > max_bins:
                loss = [
                    s[j][0] * s[j + 1][0] / (s[j][0] + s[j + 1][0]) * gaps[j] ** 2 for j in range(len(gaps))
                ]
                k = int(np.argmin(loss))
            else:
                break
            groups[k : k + 2] = [groups[k] + groups[k + 1]]
        edges = cuts[[g[0] - 1 for g in groups[1:]]]
    out = Binning(feature, edges, np.zeros(0), np.zeros(0), np.zeros(0), direction, 0.0)
    b, n = out.index(v), len(edges) + 2
    yes, no = _sums(b, y, w, n)
    tot = yes + no
    p = (yes + smooth * base) / (tot + smooth)
    out.woe = np.log(p / (1 - p)) - np.log(base / (1 - base))
    out.share = tot / tot.sum()
    out.rate = np.where(tot > 0, yes / np.maximum(tot, 1e-12), np.nan)
    out.iv = float(((yes / yes.sum() - no / no.sum()) * out.woe).sum())
    return out


def _sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -35, 35)))


def fit_nonneg_logit(
    x: np.ndarray, y: np.ndarray, level: np.ndarray, w: np.ndarray, l2: float, prior: float = 1.0
) -> tuple[np.ndarray, np.ndarray]:
    """Logistic model with one base level per value of `level` and weights >= 0, pulled towards `prior / n signals`.
    `l2` counts in rows: the penalty weighs as much as that many observations."""
    k, m = int(level.max()) + 1, x.shape[1]
    centre = prior / max(m, 1)

    def f(t):
        a, b = t[:k], t[k:]
        eta = a[level] + x @ b
        p = _sigmoid(eta)
        loss = np.sum(w * (np.logaddexp(0, eta) - y * eta)) + 0.5 * l2 * np.sum((b - centre) ** 2)
        r = w * (p - y)
        return loss, np.r_[np.bincount(level, r, k), x.T @ r + l2 * (b - centre)]

    base = [np.average(y[level == j], weights=w[level == j]) for j in range(k)]
    base = np.clip(base, 1e-5, 1 - 1e-5)
    t0 = np.r_[np.log(base / (1 - base)), np.full(m, centre)]
    r = minimize(f, t0, jac=True, method="L-BFGS-B", bounds=[(None, None)] * k + [(0, None)] * m,
                 options={"maxiter": 2000, "ftol": 1e-10, "gtol": 1e-6})  # fmt: skip
    return r.x[:k], r.x[k:]


@dataclass
class Scorecard:
    """`features`: signal -> direction (+1, -1, 0). `l2`: penalty in rows. `day_weight`: 1 = every day counts the same
    however many funds have a gap that day, 0 = every row counts the same."""

    features: dict[str, int]
    l2: float = 50.0
    max_bins: int = 6
    min_share: float = 0.05
    smooth: float = 20.0
    day_weight: float = 0.0
    min_iv: float = 0.0
    max_corr: float = 1.0
    bins: list[Binning] = field(default_factory=list, repr=False)

    def _weights(self, d: pd.DataFrame) -> np.ndarray:
        if not self.day_weight:
            return np.ones(len(d))
        n = d.groupby(["group", "date"])["y"].transform("size").to_numpy(float)
        w = n**-self.day_weight
        return w * len(w) / w.sum()

    def _level(self, d: pd.DataFrame) -> np.ndarray:
        if "horizon" not in d:
            return np.zeros(len(d), int)
        return np.array([self.horizons.index(h) for h in d["horizon"]])

    def fit(self, d: pd.DataFrame) -> Scorecard:
        y, w = d["y"].to_numpy(float), self._weights(d)
        self.horizons = sorted(d["horizon"].unique().tolist()) if "horizon" in d else [0]
        cand = [
            fit_bins(f, d[f], y, w, s, self.max_bins, self.min_share, self.smooth)
            for f, s in self.features.items()
        ]
        cand = [b for b in cand if len(b.edges) and b.iv >= self.min_iv]
        if self.max_corr < 1:
            kept: list[Binning] = []
            cols: list[np.ndarray] = []
            for b in sorted(cand, key=lambda q: -q.iv):
                c = b.transform(d[b.feature])
                if all(abs(np.corrcoef(c, o)[0, 1]) <= self.max_corr for o in cols):
                    kept.append(b)
                    cols.append(c)
            cand = [b for b in cand if b in kept]
        self.bins = cand
        self.base, self.coef = fit_nonneg_logit(self._x(d), y, self._level(d), w, self.l2)
        return self

    def _x(self, d: pd.DataFrame) -> np.ndarray:
        if not self.bins:
            return np.zeros((len(d), 0))
        return np.column_stack([b.transform(d[b.feature]) for b in self.bins])

    def points(self, d: pd.DataFrame) -> pd.DataFrame:
        """Points per signal, one column each."""
        return pd.DataFrame(
            self._x(d) * self.coef * FACTOR, columns=[b.feature for b in self.bins], index=d.index
        )

    def probability(self, total_points, horizon: int = 0) -> np.ndarray:
        """Points -> probability."""
        a = self.base[self.horizons.index(horizon)]
        return _sigmoid(a + np.asarray(total_points, float) / FACTOR)

    def predict(self, d: pd.DataFrame) -> np.ndarray:
        return _sigmoid(self.base[self._level(d)] + self._x(d) @ self.coef)

    def table(self) -> pd.DataFrame:
        """The card on paper: signal, bin, points, share of days and how often the answer was yes."""
        rows = []
        for b, c in zip(self.bins, self.coef, strict=True):
            for j in range(len(b.woe)):
                if b.share[j] > 0:
                    rows.append((b.feature, b.label(j), b.woe[j] * c * FACTOR, b.share[j], b.rate[j]))
        return pd.DataFrame(rows, columns=["signal", "bin", "points", "share_of_days", "yes_rate"])

    def reasons(self, d: pd.DataFrame, n: int = 3) -> list[list[tuple[str, str, float]]]:
        """Per row: the `n` bins with the most points (either sign), largest first."""
        p = self.points(d).to_numpy()
        idx = [b.index(d[b.feature]) for b in self.bins]
        out = []
        for i in range(len(d)):
            order = np.argsort(-np.abs(p[i]), kind="stable")[:n]
            out.append([(self.bins[j].feature, self.bins[j].label(idx[j][i]), float(p[i, j])) for j in order])
        return out
