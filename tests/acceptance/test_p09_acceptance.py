"""P09 acceptance: labels, episodes, triggers, variants; anchor episodes; event-count gate; reports."""

import pandas as pd
import pytest

from esw.config import find_repo_root, get_settings

pytestmark = pytest.mark.acceptance
ROOT = find_repo_root()
LAB = get_settings().path("derived") / "labels"


@pytest.fixture(scope="module")
def eps():
    return pd.read_parquet(LAB / "episodes.parquet")


def test_ac_09_2_outputs_and_variants():
    for f in ("daily_labels.parquet", "episodes.parquet", "secondary_triggers.parquet"):
        assert (LAB / f).exists()
    assert len(list((LAB / "variants").glob("*/episodes.parquet"))) == 27
    t = pd.read_parquet(LAB / "secondary_triggers.parquet")
    assert {"sec", "sebi", "noquote", "op_event"} <= set(t["trigger_type"])


def test_ac_09_3_anchor_episodes(eps):
    def onset(iid, lo, hi):
        e = eps[(eps.instrument_id == iid) & eps.onset.between(lo, hi)]
        return e.onset.min()

    assert onset("US:USO", "2020-04-01", "2020-05-15") <= pd.Timestamp("2020-04-21")
    assert onset("US:LQD", "2020-03-01", "2020-03-31") <= pd.Timestamp("2020-03-23")
    # UNG: persistent premium from 7 Aug 2009 (suspension 7 Jul; July premiums intermittent) - D-021
    assert (
        pd.Timestamp("2009-07-07")
        <= onset("US:UNG", "2009-07-01", "2009-09-30")
        <= pd.Timestamp("2009-08-28")
    )


def test_ac_09_4_gate():
    c = pd.read_csv(ROOT / "reports" / "labels" / "event_counts.csv").set_index("period")
    assert (
        c.loc["US dev", "onsets"] >= 40 and c.loc["US dev", "groups"] >= 3 and c.loc["US dev", "years"] >= 6
    )
    assert c.loc["US lockbox", "onsets"] >= 20


def test_ac_09_5_6_reports():
    for f in ("label_card.md", "incident_linking.csv", "event_counts.csv"):
        assert (ROOT / "reports" / "labels" / f).exists()
