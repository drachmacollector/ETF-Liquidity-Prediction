"""P23 T23.1: prices of Indian gold and silver ETFs within the day, from Yahoo, with COMEX gold and silver and the rupee.

Yahoo keeps about 730 trading days of hourly and 60 days of 5-minute bars, then deletes them. Every download therefore goes to
its own folder `data/raw/in_yf_intraday/<stamp>/`, is logged with its checksum and never overwritten. `build` puts all folders
together into one table per bar length: `data/curated_hours/in_hours.parquet`, `in_minutes.parquet`, `world_hours.parquet`,
`world_minutes.parquet`.

A bar carries the time at which it starts. It counts only if it was complete when it was downloaded. Where two downloads hold the
same bar, the later one counts. Prices are brought to the unit size of the NSE day file (unit splits), by the ratio of the
last price of the day to NSE's close, and only where that ratio is a known split ratio."""

from __future__ import annotations

import datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.runlog import append_ingest_log, iso_utc, sha256_file

SOURCE = "in_yf_intraday"
METAL = {"IN_GOLD": "gold", "IN_SILVER": "silver"}
WORLD = {"gold": "GC=F", "silver": "SI=F", "usdinr": "INR=X"}
STARTS = ("2024-01-20", "2024-04-01", "2024-08-01", "2025-01-06", "2025-09-15", "2026-07-06", "2026-11-02")
BAR = {"1h": pd.Timedelta(hours=1), "5m": pd.Timedelta(minutes=5)}
NAME = {"1h": "hours", "5m": "minutes"}
SPLITS = (0.01, 0.1, 10.0, 100.0)
PRICES = ["open", "high", "low", "close"]
COLS = ["t", *PRICES, "volume", "symbol"]
FIRST_LOOK_AT = "2026-12-23T16:59:00Z"  # when the files of the first look were downloaded


def store_dir(settings: Settings) -> Path:
    return settings.path("curated").parent / "curated_hours"


def raw_dir(settings: Settings) -> Path:
    return settings.root / "data" / "raw" / SOURCE


def symbols(live: Settings) -> pd.DataFrame:
    """NSE symbols of all included gold and silver ETFs, today's and those used since 2024, with the days they were valid."""
    i = pd.read_parquet(live.path("curated") / "instrument.parquet")
    i = i[i["group"].isin(METAL) & i["include"].eq(True)]
    h = pd.read_parquet(live.path("curated") / "symbol_history.parquet")
    h = h[h["exchange"].eq("NSE") & h["instrument_id"].isin(i["instrument_id"])]
    h = h[h["valid_to"].isna() | h["valid_to"].ge("2024-01-01")]
    h = h.merge(i[["instrument_id", "ticker", "group"]], on="instrument_id")
    h["metal"] = h["group"].map(METAL)
    g = h.groupby(["instrument_id", "symbol", "ticker", "metal"], as_index=False)
    return g.agg(valid_from=("valid_from", "min"), valid_to=("valid_to", lambda x: x.max() if x.notna().all() else pd.NaT))  # fmt: skip


def _bars(ticker: str, interval: str, start: str | None) -> pd.DataFrame | None:
    import yfinance as yf

    if interval == "5m" and start is None:
        tries = [{"period": "60d"}]
    else:
        tries = [{"start": s} for s in ([start] if start else STARTS)]
    for k in tries * (1 if start is None else 2):  # a short range that fails is asked once more
        try:
            d = yf.Ticker(ticker).history(interval=interval, auto_adjust=False, **k)
        except Exception:  # noqa: BLE001, S112 - Yahoo raises many kinds of errors for a range it does not hold
            continue
        if len(d):
            d = d.rename(columns=str.lower).assign(t=pd.to_datetime(d.index, utc=True).as_unit("us"))
            return d.assign(symbol=ticker.removesuffix(".NS"))[COLS].dropna(subset=["close"])
    return None


