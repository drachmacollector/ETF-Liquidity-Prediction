"""P13 T13.1: the chain multiplies to the total and the attribution adds up."""

import numpy as np
import pandas as pd
import pytest

from esw.waterfall import attribute, levels, metal_per_unit


def _chain(n=60, seed=1):
    r = np.random.default_rng(seed)
    d = pd.DataFrame({"date": pd.bdate_range("2023-01-02", periods=n)})
    d["g_usd"] = 1800 * np.exp(np.cumsum(r.normal(0, 0.01, n)))
    d["fx"] = 82 * np.exp(np.cumsum(r.normal(0, 0.002, n)))
    d["duty_total_pct"] = np.where(np.arange(n) < 40, 10.0, 15.0)
    d["parity_inr"] = d["g_usd"] * d["fx"] * (1 + d["duty_total_pct"] / 100) * 0.32
    d["domestic_spot_inr"] = d["parity_inr"] * (1 + r.normal(0.002, 0.003, n))
    d["nav"] = d["parity_inr"] * 0.1
    d["close"] = d["nav"] * (1 + r.normal(0, 0.004, n))
    d["nav_basis"] = "in_import_parity"
    return d


def test_levels_reconcile_and_k_is_backward_looking():
    out = levels(_chain())
    ok = out["wf_null_reason"].eq("")
    assert ok.sum() == 50  # k needs 10 earlier days
    assert out.loc[ok, "wf_residual_bps"].abs().max() < 1e-6
    assert out.loc[ok, "k"].to_numpy() == pytest.approx(0.1)


def test_k_restarts_when_the_nav_basis_changes():
    n = 40
    nav, ref = pd.Series(10.0, index=range(n)), pd.Series(100.0, index=range(n))
    ref[20:] = 50.0
    k = metal_per_unit(nav, ref, pd.Series(["a"] * 20 + ["b"] * 20))
    assert k[19] == 0.1 and k[20:30].isna().all() and k[35] == 0.2


def test_attribution_is_exact():
    d = _chain()
    a = attribute(d, d["date"].iloc[5], d["date"].iloc[55])
    assert abs(a["residual_log_pct"]) < 1e-9
    assert a["parts_log_pct"]["duty"] == pytest.approx(100 * np.log(1.15 / 1.10))
    with pytest.raises(ValueError, match="missing inputs"):
        attribute(d.assign(fx=np.nan), d["date"].iloc[5], d["date"].iloc[55])
