"""P13 T13.1/T13.3: waterfall and fair-NAV tables -> `data/derived/waterfall/*.parquet`.

Reads the pricing panel and the curated store. Tables cover all dates (they are inputs); reports must stay
inside the development periods (P13 lockbox rule).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.pricing.band import gap_state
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


def build_layer1(settings: Settings | None = None) -> pd.DataFrame:
    """Indian premium over import cost per metal and NSE day, with its usual level, spread and band
    -> `data/derived/waterfall/layer1_daily.parquet` (one series per metal, so it does not depend on any fund)."""
    settings = settings or get_settings()
    series, cal = _cur(settings, "series_daily"), _cur(settings, "calendar")
    ser = lambda sid: series[series["series_id"].eq(sid)].set_index("date")["value"]  # noqa: E731
    spot = fill_from_street(daily_spot(_cur(settings, "in_spot_polls")), _cur(settings, "spot_street"))
    end = pd.Timestamp((settings.path("curated") / "DATA_CUTOFF.txt").read_text().strip())
    days = cal[cal["market"].eq("XNSE") & cal["is_trading"] & (cal["date"] <= end)]["date"]
    out = []
    for metal in ("gold", "silver"):
        s = spot[spot["metal"].eq(metal)]
        d = pd.Series(sorted(days[days >= max(s["date"].min(), pd.Timestamp("2007-01-01"))]))
        x = layer1(metal, d, spot, ser(f"{metal}_usd_fut"), ser("usdinr_yf"), _cur(settings, "duty"))
        x["spot_source"] = s.set_index("date")["spot_source"].reindex(x["date"]).values
        ib = street_price(_cur(settings, "spot_street"), metal).reindex(x["date"]).values
        x["street_gap_bps"] = (1e4 * (ib / x["domestic_spot_inr"] - 1)).where(x["spot_source"].eq("mcx"))
        late = pd.to_datetime(x["date"]) + pd.Timedelta(days=1, minutes=30)  # polls run to 21:00 IST
        x["known_at"] = late.dt.tz_localize("Asia/Kolkata").dt.tz_convert("UTC").astype("datetime64[ns, UTC]")
        x["duty_verified"] = ~x["lp_null_reason"].isin(["duty_unverified", "duty_unknown"])
        st = gap_state(x["lp_bps_med5"], x["lp_bps_med5"].notna(), settings.params).add_prefix("lp_")
        out.append(pd.concat([x.assign(metal=metal), st], axis=1))
    df = pd.concat(out, ignore_index=True)
    path = settings.path("derived") / "waterfall" / "layer1_daily.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    return df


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
