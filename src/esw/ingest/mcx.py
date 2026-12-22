"""P12 T12.2: MCX gold and silver futures, one row per contract and day -> `data/staged/in_fut/mcx.parquet`.

mcxindia.com answers 403 to scripts, and that is respected. Routes, best first (D-042, D-046):

| source | what | history |
|---|---|---|
| in_mcx_fut | bhavcopy files the user exports in a browser (MI-13), any symbol | as exported |
| in_mcx_fut_samco | the exchange's daily bhavcopy as republished by the broker Samco (open download form) | 2015-05 on |
| in_mcx_fut_mirror | public GitHub copy of MCX's commodity-wise bhavcopy, GOLD (1 kg), one CSV per expiry | 2013-07 on |
| in_mcx_fut_near | Kaggle copy of Investing.com's MCX silver series: near contract only, no open interest | 2014-01 on |

A lower route only fills (contract, day) rows that every higher one lacks.
`parse_activity()` reads MCX's "Historical Data, Detail report" (lots and value per commodity and day, no prices);
`check_activity()` uses it to test the mirror independently. Prices: gold INR per 10 g, silver INR per kg. MCX
publishes one `Close` (the settlement/closing price); it is used for both `close` and `settle`.
"""

from __future__ import annotations

import calendar
import datetime as dt
import io
import re
import zipfile
from concurrent.futures import ProcessPoolExecutor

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
    "oilots": "open_interest", "volumeinlots": "volume", "openinterestinlots": "open_interest",
    "strikeprice": "strike", "optiontype": "option",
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
    return _canonical(_read_table(raw))


def parse_samco_zip(raw: bytes) -> pd.DataFrame:
    """One month of daily `YYYYMMDD_MCX.csv` files. Weekend files repeat Friday: the DATE column counts."""
    z = zipfile.ZipFile(io.BytesIO(raw))
    days = []
    for name in sorted(z.namelist()):
        d = pd.read_csv(io.BytesIO(z.read(name)), dtype=str)
        days.append(d[d["SYMBOL"].str.strip().isin(UNDERLYING)])
    return _canonical(pd.concat(days, ignore_index=True))


def parse_near_series(raw: bytes, expiries: pd.DatetimeIndex) -> pd.DataFrame:
    """Investing.com layout (Date, Price, Open, High, Low, Vol.): MCX silver, near contract. The series rolls at
    expiry, so a day belongs to the first expiry after it; expiry days are dropped (which contract is unclear)."""
    d = pd.read_csv(io.BytesIO(raw), dtype=str)
    num = lambda c: pd.to_numeric(d[c].str.replace(",", ""), errors="coerce")  # noqa: E731
    vol = d["Vol."].fillna("")
    scale = vol.str[-1:].map({"K": 1e3, "M": 1e6}).fillna(1.0)
    out = pd.DataFrame({"date": pd.to_datetime(d["Date"], format=_date_format(d["Date"]))})
    out["open"], out["high"], out["low"], out["close"] = num("Open"), num("High"), num("Low"), num("Price")
    out["volume"] = pd.to_numeric(vol.str.rstrip("KM"), errors="coerce") * scale
    exp = pd.DatetimeIndex(expiries).sort_values()
    out = out[(out["date"] < exp[-1]) & ~out["date"].isin(exp)].dropna(subset=["close"])
    out["expiry"] = exp[exp.searchsorted(out["date"], side="right")]
    out["symbol"], out["open_interest"] = "SILVER", float("nan")
    return _finish(out)


def _date_format(s: pd.Series) -> str:
    """Slash or dash dates whose order is proven by a field above 12."""
    parts = s.str.extract(r"^(\d+)([/-])(\d+)[/-](\d{4})$")
    first, sep, second = parts[0].astype(int), parts[1].iloc[0], parts[2].astype(int)
    if first.max() > 12 and second.max() <= 12:
        return f"%d{sep}%m{sep}%Y"
    if second.max() > 12 and first.max() <= 12:
        return f"%m{sep}%d{sep}%Y"
    raise ValueError("day and month order cannot be proven")


def _canonical(t: pd.DataFrame) -> pd.DataFrame:
    names = {c: _ALIASES.get(re.sub(r"[^a-z]", "", str(c).lower())) for c in t.columns}
    t = t.rename(columns={c: n for c, n in names.items() if n})
    t = t.loc[:, ~t.columns.duplicated()]
    missing = {"date", "symbol", "expiry", "close"} - set(t.columns)
    if missing:
        raise ValueError(f"not an MCX bhavcopy table: missing {sorted(missing)}")
    t["symbol"] = t["symbol"].str.strip().str.upper()
    if "instrument" in t:  # blank before 16 Oct 2017 in Samco files, when only futures were listed
        kind = t["instrument"].fillna("").str.strip()
        blank = kind.eq("") & (t["option"].fillna("").str.strip().isin(["", "-"]) if "option" in t else True)
        t = t[kind.eq("FUTCOM") | blank]
    t = t[t["symbol"].isin(UNDERLYING)].copy()
    t["date"], t["expiry"] = _dates(t["date"]), _dates(t["expiry"])
    if t[["date", "expiry"]].isna().any().any():
        raise ValueError("unreadable dates in MCX bhavcopy")
    for c in ("open", "high", "low", "close", "volume", "open_interest"):
        t[c] = pd.to_numeric(t[c].str.replace(",", ""), errors="coerce") if c in t else float("nan")
    return _finish(t)


