"""P11 T11.2: folds, embargo, purge and calibration block on synthetic dates."""

import pandas as pd

from esw.evaluation import splits

DAYS = pd.bdate_range("2008-01-01", "2020-12-31")


def _df():
    d = pd.DataFrame({"date": DAYS})
    d["instrument_id"] = "US:X"
    return d


def test_no_test_date_in_training_and_embargo():
    for f in [splits.make_fold(y, DAYS, 10, "tuning") for y in range(2010, 2020)]:
        tr = _df()[_df()["date"] <= f.train_end]
        assert tr["date"].max() < f.test_start
        gap = DAYS.searchsorted(f.test_start) - DAYS.searchsorted(tr["date"].max())
        assert gap == 10  # EMBARGO trading days between the last training and first test day


def test_purge_removes_rows_whose_window_reaches_test():
    f = splits.make_fold(2012, DAYS, 3, "tuning")  # short embargo so that purge has work to do
    tr = _df()[_df()["date"] <= f.train_end]
    kept = splits.purge(tr, f, DAYS, window=9)
    i0 = DAYS.searchsorted(f.test_start)
    assert kept["date"].max() == DAYS[i0 - 10]  # t + 9 < first test day
    assert len(tr) - len(kept) == 7  # rows i0-9 .. i0-3


def test_roles_and_calibration_block():
    roles = {f.year: f.role for f in [splits.make_fold(y, DAYS, 10, "x") for y in []]}
    assert roles == {}
    assert list(range(2010, 2017)) == splits.TUNING_YEARS and splits.CONFIRMATION_YEARS == [2017, 2018, 2019]
    tr = _df().iloc[:1000]
    fit, cal = splits.calibration_split(tr)
    assert fit["date"].max() < cal["date"].min()
    assert abs(len(cal) / len(tr) - 0.2) < 0.01
