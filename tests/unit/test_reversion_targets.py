"""P14 T14.1-T14.2: elevated state and reversion targets on synthetic paths (Spec §4.17, §4.18)."""

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.labels.reversion import elevated_state, panel_targets, reversion_targets

NAN = np.nan
H = (1, 3, 5)


def _run(value, valid=None, exclude=None, segment=None, b=0.0, s=10.0, lo=-20.0, hi=20.0, value0=None):
    v = np.asarray(value, float)
    n = len(v)
    b, s, lo, hi = (np.full(n, float(x)) for x in (b, s, lo, hi))
    st = elevated_state(v, b, s, lo, hi, 2.0, 30, valid, exclude)
    tg = reversion_targets(v, b, lo, hi, st["E"], st["scorable"], H, 0.5, valid, exclude, segment)
    return pd.concat([st, tg], axis=1)


def _row(df, t=0, fam="rev"):
    return [df[f"{fam}_h{h}"].iloc[t] for h in H]


def test_spike_that_halves_next_day():
    r = _run([100, 50, 50, 50, 50, 50, 50])
    assert r["E"].iloc[0] and r["direction"].iloc[0] == 1
    assert _row(r) == [1, 1, 1]
    assert _row(r, fam="dprem") == [-50, -50, -50]
    assert _row(r, fam="rev_full") == [0, 0, 0]  # 50 is still outside the band (20)


def test_just_short_of_half_does_not_qualify():
    assert _row(_run([100, 50.1, 50.1, 50.1, 50.1, 50.1])) == [0, 0, 0]


def test_persistent_premium():
    r = _run([100] * 7)
    assert _row(r) == [0, 0, 0]
    assert _row(r, t=1) == [0, 0, 0]
    # window of h=5 not fully observed at the end of the data
    np.testing.assert_array_equal(_row(r, t=2), [0, 0, NAN])
    np.testing.assert_array_equal(_row(r, t=6), [NAN, NAN, NAN])


def test_reversion_later_in_window():
    assert _row(_run([100, 90, 80, 40, 90, 90])) == [0, 1, 1]


def test_missing_row_inside_window():
    # nothing qualifies and one row is missing: null; h=1 is unaffected
    np.testing.assert_array_equal(_row(_run([100, 90, NAN, 90, 90, 90])), [0, NAN, NAN])
    # a qualifying valid row decides the target although another row is missing
    np.testing.assert_array_equal(_row(_run([100, NAN, 40, 90, 90, 90])), [NAN, 1, 1])
    # an invalid row never qualifies, whatever its value
    v = _run([100, 0, 90, 90, 90, 90], valid=[True, False, True, True, True, True])
    np.testing.assert_array_equal(_row(v), [NAN, NAN, NAN])
    # hit before the data end: defined although t+5 is not observed
    np.testing.assert_array_equal(_row(_run([100, 40])), [1, 1, 1])


def test_dprem_needs_only_the_end_row():
    r = _run([100, NAN, 90, 70, NAN, 60])
    np.testing.assert_array_equal(_row(r, fam="dprem"), [NAN, -30, -40])


def test_sign_flip_counts_as_reversion():
    r = _run([100, -100, -100, -100, -100, -100])
    assert _row(r) == [1, 1, 1]
    assert _row(r, fam="rev_full") == [0, 0, 0]  # jumped across the band, never inside it
    d = _run([-100, 10, 0, 0, 0, 0])
    assert d["direction"].iloc[0] == -1 and _row(d) == [1, 1, 1]


def test_baseline_frozen_at_t():
    # the later baseline catches up with the premium; the target must still use b(t) = 0
    v = np.full(6, 100.0)
    b = np.array([0, 100, 100, 100, 100, 100.0])
    n = len(v)
    lo, hi, s = np.full(n, -20.0), np.full(n, 20.0), np.full(n, 10.0)
    st = elevated_state(v, b, s, lo, hi, 2.0, 30)
    assert st["E"].tolist() == [True] + [False] * 5
    tg = reversion_targets(v, b, lo, hi, st["E"], st["scorable"], H, 0.5)
    assert _row(tg) == [0, 0, 0]
    assert tg["rev_h1"].iloc[1:].isna().all()  # null where E = 0


