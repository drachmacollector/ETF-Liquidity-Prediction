"""P11 T11.4: month-block bootstrap is reproducible with a fixed seed and resamples whole months."""

import numpy as np
import pandas as pd
import pytest

from esw.evaluation.bootstrap import bootstrap, ci, month_counts


def test_reproducible_and_month_blocks():
    months = pd.Series(np.repeat([f"2015-{m:02d}" for m in range(1, 13)], 10))
    c1, codes = month_counts(months, 50, 7)
    c2, _ = month_counts(months, 50, 7)
    assert (c1 == c2).all() and (c1.sum(axis=1) == 12).all()
    w = c1[0][codes]
    for m in range(12):  # every row of a month gets the same weight
        assert len(set(w[codes == m])) == 1
    v = bootstrap(lambda w: float(np.sum(w)), months, 100, 3)
    assert np.allclose(v, 120.0)
    lo, hi = ci(np.arange(1001, dtype=float))
    assert lo == pytest.approx(25) and hi == pytest.approx(975)
