"""P16 T16.1: four splits, lockbox guard and cross-market rule (Spec §4.22) on synthetic rows."""

import pandas as pd
import pytest

from esw.config import load_settings
from esw.evaluation import dataset as ds

DAYS = pd.bdate_range("2019-11-01", "2024-03-29")


@pytest.fixture(scope="module")
def settings():
    return load_settings()


def _rows(*pairs):
    return pd.DataFrame(
        {"instrument_id": [i for i, _ in pairs], "date": pd.to_datetime([d for _, d in pairs])}
    )


def _full(ids=("US:X", "IN:Y")):
    f = [pd.DataFrame({"instrument_id": i, "date": DAYS, "pos": range(len(DAYS))}) for i in ids]
    return pd.concat(f, ignore_index=True)


def test_split_of_each_boundary(settings):
    df = _rows(("US:X", "2019-12-31"), ("US:X", "2020-01-01"), ("IN:Y", "2023-12-31"), ("IN:Y", "2024-01-01"))
    assert ds.split_of(df, settings).tolist() == ["US_dev", "US_lockbox", "IN_dev", "IN_lockbox"]


@pytest.mark.parametrize("row", [("XX:Z", "2015-01-01"), ("US:X", None), (None, "2015-01-01")])
def test_unassignable_rows_fail_closed(settings, row):
    with pytest.raises(ds.LockboxError):
        ds.split_of(_rows(row), settings)


def test_cross_market_rule(settings):
    ds.assert_no_lockbox(_rows(("US:X", "2019-12-31"), ("IN:Y", "2023-12-29")), settings)
    # US 2021 is lockbox even next to an Indian fold of 2021
    pooled = _rows(("US:X", "2021-06-01"), ("IN:Y", "2021-06-01"))
    with pytest.raises(ds.LockboxError):
        ds.assert_no_lockbox(pooled, settings)
    ds.assert_no_lockbox(pooled, settings, frozen=True)
    with pytest.raises(ds.LockboxError):
        ds.assert_no_lockbox(_rows(("IN:Y", "2024-01-01")), settings)


def test_select_dev_purges_per_market(settings):
    df = _full()
    out = ds.select_period(df, df, "dev", 9, settings)
    last = out.groupby("instrument_id")["date"].max()
    for i, end in (("US:X", "2019-12-31"), ("IN:Y", "2023-12-29")):
        assert DAYS.get_loc(pd.Timestamp(end)) - DAYS.get_loc(last[i]) == 9
    longer = ds.select_period(df, df, "dev", 21, settings)
    assert len(out) - len(longer) == 2 * 12


def test_lockbox_and_all_need_frozen(settings):
    df = _full()
    for period in ("lockbox", "all"):
        with pytest.raises(ds.LockboxError):
            ds.select_period(df, df, period, 9, settings)
    out = ds.select_period(df, df, "lockbox", 9, settings, frozen=True)
    first = out.groupby("instrument_id")["date"].min()
    assert first["US:X"] == pd.Timestamp("2020-01-01") and first["IN:Y"] == pd.Timestamp("2024-01-01")
    with pytest.raises(ValueError):
        ds.select_period(df, df, "test", 9, settings, frozen=True)


@pytest.fixture
def store(settings, tmp_path):
    """A small derived store on disk so that `build` itself is exercised."""
    s = settings.model_copy(update={"root": tmp_path})
    base = s.path("derived")
    for d in ("features", "labels", "pricing"):
        (base / d).mkdir(parents=True)
    full = _full()[["instrument_id", "date"]]
    for m in ("US", "IN"):
        f = full[full["instrument_id"].str.startswith(m)].assign(market=m, f1=1.0)
        f.to_parquet(base / "features" / f"features_{m.lower()}.parquet")
    full.assign(y=0.0, y_h1=0.0, y_h3=0.0, eligible=True, episode_id=None).astype(
        {"episode_id": "object"}
    ).to_parquet(base / "labels" / "daily_labels.parquet")
    full.assign(group="G", lock_class="unconstrained", prem_bps=0.0).to_parquet(
        base / "pricing" / "pricing_panel.parquet"
    )
    return s


def test_build_respects_the_splits(store):
    us, ind = ds.build("US", settings=store), ds.build("IN", settings=store)
    assert us["date"].max() < pd.Timestamp("2020-01-01") and ind["date"].max() < pd.Timestamp("2024-01-01")
    ds.assert_dev_only(us, store)
    with pytest.raises(ds.LockboxError):
        ds.assert_dev_only(ind, store)  # P11 meaning unchanged: US development rows only
    pooled = ds.build("ALL", settings=store)
    assert len(pooled) == len(us) + len(ind)
    ds.assert_no_lockbox(pooled, store)
    assert set(ds.split_of(pooled, store)) == {"US_dev", "IN_dev"}


@pytest.mark.parametrize("market", ["US", "IN", "ALL"])
@pytest.mark.parametrize("period", ["lockbox", "all"])
def test_build_blocks_lockbox(store, market, period):
    with pytest.raises(ds.LockboxError):
        ds.build(market, period, settings=store)
    assert len(ds.build(market, period, settings=store, frozen=True))
