"""The live code gives on past days the same signals as the test code (P23)."""

import pandas as pd
import pytest

from esw.afternoon import live as L
from esw.afternoon import study as S
from esw.afternoon.rule import pick
from esw.config import get_settings
from esw.ingest.yf_hours import store_dir
from esw.monitors.live import live_settings


@pytest.mark.parametrize(
    "day", ["2025-09-08", "2025-10-14", "2026-01-21", "2026-02-02", "2026-02-03", "2026-06-10"]
)
def test_same_signals(day):
    s = get_settings()
    cases, hours = s.path("derived") / "afternoon" / "cases.parquet", store_dir(s) / "in_hours.parquet"
    if not cases.exists() or not hours.exists():
        pytest.skip("run esw.ingest.yf_hours and esw.afternoon.run first")
    d, h = pd.Timestamp(day), pd.read_parquet(hours)
    o = pd.read_parquet(cases)
    o = o[o["test"].eq("hours") & o["date"].eq(d)]
    st, got = L.Store(live_settings(s), s, d), []
    assert st.last < d
    for m in ("gold", "silver"):
        now = S.hour_prices(h, m)[0]
        price = now.loc[d].dropna().to_dict() if d in now.index else {}
        got += [
            (x["fund"], x["other"], round(x["dear"])) for x in pick(st.gaps(m, price), st.cost) if x["other"]
        ]
    assert sorted(got) == sorted((r.fund, r.other, round(r.dear)) for r in o.itertuples())
