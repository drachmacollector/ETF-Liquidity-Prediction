"""P08: Layer-1 unit conversion against a hand calculation."""

import numpy as np
import pandas as pd
import pytest

from esw.pricing.layer1 import TROY_OZ_G, daily_spot, fill_from_street, layer1


def test_gold_parity_hand_calc():
    dates = pd.Series(pd.to_datetime(["2024-08-01"]))
    spot = pd.DataFrame(
        {"metal": ["gold"], "date": pd.to_datetime(["2024-08-01"]), "domestic_spot_inr": [70000.0]}
    )
    g = pd.Series([2400.0], index=pd.to_datetime(["2024-07-31"]))
    fx = pd.Series([83.5], index=pd.to_datetime(["2024-07-31"]))
    duty = pd.DataFrame(
        {
            "metal": ["gold"],
            "effective_from": pd.to_datetime(["2024-07-24"]),
            "effective_to": [pd.NaT],
            "total_pct": [6.0],
            "verified": ["y"],
        }
    )
    out = layer1("gold", dates, spot, g, fx, duty)
    parity = 2400 * 83.5 / TROY_OZ_G * 10 * 0.995 * 1.06
    assert out.loc[0, "parity_inr"] == pytest.approx(parity)
    assert out.loc[0, "lp_bps"] == pytest.approx(1e4 * (70000 / parity - 1))


def test_unverified_duty_gives_null():
    dates = pd.Series(pd.to_datetime(["2013-09-02"]))
    spot = pd.DataFrame({"metal": ["gold"], "date": dates, "domestic_spot_inr": [30000.0]})
    g = pd.Series([1400.0], index=pd.to_datetime(["2013-08-30"]))
    fx = pd.Series([66.0], index=pd.to_datetime(["2013-08-30"]))
    duty = pd.DataFrame(
        {
            "metal": ["gold"],
            "effective_from": pd.to_datetime(["2013-08-13"]),
            "effective_to": [pd.Timestamp("2019-07-05")],
            "total_pct": [10.0],
            "verified": ["n"],
        }
    )
    out = layer1("gold", dates, spot, g, fx, duty)
    assert pd.isna(out.loc[0, "lp_bps"]) and out.loc[0, "lp_null_reason"] == "duty_unverified"


def _polls(rows):
    t = pd.to_datetime([r[0] for r in rows]).tz_localize("Asia/Kolkata")
    return pd.DataFrame(
        {"metal": "gold", "date": t.tz_localize(None).normalize(), "polled_at_ist": t,
         "price_inr": [r[1] for r in rows], "unit": "per_10g"}
    )  # fmt: skip


def test_spot_is_interpolated_to_the_etf_close():
    s = daily_spot(
        _polls(
            [
                ("2023-01-02 13:15", 50000.0),
                ("2023-01-02 17:15", 51000.0),  # 15:15 is half way
                ("2023-01-03 13:00", 52000.0),  # no late poll
                ("2023-01-04 17:00", 53000.0),  # no early poll
                ("2023-01-05 13:00", 53000.0),  # repeats the evening before; the late poll is new
                ("2023-01-05 17:00", 54000.0),
                ("2023-01-06 13:00", 54000.0),  # frozen all day
                ("2023-01-06 17:00", 54000.0),
            ]
        )
    )
    assert s["domestic_spot_inr"].iloc[0] == pytest.approx((50000 * 51000) ** 0.5)
    assert s["domestic_spot_inr"].iloc[1:4].tolist() == [52000.0, 53000.0, 54000.0]
    assert s["stale"].tolist() == [False, False, False, False, True]
    assert s["spot_time_local"].iloc[0] == "15:15"


def test_street_price_fills_frozen_days_at_mcx_level():
    d = pd.bdate_range("2020-01-01", periods=40)
    mcx = pd.Series(40000.0 + 10 * np.arange(40), index=d)
    stale = np.zeros(40, bool)
    stale[30:33] = True
    spot = pd.DataFrame(
        {"metal": "gold", "date": d, "domestic_spot_inr": mcx.where(~stale, 40290.0).values, "unit": "x",
         "spot_time_local": "15:15", "stale": stale}
    )  # fmt: skip
    ib = (mcx * 1.02).drop(d[32])  # the street stands 2% above MCX and is missing on the last frozen day
    street = pd.DataFrame(
        {"metal": "gold", "purity": 995, "date": ib.index, "session": "PM", "price_inr": ib.values}
    )
    street = pd.concat([street, street.assign(purity=999, price_inr=street["price_inr"] / 0.996)])
    out = fill_from_street(spot, street).set_index("date")
    assert out.loc[d[30], "domestic_spot_inr"] == pytest.approx(mcx.iloc[30])
    assert out["spot_source"].eq("ibja").sum() == 2 and out["stale"].tolist().count(True) == 1
    changed = street.copy()
    changed.loc[changed["date"] > d[30], "price_inr"] *= 3  # later prices must not matter
    again = fill_from_street(spot, changed).set_index("date")
    assert again.loc[d[30], "domestic_spot_inr"] == pytest.approx(mcx.iloc[30])


def test_specific_duty_is_added_per_quote_unit():
    d = pd.Series(pd.to_datetime(["2011-06-01"]))
    spot = pd.DataFrame({"metal": ["gold"], "date": d, "domestic_spot_inr": [22500.0]})
    one = pd.Series([1540.0], index=pd.to_datetime(["2011-05-31"]))
    fx = pd.Series([45.0], index=pd.to_datetime(["2011-05-31"]))
    duty = pd.DataFrame(
        {"metal": ["gold"], "effective_from": pd.to_datetime(["2010-02-27"]), "effective_to": [pd.NaT],
         "total_pct": [np.nan], "specific_inr": [309.0], "verified": ["y"]}
    )  # fmt: skip
    out = layer1("gold", d, spot, one, fx, duty)
    assert out.loc[0, "parity_inr"] == pytest.approx(1540 * 45 / TROY_OZ_G * 10 * 0.995 + 309)
    assert out.loc[0, "lp_null_reason"] == ""
