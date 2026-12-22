"""P16 T16.4: baselines of the v2 targets (Spec §8.3).

Classification: B0 to B3 of `esw.evaluation.baselines` and **B-RULE**, the rule-based bucket score whose points were
fixed in `config/b_rule_annex.md` before any outcome was computed (D-039). Changes in bps: B-PERS (no change expected)
and B-AR (part of the gap closes, the share fitted on past years). Trades: see `TRADE_RULES`.

Where the annex is silent (it was written for days with an unusual ETF premium):
* a missing volume counts as "no unusual volume", as the annex does for an unknown supply strain;
* on normal days (|z| below 2; breakdown targets only) gap size gets 0 points and persistence the points of "1 day";
* for breakdowns, more points should mean less risk. The direction is taken from the training years.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression

from esw.evaluation.baselines import B0, B1, B2, B3_C_GRID
from esw.evaluation.metrics import log_loss
from esw.evaluation.splits import calibration_split

CLASSIFIERS = ("B0", "B1", "B2", "B3", "B-RULE")
CHANGE_MODELS = ("B-PERS", "B-AR")
RULE_ACT = 4  # annex: act when the score is at least 4
BIG_GAP_BPS = 200  # "the gap is already big" as a trading rule
MIN_EDGE_ROWS = 100


def rule_points(x: pd.DataFrame) -> pd.DataFrame:
    """Points per signal of the annex and their sum (`score`, 0 to 6)."""
    z, n5 = x["f1_abs_z"].to_numpy(float), x["f1_n_absz_gt2_5"].to_numpy(float)
    vol = x["volume_ratio"].to_numpy(float)
    with np.errstate(invalid="ignore"):
        strain = (x["backw_run"].to_numpy(float) >= 3) | (x["local_z"].to_numpy(float) > 3)
        out = pd.DataFrame(
            {
                "gap": np.where(z >= 5, 2, np.where(z >= 3, 1, 0)),
                "persistence": np.where(n5 >= 4, 0, np.where(n5 >= 2, 1, 2)),
                "supply": np.where(strain, 0, 1),
                "volume": np.where(vol >= 2, 0, 1),
            },
            index=x.index,
        )
    out["score"] = out.sum(axis=1)
    return out


class BRule:
    name = "B-RULE"

    def __init__(self, closing: bool = True):
        self.closing = closing

    def fit(self, tr: pd.DataFrame) -> BRule:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # "auto" warns when the direction is uncertain
            self.iso = IsotonicRegression(
                y_min=0, y_max=1, increasing=True if self.closing else "auto", out_of_bounds="clip"
            ).fit(rule_points(tr)["score"], tr["y"].to_numpy(float))
        return self

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        return self.iso.predict(rule_points(te)["score"])


class Logit:
    """B3 for any list of signals: standardised, medians for gaps in the data plus a marker for them."""

    name = "B3"

    def __init__(self, features: list[str], C: float = 1.0):
        self.features, self.C = features, C

    def _x(self, d: pd.DataFrame) -> np.ndarray:
        x = d[self.used].astype(float)
        z = ((x.fillna(self.med) - self.mu) / self.sd).clip(-10, 10)
        return np.c_[z.to_numpy(), x[self.gaps].isna().to_numpy(float)]

    def fit(self, tr: pd.DataFrame) -> Logit:
        x = tr[self.features].astype(float)
        self.used = [c for c in self.features if x[c].nunique() > 1]
        x = x[self.used]
        self.med = x.median()
        f = x.fillna(self.med)
        self.mu, self.sd = f.mean(), f.std().replace(0, 1.0)
        self.gaps = [c for c in self.used if x[c].isna().any()]
        self.lr = LogisticRegression(C=self.C, max_iter=5000).fit(self._x(tr), tr["y"].to_numpy(int))
        return self

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        return self.lr.predict_proba(self._x(te))[:, 1]


class Constant:
    """Used when the training years hold only one outcome."""

    def fit(self, tr: pd.DataFrame) -> Constant:
        self.p = float(tr["y"].mean())
        return self

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        return np.full(len(te), self.p)


def choose_c(train_sets: list[pd.DataFrame], features: list[str]) -> float:
    """Regularisation with the lowest log loss on the last 20% of the training dates, averaged over the tuning folds."""
    loss = {c: [] for c in B3_C_GRID}
    for tr in train_sets:
        fit, val = calibration_split(tr)
        if fit["y"].nunique() < 2 or not len(val):
            continue
        for c in B3_C_GRID:
            loss[c].append(log_loss(val["y"], Logit(features, c).fit(fit).predict(val)))
    if not loss[1.0]:
        return 1.0
    return min(B3_C_GRID, key=lambda c: np.mean(loss[c]))


def make_classifier(name: str, features: list[str], C: float, closing: bool):
    if name == "B3":
        return Logit(features, C)
    if name == "B-RULE":
        return BRule(closing)
    return {"B0": B0, "B1": B1, "B2": B2}[name]()


# ---------------------------------------------------------------- changes in bps
class BPers:
    """No change expected. The range is that of past changes, in units of the gap's usual spread."""

    name = "B-PERS"

    def fit(self, tr: pd.DataFrame) -> BPers:
        r = (tr["d"] / tr["s_bps"]).to_numpy(float)
        self.q = {k: np.quantile(r[i], [0.1, 0.9]) for k, i in tr.groupby("asset_class").indices.items()}
        self.all = np.quantile(r, [0.1, 0.9])
        return self

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        q = np.array([self.q.get(k, self.all) for k in te["asset_class"]]).reshape(-1, 2)
        s = te["s_bps"].to_numpy(float)
        return np.column_stack([s * q[:, 0], np.zeros(len(te)), s * q[:, 1]])