def download(
    settings: Settings,
    live: Settings,
    run_id: str = "",
    intervals=("1h", "5m"),
    start: str | None = None,
    now: dt.datetime | None = None,
) -> dict:
    """One file per bar length for the ETFs and one for the world prices. `start=None`: as far back as Yahoo goes."""
    now = now or dt.datetime.now(dt.UTC)
    out = raw_dir(settings) / f"{now:%Y-%m-%d_%H%M%S}"
    out.mkdir(parents=True, exist_ok=False)
    sym, res = symbols(live), {"folder": out.name}
    current = sym if start is None else sym[sym["valid_to"].isna()]
    lists = {"etf": [f"{s}.NS" for s in current["symbol"]], "world": list(WORLD.values())}
    for iv in intervals:
        for what, tickers in lists.items():
            asked = dt.datetime.now(dt.UTC)
            with ThreadPoolExecutor(4) as pool:
                got = [x for x in pool.map(lambda t, iv=iv: _bars(t, iv, start), tickers) if x is not None]
            rec = {"run_id": run_id, "source": SOURCE, "url": f"yfinance:{what}:{iv}:{start or 'all'}", "instrument_id": None, "error": None,
                   "ts_utc": iso_utc(), "http_status": None, "bytes": 0, "sha256": None, "path": None, "rows_parsed": 0, "status": "failed", "date_min": None, "date_max": None}  # fmt: skip
            if got:
                x = pd.concat(got, ignore_index=True).assign(asked_at=pd.Timestamp(asked).as_unit("us"))
                p = out / f"{what}_{iv}.parquet"
                x.to_parquet(p, index=False)
                rec |= {"bytes": p.stat().st_size, "sha256": sha256_file(p), "path": p.relative_to(settings.root).as_posix(), "rows_parsed": len(x), "status": "ok",
                        "date_min": str(x["t"].min()), "date_max": str(x["t"].max())}  # fmt: skip
            else:
                rec["error"] = "no answer"
            append_ingest_log(rec)
            res[f"{what}_{iv}"] = {
                "symbols": len(got),
                "asked": len(tickers),
                "rows": sum(len(x) for x in got),
            }
    return res


def _first_look(folder: Path, what: str, iv: str) -> pd.DataFrame | None:
    """The files of 23 December 2026, saved with other names and columns."""
    at = pd.Timestamp(FIRST_LOOK_AT)
    if what == "etf":
        x = pd.read_parquet(folder / f"IN_metal_etfs_{iv}.parquet")
        x.columns = [str(c).lower() for c in x.columns]
        x = x.rename(columns={"fund": "symbol"})
        return x.assign(t=pd.to_datetime(x["t"], utc=True).dt.as_unit("us"))[COLS].assign(asked_at=at)
    parts = []
    for s in WORLD.values():
        p = folder / f"{s.replace('=', '_')}_{iv}.parquet"
        if p.exists():
            d = pd.read_parquet(p)
            d.columns = [str(c).lower() for c in d.columns]
            parts.append(d.assign(t=pd.to_datetime(d.index, utc=True).as_unit("us"), symbol=s)[COLS])
    return pd.concat(parts, ignore_index=True).assign(asked_at=at) if parts else None


def _read_all(settings: Settings, what: str, iv: str) -> pd.DataFrame:
    parts = []
    for f in sorted(p for p in raw_dir(settings).iterdir() if p.is_dir()):
        if f.name.startswith("first_look"):
            x = _first_look(f, what, iv)
        else:
            p = f / f"{what}_{iv}.parquet"
            x = pd.read_parquet(p) if p.exists() else None
        if x is not None:
            parts.append(x.assign(folder=f.name))
    x = pd.concat(parts, ignore_index=True)
    x = x[
        x["t"] + BAR[iv] <= x["asked_at"]
    ]  # a bar still running when it was read is not a price of that hour
    x = x.sort_values(["symbol", "t", "asked_at"]).drop_duplicates(["symbol", "t"], keep="last")
    return x.drop(columns="asked_at").reset_index(drop=True)


