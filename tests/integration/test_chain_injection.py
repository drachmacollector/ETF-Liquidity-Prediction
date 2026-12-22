"""P13/P15 point-in-time test of the price chain: rebuild basis, Layer 1 and fair NAV from curated tables in which
everything published after a decision time is changed. Rows known by then must not move."""

import numpy as np
import pandas as pd
import pytest

from esw.config import get_settings

pytestmark = pytest.mark.slow
# (market whose clock sets the decision time, day t)
CASES = [("IN", "2016-03-22"), ("US", "2015-08-24"), ("IN", "2022-08-01")]
VALUES = {
    "series_daily": ["value"], "in_spot_polls": ["price_inr"], "spot_street": ["price_inr"],
    "futures_daily": ["settle", "close", "high", "low"], "nav_daily": ["nav"],
}  # fmt: skip


@pytest.mark.parametrize("market,day", CASES)
def test_rows_known_by_the_decision_time_do_not_change(market, day, tmp_path):
    from esw.basis.build import build_basis
    from esw.waterfall.build import build_layer1
    from esw.waterfall.fairnav import build_fairnav

    st = get_settings()
    cur, der = st.path("curated"), st.path("derived")
    if not (der / "waterfall" / "layer1_daily.parquet").exists():
        pytest.skip("price chain not built")
    t = pd.Timestamp(day)
    tz = {"IN": "Asia/Kolkata", "US": "America/New_York"}[market]
    tau = (t + pd.Timedelta(days=1, hours=8)).tz_localize(tz).tz_convert("UTC")
    rng = np.random.default_rng(st.params.SEED)
    new = st.model_copy(deep=True)
    new.paths.curated, new.paths.derived = str(tmp_path / "cur"), str(tmp_path / "der")
    for d in ("cur", "der/pricing"):
        (tmp_path / d).mkdir(parents=True)
    for name in ("calendar", "duty"):
        pd.read_parquet(cur / f"{name}.parquet").to_parquet(tmp_path / "cur" / f"{name}.parquet")
    (tmp_path / "cur" / "DATA_CUTOFF.txt").write_text((cur / "DATA_CUTOFF.txt").read_text())
    for name, cols in VALUES.items():
        x = pd.read_parquet(cur / f"{name}.parquet")
        m = (x["known_at"] > tau).to_numpy()
        for c in cols:
            x.loc[m, c] = x.loc[m, c] * (1 + rng.uniform(0.2, 0.8, int(m.sum())))
        x.to_parquet(tmp_path / "cur" / f"{name}.parquet")
    p = pd.read_parquet(der / "pricing" / "pricing_panel.parquet")
    m = p["date"] > t
    for c in ("close", "nav", "prem_bps"):
        p.loc[m, c] = p.loc[m, c] * 1.5
    p.to_parquet(tmp_path / "der" / "pricing" / "pricing_panel.parquet")

    for build, name, key in (
        (build_basis, "basis/basis_daily", ["underlying", "date"]),
        (build_layer1, "waterfall/layer1_daily", ["metal", "date"]),
        (build_fairnav, "waterfall/fairnav_daily", ["instrument_id", "date"]),
    ):
        old, got = pd.read_parquet(der / f"{name}.parquet"), build(new)
        if "known_at" in old:
            old, got = old[old["known_at"] <= tau], got[got["known_at"] <= tau]
        else:  # fair NAV: every row up to t of this market is claimed to be known by tau
            old, got = (x[x["instrument_id"].str.startswith(market) & (x["date"] <= t)] for x in (old, got))
        assert len(old) > 1000
        num = [c for c in old if pd.api.types.is_float_dtype(old[c])]
        a, b = (x.set_index(key).sort_index()[num] for x in (old, got))
        pd.testing.assert_frame_equal(a, b, check_exact=False, rtol=1e-10, atol=1e-8)
