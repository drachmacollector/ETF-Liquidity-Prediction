"""P11 T11.3 metrics against hand-computed examples and scikit-learn."""

import numpy as np
import pytest
from sklearn.metrics import average_precision_score

from esw.evaluation import metrics


def test_pr_auc_matches_sklearn_with_ties():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 500)
    p = np.round(rng.random(500), 1)  # many ties
    assert metrics.pr_auc(y, p) == pytest.approx(average_precision_score(y, p))


def test_pr_auc_hand_example_and_weights():
    y, p = [1, 0, 1, 0], [0.9, 0.8, 0.7, 0.1]
    assert metrics.pr_auc(y, p) == pytest.approx((1.0 + 2 / 3) / 2)
    # integer weights equal duplicated rows
    w = [2, 1, 1, 3]
    yy, pp = [1, 1, 0, 1, 0, 0, 0], [0.9, 0.9, 0.8, 0.7, 0.1, 0.1, 0.1]
    assert metrics.pr_auc(y, p, w) == pytest.approx(average_precision_score(yy, pp))


def test_brier_bss_logloss():
    y, p = np.array([1, 0, 0, 0]), np.array([0.5, 0.5, 0.0, 0.0])
    assert metrics.brier(y, p) == pytest.approx(0.125)
    ref = np.full(4, 0.25)
    assert metrics.bss(y, p, ref) == pytest.approx(1 - 0.125 / 0.1875)
    assert metrics.log_loss([1], [1.0]) == pytest.approx(-np.log(1 - 1e-6))


def test_ece_and_calibration_slope():
    rng = np.random.default_rng(1)
    p = rng.uniform(0.01, 0.5, 200_000)
    y = (rng.random(len(p)) < p).astype(int)
    assert metrics.ece(y, p) < 0.005
    slope, icpt = metrics.calibration_slope_intercept(y, p)
    assert slope == pytest.approx(1.0, abs=0.03) and icpt == pytest.approx(0.0, abs=0.05)
    slope2, _ = metrics.calibration_slope_intercept(y, np.clip(p * 2, 0, 0.99))
    assert slope2 < 0.95  # overconfident -> slope below 1 not required but intercept shifts; slope sanity
