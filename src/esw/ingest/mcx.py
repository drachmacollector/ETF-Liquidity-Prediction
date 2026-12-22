"""P12 T12.2: MCX gold and silver futures, one row per contract and day -> `data/staged/in_fut/mcx.parquet`.

mcxindia.com answers 403 to scripts (access control), and that control is respected: the only route is files
the user exports in a browser from the MCX bhavcopy page (MI-13), dropped in `data/manual_drop/in_mcx_fut/`.
Prices: gold INR per 10 g, silver INR per kg. MCX publishes one `Close` (the settlement/closing price); it is
used for both `close` and `settle`.
"""

from __future__ import annotations

import io
import re

import pandas as pd

from esw.config import Settings, get_settings
from esw.ingest.base import stage

UNDERLYING = {
    **dict.fromkeys(["GOLD", "GOLDM", "GOLDGUINEA", "GOLDPETAL", "GOLDTEN"], "gold"),
    **dict.fromkeys(["SILVER", "SILVERM", "SILVERMIC", "SILVER100", "SILVER1000"], "silver"),
}
COLS = [
    "contract_id", "exchange", "symbol", "underlying", "expiry", "date", "open", "high", "low", "settle",
    "close", "volume", "open_interest", "source_id", "raw_path",
]  # fmt: skip

# normalised header -> canonical name; covers the JSON-style and the website CSV/XLS headers
_ALIASES = {
    "date": "date", "tradedate": "date", "symbol": "symbol", "commoditysymbol": "symbol", "contract": "symbol",
    "expirydate": "expiry", "expiry": "expiry", "instrumentname": "instrument", "instrument": "instrument",
    "open": "open", "high": "high", "low": "low", "close": "close", "volume": "volume",
    "volumelots": "volume", "openinterest": "open_interest", "openinterestlots": "open_interest",
    "oilots": "open_interest",
}  # fmt: skip


def _dates(s: pd.Series) -> pd.Series:
    """ISO, `05 Dec 2025`, `05DEC2025` and `DD/MM/YYYY` (website exports); never guesses month order."""
    s = s.astype(str).str.strip()
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    for fmt in ("%Y-%m-%d", "%d%b%Y", "%d %b %Y", "%d-%b-%Y", "%d/%m/%Y", "%d-%m-%Y"):
        m = out.isna()
        if not m.any():
            break
        out[m] = pd.to_datetime(s[m], format=fmt, errors="coerce")
    return out


def _read_table(raw: bytes) -> pd.DataFrame:
    head = raw[:4]
    if head[:2] == b"PK" or head == b"\xd0\xcf\x11\xe0":
        return pd.read_excel(io.BytesIO(raw), dtype=str)
    if b"<table" in raw[:5000].lower() or b"<html" in raw[:5000].lower():
        return max(pd.read_html(io.BytesIO(raw)), key=len).astype(str)
    return pd.read_csv(io.BytesIO(raw), dtype=str)


def parse_bhavcopy(raw: bytes) -> pd.DataFrame:
    """Any MCX bhavcopy layout -> canonical futures rows (options and other commodities dropped)."""
    t = _read_table(raw)
    names = {c: _ALIASES.get(re.sub(r"[^a-z]", "", str(c).lower())) for c in t.columns}
    t = t.rename(columns={c: n for c, n in names.items() if n})
    t = t.loc[:, ~t.columns.duplicated()]
    missing = {"date", "symbol", "expiry", "close"} - set(t.columns)
    if missing:
        raise ValueError(f"not an MCX bhavcopy table: missing {sorted(missing)}")
    t["symbol"] = t["symbol"].str.strip().str.upper()
    if "instrument" in t:
        t = t[t["instrument"].str.strip().eq("FUTCOM")]
    t = t[t["symbol"].isin(UNDERLYING)].copy()
    t["date"], t["expiry"] = _dates(t["date"]), _dates(t["expiry"])
    if t[["date", "expiry"]].isna().any().any():
        raise ValueError("unreadable dates in MCX bhavcopy")
    for c in ("open", "high", "low", "close", "volume", "open_interest"):
        t[c] = pd.to_numeric(t[c].str.replace(",", ""), errors="coerce") if c in t else float("nan")
    for c in ("open", "high", "low", "close"):
        t[c] = t[c].where(t[c] > 0)  # MCX writes 0 for "no trade"
    t = t.dropna(subset=["close"])
    t["settle"], t["exchange"] = t["close"], "MCX"
    t["underlying"] = t["symbol"].map(UNDERLYING)
    t["contract_id"] = "MCX:" + t["symbol"] + ":" + t["expiry"].dt.strftime("%Y-%m-%d")
    out = t.reindex(columns=COLS[:-2]).sort_values(["contract_id", "date"])
    return out.drop_duplicates(["contract_id", "date"], keep="last").reset_index(drop=True)


def stage_mcx(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    frames = []
    folder = settings.path("manual_drop") / "in_mcx_fut"
    for p in sorted(folder.glob("*.*")) if folder.exists() else []:
        d = parse_bhavcopy(p.read_bytes())
        d["source_id"], d["raw_path"] = "in_mcx_fut", p.relative_to(settings.root).as_posix()
        frames.append(d)
    if not frames:
        return pd.DataFrame(columns=COLS)
    df = pd.concat(frames, ignore_index=True)
    df = df.drop_duplicates(["contract_id", "date"], keep="first")
    stage(df[COLS].sort_values(["contract_id", "date"]), "in_fut", "mcx", settings)
    return df