def to_nse_units(x: pd.DataFrame, px: pd.DataFrame) -> pd.DataFrame:
    """Prices in the unit size of the NSE day file; `split` is the factor used (1 = none)."""
    last = x[x["volume"].gt(0)].sort_values("t").groupby(["instrument_id", "date"])["close"].last()
    c = px.set_index(["instrument_id", "date"])["close"].reindex(last.index)
    r = c / last
    f = pd.Series(1.0, r.index)
    for s in SPLITS:
        f[(r / s).between(0.8, 1.25)] = s
    x = x.merge(f.rename("split").reset_index(), on=["instrument_id", "date"], how="left")
    x["split"] = x["split"].fillna(1.0)
    x[PRICES] = x[PRICES].mul(x["split"], axis=0)
    return x.assign(volume=x["volume"] / x["split"])


def build(settings: Settings, live: Settings, write: bool = True) -> dict[str, pd.DataFrame]:
    sym = symbols(live)
    px = pd.read_parquet(live.path("curated") / "px_daily.parquet", columns=["instrument_id", "date", "close"])  # fmt: skip
    out = {}
    for iv, name in NAME.items():
        x = _read_all(settings, "etf", iv).merge(sym, on="symbol")
        day = x["t"].dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
        x["date"], x["hm"] = day.dt.normalize().astype(px["date"].dtype), day.dt.strftime("%H:%M")
        x = x[x["date"].ge(x["valid_from"]) & (x["valid_to"].isna() | x["date"].le(x["valid_to"]))]
        x = to_nse_units(x, px).rename(columns={"ticker": "fund"})
        cols = ["instrument_id", "fund", "metal", "date", "hm", "t", *PRICES, "volume", "split", "symbol", "folder"]  # fmt: skip
        out[f"in_{name}"] = x[cols].sort_values(["instrument_id", "t"], ignore_index=True)
        w = _read_all(settings, "world", iv)
        out[f"world_{name}"] = w.assign(name=w["symbol"].map({v: k for k, v in WORLD.items()}))
    if write:
        d = store_dir(settings)
        d.mkdir(parents=True, exist_ok=True)
        for n, x in out.items():
            x.to_parquet(d / f"{n}.parquet", index=False)
    return out


def compare_with_nse(x: pd.DataFrame, px: pd.DataFrame, last_bar: str = "15:15") -> pd.DataFrame:
    """One row per fund and day of the NSE file: hourly prices against it, differences in bps, share of the volume."""
    y = x[x["volume"].gt(0)]
    g = y.sort_values("t").groupby(["instrument_id", "fund", "metal", "date"])
    d = g.agg(first=("open", "first"), high=("high", "max"), low=("low", "min"), last=("close", "last"), volume=("volume", "sum"),
              bars=("t", "size"), last_hm=("hm", "last"), split=("split", "last")).reset_index()  # fmt: skip
    first = x.groupby("instrument_id")["date"].min().rename("from")
    p = px[px["instrument_id"].isin(first.index) & px["volume"].gt(0)].merge(first, on="instrument_id")
    p = p[p["date"].ge(p["from"]) & p["date"].le(x["date"].max())]
    m = p.merge(d, on=["instrument_id", "date"], how="outer", suffixes=("_nse", ""), indicator="where")
    for a in ("high", "low"):
        m[f"d_{a}"] = 1e4 * np.log(m[a] / m[f"{a}_nse"])
    m["d_close"] = 1e4 * np.log(m["last"] / m["close"])
    m["volume_share"] = m["volume"] / m["volume_nse"]
    m["has_last_bar"] = m["last_hm"].eq(last_bar)
    return m


def main(full: bool = True) -> dict:
    from esw.monitors.live import live_settings
    from esw.runlog import RunContext

    s = get_settings()
    live = live_settings(s)
    with RunContext(phase="P23", purpose="ingest", slug="hours") as run:
        start = None if full else f"{dt.date.today() - dt.timedelta(days=10)}"
        res = download(s, live, run.run_id, start=start)
        t = build(s, live)
        run.log_metrics({**res, **{k: len(v) for k, v in t.items()}})
    return res


if __name__ == "__main__":
    print(main())
