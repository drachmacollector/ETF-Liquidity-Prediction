"""P13 T13.1/T13.3: waterfall and fair-NAV tables -> `data/derived/waterfall/*.parquet`.

Reads the pricing panel and the curated store. Tables cover all dates (they are inputs); reports must stay
inside the development periods (P13 lockbox rule).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.pricing.layer1 import daily_spot, layer1
from esw.waterfall.core import levels

METAL = {"IN_GOLD": "gold", "IN_SILVER": "silver"}
KEEP = [
    "instrument_id", "date", "group", "nav_basis", "g_usd", "fx", "duty_total_pct", "parity_inr",
    "domestic_spot_inr", "street_inr", "F1", "nav", "close", "k", "wf_parity_to_spot", "wf_spot_to_nav",
    "wf_nav_to_price", "wf_total", "wf_spot_to_future", "wf_street_vs_mcx", "wf_residual_bps",
    "wf_null_reason", "traded_value", "valid",
]  # fmt: skip


def _cur(settings: Settings, name: str) -> pd.DataFrame | None:
    p = settings.path("curated") / f"{name}.parquet"
    return pd.read_parquet(p) if p.exists() else None


def _street(street: pd.DataFrame | None, metal: str) -> pd.Series:
    """IBJA PM rate on the purity of the MCX spot, by date. Gold 995 is sparse before 2020, so missing days use
    the 999 rate times 0.996 (IBJA's own ratio; about 0.994 before 2018, an error of at most 20 bps)."""
    if street is None:
        return pd.Series(dtype=float)
    s = street[street["metal"].eq(metal) & street["session"].eq("PM")]
    w = s.assign(purity=s["purity"].astype(int)).pivot(index="date", columns="purity", values="price_inr")
    return w[995].fillna(w[999] * 0.996) if metal == "gold" else w[999]


def build_waterfall(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    panel = pd.read_parquet(settings.path("derived") / "pricing" / "pricing_panel.parquet")
    panel = panel[panel["group"].isin(METAL)]
    series = _cur(settings, "series_daily")
    ser = lambda sid: series[series["series_id"].eq(sid)].set_index("date")["value"]  # noqa: E731
    fx, g = ser("usdinr_yf"), {"gold": ser("gold_usd_fut"), "silver": ser("silver_usd_fut")}
    spot, duty = daily_spot(_cur(settings, "in_spot_polls")), _cur(settings, "duty")
    street = _cur(settings, "spot_street")
    basis_p = settings.path("derived") / "basis" / "basis_daily.parquet"
    basis = pd.read_parquet(basis_p) if basis_p.exists() else None
    out = []
    for _, p in panel.groupby("instrument_id", sort=True):
        p = p.sort_values("date").reset_index(drop=True)
        metal = METAL[p["group"].iloc[0]]
        l1 = layer1(metal, p["date"], spot, g[metal], fx, duty)
        bad = l1["lp_null_reason"].ne("")
        for c in ("g_usd", "fx", "duty_total_pct", "parity_inr", "domestic_spot_inr"):
            p[c] = l1[c].values
        p.loc[bad.values, "parity_inr"] = np.nan  # unverified duty: no parity, no chain
        p["street_inr"] = _street(street, metal).reindex(p["date"]).values
        if basis is not None:
            b = basis[basis["underlying"].eq(f"mcx_{metal}")].set_index("date")["F1"]
            p["F1"] = b.reindex(p["date"]).values
        out.append(levels(p).reindex(columns=KEEP))
    wf = pd.concat(out, ignore_index=True)
    path = settings.path("derived") / "waterfall" / "waterfall_daily.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    wf.to_parquet(path, index=False)
    return wf
