"""P19, I-017: India stays closed after 30 June 2025, whatever flag or setting is used; the cut of the data copy; sign-off."""

import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from esw.config import get_settings, load_settings, use_settings
from esw.evaluation import baselines_run_v2, held_out, splits, tasks, verdicts
from esw.evaluation import dataset as ds
from esw.trading import carry
from esw.trading.gold_switch import load_market

S = load_settings()
END = pd.Timestamp("2025-06-30")
CLOSED = f"{ds.IN_OPEN_END + pd.Timedelta(days=1):%Y-%m-%d}"  # first closed Indian day


def _rows(*pairs):
    return pd.DataFrame({"instrument_id": [i for i, _ in pairs], "date": pd.to_datetime([d for _, d in pairs]), "pos": range(len(pairs))})  # fmt: skip


# ---------------------------------------------------------------- the normal store refuses India
def test_frozen_flag_does_not_open_part_2():
    late = _rows(("IN:Y", "2024-05-02"), ("IN:Y", CLOSED))
    with pytest.raises(ds.LockboxError, match="closed"):
        ds.assert_no_lockbox(late, S, frozen=True)
    for period in ("lockbox", "all"):
        with pytest.raises(ds.LockboxError):
            ds.select_period(late, late, period, 5, S, frozen=True)
        with pytest.raises(ds.LockboxError):  # also if only the calendar of the fund reaches further
            ds.select_period(late.iloc[:1], late, period, 5, S, frozen=True)
    ds.assert_no_lockbox(_rows(("IN:Y", "2025-06-30"), ("US:X", "2026-11-16")), S, frozen=True)


def test_studies_of_the_normal_store_refuse_the_flag():
    s = S.model_copy(
        update={"params": S.params.model_copy(update={"DATA_CUTOFF": pd.Timestamp(CLOSED).date()})}
    )
    with pytest.raises(ds.LockboxError):
        carry.study_end(s, frozen=True)
    with pytest.raises(ds.LockboxError):
        load_market("gold", s, frozen=True)
    live = S.model_copy(update={"paths": S.paths.model_copy(update={"curated": "data/live/curated"})})
    assert carry.study_end(live, frozen=True) == pd.Timestamp(S.params.DATA_CUTOFF)  # the daily monitors


def test_real_store_refuses_india_with_the_flag():
    if not (S.path("derived") / "labels" / "targets_v2.parquet").exists():
        pytest.skip("no data")
    if pd.Timestamp(S.params.DATA_CUTOFF) <= ds.IN_OPEN_END:
        pytest.skip("part 2 has been opened (D-066)")
    for t in (tasks.Task("rev", 5, "IN", "core"), tasks.Task("lp_rev", 5, "IN", "metals"), tasks.Task("bas_rev", 1, "IN", "mcx")):  # fmt: skip
        with pytest.raises(ds.LockboxError):
            tasks.load(t, S, "all", True)


def test_no_setting_moves_the_indian_end_past_the_opened_day():
    s = S.model_copy(
        update={"params_v2": S.params_v2.model_copy(update={"INDIA_DEV_END": pd.Timestamp(CLOSED).date()})}
    )
    with pytest.raises(ds.LockboxError):
        ds.dev_end("IN", s)
    for o in held_out.OPENINGS.values():
        assert o.market == "US" or pd.Timestamp(o.end) <= max(END, pd.Timestamp("2026-11-16"))


def test_no_call_with_the_flag_in_the_package():
    """`models.inputs.signal_table` is frozen code without a guard of its own: nothing may call it with the flag. The only
    callers of `frozen=True` are the two live monitors, which read `data/live/` only (tested in `test_value.py`)."""
    hits = [
        p.relative_to("src/esw").as_posix()
        for p in Path("src/esw").rglob("*.py")
        for line in p.read_text(encoding="utf-8").splitlines()
        if re.search(r"\(.*frozen=True\)", line)
        and "@dataclass" not in line
        and "raise" not in line
        and "`" not in line
    ]
    assert sorted(hits) == ["monitors/switch.py", "value/live.py"]


# ---------------------------------------------------------------- settings and folds
def test_settings_of_an_opening():
    s = held_out.settings_for("in_part1", S)
    assert ds.dev_end("IN", s) == END and ds.dev_end("US", s) == pd.Timestamp("2019-12-31")
    assert s.paths.curated == "data/held_out/in_part1/curated" and "not_available" in s.paths.staged
    assert s.paths.reports.startswith("data/held_out") and s.paths.reference == S.paths.reference
    with pytest.raises(ds.LockboxError):
        ds.assert_no_lockbox(_rows(("IN:Y", "2025-07-01")), s)
    u = held_out.settings_for("us", S)
    assert ds.dev_end("US", u) == pd.Timestamp("2026-11-16") and ds.dev_end("IN", u) == pd.Timestamp(
        "2023-12-31"
    )
    assert S.params_v2.INDIA_DEV_END.year == 2023  # the normal settings are untouched


