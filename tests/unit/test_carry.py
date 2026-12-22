"""P14 T14.4: owning metal through the future or through the ETF."""

import numpy as np
import pandas as pd
import pytest

from esw.trading.carry import choose, futures_route


def test_futures_route_by_hand():
    d = pd.to_datetime(["2023-01-02", "2023-01-03", "2023-01-06"])
    idx = pd.Series([1.0, 1.01, 1.01], index=d)
    roll = pd.Series([False, False, True], index=d)
    x = futures_route(idx, roll, pd.Series(0.073, index=d), 0.10, np.full(3, 6.0), np.full(3, 5.0))
    assert x["future"].tolist() == pytest.approx([0, 0.01, 0])
    assert x["cash"].tolist() == pytest.approx([0, 0.9 * 0.073 / 365, 0.9 * 0.073 * 3 / 365])
    assert x["roll_cost"].tolist() == pytest.approx(
        [0, 0, 0.0016]
    )  # one sale + one purchase + two half-spreads
    assert x["ret"].iloc[2] == pytest.approx(0.9 * 0.073 * 3 / 365 - 0.0016)


def test_rule_decides_on_roll_days_with_yesterdays_numbers():
    d = pd.bdate_range("2023-01-02", periods=6)
    slope = pd.Series([4.0, 9.0, 9.0, 9.0, 1.0, 1.0], index=d)
    roll = pd.Series([False, False, False, True, False, True], index=d)
    use = choose(slope, pd.Series(0.07, index=d), roll, etf_cost_pa=0.008, roll_cost_pa=0.01, margin=0.0)
    # first decision on the second day, from the first day's 4%; the 9% of day 2 acts at the roll on day 4;
    # the 1% of day 5 acts at the roll on day 6
    assert pd.isna(use.iloc[0])
    assert use.iloc[1:].astype(bool).tolist() == [True, True, False, False, True]
    later = slope.copy()
    later.iloc[5] = 50.0
    assert choose(later, pd.Series(0.07, index=d), roll, 0.008, 0.01, 0.0).iloc[5] == use.iloc[5]
