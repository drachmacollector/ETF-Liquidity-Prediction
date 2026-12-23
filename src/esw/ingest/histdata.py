"""P24 T24.1: world gold and silver by the minute, from HistData (one zip per year, one per month in the running year).

Raw files: `data/raw/mkt_histdata/<SYMBOL>/`, logged with checksum, never overwritten. `build` writes
`data/curated_hours/world_long.parquet`: one row per metal and minute, time in UTC, bid prices. HistData
says its clock is New York winter time all year round. That is wrong for these files. The hour at which the week ends and COMEX
(from August 2024) show: New York's wall clock until 2018, London's wall clock minus 5 hours from 2019. The two differ in two to
four weeks a year. `esw.contra.check` tests the clock in every quarter against MCX."""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

import pandas as pd

from esw.config import Settings, get_settings
from esw.ingest.http import PoliteSession
from esw.runlog import append_ingest_log, iso_utc, sha256_file

SOURCE = "mkt_histdata"
PAGE = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes"
SYMBOLS = {"gold": "XAUUSD", "silver": "XAGUSD"}
LONDON_FROM = pd.Timestamp("2019-01-01")
PAUSE = 6.0


def raw_dir(settings: Settings) -> Path:
    return settings.root / "data" / "raw" / SOURCE


def periods(first: int, last: pd.Timestamp) -> list[str]:
    return [str(y) for y in range(first, last.year)] + [
        f"{last.year}{m:02d}" for m in range(1, last.month + 1)
    ]


def download(
    settings: Settings, first: int = 2014, last: str = "2026-12-01", run_id: str = ""
) -> pd.DataFrame:
    s, rows = PoliteSession(settings, browser=True, min_seconds=PAUSE, timeout=120), []
    for metal, sym in SYMBOLS.items():
        for per in periods(first, pd.Timestamp(last)):
            out = raw_dir(settings) / sym / f"HISTDATA_COM_ASCII_{sym}_M1{per}.zip"
            if out.exists():
                continue
            url = f"{PAGE}/{sym.lower()}/{per[:4]}" + (f"/{int(per[4:])}" if len(per) > 4 else "")
            rec = {"run_id": run_id, "source": SOURCE, "url": url, "instrument_id": None, "error": None, "ts_utc": iso_utc(), "http_status": None,
                   "bytes": 0, "sha256": None, "path": None, "rows_parsed": 0, "status": "failed", "date_min": None, "date_max": None}  # fmt: skip
            page = s.get(url)
            rec["http_status"] = page.status_code
            form = dict(
                re.findall(
                    r'name="(tk|date|datemonth|platform|timeframe|fxpair)" id="\w+" value="([^"]*)"',
                    page.text,
                )
            )
            if form.get("tk") and form.get("datemonth") == per:
                s._wait_for_host("www.histdata.com")
                r = s.session.post(
                    "https://www.histdata.com/get.php", data=form, headers={"Referer": url}, timeout=180
                )
                rec["http_status"] = r.status_code
                if r.ok and r.content[:2] == b"PK":
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(r.content)
                    x = read_zip(out)
                    rec |= {"bytes": len(r.content), "sha256": sha256_file(out), "path": out.relative_to(settings.root).as_posix(), "rows_parsed": len(x),
                            "status": "ok", "date_min": str(x["t"].min()), "date_max": str(x["t"].max())}  # fmt: skip
                else:
                    rec["error"] = f"no zip: {r.content[:80]!r}"
            else:
                rec["error"] = "no file offered for this period"
            append_ingest_log(rec)
            rows.append(
                {
                    "metal": metal,
                    "period": per,
                    "status": rec["status"],
                    "rows": rec["rows_parsed"],
                    "error": rec["error"],
                }
            )
            print(rows[-1], flush=True)
    return pd.DataFrame(rows)


def read_zip(p: Path) -> pd.DataFrame:
    with zipfile.ZipFile(p) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        x = pd.read_csv(
            io.BytesIO(z.read(name)),
            sep=";",
            header=None,
            names=["t", "open", "high", "low", "close", "volume"],
        )
    t = pd.to_datetime(x["t"], format="%Y%m%d %H%M%S")
    ny = t.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
    ldn = (
        (t + pd.Timedelta(hours=5))
        .dt.tz_localize("Europe/London", ambiguous="NaT", nonexistent="NaT")
        .dt.tz_convert("UTC")
    )
    x["t"] = ny.where(t < LONDON_FROM, ldn).dt.as_unit("us")
    return x.drop(columns="volume").dropna(subset=["t"])


def build(settings: Settings) -> pd.DataFrame:
    out = []
    for metal, sym in SYMBOLS.items():
        x = pd.concat(
            [read_zip(p) for p in sorted((raw_dir(settings) / sym).glob("*.zip"))], ignore_index=True
        )
        out.append(x.sort_values("t", kind="stable").drop_duplicates("t").assign(metal=metal))
    x = pd.concat(out, ignore_index=True)
    p = settings.path("curated").parent / "curated_hours" / "world_long.parquet"
    p.parent.mkdir(parents=True, exist_ok=True)
    x.to_parquet(p, index=False)
    return x


if __name__ == "__main__":
    st = get_settings()
    download(st)
    print(build(st).groupby("metal")["t"].agg(["min", "max", "count"]))