def test_folds_follow_the_settings():
    if not (S.path("curated") / "calendar.parquet").exists():
        pytest.skip("no data")
    s = held_out.settings_for("in_part1", S)
    s.paths.curated = S.paths.curated  # the calendar is the same in every copy
    f = splits.folds_for("IN", "dev", s)
    assert [x.year for x in f] == [2024, 2025] and {x.role for x in f} == {splits.HELD_OUT}
    assert f[0].train_end < pd.Timestamp("2023-12-20") and splits.first_test_day("IN", s).year == 2024
    assert [x.year for x in splits.folds_for("US", "dev", s)] == list(range(2010, 2020))
    assert splits.folds_for("IN", "dev", S)[0].year == 2014
    with pytest.raises(ValueError, match="frozen penalty"):
        t = tasks.Task("rev", 5, "IN", "core")
        old = tasks.load
        try:
            tasks.load = lambda *a: _fake_task_rows()
            baselines_run_v2.out_of_fold(t, s)
        finally:
            tasks.load = old


def _fake_task_rows():
    d = pd.bdate_range("2023-01-02", "2024-06-28")
    return pd.DataFrame({"instrument_id": "IN:X", "date": d, "pos": range(len(d)), "y": np.arange(len(d)) % 2, "month": "m", "group": "IN_GOLD"})  # fmt: skip


def test_use_settings_switches_and_restores():
    s = held_out.settings_for("rehearsal_in", S)
    use_settings(s)
    try:
        assert get_settings() is s
    finally:
        use_settings(None)
    assert get_settings().paths.curated == S.paths.curated


# ---------------------------------------------------------------- the cut
def test_cut_by_date_known_at_and_until():
    end = pd.Timestamp("2025-06-30")
    utc = lambda *d: pd.to_datetime(list(d), utc=True, format="mixed")  # noqa: E731
    x = pd.DataFrame(
        {"instrument_id": "IN:X", "date": pd.to_datetime(["2025-06-30", "2025-06-30", "2025-07-01"]),
         "known_at": utc("2025-07-01 02:00", "2025-08-01", "2025-07-02"), "ingested_at": utc("2026-11-01", "2026-11-01", "2026-11-01")}
    )  # fmt: skip
    assert held_out.cut(x, "nav_daily", end).index.tolist() == [0]
    e = pd.DataFrame(
        {"effective_at": pd.to_datetime(["2024-04-01", "2025-07-01"]), "known_at": utc("2024-03-21", "2025-06-15"),
         "ended_known_at": utc("2025-09-01", None), "ended_at": ["2025-09-01", None]}
    )  # fmt: skip
    k = held_out.cut(e, "operational_event", end)
    assert len(k) == 1 and pd.isna(k["ended_known_at"].iloc[0]) and pd.isna(k["ended_at"].iloc[0])
    i = pd.DataFrame({"approx_onset": ["2024-04-01", "2025-10-09"], "approx_end": ["2025-12-01", None], "peak_date": ["2024-04-05", None]})  # fmt: skip
    k = held_out.cut(i, "incident", end)
    assert len(k) == 1 and pd.isna(k["approx_end"].iloc[0]) and k["peak_date"].iloc[0] == "2024-04-05"
    cal = pd.DataFrame({"date": pd.to_datetime(["2026-01-01"])})
    assert len(held_out.cut(cal, "calendar", end)) == 1


def test_us_copy_holds_no_indian_rows():
    x = pd.DataFrame({"instrument_id": ["US:X", "IN:Y"], "market": ["US", "IN"]})
    assert held_out.without_india(x, "px_daily")["instrument_id"].tolist() == ["US:X"]
    s = pd.DataFrame({"series_id": ["vix", "in_tbill91", "india_vix"], "value": 1.0})
    assert held_out.without_india(s, "series_daily")["series_id"].tolist() == ["vix"]
    b = pd.DataFrame(
        {"instrument_id": ["BAS:mcx_gold", "BAS:comex_gold"], "underlying": ["mcx_gold", "comex_gold"]}
    )
    assert held_out.without_india(b, "targets_basis")["underlying"].tolist() == ["comex_gold"]
    assert held_out.without_india(pd.DataFrame({"a": [1]}), "spot_street").empty


@pytest.mark.parametrize("name", list(held_out.OPENINGS))
def test_every_copy_on_disk_ends_on_its_last_day(name):
    if held_out.OPENINGS[name].market == "IN" and pd.Timestamp(held_out.OPENINGS[name].end) > ds.IN_OPEN_END:
        with pytest.raises(ds.LockboxError):
            held_out.settings_for(name, S)
        return
    s = held_out.settings_for(name, S)
    if not (s.path("derived") / "labels" / "trade_outcomes.parquet").exists():
        pytest.skip("this copy has not been built")
    t = held_out.check_store(s)
    dates = t[t["column"].eq("date")]
    assert len(dates) > 15 and (dates["last"].dropna() <= pd.Timestamp(held_out.OPENINGS[name].end)).all()


