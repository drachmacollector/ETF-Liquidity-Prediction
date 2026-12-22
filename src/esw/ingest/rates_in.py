"""P12 T12.3: Indian funding rate -> `data/staged/in_rates/in_tbill91.parquet`.

91-day Treasury-bill auction cut-off yields since 1993. The file is Measure of India's republication of
RBI DBIE report 307 (open to machine readers). The date is the auction date; the result is public the same
evening (`known_at` = 19:00 IST, System Specification §7).
"""

from __future__ import annotations

import io

import pandas as pd

from esw.config import Settings, get_settings
from esw.ingest.base import Fetcher, FetchTask, stage
from esw.ingest.http import PoliteSession

URL = "https://measure.thisindianlife.today/data/rates-tbill-91.csv"


def parse_tbill(raw: bytes) -> pd.DataFrame:
    d = pd.read_csv(io.BytesIO(raw), encoding="utf-8")
    col = next(c for c in d.columns if "cut-off yield" in c)
    out = pd.DataFrame(
        {
            "date": pd.to_datetime(d["date"], format="%Y-%m-%d"),
            "value": pd.to_numeric(d[col], errors="coerce"),
        }
    )
    return out.dropna().drop_duplicates("date", keep="last").sort_values("date").reset_index(drop=True)


def fetch_and_stage(settings: Settings | None = None, run_id: str = "", refresh: bool = False) -> int:
    settings = settings or get_settings()
    s = PoliteSession(settings)
    path = settings.path("raw") / "in_tbill" / "rates-tbill-91.csv"
    Fetcher(settings, run_id).run(
        FetchTask("in_tbill_moi", "SERIES:in_tbill91", URL, path),
        lambda u, params=None, headers=None: s.get(u),
        refresh,
        validate=lambda b: b[:4] == b"date",
    )
    d = parse_tbill(path.read_bytes())
    d["series_id"], d["unit"], d["source_id"] = "in_tbill91", "percent", "in_tbill_moi"
    d["raw_path"] = path.relative_to(settings.root).as_posix()
    stage(d, "in_rates", "in_tbill91", settings)
    return len(d)
