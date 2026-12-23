"""The paper log of P24 finds the same gaps as the test code on days that both know (16 October to 13 November 2026), although world metal comes
from another source there."""

import numpy as np
import pandas as pd
import pytest

from esw.config import load_settings
from esw.contra import paper as P
from esw.contra import run as R
from esw.contra import trade as T
from esw.monitors.live import live_settings

ST = load_settings()
pytestmark = pytest.mark.skipif(
    not (ST.root / "data" / "live" / "curated" / "px_daily.parquet").exists(),
    reason="live store not on this machine",
)


def table(funds, col):
    x = pd.concat([pd.DataFrame({"fund": f["fund"], "date": f["date"], "v": f[col]}) for f in funds])
    return x[x["date"].between("2026-10-16", "2026-11-13")].set_index(["fund", "date"])["v"]


def test_same_gaps_and_same_future():
    s, fut, tab = R.store("second")
    old = T.markets("Rs 1 lakh", s, tab, fut)
    new, _ = P.markets(ST, live_settings(ST), P.world(ST))
    a, b = table(old, "early"), table(new, "early")
    m = pd.concat([a, b], axis=1, keys=["a", "b"]).dropna()
    assert len(m) > 200
    assert (m["a"] - m["b"]).abs().median() < 10  # bps
    assert (m["a"] - m["b"]).abs().quantile(0.95) < 40
    # price of the future at 3:15 PM against the settlement of the night
    x = pd.concat(
        [table(old, "between") - table(old, "true_night"), table(new, "between") - table(new, "true_night")],
        axis=1,
    ).dropna()
    assert len(x) > 200 and 1e4 * np.median(np.abs(x.iloc[:, 0] - x.iloc[:, 1])) < 10
