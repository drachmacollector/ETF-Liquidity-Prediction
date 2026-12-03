"""P10: per-family hand-computed feature tests and the registry meta-test (T10.5 items 4; AC-10.3).

A small synthetic market (no files) is pushed through the real feature functions."""

import numpy as np
import pandas as pd
import pytest

from esw.features.build import NAV_DEPENDENT, _pit_gap, compute
from esw.features.pit import decision_times
from esw.features.registry import REGISTRY, FeatureContext

N = 320
US_IDS = {
    "US:USO": ("US_COMM_FUT", "crude"),
    "US:GLD": ("US_COMM_PHYS", "gold"),
    "US:P1": ("US_COMM_PHYS", "gold"),
    "US:P2": ("US_COMM_PHYS", "gold"),
    "US:EWJ": ("US_INTL", "single_country_dm"),
    "US:SPY": ("US_CTRL", "large_cap_us"),
}
IN_IDS = {
    "IN:G1": ("IN_GOLD", "gold"),
    "IN:G2": ("IN_GOLD", "gold"),
    "IN:G3": ("IN_GOLD", "gold"),
    "IN:INF769K01HP3": ("IN_INTL", "single_country_dm"),
}


def _days(start="2018-01-02", n=N + 30):
    return pd.bdate_range(start, periods=n)


def _market(ids: dict, market: str, seed: int = 0, days=None) -> FeatureContext:
    rng = np.random.default_rng(seed)
    days = days if days is not None else _days()
    rows = []
    for k, (iid, (grp, sub)) in enumerate(ids.items()):
        d = days[:N]
        nav = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, N)))
        prem = rng.normal(0, 10, N)
        close = nav * (1 + prem / 1e4)
        rows.append(
            pd.DataFrame(
                {
                    "instrument_id": iid,
                    "date": d,
                    "market": market,
                    "group": grp,
                    "subgroup": sub,
                    "legal_form": "etf",
                    "nav_basis": "standard",
                    "open": close * (1 + rng.normal(0, 0.002, N)),
                    "high": close * 1.01,
                    "low": close * 0.99,
                    "close": close,
                    "volume": rng.integers(1_000, 10_000, N).astype(float),
                    "traded_value": np.nan,
                    "n_trades": rng.integers(10, 100, N).astype(float),
                    "nav": nav,
                    "shares_out": 1e6 + 1e3 * np.arange(N) * (k + 1),
                    "prem_bps": prem,
                    "lock_class": "unconstrained",
                    "nav_spike": False,
                    "post_strike_move_bps": rng.normal(0, 5, N) if iid == "US:GLD" else np.nan,
                    "lp_bps_med5": rng.normal(50, 20, N) if grp == "IN_GOLD" else np.nan,
                    "band_regime_code": "t2_nav_20" if market == "IN" else None,
                }
            )
        )
    df = pd.concat(rows, ignore_index=True)
    g = df.groupby("instrument_id", sort=False)
    df["ret_px"] = g["close"].pct_change()
    df["ret_nav"] = g["nav"].pct_change()
    df["div_bps"] = 1e4 * (df["ret_px"] - df["ret_nav"])
    df["b_bps"] = 0.0
    df["s_bps"] = 10.0
    df["dev_bps"] = df["prem_bps"] - df["b_bps"]
    df["z"] = df["dev_bps"] / df["s_bps"]
    df["band_lo_bps"], df["band_hi_bps"] = -20.0, 20.0
    df["band_width_bps"] = 40.0
    df["excess_bps"] = np.where(
        df["prem_bps"] > 20, df["prem_bps"] - 20, np.where(df["prem_bps"] < -20, df["prem_bps"] + 20, 0.0)
    )
    mic = "XNYS" if market == "US" else "XNSE"
    df["tau"] = decision_times(df["date"], market, days).astype("datetime64[ns, UTC]")
    df["nav_late"] = False
    series = {}
    for sid in (
        "vix",
        "india_vix",
        "baa10y",
        "usd_broad",
        "usdinr_yf",
        "usdjpy",
        "usdhkd",
        "wti_fut",
        "gold_usd_fut",
        "idx_spx",
        "idx_n225",
        "idx_nifty50",
        "idx_nyfang",
        "wti_c1",
        "wti_c2",
    ):
        series[sid] = 20 + np.abs(np.cumsum(rng.normal(0, 1, len(df))))
    events = pd.DataFrame(
        {
            "event_id": ["E1", "E2"],
            "type": ["creation_suspended", "creation_resumed"],
            "instrument_ids": [list(ids)[0]] * 2,
            "known_at": pd.to_datetime([days[100], days[110]]).tz_localize("UTC") + pd.Timedelta(hours=14),
            "ended_known_at": pd.to_datetime([pd.NaT, pd.NaT]).tz_localize("UTC"),
        }
    )
    cap = pd.DataFrame(
        {
            "instrument_id": [list(ids)[0]],
            "metric": ["registered_shares_remaining"],
            "known_at": pd.to_datetime([days[50]]).tz_localize("UTC"),
            "value": [5e5],
        }
    )
    cals = {mic: days, "XTKS": days.delete(150)}
    return FeatureContext(
        market, df, pd.DataFrame(series), events, cap, cals, pd.DataFrame(), listing_mic=mic
    )


