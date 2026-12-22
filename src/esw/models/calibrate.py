"""P17: calibration on the time-ordered calibration block, horizons in order, alert levels (Spec §8.5, §4.20)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression

from esw.config import Settings
from esw.evaluation import events
from esw.evaluation.metrics import calibration_slope_intercept
from esw.evaluation.splits import calibration_split

EPS = 1e-6


def logit(p) -> np.ndarray:
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return np.log(p / (1 - p))


def expit(x) -> np.ndarray:
    return 1 / (1 + np.exp(-np.clip(np.asarray(x, float), -35, 35)))


class Identity:
    def fit(self, p, y) -> Identity:
        return self

    def predict(self, p) -> np.ndarray:
        return np.asarray(p, float)


class Sigmoid(Identity):
    """Shifts and stretches the forecasts on the log-odds scale. The slope stays within [0.25, 4]; a calibration block
    with fewer than `MIN_EACH` cases of either outcome leaves the forecasts as they are."""

    MIN_EACH = 10

    def fit(self, p, y) -> Sigmoid:
        y = np.asarray(y, float)
        self.a, self.b = 0.0, 1.0
        if min(y.sum(), len(y) - y.sum()) >= self.MIN_EACH and np.std(logit(p)) > 1e-6:
            b, a = calibration_slope_intercept(y, p)
            if 0.25 <= b <= 4:
                self.a, self.b = a, b
        return self

    def predict(self, p) -> np.ndarray:
        return expit(self.a + self.b * logit(p))


class Isotonic(Identity):
    def fit(self, p, y) -> Isotonic:
        self.iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip").fit(p, np.asarray(y, float))
        return self

    def predict(self, p) -> np.ndarray:
        return self.iso.predict(np.asarray(p, float))


METHODS = {"none": Identity, "sigmoid": Sigmoid, "isotonic": Isotonic}


class Calibrated:
    """Fits the model on the first 80% of the training dates, the calibration on the last 20%, then the model again on
    all training rows. With a column `horizon`, one calibration serves all horizons."""

    def __init__(self, make, method: str = "sigmoid"):
        self.make, self.method = make, method
        self.features = getattr(make(), "features", {})

    def fit(self, d: pd.DataFrame) -> Calibrated:
        self.cal = METHODS[self.method]()
        if self.method != "none":
            a, b = calibration_split(d)
            if a["y"].nunique() > 1 and len(b):
                self.cal.fit(self.make().fit(a).predict(b), b["y"])
            else:
                self.cal = Identity()
        self.model = self.make().fit(d)
        return self

    def predict(self, d: pd.DataFrame) -> np.ndarray:
        return self.cal.predict(self.model.predict(d))


def in_order(p: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Columns = horizons, shortest first. A longer horizon never gets less than a shorter one (running maximum);
    also returns the number of rows that had to be changed."""
    v = p.to_numpy(float)
    m = np.fmax.accumulate(v, axis=1)
    m = np.where(np.isfinite(v), m, np.nan)
    changed = int((np.nan_to_num(m - v) > 1e-12).any(axis=1).sum())
    return pd.DataFrame(m, index=p.index, columns=p.columns), changed


def alert_levels(o: pd.DataFrame, p, settings: Settings) -> dict[str, float]:
    """WATCH and HIGH thresholds from the alert budgets (at most 1 alert day per fund and month, or quarter)."""
    s = settings.params
    return {
        "WATCH": events.threshold_for_budget(o, p, s.ALERT_BUDGET_WATCH, "month"),
        "HIGH": events.threshold_for_budget(o, p, s.ALERT_BUDGET_HIGH, "quarter"),
    }
