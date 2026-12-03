"""P11 T11.6: baselines B0-B3. Each is fitted on a fold's training rows only and outputs probabilities
(probability models by construction, so no extra calibration step)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

from esw.evaluation.metrics import log_loss

B3_FEATURES = [
    "f1_abs_z",
    "f1_z_mean5",
    "f1_n_absz_gt2_5",
    "f1_z_slope5",
    "f4_edge_spread21_z",
    "f7_turnover_surge5",
    "f6_nav_rv_ratio",
    "f5_absdiv_mean5_z",
    "f8_global_vix_z",
    "f7_peer_z_median",
]
B3_C_GRID = [0.001, 0.01, 0.1, 1.0, 10.0]
B2_STRENGTH = 20.0


class B0:
    """Climatology: base rate of y per asset class in the training rows."""

    name = "B0"

    def fit(self, tr: pd.DataFrame) -> B0:
        self.overall = float(tr["y"].mean())
        self.rate = tr.groupby("asset_class")["y"].mean()
        return self

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        return te["asset_class"].map(self.rate).fillna(self.overall).to_numpy(float)


class B1:
    """Single-signal rule: isotonic regression of y on f1_abs_z (rows with missing |z|: training base rate)."""

    name = "B1"

    def fit(self, tr: pd.DataFrame) -> B1:
        ok = tr["f1_abs_z"].notna()
        self.overall = float(tr["y"].mean())
        self.iso = IsotonicRegression(y_min=0.0, y_max=1.0, increasing=True, out_of_bounds="clip")
        self.iso.fit(tr.loc[ok, "f1_abs_z"].to_numpy(float), tr.loc[ok, "y"].to_numpy(float))
        return self

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        x = te["f1_abs_z"].to_numpy(float)
        out = np.full(len(te), self.overall)
        ok = np.isfinite(x)
        if ok.any():
            out[ok] = self.iso.predict(x[ok])
        return out


def _b2_cells(df: pd.DataFrame) -> pd.Series:
    n = df["f1_n_absz_gt2_5"]
    nb = np.where(n.isna(), "na", np.where(n >= 3, "3+", n.fillna(-1).astype(int).astype(str)))
    z = df["f1_abs_z"]
    zb = pd.cut(z, [-np.inf, 1, 2, 3, np.inf], right=False, labels=["<1", "1-2", "2-3", ">=3"]).astype(str)
    zb = np.where(z.isna(), "na", zb)
    return (
        pd.Series(nb, index=df.index)
        + "|"
        + pd.Series(zb, index=df.index)
        + "|"
        + df["asset_class"].astype(str)
    )


class B2:
    """Persistence lookup: rate of y per (count of |z|>2 in 5 days) x (|z| bin) x asset class, smoothed toward
    the asset-class base rate with 20 pseudo-rows."""

    name = "B2"

    def fit(self, tr: pd.DataFrame) -> B2:
        self.overall = float(tr["y"].mean())
        self.ac = tr.groupby("asset_class")["y"].mean()
        cell = _b2_cells(tr)
        g = tr.groupby(cell)["y"].agg(["sum", "size"])
        prior = g.index.to_series().str.split("|").str[2].map(self.ac).fillna(self.overall)
        self.rate = (g["sum"] + B2_STRENGTH * prior) / (g["size"] + B2_STRENGTH)
        return self

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        prior = te["asset_class"].map(self.ac).fillna(self.overall)
        return _b2_cells(te).map(self.rate).fillna(prior).to_numpy(float)


class B3:
    """L2-regularised logistic regression on 10 core features, standardised within the fold, with fold-wise
    median imputation plus missing indicators."""

    name = "B3"

    def __init__(self, C: float = 1.0, seed: int = 0):
        self.C, self.seed = C, seed

    def _X(self, df: pd.DataFrame) -> np.ndarray:
        X = df[B3_FEATURES].astype(float)
        miss = X.isna().astype(float).add_suffix("_na")
        X = (X.fillna(self.med) - self.mu) / self.sd
        return np.c_[X.to_numpy(), miss[self.miss_cols].to_numpy()]

    def fit(self, tr: pd.DataFrame) -> B3:
        X = tr[B3_FEATURES].astype(float)
        self.med = X.median()
        Xf = X.fillna(self.med)
        self.mu, self.sd = Xf.mean(), Xf.std().replace(0, 1.0).fillna(1.0)
        self.miss_cols = [c + "_na" for c in B3_FEATURES if X[c].isna().any()]
        self.lr = LogisticRegression(C=self.C, max_iter=5000, solver="lbfgs", random_state=self.seed)
        self.lr.fit(self._X(tr), tr["y"].to_numpy(int))
        return self

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        return self.lr.predict_proba(self._X(te))[:, 1]


def choose_b3_c(train_sets: list[pd.DataFrame], seed: int) -> tuple[float, pd.DataFrame]:
    """C by inner time-ordered validation on the tuning folds: in each fold's training rows, fit on the first
    80% of dates and score log loss on the last 20%; pick the C with the lowest mean log loss."""
    from esw.evaluation.splits import calibration_split

    rows = []
    for k, tr in enumerate(train_sets):
        fit, val = calibration_split(tr)
        if val["y"].sum() == 0 or fit["y"].sum() == 0:
            continue
        for C in B3_C_GRID:
            m = B3(C, seed).fit(fit)
            rows.append({"fold": k, "C": C, "log_loss": log_loss(val["y"], m.predict(val))})
    res = pd.DataFrame(rows)
    best = res.groupby("C")["log_loss"].mean().idxmin()
    return float(best), res


def make(name: str, C: float = 1.0, seed: int = 0):
    return {"B0": B0, "B1": B1, "B2": B2}[name]() if name != "B3" else B3(C, seed)