@pytest.fixture(scope="module")
def us():
    ctx = _market(US_IDS, "US")
    return ctx, compute(ctx)


@pytest.fixture(scope="module")
def ind():
    ctx = _market(IN_IDS, "IN", seed=1)
    return ctx, compute(ctx)


def _row(ctx, iid, i):
    return ctx.df.index[(ctx.df["instrument_id"] == iid)][i]


def test_meta_every_registered_feature_exercised(us, ind):
    """AC-10.3: every registered feature is computed by at least one test and is not all-null."""
    for fid, spec in REGISTRY.items():
        outs = [o for (c, o), m in ((us, "US"), (ind, "IN")) if m in spec.markets]
        assert outs, fid
        assert any(fid in o and o[fid].notna().any() for o in outs), f"{fid} never produced a value"


def test_f1_slope_and_sign(us):
    ctx, _ = us
    ctx = _market(US_IDS, "US")
    i0 = _row(ctx, "US:SPY", 200)
    for k in range(5):
        ctx.df.loc[i0 - 4 + k, "z"] = float(k)
        ctx.df.loc[i0 - 4 + k, "dev_bps"] = 1.0 if k != 1 else -1.0
    assert REGISTRY["f1_z_slope5"].fn(ctx)[i0] == pytest.approx(1.0)
    assert REGISTRY["f1_sign_consistency5"].fn(ctx)[i0] == pytest.approx(0.8)
    assert REGISTRY["f1_abs_z"].fn(ctx)[i0] == 4.0


def test_f2_shares_change(us):
    ctx, out = us
    i = _row(ctx, "US:GLD", 200)
    so = ctx.df["shares_out"]
    assert out.loc[i, "f2_so_chg5"] == pytest.approx(so[i] / so[i - 5] - 1)


def test_f3_constraint_resolved_by_later_event(us):
    ctx, out = us
    rows = ctx.df["instrument_id"] == "US:USO"
    a = out.loc[rows, "f3_constraint_active"].to_numpy()
    # known at days[100] 14:00 UTC -> first τ after it is that of row 99 (08:00 on day 100 is earlier) -> row 100
    assert a[:100].sum() == 0 and a[100] == 1 and a[109] == 1 and a[110:].sum() == 0
    age = out.loc[rows, "f3_constraint_age"].to_numpy()
    assert age[100] == 0 and age[105] == 5 and np.isnan(age[99])
    peer = out.loc[ctx.df["instrument_id"] == "US:GLD", "f3_peer_constraint_active"]
    assert peer.sum() == 0  # USO is the only crude fund


def test_f3_open_constraint_decays():
    ctx = _market(US_IDS, "US")
    ctx.events = ctx.events.iloc[[0]]
    a = REGISTRY["f3_constraint_active"].fn(ctx)[ctx.df["instrument_id"] == "US:USO"].to_numpy()
    assert a[100] == 1 and a[160] == 1 and a[200:].sum() == 0  # 90 calendar days later it lapses


def test_f4_zero_volume_and_stale():
    ctx = _market(US_IDS, "US")
    i = _row(ctx, "US:SPY", 200)
    ctx.df.loc[i - 2 : i, "volume"] = 0
    ctx.df.loc[i, "close"] = ctx.df.loc[i - 1, "close"]
    assert REGISTRY["f4_zero_vol_days20"].fn(ctx)[i] == 3
    assert REGISTRY["f4_stale_close_flag"].fn(ctx)[i] == 1


def test_f5_nav_unchanged_run_and_home_closed(us):
    ctx = _market(US_IDS, "US")
    i = _row(ctx, "US:SPY", 200)
    ctx.df.loc[i - 3 : i, "nav"] = ctx.df.loc[i - 4, "nav"]
    assert REGISTRY["f5_nav_unchanged_run"].fn(ctx)[i] == 4
    c = REGISTRY["f5_home_closed_today"].fn(ctx)
    j = _row(ctx, "US:EWJ", 150)
    assert c[j] == 1 and c[j - 1] == 0 and c[_row(ctx, "US:SPY", 150)] == 0
    assert REGISTRY["f5_home_closed_next"].fn(ctx)[j - 1] == 1


