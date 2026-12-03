"""P10 T10.5 item 3: a second feature build gives the same Parquet content hash as the stored one."""

import pandas as pd
import pytest

from esw.config import get_settings
from esw.features.build import compute, context
from esw.runlog import parquet_content_hash

pytestmark = pytest.mark.slow


@pytest.mark.parametrize("market", ["US", "IN"])
def test_features_rebuild_identical(market, tmp_path):
    st = get_settings()
    fp = st.path("derived") / "features" / f"features_{market.lower()}.parquet"
    if not fp.exists():
        pytest.skip("feature panel not built")
    panel = pd.read_parquet(st.path("derived") / "pricing" / "pricing_panel.parquet")
    f = compute(context(market, st, panel))
    out = tmp_path / fp.name
    f.sort_values(["instrument_id", "date"]).reset_index(drop=True).to_parquet(out, index=False)
    assert parquet_content_hash(out) == parquet_content_hash(fp)
