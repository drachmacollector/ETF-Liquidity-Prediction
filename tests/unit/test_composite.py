"""P14 T14.3: composite breakdown target."""

import numpy as np
import pandas as pd

from esw.labels.composite import composite_targets


def _labels(n=10, **kw):
    d = pd.bdate_range("2023-01-02", periods=n)
    x = {"instrument_id": "US:X", "date": d, "eligible": True, "y_h1": 0.0, "y_h3": 0.0, "y_h5": 0.0}
    return pd.DataFrame({**x, **kw})


def test_event_counts_from_the_day_before_it_and_uses_the_next_trading_day():
    lab = _labels()
    ev = pd.DataFrame({"instrument_id": ["US:X"], "trigger_date": [pd.Timestamp("2023-01-07")]})  # a Saturday
    y = composite_targets(lab, ev)  # effective Monday 9 Jan = row 5
    assert y["y_comp_h1"].tolist() == [0, 0, 0, 0, 1, 0, 0, 0, 0, 0]
    assert y["y_comp_h3"].tolist() == [0, 0, 1, 1, 1, 0, 0, 0, 0, 0]
    assert y["y_comp_h5"].tolist() == [1, 1, 1, 1, 1, 0, 0, 0, 0, 0]


def test_ineligible_rows_stay_null_and_missing_windows_can_only_become_one():
    elig = np.array([True, True, True, False, True, True, True, True, True, True])
    lab = _labels(eligible=elig, y_h1=np.where(elig, np.nan, np.nan))
    ev = pd.DataFrame({"instrument_id": ["US:X"], "trigger_date": [pd.Timestamp("2023-01-06")]})  # row 4
    y = composite_targets(lab, ev)["y_comp_h1"]
    assert y.isna().all()  # row 3 is ineligible, the others have no event the next day
    y = composite_targets(lab.assign(eligible=True), ev)["y_comp_h1"]
    assert y[3] == 1 and y.drop(3).isna().all()


def test_price_onsets_are_kept_and_other_funds_ignored():
    lab = _labels(y_h5=1.0)
    ev = pd.DataFrame({"instrument_id": ["US:OTHER"], "trigger_date": [pd.Timestamp("2023-01-06")]})
    y = composite_targets(lab, ev)
    assert (y["y_comp_h5"] == 1).all() and (y["y_comp_h1"] == 0).all()
