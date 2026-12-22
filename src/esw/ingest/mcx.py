"""P12 T12.2: MCX gold and silver futures, one row per contract and day -> `data/staged/in_fut/mcx.parquet`.

mcxindia.com answers 403 to scripts, and that is respected. Two routes (D-042):

| source | what | history |
|---|---|---|
| in_mcx_fut_mirror | public GitHub copy of MCX's commodity-wise bhavcopy, GOLD (1 kg), one CSV per expiry; use approved by the user | 2013-07 on |
| in_mcx_fut | bhavcopy files the user exports in a browser (MI-13), any symbol; they win over the mirror | as exported |

`parse_activity()` reads MCX's "Historical Data, Detail report" (lots and value per commodity and day, no prices);
`check_activity()` uses it to test the mirror independently. Prices: gold INR per 10 g, silver INR per kg. MCX
publishes one `Close` (the settlement/closing price); it is used for both `close` and `settle`.
"""

from __future__ import annotations

import io
import re

import pandas as pd

from esw.config import Settings, get_settings
from esw.ingest.base import Fetcher, FetchTask, stage
from esw.ingest.http import PoliteSession

MIRROR_REPO = "kunalAgarwal35/mcx-gold-backtest"
MIRROR_TREE = f"https://api.github.com/repos/{MIRROR_REPO}/git/trees/main?recursive=1"
MIRROR_RAW = f"https://raw.githubusercontent.com/{MIRROR_REPO}/main/{{path}}"
MIRROR_FILE = re.compile(r"^gold_daily_ohlc/(\d{2}[A-Z]{3}\d{4})\.csv$")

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


def fetch_mirror(settings: Settings | None = None, run_id: str = "", refresh: bool = False) -> dict[str, str]:
    settings = settings or get_settings()
    s, f = PoliteSession(settings), Fetcher(settings, run_id)
    out = {}
    for x in s.get(MIRROR_TREE).json()["tree"]:
        m = MIRROR_FILE.match(x["path"])
        if not m:
            continue
        folder = settings.path("raw") / "in_mcx_fut" / "mirror_gold"
        url = MIRROR_RAW.format(path=x["path"])
        task = FetchTask("in_mcx_fut_mirror", "SERIES:mcx_gold_fut", url, folder / f"{m.group(1)}.csv")
        out[m.group(1)] = f.run(
            task,
            lambda u, params=None, headers=None: s.get(u),
            refresh,
            validate=lambda b: b"ExpiryDate" in b[:300],
        ).status
    return out


def is_activity(raw: bytes) -> bool:
    return b"Traded Contract" in raw[:5000]


def parse_activity(raw: bytes) -> pd.DataFrame:
    """ "Detail report": date, symbol, lots, value (INR lakh) over all expiries."""
    t = _read_table(raw)
    t = t[t["Instrument"].str.strip().eq("FUTCOM")]
    num = lambda c: pd.to_numeric(t[c].str.replace(",", ""), errors="coerce")  # noqa: E731
    return pd.DataFrame(
        {
            "date": _dates(t["Date"]),
            "symbol": t["Commodity"].str.strip(),
            "lots": num("Traded Contract (Lots)"),
            "value_lakh": num("Total Value (Lakhs)"),
        }
    ).reset_index(drop=True)


def check_activity(fut: pd.DataFrame, act: pd.DataFrame, symbol: str = "GOLD") -> pd.DataFrame:
    """Per day: lots in our contract files against MCX's official total, and the near close against the
    official average traded price (GOLD: 1 kg lots, so INR per 10 g = value / lots / 100)."""
    f = fut[fut["symbol"].eq(symbol)]
    d = f.groupby("date")["volume"].sum().rename("lots_ours").reset_index()
    near = (
        f[f["volume"].gt(0)].sort_values("volume").groupby("date").tail(1)[["date", "high", "low", "close"]]
    )
    a = act[act["symbol"].eq(symbol)]
    out = a.merge(d, on="date", how="left").merge(near, on="date", how="left")
    out["lots_ratio"] = out["lots_ours"] / out["lots"]
    out["vwap"] = out["value_lakh"] * 1e5 / out["lots"] / 100
    out["vwap_in_range"] = out["vwap"].between(out["low"] * 0.998, out["high"] * 1.002)
    return out


def stage_mcx(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    frames = []
    routes = [  # official exports first: they win
        ("in_mcx_fut", settings.path("manual_drop") / "in_mcx_fut"),
        ("in_mcx_fut_mirror", settings.path("raw") / "in_mcx_fut" / "mirror_gold"),
    ]
    for sid, folder in routes:
        for p in sorted(folder.glob("*.*")) if folder.exists() else []:
            raw = p.read_bytes()
            if is_activity(raw):
                continue
            d = parse_bhavcopy(raw)
            d["source_id"], d["raw_path"] = sid, p.relative_to(settings.root).as_posix()
            frames.append(d)
    if not frames:
        return pd.DataFrame(columns=COLS)
    df = pd.concat(frames, ignore_index=True).drop_duplicates(["contract_id", "date"], keep="first")
    stage(df[COLS].sort_values(["contract_id", "date"]), "in_fut", "mcx", settings)
    return df