# ---------------------------------------------------------------- permission
def test_sign_off_is_checked(tmp_path):
    assert len(held_out.check_sign_off(S, need_clean=False)) == 64
    for d in ("config", "records"):
        (tmp_path / d).mkdir()
    text = (S.path("config") / "pre_registration.md").read_bytes()
    log = (S.path("records") / "DECISIONS.md").read_text(encoding="utf-8")
    s = S.model_copy(update={"root": tmp_path})
    (tmp_path / "records" / "DECISIONS.md").write_text(log, encoding="utf-8")
    (tmp_path / "config" / "pre_registration.md").write_bytes(text)
    held_out.check_sign_off(s, need_clean=False)
    (tmp_path / "config" / "pre_registration.md").write_bytes(text + b" ")
    with pytest.raises(ds.LockboxError, match="changed after the sign-off"):
        held_out.check_sign_off(s, need_clean=False)
    (tmp_path / "records" / "DECISIONS.md").write_text("nothing", encoding="utf-8")
    with pytest.raises(ds.LockboxError, match="not signed"):
        held_out.check_sign_off(s, need_clean=False)


# ---------------------------------------------------------------- measures
def test_auc_draws_agree_with_the_plain_measure():
    rng = np.random.default_rng(1)
    y, p, month = (
        rng.integers(0, 2, 300).astype(float),
        rng.random(300).round(2),
        np.repeat(np.arange(10), 30),
    )
    one = verdicts.auc_draws(y, p, month, np.ones((1, 10)))[0]
    assert one == pytest.approx(verdicts.metrics.roc_auc(y, p))
    drop = np.ones((1, 10))
    drop[0, 3] = 0
    keep = month != 3
    assert verdicts.auc_draws(y, p, month, drop)[0] == pytest.approx(
        verdicts.metrics.roc_auc(y[keep], p[keep])
    )


# ---------------------------------------------------------------- points of the independent review
def test_indian_rates_leave_the_us_features():
    x = pd.DataFrame({"instrument_id": ["US:X"], "market": ["US"], "f12_in_bill": [6.5], "f12_gvz_z": [1.0]})
    y = held_out.without_india(x, "features_us")
    assert y["f12_in_bill"].isna().all() and y["f12_gvz_z"].eq(1).all()


def test_a_killed_run_counts_as_an_opening(tmp_path):
    s = S.model_copy(update={"root": tmp_path})
    for n in (
        "20270101-101010_lockbox_us",
        "20270101-101010_rehearsal_dev_us",
        "20270102-101010_lockbox_in_part1_2",
    ):
        (tmp_path / "runs" / n).mkdir(parents=True)
    assert held_out.earlier_runs(s, "lockbox_us") == ["20270101-101010_lockbox_us"]
    assert held_out.earlier_runs(s, "lockbox_in_part1") == ["20270102-101010_lockbox_in_part1_2"]


def test_cause_tags_are_judged_on_both_markets_together():
    t = pd.DataFrame(
        {"cause": ["CRE", "CRE", "STL"], "tag": ["CRE", "NONE", "STL"], "second": "NONE", "points_rule": "NONE",
         "largest_swing_rule": "CRE", "window": "start"}
    )  # fmt: skip
    row, table = verdicts.tag_verdict(t)
    assert row["test"] == "H-EXPL" and row["events"] == 2 and row["reference"] == pytest.approx(2 / 3)
    assert table.loc[table["rule"].eq("largest_swing_rule"), "agree"].iloc[0] == 2


def test_after_tax_is_a_yearly_rate_for_a_part_year():
    from esw.evaluation.lockbox_money import tax_table

    t = tax_table(pd.Series([0.12, 0.06]), pd.Series([0.12, 0.06]), 18).set_index("investor")
    assert t["difference"].iloc[0] == pytest.approx(0)
    assert t["future_pct"].iloc[0] == pytest.approx(100 * ((1.12 * 1.06) ** (12 / 18) - 1))


def test_difference_of_two_books_uses_the_same_months():
    from esw.evaluation.lockbox_money import difference

    d = pd.to_datetime(["2020-01-05", "2020-02-05", "2020-03-05"])
    a = pd.DataFrame({"date": d, "net": [10.0, 20.0, 30.0]})
    r = difference(a, a, 1)
    assert r["net"] == 0 and r["lo"] == 0 and r["hi"] == 0
    r = difference(a, a.assign(net=a["net"] - 5), 1)
    assert r["lo"] == pytest.approx(5) and r["hi"] == pytest.approx(5)
