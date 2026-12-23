"""P24 T24.1: world gold and silver by the minute from Dukascopy, one file per day. Used for two things only: an independent check of
HistData on days drawn by chance, and to fill the hours HistData lacks (March to July 2023, evening in India).

One request every 6 seconds. The month in the address counts from 0. Days start at midnight UTC."""

from __future__ import annotations

import lzma
import struct
from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.ingest.histdata import SYMBOLS
from esw.ingest.http import PoliteSession
from esw.runlog import append_ingest_log, iso_utc, sha256_file

SOURCE = "mkt_dukascopy"
URL = "https://datafeed.dukascopy.com/datafeed/{s}/{y}/{m:02d}/{d:02d}/BID_candles_min_1.bi5"
HOLE = ("2023-03-01", "2023-07-31")


def raw_dir(settings: Settings) -> Path:
    return settings.root / "data" / "raw" / SOURCE


def wanted(seed: int, n: int = 40) -> list[pd.Timestamp]:
    """`n` working days of 2015 to 2026 drawn by chance, and every working day of the hole."""
    days = pd.bdate_range("2015-05-01", "2026-11-13")
    pick = np.random.default_rng(seed).choice(len(days), n, replace=False)
    return sorted(set(days[np.sort(pick)]) | set(pd.bdate_range(*HOLE)))


def decode(raw: bytes, day: pd.Timestamp) -> pd.DataFrame:
    b = lzma.decompress(raw)
    x = pd.DataFrame(struct.iter_unpack(">5if", b), columns=["sec", "open", "close", "low", "high", "volume"])
    x = x[x["volume"] > 0]  # minutes without a quote repeat the last price
    out = {c: x[c].to_numpy(float) / 1000 for c in ("open", "high", "low", "close")}
    return pd.DataFrame(
        {"t": pd.Timestamp(day, tz="UTC") + pd.to_timedelta(x["sec"].to_numpy(), unit="s"), **out}
    )


def download(settings: Settings, days, run_id: str = "") -> int:
    s, got = PoliteSession(settings, browser=True, min_seconds=6.0, timeout=60), 0
    for day in days:
        for sym in SYMBOLS.values():
            p = raw_dir(settings) / sym / f"{day:%Y-%m-%d}.bi5"
            if p.exists():
                continue
            url = URL.format(s=sym, y=day.year, m=day.month - 1, d=day.day)
            rec = {"run_id": run_id, "source": SOURCE, "url": url, "instrument_id": None, "error": None, "ts_utc": iso_utc(), "http_status": None,
                   "bytes": 0, "sha256": None, "path": None, "rows_parsed": 0, "status": "failed", "date_min": None, "date_max": None}  # fmt: skip
            try:
                r = s.get(url)
                rec["http_status"] = r.status_code
                if r.ok and r.content:
                    x = decode(r.content, day)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(r.content)
                    rec |= {"bytes": len(r.content), "sha256": sha256_file(p), "path": p.relative_to(settings.root).as_posix(), "rows_parsed": len(x), "status": "ok",
                            "date_min": f"{day:%Y-%m-%d}", "date_max": f"{day:%Y-%m-%d}"}  # fmt: skip
                    got += 1
                else:
                    rec["error"] = "empty or refused"
            except Exception as e:  # noqa: BLE001 - written down, the next day is tried
                rec["error"] = f"{type(e).__name__}: {e}"[:200]
            append_ingest_log(rec)
            print(day.date(), sym, rec["http_status"], rec["rows_parsed"], rec["error"], flush=True)
    return got


def read(settings: Settings, metal: str) -> pd.DataFrame:
    files = sorted((raw_dir(settings) / SYMBOLS[metal]).glob("*.bi5"))
    x = pd.concat([decode(p.read_bytes(), pd.Timestamp(p.stem)) for p in files], ignore_index=True)
    return x.assign(t=x["t"].dt.as_unit("us"), metal=metal)


def fill(settings: Settings) -> pd.DataFrame:
    """HistData, with the minutes it lacks inside the hole of 2023 taken from Dukascopy: `world_filled.parquet`."""
    d = settings.path("curated").parent / "curated_hours"
    a, out = pd.read_parquet(d / "world_long.parquet"), []
    lo, hi = pd.Timestamp(HOLE[0], tz="UTC"), pd.Timestamp(HOLE[1], tz="UTC") + pd.Timedelta(days=1)
    for m in SYMBOLS:
        x, y = a[a["metal"].eq(m)], read(settings, m)
        y = y[y["t"].ge(lo) & y["t"].lt(hi) & ~y["t"].isin(x["t"])]
        out.append(pd.concat([x, y[x.columns]]).sort_values("t"))
    out = pd.concat(out, ignore_index=True)
    out.to_parquet(d / "world_filled.parquet", index=False)
    return out


if __name__ == "__main__":
    st = get_settings()
    download(st, wanted(st.params.SEED))
    print(len(fill(st)))
