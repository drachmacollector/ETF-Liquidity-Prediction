"""P17: adoption rule, order of the horizons, comparison with the simple methods, report wording (synthetic data)."""

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.models import train
from esw.models.calibrate import expit
from esw.models.report import _verdict, band_table, meaning

S = load_settings()


def _oof(n=1500, seed=0, good="trees"):
    r = np.random.default_rng(seed)
    x, z = r.normal(size=n), r.normal(size=n)
    y = (r.random(n) < expit(1.2 * x + 1.2 * z)).astype(int)
    days = pd.bdate_range("2014-01-01", "2023-06-30")[np.sort(r.integers(0, 2400, n))]
    o = pd.DataFrame({"instrument_id": [f"IN:{i}" for i in range(n)], "date": days, "y": y})
    o["month"] = o["date"].dt.to_period("M").astype(str)
    o["role"] = np.where(o["date"].dt.year <= 2020, "tuning", "confirmation")
    full, half = expit(1.2 * x + 1.2 * z), expit(0.9 * x)
    o["p_trees"], o["p_card"] = (full, half) if good == "trees" else (half, full)
    return o


def test_trees_are_adopted_only_when_clearly_better_in_both_periods_and_calibrated():
    o = _oof()
    a = train.adopt_trees(o, S)
    assert a["adopt"] and a["low"] > 0 and 0.7 <= a["slope"] <= 1.3
    assert not train.adopt_trees(_oof(good="card"), S)["adopt"]
    assert not train.adopt_trees(o.assign(p_trees=o["p_card"]), S)["adopt"]  # equal is not better
    extreme = expit(3 * np.log(o["p_trees"] / (1 - o["p_trees"])))
    assert not train.adopt_trees(o.assign(p_trees=extreme), S)["adopt"]  # same ranking, too extreme
    late = o["role"].eq("confirmation")
    assert not train.adopt_trees(o.assign(p_trees=o["p_trees"].where(~late, 1 - o["p_trees"])), S)["adopt"]


def test_paired_difference_of_a_method_with_itself_is_zero():
    o = _oof()
    d = train.paired(o, "p_card", "p_card", "pr_auc", S)
    assert (d["diff"], d["low"], d["high"]) == (0, 0, 0)
    assert train.paired(o, "p_trees", "p_card", "roc_auc", S)["low"] > 0


def test_longer_horizons_never_get_less():
    o = _oof(200)
    f = {1: o.assign(p=0.5), 3: o.iloc[:150].assign(p=0.4), 5: o.assign(p=0.6)}
    out, changed = train.order_horizons(f, "p")
    assert changed == 150 and (out[3]["p"] == 0.5).all() and (out[5]["p"] == 0.6).all()
    assert len(out[3]) == 150


def test_forecasts_must_have_the_rows_of_the_simple_methods(tmp_path):
    (tmp_path / "oof").mkdir()
    o = _oof(50)
    o[["instrument_id", "date"]].assign(p_B2=0.3).to_parquet(tmp_path / "oof" / "rev_h5_IN_core.parquet")
    assert (train.add_simple(o, "rev_h5|IN|core", tmp_path)["p_B2"] == 0.3).all()
    with pytest.raises(ValueError, match="rows differ"):
        train.add_simple(o.iloc[1:], "rev_h5|IN|core", tmp_path)


def test_bands_and_verdicts():
    t = band_table(_oof().rename(columns={"p_trees": "p_final"}))
    assert t["cases"].sum() == 1500 and t["forecast"].iloc[-1] == "70% or more"
    up, flat, down = {"low": 0.1, "diff": 0.2}, {"low": -0.1, "diff": 0.1}, {"low": -0.2, "diff": -0.1}
    assert _verdict({"tuning": up, "confirmation": up}).startswith("Clear in both")
    assert "too few cases" in _verdict({"tuning": up, "confirmation": flat})
    assert "do not support" in _verdict({"tuning": up, "confirmation": down})


def test_every_signal_of_the_settings_has_a_plain_meaning():
    for c in train.read_configs(S).values():
        for k in c["card"]["signals"]:
            assert meaning(k) != k, k