class BAr:
    """A fixed share of today's distance from normal closes (per asset class); the range around it depends on how
    unusual the gap is. Extreme values are capped in the fit only."""

    name = "B-AR"
    EDGES = np.array([1.0, 2.0, 4.0])

    def _unit(self, x: pd.DataFrame) -> np.ndarray:
        return (x["dev_bps"] / x["s_bps"]).to_numpy(float)

    def fit(self, tr: pd.DataFrame) -> BAr:
        u, r = self._unit(tr), (tr["d"] / tr["s_bps"]).to_numpy(float)
        uc, rc = np.clip(u, -20, 20), np.clip(r, -40, 40)
        self.k_all = float((uc * rc).sum() / max((uc * uc).sum(), 1e-9))
        self.k = {
            a: float((uc[i] * rc[i]).sum() / max((uc[i] ** 2).sum(), 1e-9))
            for a, i in tr.groupby("asset_class").indices.items()
        }
        res = r - self._share(tr) * u
        b = np.searchsorted(self.EDGES, np.abs(u))
        base = np.quantile(res, [0.1, 0.5, 0.9])
        self.q = np.array(
            [np.quantile(res[b == j], [0.1, 0.5, 0.9]) if (b == j).sum() >= 50 else base for j in range(4)]
        )
        return self

    def _share(self, x: pd.DataFrame) -> np.ndarray:
        return x["asset_class"].map(self.k).fillna(self.k_all).to_numpy(float)

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        u, s = self._unit(te), te["s_bps"].to_numpy(float)
        q = self.q[np.searchsorted(self.EDGES, np.abs(u))]
        return s[:, None] * ((self._share(te) * u)[:, None] + q)


# ---------------------------------------------------------------- trades
class BEdge:
    """B-EDGE: expected gain as a straight line in the size of the gap, fitted on past trades; trade when it exceeds the
    cost known in advance. The simplest form of "predict the gain, subtract the cost" (P15 finding)."""

    name = "B-EDGE"

    def fit(self, tr: pd.DataFrame) -> BEdge:
        self.coef = None
        if len(tr) >= MIN_EDGE_ROWS:
            y = tr["gain_bps"].clip(*tr["gain_bps"].quantile([0.01, 0.99]))
            self.coef = np.polyfit(tr["dev_bps"].abs().clip(upper=2000), y, 1)
        return self

    def predict(self, te: pd.DataFrame) -> np.ndarray:
        """Expected gain before trading costs; missing if there are too few past trades."""
        if self.coef is None:
            return np.full(len(te), np.nan)
        return np.polyval(self.coef, te["dev_bps"].abs().clip(upper=2000))


def _rule_edge(x: pd.DataFrame, edge_min: float) -> pd.Series:
    return x["edge_gain"] - x["known_cost_bps"] > edge_min


TRADE_RULES = {
    "B-ALWAYS": lambda x, m: pd.Series(True, index=x.index),
    "B-BIG": lambda x, m: x["dev_bps"].abs() >= BIG_GAP_BPS,
    "B-RULE": lambda x, m: x["score"] >= RULE_ACT,
    "B-EDGE": _rule_edge,
}
