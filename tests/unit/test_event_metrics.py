"""P11 T11.3 event metrics on a toy timeline: recall, lead time, chains, false alerts, budget, business."""

import numpy as np
import pandas as pd
import pytest

from esw.evaluation import business, events


def _toy():
    # one instrument, 20 scored days (pos 0..19); onset of E1 at pos 10 -> y = 1 at pos 5..9
    d = pd.DataFrame(
        {"instrument_id": "US:X", "pos": range(20), "date": pd.bdate_range("2015-01-01", periods=20)}
    )
    d["y"] = ((d["pos"] >= 5) & (d["pos"] <= 9)).astype(int)
    d["onset_episode_id"] = np.where(d["y"] == 1, "US:X#0", None)
    d["days_to_onset"] = np.where(d["y"] == 1, 10 - d["pos"], np.nan)
    return d


def test_chains_recall_lead_false():
    d = _toy()
    p = np.zeros(20)
    p[[1, 2]] = 0.9  # false chain
    p[[7, 8]] = 0.9  # true chain warning E1, first alert 3 days before the onset
    c = events.chains(d, p, 0.5)
    assert len(c) == 2 and list(c["has_pos"]) == [0, 1] and c["episode_id"].iloc[1] == "US:X#0"
    assert events.event_recall(d, p, 0.5) == 1.0
    assert events.lead_time(d, p, 0.5) == 3
    assert events.false_alert_rate(d, p, 0.5, "month") == pytest.approx(1 / 1)  # 1 false chain, 1 inst-month
    assert events.event_recall(d, p, 0.95) == 0.0


def test_gap_splits_chains_and_budget():
    d = _toy()
    p = np.zeros(20)
    p[[1, 3]] = 0.9  # not consecutive -> two chains
    assert len(events.chains(d, p, 0.5)) == 2
    thr = events.threshold_for_budget(d, p, budget=1.0, per="quarter")
    assert events.chains_per_unit(d, p, thr, "quarter") <= 1.0


def test_trigger_lead():
    d = _toy()
    p = np.zeros(20)
    p[12] = 0.9
    trig = pd.DataFrame({"instrument_id": ["US:X"], "trigger_date": [d["date"][15]]})
    r = events.trigger_lead(d, p, 0.5, trig, d[["instrument_id", "date", "pos"]], lead_window=5)
    assert r["n"] == 1 and r["warned_share"] == 1.0 and r["median_lead"] == 3


def test_premium_cost_avoided_literal():
    d = _toy()
    p = np.zeros(20)
    p[[6]] = 0.9
    eps = pd.DataFrame({"episode_id": ["US:X#0"], "end": [d["date"][13]], "direction": ["PREMIUM"]})
    prem = d[["instrument_id", "pos", "date"]].assign(prem_bps=np.arange(20) * 10.0)
    out = business.premium_cost_avoided(d, p, 0.5, eps, prem)
    # alert at pos 6 (60 bps); reference = min(end pos 13, 6 + 10) = 13 (130 bps); PREMIUM sign +1
    assert out["value_bps"].iloc[0] == pytest.approx(60 - 130)
    assert out["rupees_per_crore"].iloc[0] == pytest.approx(-70 * 1000)


def test_budget_counts_alert_days_not_chains():
    """D-026: an always-on alert is one chain but 20 alert days; it must not pass a 1-per-quarter budget."""
    d = _toy()
    p = np.full(20, 0.5)
    thr = events.threshold_for_budget(d, p, budget=1.0, per="quarter")
    assert thr > 0.5 and events.alert_days_per_unit(d, p, thr, "quarter") <= 1.0
    assert len(events.chains(d, p, 0.5)) == 1
