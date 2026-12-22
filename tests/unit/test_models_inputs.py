"""P17: the signals of the gap itself use no later day, outcomes count only when complete, no held-out rows."""

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.evaluation import tasks
from esw.evaluation.dataset import LockboxError, dev_end
from esw.models import inputs, train

S = load_settings()


def _panel(funds=5, n=260, seed=0):
    r = np.random.default_rng(seed)
    days = pd.bdate_range("2015-01-01", periods=n)
    parts = []
    for i in range(funds):
        dev = r.normal(0, 40, n).cumsum() * 0.2 + r.normal(0, 30, n)
        parts.append(
            pd.DataFrame(
                {"instrument_id": f"IN:{i}", "date": days, "group": "IN_GOLD", "prem_bps": dev + 5, "dev_bps": dev,
                 "s_bps": 30.0, "z": dev / 30, "ret_nav": r.normal(0, 0.01, n), "valid": True}
            )
        )  # fmt: skip
    return pd.concat(parts, ignore_index=True)


def test_signals_of_a_day_do_not_change_when_later_days_are_added():
    p = _panel()
    cut = p["date"].unique()[180]
    early = inputs.gap_signals(p[p["date"] <= cut].reset_index(drop=True))
    full = inputs.gap_signals(p)
    pd.testing.assert_frame_equal(early, full[full["date"] <= cut].reset_index(drop=True))


def test_gap_signals_on_a_case_worked_out_by_hand():
    p = _panel(1, 40).assign(prem_bps=0.0, ret_nav=0.0)
    p.loc[36:, "prem_bps"] = [40.0, 100.0, 110.0, 100.0]
    p["dev_bps"], p["z"] = p["prem_bps"], p["prem_bps"] / 30
    x = inputs.gap_signals(p).iloc[-1]
    assert x["x_age"] == 2  # 110 and 100 were at least half of today's 100, 40 was not
    assert x["x_jump_share"] == pytest.approx(-0.1)
    assert x["x_dist"] == pytest.approx(0.5)  # limit: 200 bps


def test_median_of_the_other_funds():
    d = pd.DataFrame({"group": "G", "date": pd.Timestamp("2015-01-01"), "v": [1.0, 5.0, 2.0, 9.0, np.nan]})
    assert inputs._loo_median(d, "v").tolist()[:4] == [5.0, 2.0, 5.0, 2.0]


def test_an_outcome_counts_only_after_its_window():
    days = pd.bdate_range("2015-01-01", periods=60)
    past = pd.DataFrame({"date": days[:30], "group": "G", "y": 1})
    q = pd.DataFrame({"date": [days[5], days[6]], "group": "G"})
    first, second = inputs.recent_close(q, past, days, window=5)
    assert np.isnan(first) and second == 1  # day 0 is complete on day 5 and known on day 6
    more = pd.concat([past, pd.DataFrame({"date": days[30:40], "group": "G", "y": 0})])
    assert inputs.recent_close(q, more, days, window=5)[1] == 1


def test_no_held_out_rows_reach_a_model():
    path = S.path("derived") / "labels" / "targets_v2.parquet"
    if not path.exists():
        pytest.skip("derived tables not built")
    with pytest.raises(LockboxError):
        tasks.load(tasks.Task("rev", 5, "IN", "core"), S, "lockbox")
    for name, c in train.read_configs(S).items():
        if c["target"] == "rev" and c["pool"] == "core":
            d = inputs.load(tasks.Task("rev", 5, c["market"], "core"), S)
            assert d["date"].max() <= dev_end(c["market"], S), name
            for year, hs in train.family_folds(c, S).items():
                for h, (f, tr, te) in hs.items():
                    assert tr["date"].max() < f.test_start <= te["date"].min(), (name, year, h)


def test_settings_files_name_known_signals_and_directions():
    known = set(inputs.EXTRA) | set(inputs.numeric_features("IN")) | set(inputs.numeric_features("US"))
    known |= {f"s_{k.split('_', 1)[1]}" for k in inputs.SIGNED}
    configs = train.read_configs(S)
    assert configs
    for name, c in configs.items():
        for part in ("card", "trees"):
            sig = c.get(part, {}).get("signals", {})
            assert set(sig) <= known, (name, set(sig) - known)
            assert set(sig.values()) <= {-1, 0, 1}