def _finish(t: pd.DataFrame) -> pd.DataFrame:
    t = t.copy()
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


SAMCO = "https://www.samco.in/bse_nse_mcx/getBhavcopy"
SAMCO_START = (2015, 5)


def fetch_samco(
    settings: Settings | None = None, run_id: str = "", until: dt.date | None = None
) -> dict[str, str]:
    """One zip per calendar month through Samco's public download form. Months already on disk are kept."""
    settings = settings or get_settings()
    s, f = PoliteSession(settings, min_seconds=5.0, timeout=180), Fetcher(settings, run_id)
    until = until or dt.date.today()
    out = {}
    for y in range(SAMCO_START[0], until.year + 1):
        for m in range(1, 13):
            if not SAMCO_START <= (y, m) <= (until.year, until.month):
                continue
            end = min(dt.date(y, m, calendar.monthrange(y, m)[1]), until)
            form = {"start_date": f"{y}-{m:02d}-01", "end_date": f"{end}", "show_or_down": "2"}
            task = FetchTask(
                "in_mcx_fut_samco",
                "SERIES:mcx_fut",
                SAMCO,
                settings.path("raw") / "in_mcx_fut" / "samco" / f"{y}{m:02d}.zip",
                params=form,
            )

            def post(url, params=None, headers=None):
                s._wait_for_host("www.samco.in")
                return s.session.post(url, data={**params, "bhavcopy_data[]": "MCX"}, timeout=s.timeout)

            folder = task.path.parent
            if any(folder.glob(f"{y}{m:02d}*.zip")):  # some months were served in pieces
                out[f"{y}-{m:02d}"] = "skipped_cached"
                continue
            out[f"{y}-{m:02d}"] = f.run(task, post, validate=lambda b: b[:2] == b"PK").status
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
    raw = settings.path("raw") / "in_mcx_fut"
    cal = pd.read_csv(settings.path("reference") / "expiry_calendar.csv", parse_dates=["expiry_date"])
    silver = cal[cal["exchange"].eq("MCX") & cal["symbol"].eq("SILVER")]["expiry_date"]
    frames = []

    def add(sid, folder, pattern, parse, pool=None):
        files = sorted(folder.glob(pattern)) if folder.exists() else []
        files = [p for p in files if not is_activity(p.read_bytes()[:5000])]
        parsed = (pool.map if pool else map)(parse, [p.read_bytes() for p in files])
        for p, d in zip(files, parsed, strict=True):
            d["source_id"], d["raw_path"] = sid, p.relative_to(settings.root).as_posix()
            frames.append(d)

    add("in_mcx_fut", settings.path("manual_drop") / "in_mcx_fut", "*.*", parse_bhavcopy)
    with ProcessPoolExecutor(max_workers=6) as pool:
        add("in_mcx_fut_samco", raw / "samco", "*.zip", parse_samco_zip, pool)
    add("in_mcx_fut_mirror", raw / "mirror_gold", "*.csv", parse_bhavcopy)
    # the exchange's real expiries, where known, date the near series better than the rule-based calendar
    known = {x for f in frames for x in f.loc[f["symbol"].eq("SILVER"), "expiry"].unique()}
    first = min(known, default=pd.Timestamp("2100-01-01"))
    expiries = pd.DatetimeIndex(sorted(known | {x for x in silver if x < first}))
    add("in_mcx_fut_near", raw / "near_silver", "*.csv", lambda b: parse_near_series(b, expiries))
    if not frames:
        return pd.DataFrame(columns=COLS)
    df = pd.concat(frames, ignore_index=True).drop_duplicates(["contract_id", "date"], keep="first")
    if (df["source_id"] == "in_mcx_fut_near").any():  # keep near rows only on days without contract files
        full = set(df.loc[df["symbol"].eq("SILVER") & df["source_id"].ne("in_mcx_fut_near"), "date"])
        gold_days = set(df.loc[df["symbol"].eq("GOLD"), "date"])  # MCX trading days; drops stray weekend rows
        near = df["source_id"].eq("in_mcx_fut_near")
        df = df[~near | (~df["date"].isin(full) & df["date"].isin(gold_days))]
    stage(df[COLS].sort_values(["contract_id", "date"]), "in_fut", "mcx", settings)
    return df
