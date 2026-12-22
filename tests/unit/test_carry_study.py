"""P16: measurement and power tools of the owner's study."""

import numpy as np
import pandas as pd
import pytest

from esw.trading import carry_study as cs

D = pd.bdate_range("2015-01-01", "2020-12-31")


def test_month_averages_keep_the_drift_and_drop_the_clock_noise():
    rng = np.random.default_rng(0)
    noise = rng.normal(0, 0.006, len(D))
    x = pd.Series(0.02 / 261 + np.diff(noise, prepend=0), index=D)
    a, b = cs.monthly_steps(x, "2016-01-01"), cs.raw_steps(x, "2016-01-01")
    assert len(a) == 60 and a.index[0] == pd.Period("2016-01")
    assert 1200 * a.mean() == pytest.approx(2.0, abs=0.1)
    assert a.std() < b.std() / 3


def test_monthly_steps_need_a_base_month():
    x = pd.Series(0.001, index=D)
    assert cs.monthly_steps(x, "2015-01-01").index[0] == pd.Period("2015-02")  # no December 2014 in the data


def test_block_means():
    v = np.arange(12.0)
    assert cs.block_means(np.ones(12), 3, 50, 0) == pytest.approx(np.ones(50))
    assert cs.block_means(v, 12, 50, 0) == pytest.approx(np.full(50, v.mean()))  # one full circle
    many = cs.block_means(np.vstack([v, 2 * v]), 3, 50, 0)
    assert many.shape == (2, 50) and many[1] == pytest.approx(2 * many[0])
    assert (cs.block_means(v, 3, 50, 7) == cs.block_means(v, 3, 50, 7)).all()


def test_cost_interval_does_not_pass_a_zero_gain_too_often():
    x = np.random.default_rng(3).normal(0, 0.005, (4000, 16))
    passes = (x.mean(axis=1) > cs.cost_interval(x, 1)).mean()
    assert passes < 0.035


def test_power_grows_with_the_true_gain():
    s = pd.Series(np.random.default_rng(1).normal(0, 0.008, 108))
    p = cs.power(s, 34, n_sim=400, seed=2)["pass"]
    assert p.is_monotonic_increasing and p.iloc[0] < 0.1


def test_after_tax():
    y = pd.DataFrame({"future_route": [0.10, -0.10, 0.10], "etf": [0.10, -0.10, 0.10]})
    assert cs.after_tax(y, 0, 0)["difference"] == pytest.approx(0)
    t = cs.after_tax(y, 0.30, 0.0)
    # year 1: 1.07; year 2: 0.963, loss 0.107 carried; year 3: gain 0.0963 is covered by it
    assert t["future_pct"] == pytest.approx(100 * ((0.963 * 1.1) ** (1 / 3) - 1))
    up = pd.DataFrame({"future_route": [0.12] * 5, "etf": [0.10] * 5})
    be = cs.break_even_tax(up, 0.125)
    assert cs.after_tax(up, be, 0.125)["difference"] == pytest.approx(0, abs=1e-6)
