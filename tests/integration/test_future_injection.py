"""P10 T10.5 item 1 (System Specification §7 leakage control 3): future-injection test.

For sampled decision dates t, every input row not known by τ(t) is perturbed:
* pricing-panel rows dated after t (all numeric columns scaled by a random factor), and rows dated t
  whose NAV was uploaded after τ(t) (their NAV-derived columns);
* external series rows with known_at > τ(t) (values scaled);
* capacity rows with known_at > τ(t) (values scaled);
* operational events with known_at > τ(t) (known_at and effective_at shifted later; their end and any
  ended_known_at > τ(t) shifted too); NAV upload times after τ(t) shifted later;
* basis, Layer-1 and fair-NAV rows (P13) not known by τ(t) (values scaled).
Features are recomputed on the perturbed inputs; for every instrument the row dated t must equal the
stored feature panel exactly. The test needs the built data (skipped otherwise)."""

import numpy as np
import pandas as pd
import pytest

from esw.config import get_settings
from esw.features.build import _read, compute, context

pytestmark = pytest.mark.slow
N_DATES = {"US": 4, "IN": 5}  # IN dates carry >= 21 instruments (median filter) -> >= 105 pairs
NAV_COLS = ["nav", "prem_bps", "dev_bps", "z", "ret_nav", "div_bps", "excess_bps", "issuer_prem_diff_bps"]


def _scale(df: pd.DataFrame, mask: pd.Series, cols, rng) -> pd.DataFrame:
    df = df.copy()
    f = 1 + rng.uniform(0.2, 0.8, int(mask.sum()))
    for c in cols:
        if c in df and pd.api.types.is_float_dtype(df[c]):
            df.loc[mask, c] = df.loc[mask, c] * f
    return df


def _perturbed(settings, panel, market, t, tau, rng):
    p = panel.copy()
    mk = p["market"] == market
    num = [c for c in p.columns if pd.api.types.is_float_dtype(p[c])]
    p = _scale(p, mk & (p["date"] > t), num, rng)
    nav = _read(settings, "nav_daily")
    late = nav[(nav["date"] == t) & (nav["known_at"] > tau)][["instrument_id", "date"]]
    if len(late):
        lm = p.set_index(["instrument_id", "date"]).index.isin(
            late.set_index(["instrument_id", "date"]).index
        )
        p = _scale(p, pd.Series(lm, index=p.index), NAV_COLS, rng)
    nav = nav.copy()
    fut = nav["known_at"] > tau
    nav.loc[fut, "known_at"] = nav.loc[fut, "known_at"] + pd.Timedelta(days=1)
    ser = _read(settings, "series_daily")
    ser = _scale(ser, ser["known_at"] > tau, ["value"], rng)
    cap = _read(settings, "capacity").copy()
    num = pd.to_numeric(cap["value"], errors="coerce")
    cm = (cap["known_at"] > tau) & num.notna()
    scaled = num[cm] * (1 + rng.uniform(0.2, 0.8, int(cm.sum())))
    cap["value"] = cap["value"].astype(object)
    cap.loc[cm, "value"] = scaled.map(repr)
    ev = _read(settings, "operational_event").copy()
    em = ev["known_at"] > tau
    shift = pd.to_timedelta(rng.integers(1, 30, int(em.sum())), unit="D")
    ev.loc[em, "known_at"] = ev.loc[em, "known_at"] + shift
    ev.loc[em, "effective_at"] = ev.loc[em, "effective_at"] + shift
    endm = ev["ended_known_at"] > tau
    ev.loc[endm, "ended_known_at"] = ev.loc[endm, "ended_known_at"] + pd.Timedelta(days=7)
    over = {"nav_daily": nav, "series_daily": ser, "capacity": cap, "operational_event": ev}
    # derived tables of P13: rows not known by tau are scaled (their own construction: test_chain_injection.py)
    for name in ("basis/basis_daily", "waterfall/layer1_daily"):
        x = pd.read_parquet(settings.path("derived") / f"{name}.parquet")
        num = [c for c in x if pd.api.types.is_float_dtype(x[c])]
        over[name.split("/")[1]] = _scale(x, x["known_at"] > tau, num, rng)
    x = pd.read_parquet(settings.path("derived") / "waterfall" / "fairnav_daily.parquet")
    num = [c for c in x if pd.api.types.is_float_dtype(x[c])]
    over["fairnav_daily"] = _scale(x, x["date"] > t, num, rng)
    return p, over


@pytest.mark.parametrize("market", ["US", "IN"])
def test_future_injection(market):
    st = get_settings()
    fp = st.path("derived") / "features" / f"features_{market.lower()}.parquet"
    pp = st.path("derived") / "pricing" / "pricing_panel.parquet"
    if not (fp.exists() and pp.exists()):
        pytest.skip("built panels not present")
    stored = pd.read_parquet(fp)
    panel = pd.read_parquet(pp)
    rng = np.random.default_rng(st.params.SEED)
    n_inst = stored.groupby("date").size()
    dates = n_inst.index.to_series()
    # random dates in the middle of the history with at least the median cross-section, so the pair
    # count does not depend on drawing a thin early date
    dates = dates[
        (dates > dates.quantile(0.2)) & (dates < dates.quantile(0.95)) & (n_inst >= n_inst.median())
    ].sort_values()
    picks = sorted(rng.choice(dates.to_numpy(), N_DATES[market], replace=False))
    pairs = 0
    for t in pd.to_datetime(picks):
        base = context(market, st, panel)
        tau = base.df.loc[base.df["date"] == t, "tau"].iloc[0]
        p2, ov = _perturbed(st, panel, market, t, tau, rng)
        got = compute(context(market, st, p2, overrides=ov))
        a = got[got["date"] == t].set_index("instrument_id").sort_index()
        b = stored[stored["date"] == t].set_index("instrument_id").sort_index()
        cols = [c for c in b.columns if c not in ("date", "market")]
        pd.testing.assert_frame_equal(a[cols], b[cols], check_dtype=False, check_exact=False, rtol=1e-12)
        pairs += len(b)
    assert pairs >= (120 if market == "US" else 100)  # together > 200 (T10.5: 200 random pairs)
