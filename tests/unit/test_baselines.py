"""P11 T11.6 baseline sanity: B0 Brier equals the base-rate variance on its training data; B1 monotone;
B2 smoothing; B3 fits and predicts probabilities."""

import numpy as np
import pandas as pd
import pytest

from esw.evaluation import baselines
from esw.evaluation.metrics import brier


def _data(n=20000, seed=0):
    rng = np.random.default_rng(seed)
    z = np.abs(rng.normal(size=n)) * 1.5
    p = 1 / (1 + np.exp(-(z - 5)))
    y = (rng.random(n) < p).astype(int)
    df = pd.DataFrame({"y": y, "f1_abs_z": z, "asset_class": rng.choice(["bond", "dom_equity"], n)})
    df["f1_n_absz_gt2_5"] = rng.integers(0, 6, n).astype(float)
    for f in baselines.B3_FEATURES:
        if f not in df:
            df[f] = rng.normal(size=n)
    df.loc[::50, "f7_peer_z_median"] = np.nan
    df["date"] = pd.bdate_range("2005-01-03", periods=n)
    return df


def test_b0_brier_is_base_rate_variance():
    df = _data()
    df["asset_class"] = "bond"
    m = baselines.B0().fit(df)
    r = df["y"].mean()
    assert brier(df["y"], m.predict(df)) == pytest.approx(r * (1 - r))


def test_b1_monotone_in_abs_z():
    df = _data()
    m = baselines.B1().fit(df)
    grid = pd.DataFrame({"f1_abs_z": np.linspace(0, 8, 50)})
    assert np.all(np.diff(m.predict(grid)) >= 0)
    assert m.predict(pd.DataFrame({"f1_abs_z": [np.nan]}))[0] == pytest.approx(df["y"].mean())


def test_b2_smoothing_toward_asset_class_rate():
    df = _data()
    m = baselines.B2().fit(df)
    p = m.predict(df)
    assert ((p >= 0) & (p <= 1)).all()
    unseen = df.iloc[:1].assign(f1_abs_z=np.nan, f1_n_absz_gt2_5=np.nan, asset_class="bond")
    assert m.predict(unseen)[0] == pytest.approx(df.loc[df["asset_class"] == "bond", "y"].mean())


def test_b3_fit_predict_and_c_choice():
    df = _data()
    m = baselines.B3(C=1.0).fit(df)
    p = m.predict(df)
    assert p.shape == (len(df),) and ((p > 0) & (p < 1)).all()
    C, tab = baselines.choose_b3_c([df.iloc[:10000], df], seed=0)
    assert C in baselines.B3_C_GRID and len(tab) > 0