def test_elevated_state_conditions():
    n = 1

    def e(value, b=0.0, s=10.0, lo=-20.0, hi=20.0):
        return elevated_state(*[np.full(n, float(x)) for x in (value, b, s, lo, hi)], 2.0, 30).iloc[0]

    assert e(30)["E"]
    assert not e(29.9)["E"]  # below ELEV_MIN_BPS
    assert not e(39, s=20)["E"]  # z below 2
    assert not e(35, hi=40)["E"]  # inside the band
    for bad in ({"b": NAN}, {"s": NAN}, {"lo": NAN}, {"hi": NAN}, {"value": NAN}):
        r = e(**({"value": 100} | bad))
        assert not r["E"] and not r["scorable"]
    # after a level shift dev and band excess can disagree
    r = e(-50, b=-100)
    assert r["E"] and r["direction"] == 1 and r["dir_conflict"]


def test_expiry_exclusion_and_segment():
    x = [False, False, True, False, False, False]
    r = _run([100, 90, 10, 90, 90, 90], exclude=x)
    np.testing.assert_array_equal(_row(r), [0, NAN, NAN])  # the excluded day cannot count as reversion
    assert not r["E"].iloc[2] and np.isnan(r["dprem_h1"].iloc[1]) and np.isnan(r["dprem_h1"].iloc[2])
    # reversion that appears only because the near contract rolled
    r = _run([100, 90, 10, 10, 10, 10], segment=["A", "A", "B", "B", "B", "B"])
    np.testing.assert_array_equal(_row(r), [0, NAN, NAN])


def test_future_beyond_horizon_is_not_used():
    a, b = _run([100, 90, 90, 90, 90, 90, 90, 90]), _run([100, 90, 90, 90, 90, 90, 0, 0])
    cols = [c for c in a if "_h" in c]
    pd.testing.assert_series_equal(a.loc[0, cols], b.loc[0, cols])


def _panel(n=8):
    d = pd.bdate_range("2015-01-01", periods=n)
    frames = [
        pd.DataFrame({"instrument_id": i, "date": d, "prem_bps": v, "valid": True})
        for i, v in (("US:A", [0.0] * (n - 1) + [100.0]), ("US:B", [0.0] * n))
    ]
    return pd.concat(frames, ignore_index=True).assign(
        b_bps=0.0, s_bps=10.0, band_lo_bps=-20.0, band_hi_bps=20.0
    ), d


def test_panel_keeps_instruments_apart_and_index():
    df, d = _panel()
    p = load_settings().params_v2
    shuffled = df.sample(frac=1, random_state=0)
    out = panel_targets(shuffled, p, calendar=d)
    assert out.index.equals(shuffled.index)
    last_a = out.loc[7]
    assert last_a["E"] and np.isnan(last_a["rev_h1"]) and np.isnan(last_a["dprem_h1"])  # not read from US:B
    renamed = panel_targets(df, p, names=("bas_rev", "bas_rev_full", "dmispr"))
    assert {"bas_rev_h5", "dmispr_h1"} <= set(renamed)


def test_panel_rejects_absent_trading_day():
    df, d = _panel()
    with pytest.raises(ValueError, match="trading calendar"):
        panel_targets(df.drop(index=3), load_settings().params_v2, calendar=d)


def test_matches_a_direct_loop():
    rng = np.random.default_rng(1)
    n = 400
    v = np.where(rng.random(n) < 0.1, NAN, rng.normal(0, 60, n))
    r = _run(v)
    for h in H:
        for t in range(n):
            exp = NAN
            if r["E"].iloc[t]:
                w = v[t + 1 : t + 1 + h]
                hit = any(np.sign(v[t]) * x <= 0.5 * abs(v[t]) for x in w if np.isfinite(x))
                if hit:
                    exp = 1
                elif len(w) == h and np.isfinite(w).all():
                    exp = 0
            np.testing.assert_equal(r[f"rev_h{h}"].iloc[t], exp)
