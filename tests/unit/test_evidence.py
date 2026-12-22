"""P15 T15.6: evidence statistics on made-up data."""

import numpy as np
import pandas as pd
import pytest

from esw.evaluation import evidence as ev


def _data(n=4000, seed=0):
    r = np.random.default_rng(seed)
    d = pd.DataFrame({"date": pd.bdate_range("2008-01-01", periods=n)})
    d["f1_z"], d["f4_volume_zero"] = r.normal(size=n), r.normal(size=n)
    d["y"] = (d["f1_z"] + r.normal(0, 2, n) > 0).astype(float)
    return d


def test_auc_and_information_value():
    y = np.array([0, 0, 1, 1.0])
    assert ev.auc(np.array([1, 2, 3, 4.0]), y) == 1.0
    assert ev.auc(np.array([1, 1, 1, 1.0]), y) == 0.5
    x = np.arange(1000.0)
    assert ev.information_value(x, (x >= 500).astype(float)) > 1 > 0.05 > ev.information_value(x, x % 2)


def test_real_signal_survives_and_noise_does_not(monkeypatch):
    d = _data()
    names = ["f1_z", *[f"f{i}" for i in range(20)]]
    r = np.random.default_rng(5)
    for f in names[1:]:
        d[f] = r.normal(size=len(d))
    spec = type("S", (), {"family": "GAP"})
    monkeypatch.setattr(ev, "REGISTRY", dict.fromkeys(names, spec))
    x = ev.evidence(d, names, "y", 1).set_index("feature")
    assert x.loc["f1_z", "survives"] and x.loc["f1_z", "low"] > 0 and x.loc["f1_z", "same_sign_years"] == 1
    assert not x.drop("f1_z")["survives"].any()


def test_weighted_correlation_with_equal_weights_is_the_plain_one():
    d = _data(500)
    x, y = d["f1_z"].to_numpy(), d["y"].to_numpy()
    assert ev.weighted_slope(x, y, np.ones((1, 500)))[0] == pytest.approx(np.corrcoef(x, y)[0, 1])
