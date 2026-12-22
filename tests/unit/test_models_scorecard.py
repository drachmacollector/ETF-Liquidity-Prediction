"""P17: scorecard, share table, calibration and alert levels on synthetic data."""

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.evaluation import events, metrics
from esw.models import calibrate as cal
from esw.models.challenger import Trees, draw_configs
from esw.models.quantile import ShareTable, ShareTrees, weighted_quantile
from esw.models.scorecard import FACTOR, Scorecard, fit_bins

S = load_settings()


def _rows(n=3000, seed=0):
    r = np.random.default_rng(seed)
    a, b = r.normal(size=n), r.normal(size=n)
    y = (r.random(n) < 1 / (1 + np.exp(-(0.3 + 1.2 * a - 0.8 * b)))).astype(int)
    d = pd.DataFrame({"a": a, "b": b, "noise": r.normal(size=n), "y": y, "group": "G", "asset_class": "x"})
    d.loc[r.random(n) < 0.08, "b"] = np.nan
    d["date"] = pd.Timestamp("2015-01-01") + pd.to_timedelta(np.arange(n) // 5, "D")
    return d


SIGNS = {"a": 1, "b": -1}


@pytest.mark.parametrize("direction", [1, -1])
def test_bins_are_monotone_in_the_given_direction_even_against_the_data(direction):
    d = _rows()
    b = fit_bins("a", d["a"], d["y"], direction=direction)
    w = b.woe[:-1]
    assert (np.diff(w) * direction >= -1e-12).all()
    assert len(w) == 1 if direction == -1 else 2 <= len(w) <= 6
    assert b.share[:-1].min() >= 0.05


def test_direction_is_learned_and_missing_values_have_their_own_bin():
    d = _rows()
    b = fit_bins("b", d["b"], d["y"])
    assert b.direction == -1
    assert b.index(np.array([np.nan]))[0] == len(b.edges) + 1 and b.label(len(b.edges) + 1) == "missing"
    assert b.share[-1] == pytest.approx(d["b"].isna().mean())
    empty = fit_bins("c", np.full(len(d), np.nan), d["y"])
    assert not len(empty.edges) and empty.woe[-1] == pytest.approx(0)


def test_points_reproduce_the_probability_and_twenty_points_double_the_odds():
    d = _rows()
    m = Scorecard(SIGNS).fit(d)
    p, total = m.predict(d), m.points(d).sum(axis=1)
    assert np.allclose(m.probability(total), p, atol=1e-12)
    odds = m.probability([0.0, 20.0]) / (1 - m.probability([0.0, 20.0]))
    assert odds[1] / odds[0] == pytest.approx(2) and pytest.approx(20 / np.log(2)) == FACTOR
    assert metrics.roc_auc(d["y"], p) > 0.75
    slope, _ = metrics.calibration_slope_intercept(d["y"], p)
    assert 0.8 < slope < 1.25


def test_same_rows_give_the_same_card_and_weights_are_never_negative():
    d = _rows()
    feats = SIGNS | {"noise": 1}
    a, b = Scorecard(feats).fit(d), Scorecard(feats).fit(d)
    assert (a.predict(d) == b.predict(d)).all() and (a.coef >= 0).all()
    pd.testing.assert_frame_equal(a.table(), b.table())


def test_reasons_are_the_bins_with_the_most_points():
    d = _rows()
    m = Scorecard(SIGNS).fit(d)
    r = m.reasons(d.head(50), 1)
    pts = m.points(d.head(50))
    for i, ((name, label, x),) in enumerate(r):
        assert name == pts.iloc[i].abs().idxmax() and x == pytest.approx(pts.iloc[i][name])
        assert label in set(m.table()["bin"])


def test_one_card_for_all_horizons_never_lowers_a_longer_horizon():
    d = _rows()
    r = np.random.default_rng(1)
    long = pd.concat([d.assign(horizon=1, y=d["y"] * (r.random(len(d)) < 0.5)), d.assign(horizon=5)])
    m = Scorecard(SIGNS).fit(long)
    assert (m.predict(d.assign(horizon=1)) < m.predict(d.assign(horizon=5))).all()
    t = Trees(SIGNS, {"rounds": 40}, seeds=1).fit(long)
    assert (t.predict(d.assign(horizon=1)) <= t.predict(d.assign(horizon=5)) + 1e-12).all()


def test_trees_are_reproducible_follow_the_directions_and_the_search_is_limited():
    d = _rows()
    a, b = (Trees(SIGNS, {"rounds": 60}, seeds=2, seed=7).fit(d).predict(d) for _ in range(2))
    assert (a == b).all()
    grid = pd.DataFrame({"a": np.linspace(-3, 3, 50), "b": 0.0})
    assert (np.diff(Trees(SIGNS, {"rounds": 60}).fit(d).predict(grid)) >= -1e-12).all()
    assert draw_configs(5, 1) == draw_configs(5, 1)
    with pytest.raises(ValueError):
        draw_configs(41, 1)


def _changes(n=6000, seed=3):
    r = np.random.default_rng(seed)
    score, dev = r.random(n), r.choice([-1, 1], n) * r.uniform(50, 400, n)
    share = score + r.normal(0, 0.2, n)
    return pd.DataFrame({"score": score, "dev_bps": dev, "d": -share * dev})


def test_share_table_finds_the_share_that_closes_and_its_range():
    m = ShareTable("score", bins=5).fit(_changes())
    te = _changes(seed=4)
    q = m.predict(te)
    assert (np.diff(m.q, axis=0) >= 0).all() and (np.diff(q, axis=1) >= 0).all()
    assert m.q[:, 1] == pytest.approx([0.1, 0.3, 0.5, 0.7, 0.9], abs=0.05)
    inside = ((te["d"] >= q[:, 0]) & (te["d"] <= q[:, 2])).mean()
    assert 0.77 < inside < 0.83
    dear = q[(te["dev_bps"] > 0) & (te["score"] > 0.8), 1]
    assert (dear < 0).all()  # a dear ETF is expected to fall towards normal


def test_share_trees_are_reproducible_and_ordered():
    d = _changes(2000)
    p = {"rounds": 40}
    a = ShareTrees({"score": 1}, p, seeds=1).fit(d).predict(d)
    assert (a == ShareTrees({"score": 1}, p, seeds=1).fit(d).predict(d)).all()
    assert (np.diff(a, axis=1) >= 0).all()


def test_weighted_quantile():
    v, w = np.array([3.0, 1.0, 2.0]), np.array([1.0, 1.0, 8.0])
    assert weighted_quantile(v, w, [0.05, 0.5, 0.95]).tolist() == [1.0, 2.0, 3.0]


def test_sigmoid_calibration_repairs_a_shift_and_leaves_tiny_samples_alone():
    r = np.random.default_rng(0)
    p = r.uniform(0.05, 0.95, 4000)
    y = r.random(4000) < cal.expit(cal.logit(p) - 1)
    q = cal.Sigmoid().fit(p, y).predict(p)
    assert abs(q.mean() - y.mean()) < 0.01
    assert np.allclose(cal.Sigmoid().fit(p[:12], y[:12]).predict(p), p)


def test_horizons_in_order_counts_the_repairs():
    p = pd.DataFrame({1: [0.1, 0.4, np.nan], 3: [0.2, 0.3, 0.5], 5: [0.3, np.nan, 0.4]})
    m, changed = cal.in_order(p)
    assert changed == 2
    assert m[3].tolist() == [0.2, 0.4, 0.5] and m[5].iloc[2] == 0.5
    assert np.isnan(m.loc[1, 5]) and np.isnan(m.loc[2, 1])


def test_alert_levels_respect_the_budgets():
    days = pd.bdate_range("2015-01-01", "2016-12-31")
    o = pd.concat(
        [pd.DataFrame({"instrument_id": f"IN:{i}", "date": days, "pos": range(len(days))}) for i in range(5)]
    )
    p = np.random.default_rng(0).random(len(o))
    lev = cal.alert_levels(o, p, S)
    assert lev["HIGH"] > lev["WATCH"]
    assert events.alert_days_per_unit(o, p, lev["WATCH"], "month") <= S.params.ALERT_BUDGET_WATCH
    assert events.alert_days_per_unit(o, p, lev["HIGH"], "quarter") <= S.params.ALERT_BUDGET_HIGH