def test_f6_drawdown(us):
    ctx = _market(US_IDS, "US")
    i = _row(ctx, "US:SPY", 200)
    ctx.df.loc[i - 19 : i, "nav"] = 100.0
    ctx.df.loc[i - 5, "nav"] = 125.0
    assert REGISTRY["f6_nav_dd20"].fn(ctx)[i] == pytest.approx(-0.2)


def test_f7_peer_median_excludes_self(us):
    ctx = _market(US_IDS, "US")
    d = ctx.df
    day = d["date"].iloc[200]
    for iid, z in (("US:GLD", 9.0), ("US:P1", 1.0), ("US:P2", 3.0)):
        d.loc[(d["instrument_id"] == iid) & (d["date"] == day), "z"] = z
    v = REGISTRY["f7_peer_z_median"].fn(ctx)
    gld = d.index[(d["instrument_id"] == "US:GLD") & (d["date"] == day)][0]
    p1 = d.index[(d["instrument_id"] == "US:P1") & (d["date"] == day)][0]
    assert v[gld] == pytest.approx(2.0) and v[p1] == pytest.approx(6.0)
    assert np.isnan(v[d.index[(d["instrument_id"] == "US:USO") & (d["date"] == day)][0]])  # < 2 peers


def test_f8_breadth():
    ctx = _market(US_IDS, "US")
    d = ctx.df
    day = d["date"].iloc[200]
    m = d["date"] == day
    d.loc[m, "z"] = [3.0, 0.0, 0.0, -2.5, 0.0, 0.0]
    assert REGISTRY["f8_breadth_absz_gt2"].fn(ctx)[m].iloc[0] == pytest.approx(2 / 6)


def test_f9_adhoc_closure_only_after_announcement():
    days = pd.bdate_range("2018-01-02", "2019-06-28").delete(
        pd.bdate_range("2018-01-02", "2019-06-28").get_loc(pd.Timestamp("2018-12-05"))
    )
    ctx = _market({"US:SPY": ("US_CTRL", "large_cap_us")}, "US", days=days)
    d = ctx.df
    f = REGISTRY["f9_days_to_holiday"].fn(ctx)
    nov29 = d.index[d["date"] == "2018-11-29"][0]  # τ = 30 Nov 08:00 ET, before the 1 Dec announcement
    nov30 = d.index[d["date"] == "2018-11-30"][0]  # τ = 3 Dec 08:00 ET, after it
    assert f[nov30] == 3  # Dec 3, 4 trade; Dec 5 closed
    assert f[nov29] == 10  # the closure is not yet known: no weekday holiday within 10 days


def test_f10_asset_class(us, ind):
    assert set(us[1]["f10_asset_class"]) == {
        "commodity_futures",
        "commodity_physical",
        "intl_equity",
        "dom_equity",
    }
    assert set(ind[1]["asset_class"]) == {"commodity_physical", "intl_equity"}


def test_nav_late_rows_null_nav_dependent():
    ctx = _market(US_IDS, "US")
    i = _row(ctx, "US:SPY", 200)
    ctx.df.loc[i, "nav_late"] = True
    out = compute(ctx)
    for fid in NAV_DEPENDENT | {"f1_z"}:
        if fid in out:
            assert np.isnan(out.loc[i, fid]), fid
    assert not np.isnan(out.loc[i, "f7_ret_px5"])


def test_pit_gap_recomputes_spike_days():
    df = pd.DataFrame(
        {
            "nav_spike": [False, True],
            "close": [100.0, 110.0],
            "nav": [100.0, 100.0],
            "lock_class": ["unconstrained"] * 2,
            "prem_bps": [0.0, np.nan],
            "b_bps": [0.0, 5.0],
            "s_bps": [10.0, 10.0],
            "dev_bps": [0.0, np.nan],
            "z": [0.0, np.nan],
            "band_lo_bps": [-20.0, -20.0],
            "band_hi_bps": [20.0, 20.0],
            "excess_bps": [0.0, np.nan],
        }
    )
    out = _pit_gap(df)
    assert out.loc[1, "prem_bps"] == pytest.approx(1000) and out.loc[1, "z"] == pytest.approx(99.5)
    assert out.loc[1, "excess_bps"] == pytest.approx(980)
