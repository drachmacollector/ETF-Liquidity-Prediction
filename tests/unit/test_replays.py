"""P19 T19.3 replays: events stand on the day they became known, levels and warnings are found, missing data are named."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from esw.config import get_settings
from esw.reporting import replays as rp
from esw.reporting.wording import scan

DAYS = pd.bdate_range("2017-01-02", "2017-12-29")
ONSET = DAYS[100]


def _event(**k):
    base = {"type": "creation_suspended", "effective_at": pd.NaT, "known_at": pd.NaT, "ended_known_at": pd.NaT,
            "date_precision": "day", "instrument_ids": "US:A", "related_incident_id": "INC-T"}  # fmt: skip
    return base | k


def test_marker_stands_on_the_local_day_the_news_was_known():
    e = pd.DataFrame(
        [
            _event(effective_at=pd.Timestamp("2017-05-01"), known_at=pd.Timestamp("2017-05-10 02:00", tz="UTC"),
                   ended_known_at=pd.Timestamp("2017-06-01 20:00", tz="UTC")),
        ]
    )  # fmt: skip
    m = rp.event_markers(e, "US")  # 02:00 UTC is the evening before in New York
    assert m["day"].tolist() == [pd.Timestamp("2017-05-09"), pd.Timestamp("2017-06-01")]
    assert m["effective"].tolist() == ["01 May 2017", ""] and m["text"][1].startswith("end of")
    assert rp.event_markers(e, "IN")["day"][0] == pd.Timestamp("2017-05-10")
    e["effective_at"] = pd.Timestamp("2011-01-01")
    assert rp.event_markers(e, "US")["day"].equals(m["day"])


def test_end_of_an_event_is_not_shown_twice():
    at = pd.Timestamp("2017-06-01 12:00", tz="UTC")
    e = pd.DataFrame([_event(known_at=pd.Timestamp("2017-05-10", tz="UTC"), ended_known_at=at),
                      _event(type="creation_resumed", known_at=at)])  # fmt: skip
    assert rp.event_markers(e, "US")["text"].tolist() == [
        "creation of new units suspended",
        "creation of new units resumed",
    ]


def test_first_level_and_level_before():
    y = pd.DataFrame({"lev": [0, 1, 0, 2, 1]}, index=DAYS[[90, 92, 94, 97, 98]])
    assert rp.first_level(y, 1) == DAYS[92] and rp.first_level(y, 2) == DAYS[97]
    assert rp.first_level(y.iloc[:1], 1) is None
    assert rp.level_before(y, DAYS[100], DAYS) == 2  # evenings 95 to 99
    assert rp.level_before(y, DAYS[97], DAYS) == 1  # the day itself does not count
    assert rp.level_before(y, DAYS[80], DAYS) is None


def test_window_open_ended_long_and_short():
    d, cut = rp.window(ONSET, None, DAYS)
    assert (d[0], d[-1]) == (DAYS[80], DAYS[160]) and "no end on record" in cut
    d, cut = rp.window(DAYS[-10], None, DAYS)
    assert d[-1] == DAYS[-1] and "last day of the data" in cut
    d, cut = rp.window(ONSET, DAYS[105], DAYS)
    assert d[-1] == DAYS[105] and cut == ""
    assert "ran on until" in rp.window(ONSET, DAYS[200], DAYS)[1]
    assert "was not over" in rp.window(DAYS[-10], "2018-03-01", DAYS)[1]
    with pytest.raises(rp.NoData, match="after the last day"):
        rp.window("2018-02-01", None, DAYS)


def test_pick_days_keeps_the_start_and_the_noted_days():
    d = rp.pick_days(DAYS[80:161], ONSET, [DAYS[155]])
    assert len(d) == rp.MAX_ROWS and set(DAYS[80:111]) <= set(d) and DAYS[155] in d
    assert len(rp.pick_days(DAYS[:30], DAYS[20], [])) == 30


# ---------------------------------------------------------------- a small store
@pytest.fixture
def store(tmp_path, monkeypatch):
    s = get_settings()
    folders = {
        "derived": tmp_path / "derived",
        "curated": tmp_path / "curated",
        "reference": tmp_path / "ref",
    }
    fake = SimpleNamespace(params=s.params, params_v2=s.params_v2, sources={}, path=lambda k: folders[k])
    for p in ("labels", "pricing", "basis"):
        (folders["derived"] / p).mkdir(parents=True)
    folders["curated"].mkdir()
    folders["reference"].mkdir()
    monkeypatch.setattr(rp, "market_days", lambda m, s: pd.bdate_range("2017-01-02", "2020-06-30"))
    monkeypatch.setattr(rp, "fund_names", lambda s: pd.Series({"US:A": "AAA", "US:B": "BBB"}))

    prem = np.where((DAYS >= ONSET) & (DAYS[104] >= DAYS), 500.0, 10.0)
    px = pd.DataFrame({"instrument_id": "US:A", "date": DAYS, "close": 100 * (1 + prem / 1e4), "volume": 1e5, "nav": 100.0, "valid": True,
                       "lock_class": "unconstrained", "prem_bps": prem, "b_bps": 10.0, "s_bps": 20.0, "dev_bps": prem - 10, "band_lo_bps": -30.0,
                       "band_hi_bps": 50.0})  # fmt: skip
    px.to_parquet(folders["derived"] / "pricing" / "pricing_panel.parquet")
    ep = {
        "instrument_id": "US:A",
        "market": "US",
        "peak_dev_bps": 490.0,
        "timing_suspect": False,
        "incident_id": None,
    }
    pd.DataFrame(
        [
            ep | {"episode_id": "US:A#0", "onset": ONSET, "end": DAYS[104], "incident_id": "INC-T"},
            ep | {"episode_id": "US:A#1", "onset": DAYS[165], "end": DAYS[168], "peak_dev_bps": -300.0},
            ep | {"episode_id": "US:A#2", "onset": DAYS[180], "end": DAYS[183], "peak_dev_bps": 900.0, "timing_suspect": True},
            ep | {"episode_id": "US:A#3", "onset": pd.Timestamp("2019-12-30"), "end": pd.Timestamp("2020-01-10"), "peak_dev_bps": 2000.0},
            ep | {"episode_id": "US:A#4", "onset": pd.Timestamp("2020-03-10"), "end": pd.Timestamp("2020-03-20"), "peak_dev_bps": 3000.0},
        ]
    ).to_parquet(folders["derived"] / "labels" / "episodes.parquet")  # fmt: skip
    pd.DataFrame([_event(known_at=pd.Timestamp("2017-05-10 02:00", tz="UTC"), effective_at=pd.Timestamp("2017-05-19"))]).to_parquet(
        folders["curated"] / "operational_event.parquet")  # fmt: skip
    pd.DataFrame({"instrument_id": ["US:A", "US:B"], "is_mirae": False, "group": "US_BOND", "underlying": "bonds"}).to_parquet(
        folders["curated"] / "instrument.parquet")  # fmt: skip
    inc = {"market": "US", "include_in_validation": "y"}
    pd.DataFrame(
        [
            inc | {"incident_id": "INC-T", "name": "Test", "instrument_ids": "US:A;US:B", "approx_onset": f"{ONSET:%Y-%m-%d}", "approx_end": None},
            inc | {"incident_id": "INC-EMPTY", "name": "Nothing", "instrument_ids": "US:B", "approx_onset": "2017-06-01", "approx_end": "2017-06-20"},
        ]
    ).to_csv(folders["reference"] / "incidents.csv", index=False)  # fmt: skip

    w, h = s.params_v2.THR_WATCH["US"][5], s.params_v2.THR_HIGH["US"][5]
    text = {k: "text" for k in ("headline", "reason_1", "reason_2", "reason_3", "record", "case", "risk")}
    on = DAYS[60:100]
    y = pd.DataFrame(
        {"instrument_id": "US:A", "date": on, "p_h5": 0.001, "y": 0.0, "tag": "NONE", "second": None, **text}
    )
    y.loc[y["date"] == DAYS[97], ["p_h5", "y"]] = (w + 1e-6, 1.0)
    y.loc[y["date"] == DAYS[99], ["p_h5", "y"]] = (h + 1e-6, 1.0)
    y["p_h1"], y["p_h3"] = y["p_h5"] / 5, y["p_h5"] / 2
    run = tmp_path / "run" / "explain"
    run.mkdir(parents=True)
    y.to_parquet(run / "y_US_all.parquet")
    r = y.tail(1).assign(date=DAYS[101], p_h1=0.4, p_h3=0.6, p_h5=0.7, y=1.0)
    r.to_parquet(tmp_path / "rev_US_core.parquet")  # the other layout: directly in the folder
    r.iloc[:0].to_parquet(tmp_path / "rev_US_other.parquet")
    return fake, [tmp_path / "run", tmp_path], tmp_path / "out"


def test_replay_of_an_open_ended_incident(store):
    s, runs, out = store
    p = rp.write_replay("INC-T", "US", s, runs, out)
    t = p.read_text(encoding="utf-8")
    assert p.with_suffix(".png").exists() and not scan(t)
    assert "no end on record" in t
    assert (
        f"WATCH or higher was first shown on {DAYS[97]:%d %b %Y} (3 trading days before its breakdown began)"
        in t
    )
    assert f"HIGH was first shown on {DAYS[99]:%d %b %Y} (1 trading day before its breakdown began)" in t
    assert "Yes, there was a warning" in t and "a breakdown began within 5 days after 2 of them" in t
    assert "| 1 | 09 May 2017 | 22:00 | creation of new units suspended | 19 May 2017 | AAA |" in t
    assert "No price and NAV in this window: BBB." in t
    row = next(x for x in t.splitlines() if x.startswith("| 09 May 17"))
    assert "event 1 known" in row


def test_unlinked_breakdowns_stay_before_the_end_of_the_open_years(store):
    s, _, _ = store
    e = rp.largest_unlinked(s, "US", "2017-01-01", 3)
    assert e["episode_id"].tolist() == ["US:A#1", "US:A#2"]  # the suspect one last, though larger
    with pytest.raises(ValueError, match="neither"):
        rp.write_replay("US:A#4", "US", s, [], None)


def test_write_all_names_the_reason_for_a_missing_replay(store):
    s, runs, out = store
    r = rp.write_all("US", s, runs, "2017-01-01", "2017-12-31", out, n=1).set_index("id")
    assert list(r.index) == ["INC-T", "INC-EMPTY", "US:A#1"]
    assert r.loc["INC-T", "reason"] == "" and r.loc["US:A#1", "file"].endswith("US-A-1.md")
    assert "BBB" in r.loc["INC-EMPTY", "reason"] and pd.isna(r.loc["INC-EMPTY", "file"])
    t = (out / "US-A-1.md").read_text(encoding="utf-8")
    assert "had no breakdown forecast on any day of this window" in t


def test_missing_table_is_an_error(store):
    s, runs, out = store
    with pytest.raises(FileNotFoundError):
        rp.write_replay("INC-T", "US", s, runs[1:], out)
