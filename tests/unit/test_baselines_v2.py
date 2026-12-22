"""P16: tasks, rule-based score, baselines for changes, quantile metrics, fast bootstrap, folds."""

import hashlib

import numpy as np
import pandas as pd
import pytest

from esw.config import find_repo_root, load_settings
from esw.evaluation import baselines_v2 as b
from esw.evaluation import metrics, splits, tasks
from esw.evaluation.bootstrap import bootstrap, mean_boot, ranking_boot
from esw.evaluation.dataset import LockboxError

S = load_settings()
NAN = np.nan


def _signals(**kw):
    base = {"f1_abs_z": 2.5, "f1_n_absz_gt2_5": 1, "volume_ratio": 1.0, "backw_run": 0, "local_z": 0.0}
    n = max((len(v) for v in kw.values()), default=1)
    return pd.DataFrame({k: np.broadcast_to(kw.get(k, v), n) for k, v in base.items()}).astype(float)


def test_rule_annex_is_the_one_written_before_the_outcomes():
    text = (find_repo_root() / "config" / "b_rule_annex.md").read_bytes().replace(b"\r\n", b"\n")
    assert (
        hashlib.sha256(text).hexdigest() == "9dc7cc091f1cc71d8f50c9930f79fc39c3ca0618446710cf70bc6827e661ee63"
    )


def test_rule_points_follow_the_annex():
    p = b.rule_points
    assert p(_signals(f1_abs_z=[2, 2.99, 3, 4.99, 5, 40]))["gap"].tolist() == [0, 0, 1, 1, 2, 2]
    assert p(_signals(f1_n_absz_gt2_5=[1, 2, 3, 4, 5]))["persistence"].tolist() == [2, 1, 1, 0, 0]
    assert p(_signals(backw_run=[0, 2, 3, NAN]))["supply"].tolist() == [1, 1, 0, 1]
    assert p(_signals(local_z=[3, 3.1, -9, NAN]))["supply"].tolist() == [1, 0, 1, 1]
    assert p(_signals(volume_ratio=[1.99, 2, NAN]))["volume"].tolist() == [1, 0, 1]
    best = p(_signals(f1_abs_z=[6]))["score"].iloc[0]
    worst = p(_signals(f1_abs_z=[2], f1_n_absz_gt2_5=[5], volume_ratio=[3], backw_run=[4]))["score"].iloc[0]
    assert (best, worst) == (6, 0)


def test_rule_probability_uses_training_rows_only_and_rises_with_the_score():
    tr = _signals(f1_abs_z=np.tile([2.5, 3.5, 6.0], 40)).assign(y=np.tile([0, 1, 1], 40))
    m = b.BRule().fit(tr)
    q = m.predict(_signals(f1_abs_z=[2.5, 3.5, 6.0]))
    assert (np.diff(q) >= 0).all() and q[0] == 0 and q[2] == 1
    assert (m.predict(_signals(f1_abs_z=[2.5, 3.5, 6.0])) == q).all()


def _changes(n=4000, share=0.5, seed=0):
    r = np.random.default_rng(seed)
    s, u = r.uniform(5, 50, n), r.normal(0, 3, n)
    return pd.DataFrame(
        {"s_bps": s, "dev_bps": u * s, "d": s * (-share * u + r.normal(0, 1, n)), "asset_class": "x"}
    )


def test_ar_baseline_recovers_the_share_and_beats_no_change():
    tr, te = _changes(seed=1), _changes(seed=2)
    ar, pers = b.BAr().fit(tr), b.BPers().fit(tr)
    assert ar.k["x"] == pytest.approx(-0.5, abs=0.02)
    q = metrics.quantile_summary(te["d"], ar.predict(te), pers.predict(te))
    assert q["skill"] > 0.3 and q["coverage"] == pytest.approx(0.8, abs=0.03) and q["direction"] > 0.8
    assert (pers.predict(te)[:, 1] == 0).all()


def test_pinball_by_hand():
    q = np.array([[-1.0, 0.0, 2.0]])
    # 0.9 x 2 for the low quantile, 0.5 x 1, 0.1 x 1 for the high one
    assert metrics.pinball_rows([1.0], q)[0] == pytest.approx((0.1 * 2 + 0.5 * 1 + 0.1 * 1) / 3)


def test_fast_bootstrap_equals_the_direct_one():
    r = np.random.default_rng(3)
    n = 600
    p = np.round(r.uniform(size=n), 2)  # with ties
    y = (r.uniform(size=n) < p).astype(float)
    month = pd.Series(r.integers(0, 12, n).astype(str))
    ap, auc = ranking_boot(y, p, month, 40, 7)
    want = bootstrap(lambda w: metrics.pr_auc(y, p, w), month, 40, 7)
    assert ap == pytest.approx(want, abs=1e-9)
    ones, _ = ranking_boot(y, p, pd.Series(["a"] * n), 3, 7)
    assert ones == pytest.approx([metrics.pr_auc(y, p)] * 3)
    assert ranking_boot(y, p, pd.Series(["a"] * n), 3, 7)[1] == pytest.approx([metrics.roc_auc(y, p)] * 3)
    x = r.normal(size=n)
    direct = bootstrap(lambda w: (w * x).sum() / w.sum(), month, 40, 7)
    assert mean_boot(x, month, 40, 7)[:, 0] == pytest.approx(direct)


def test_edge_rule_trades_only_above_the_known_cost():
    tr = pd.DataFrame({"dev_bps": np.linspace(-400, 400, 201)})
    tr["gain_bps"] = 0.5 * tr["dev_bps"].abs()
    te = pd.DataFrame({"dev_bps": [100.0, -300.0], "known_cost_bps": [60.0, 60.0]})
    te["edge_gain"] = b.BEdge().fit(tr).predict(te)
    assert b.TRADE_RULES["B-EDGE"](te, 0).tolist() == [False, True]
    few = b.BEdge().fit(tr.head(50)).predict(te)
    assert np.isnan(few).all()


def test_folds_of_both_markets_and_long_windows():
    ind = splits.folds_for("IN", "dev", S)
    assert [f.year for f in ind] == list(range(2014, 2024))
    assert [f.year for f in ind if f.role == "confirmation"] == [2021, 2022, 2023]
    assert [f.year for f in splits.folds_for("US", "dev", S)] == list(range(2010, 2020))
    lock = splits.folds_for("IN", "lockbox", S)
    assert lock[0].test_start >= pd.Timestamp("2024-01-01") and lock[0].role == "lockbox"
    days = splits.market_days("IN", S)
    f = ind[3]
    d = pd.DataFrame(
        {"date": days[days.searchsorted(f.test_start) - 40 : days.searchsorted(f.test_start) + 5]}
    )
    for window in (5, 21):  # the longer window reaches further back than the embargo of 10 days
        tr, te = splits.split(d, f, S, days, window)
        gap = days.searchsorted(te["date"].min()) - days.searchsorted(tr["date"].max())
        assert gap == max(window + 1, S.params.EMBARGO)


def test_every_target_and_horizon_has_a_task():
    t = tasks.all_tasks(S)
    assert len({x.key for x in t}) == len(t)
    for name in ("rev", "rev_full", "rev_adj", "y", "y_comp", "dprem", "lp_rev", "dlp", "bas_rev", "dmispr"):
        assert {x.horizon for x in t if x.target == name} == set(S.params_v2.HORIZONS)
    assert {x.usable for x in t if x.pool == "nymex"} == {False}


def test_lockbox_needs_the_frozen_flag():
    with pytest.raises(LockboxError):
        tasks.load(tasks.Task("rev", 5, "IN", "core"), S, period="lockbox")
