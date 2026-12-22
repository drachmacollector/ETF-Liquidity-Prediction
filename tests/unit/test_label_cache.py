"""A label variant is recomputed exactly when its rows, parameters or code change."""

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.labels import build
from esw.labels.episodes import LabelParams


def test_variant_is_reused_only_when_nothing_changed(tmp_path, monkeypatch):
    st = get_settings().model_copy(deep=True)
    st.paths.derived = str(tmp_path)
    n = 200
    prem = np.random.default_rng(0).normal(0, 5, n)
    prem[150:156] = 600.0
    panel = pd.DataFrame(
        {"instrument_id": "US:X", "date": pd.bdate_range("2015-01-01", periods=n), "valid": True, "prem_bps": prem,
         "close": 1 + prem / 1e4, "nav": 1.0, "volume": 10.0, "market": "US", "group": "US_COMM_FUT"}
    )  # fmt: skip
    (tmp_path / "pricing").mkdir()
    path = tmp_path / "pricing" / "pricing_panel.parquet"
    panel.to_parquet(path)
    calls = []
    real = build.label_panel
    monkeypatch.setattr(build, "label_panel", lambda *a, **k: calls.append(1) or real(*a, **k))
    p = LabelParams()
    first = build._build_variant("v", p, st)
    again = build._build_variant("v", p, st)
    assert len(calls) == 1 and first["onsets"].tolist() == [1]
    pd.testing.assert_frame_equal(first, again, check_dtype=False)
    build._build_variant("v", LabelParams(K_MULT=4.0), st)
    assert len(calls) == 2
    panel.loc[10, "prem_bps"] += 1
    panel.to_parquet(path)
    build._build_variant("v", LabelParams(K_MULT=4.0), st)
    assert len(calls) == 3
