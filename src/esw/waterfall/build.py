"""P13 T13.1/T13.3: waterfall and fair-NAV tables -> `data/derived/waterfall/*.parquet`.

Reads the pricing panel and the curated store. Tables cover all dates (they are inputs); reports must stay
inside the development periods (P13 lockbox rule).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.pricing.layer1 import daily_spot, fill_from_street, layer1, street_price
from esw.waterfall.core import levels

METAL = {"IN_GOLD": "gold", "IN_SILVER": "silver"}
KEEP = [
    "instrument_id", "date", "group", "nav_basis", "g_usd", "fx", "duty_total_pct", "parity_inr",
    "domestic_spot_inr", "spot_source", "street_inr", "F1", "nav", "close", "k", "wf_parity_to_spot", "wf_spot_to_nav",
    "wf_nav_to_price", "wf_total", "wf_spot_to_future", "wf_street_vs_mcx", "wf_residual_bps",
    "wf_null_reason", "traded_value", "valid",
]  # fmt: skip


def _cur(settings: Settings, name: str) -> pd.DataFrame | None:
    p = settings.path("curated") / f"{name}.parquet"
    return pd.read_parquet(p) if p.exists() else None


def build_waterfall(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    panel = pd.read_parquet(settings.path("derived") / "pricing" / "pricing_panel.parquet")
    panel = panel[panel["group"].isin(METAL)]
    series = _cur(settings, "series_daily")
    ser = lambda sid: series[series["series_id"].eq(sid)].set_index("date")["value"]  # noqa: E731
    fx, g = ser("usdinr_yf"), {"gold": ser("gold_usd_fut"), "silver": ser("silver_usd_fut")}
    street, duty = _cur(settings, "spot_street"), _cur(settings, "duty")
    spot = fill_from_street(daily_spot(_cur(settings, "in_spot_polls")), street)
    basis_p = settings.path("derived") / "basis" / "basis_daily.parquet"
    basis = pd.read_parquet(basis_p) if basis_p.exists() else None
    out = []
    for _, p in panel.groupby("instrument_id", sort=True):
        p = p.sort_values("date").reset_index(drop=True)
        metal = METAL[p["group"].iloc[0]]
        l1 = layer1(metal, p["date"], spot, g[metal], fx, duty)
        bad = l1["lp_null_reason"].isin(["duty_unverified", "duty_unknown"])
        for c in ("g_usd", "fx", "duty_total_pct", "parity_inr", "domestic_spot_inr"):
            p[c] = l1[c].values
        p.loc[bad.values, "parity_inr"] = np.nan  # unverified duty: no parity, no chain
        src = spot[spot["metal"].eq(metal)].set_index("date")["spot_source"]
        p["spot_source"] = src.reindex(p["date"]).values
        p["street_inr"] = street_price(street, metal).reindex(p["date"]).values
        if basis is not None:
            b = basis[basis["underlying"].eq(f"mcx_{metal}")].set_index("date")["F1"]
            p["F1"] = b.reindex(p["date"]).values
        out.append(levels(p).reindex(columns=KEEP))
    wf = pd.concat(out, ignore_index=True)
    path = settings.path("derived") / "waterfall" / "waterfall_daily.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    wf.to_parquet(path, index=False)
    return wf
