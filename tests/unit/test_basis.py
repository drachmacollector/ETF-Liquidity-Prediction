"""P13 T13.2: contract choice, fair value, mispricing, implied rate on hand-computed cases."""

import pandas as pd
import pytest

from esw.basis import basis_table, near_next


def test_near_contract_rolls_before_expiry():
    days = pd.bdate_range("2023-01-02", "2023-03-31")
    exp = {"A": pd.Timestamp("2023-02-03"), "B": pd.Timestamp("2023-04-05")}
    rows = [
        {"contract_id": c, "date": d, "expiry": e, "settle": 100.0 if c == "A" else 101.0}
        for c, e in exp.items()
        for d in days
        if d <= e
    ]
    out = near_next(pd.DataFrame(rows), pd.bdate_range("2023-01-02", "2023-04-28"), roll_days=5)
    near = out.set_index("date")["contract_id_1"]
    assert near["2023-01-26"] == "A"  # 6 trading days left
    assert near["2023-01-27"] == "B"  # 5 left: rolled
    assert out["rolled"].sum() == 1
    assert out.set_index("date").loc["2023-01-26", "F2"] == 101.0


def test_fair_value_mispricing_and_implied_rate():
    c = pd.DataFrame(
        {
            "date": pd.to_datetime(["2023-01-02"]),
            "S": [100.0],
            "F1": [102.0],
            "T1": pd.to_datetime(["2023-03-16"]),  # 73 days = 0.2 year
            "F2": [103.0],
            "T2": pd.to_datetime(["2023-05-28"]),  # 73 days later
            "r": [7.0],
        }
    )
    b = basis_table(c).iloc[0]
    assert b["fair"] == pytest.approx(101.4)
    assert b["mispr_bps"] == pytest.approx(60.0)
    assert b["impl_rate"] == pytest.approx(10.0)
    assert b["carry_spr"] == pytest.approx(3.0)
    assert b["slope"] == pytest.approx(100 * (103 / 102 - 1) * 5)
    assert not b["backw"]


def test_backwardation_run_counts_consecutive_days():
    d = pd.bdate_range("2023-01-02", periods=5)
    c = pd.DataFrame(
        {"date": d, "S": 100.0, "F1": [101, 99, 98, 101, 99.0], "T1": pd.Timestamp("2023-06-01"), "r": 6.0}
    )
    assert basis_table(c)["backw_run"].tolist() == [0, 1, 2, 0, 1]


def test_prices_of_days_without_trades_are_dropped():
    from esw.basis.build import _drop_untraded

    d = pd.Timestamp("2023-01-02")
    c = pd.DataFrame(
        {"date": [d], "contract_id_1": ["A"], "contract_id_2": ["B"], "F1": [100.0], "F2": [101.0]}
    )
    fut = pd.DataFrame({"contract_id": ["A", "B"], "date": [d, d], "volume": [float("nan"), 0.0]})
    out = _drop_untraded(c, fut).iloc[0]
    assert out["F1"] == 100.0  # unknown volume is kept
    assert pd.isna(out["F2"])


def test_comex_front_month_is_the_nearest_unexpired():
    from esw.basis.build import _comex_front

    exp = pd.DataFrame(
        {"exchange": "COMEX", "symbol": "GC", "expiry_date": pd.to_datetime(["2015-01-28", "2015-02-25"])}
    )
    i = pd.to_datetime(["2015-01-28", "2015-01-29"])
    s = {"spot": pd.Series(1200.0, index=i), "front": pd.Series(1201.0, index=i)}
    out = _comex_front(s.get, exp, "spot", "front", "GC")
    assert out["T1"].tolist() == list(pd.to_datetime(["2015-01-28", "2015-02-25"]))
    assert out["tdays_left_1"].tolist() == [0, 19]


def test_eia_rows_are_known_when_their_last_input_is_published():
    from esw.basis.build import _eia_known_at

    d = pd.to_datetime(["2015-01-05", "2015-01-06"])
    late = pd.Timestamp("2015-01-14 15:00", tz="UTC")
    x = pd.DataFrame(
        {"series_id": ["wti_spot"] * 2 + ["wti_c1"] * 2, "date": [*d, *d],
         "known_at": [late, late, *(d.tz_localize("UTC") + pd.Timedelta(days=1))]}
    )  # fmt: skip
    assert _eia_known_at(x, ["wti_spot", "wti_c1"], pd.Series(d)).tolist() == [late, late]
