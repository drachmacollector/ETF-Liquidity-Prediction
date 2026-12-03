"""P11 T11.5 / Spec §7 control 4: a leaky canary feature equal to y is caught before any fit."""

import numpy as np
import pandas as pd
import pytest

from esw.evaluation.leakage import LeakageError, check


def _train(n=5000, seed=0):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.02).astype(int)
    return pd.DataFrame({"y": y, "noise": rng.normal(size=n), "weak": y * 0.3 + rng.normal(size=n)})


def test_clean_features_pass():
    rep = check(_train(), ["noise", "weak"])
    assert rep["ap"].max() < 0.9


def test_canary_equal_to_label_is_caught():
    tr = _train()
    tr["canary"] = tr["y"].astype(float)
    with pytest.raises(LeakageError, match="canary"):
        check(tr, ["noise", "canary"])


def test_negated_and_separating_canary_caught():
    tr = _train()
    tr["neg"] = -tr["y"] * 5.0 + np.random.default_rng(1).uniform(0, 1, len(tr))  # separates y perfectly
    with pytest.raises(LeakageError):
        check(tr, ["neg"])
