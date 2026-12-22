"""P12 T12.3: CFTC Commitments of Traders (disaggregated, futures only) -> `data/staged/cot/cot.parquet`.

Positions are as of Tuesday and released on Friday 15:30 ET; `release_date` applies that lag (three
business days, moved one day later when a US federal holiday falls in between). Government shutdowns delayed
releases (Dec 2018 to Feb 2019, Oct to Nov 2025): `RELEASE_DELAYS` holds conservative dates for them.
"""

from __future__ import annotations

import datetime as dt
import io
import zipfile

import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

from esw.config import Settings, get_settings
from esw.ingest.base import Fetcher, FetchTask, stage
from esw.ingest.http import PoliteSession

HIST = "https://www.cftc.gov/files/dea/history/fut_disagg_txt_hist_2006_2016.zip"
YEAR = "https://www.cftc.gov/files/dea/history/fut_disagg_txt_{y}.zip"
# CFTC contract market code -> our market name
MARKETS = {"088691": "gold", "084691": "silver", "067651": "wti", "023651": "natgas"}
# report dates inside [start, end] are treated as unknown until `known` (conservative, after the backlog)
RELEASE_DELAYS = [
    ("2018-12-18", "2019-02-26", "2019-03-08"),
    ("2025-09-30", "2025-12-23", "2025-12-31"),
]


def parse_cot(raw: bytes) -> pd.DataFrame:
    z = zipfile.ZipFile(io.BytesIO(raw))
    d = pd.read_csv(z.open(z.namelist()[0]), dtype=str, low_memory=False)
    d.columns = [c.strip() for c in d.columns]
    d["code"] = d["CFTC_Contract_Market_Code"].str.strip()
    d = d[d["code"].isin(MARKETS)]
    num = lambda c: pd.to_numeric(d[c].str.strip(), errors="coerce")  # noqa: E731
    return pd.DataFrame(
        {
            "market": d["code"].map(MARKETS),
            "date": pd.to_datetime(d["Report_Date_as_YYYY-MM-DD"].str.strip()),
            "open_interest": num("Open_Interest_All"),
            "mm_long": num("M_Money_Positions_Long_All"),
            "mm_short": num("M_Money_Positions_Short_All"),
            "prod_long": num("Prod_Merc_Positions_Long_All"),
            "prod_short": num("Prod_Merc_Positions_Short_All"),
        }
    )


def release_date(report: pd.Series) -> pd.Series:
    report = pd.to_datetime(report)
    hol = USFederalHolidayCalendar().holidays(report.min(), report.max() + pd.Timedelta(days=15))
    lag = pd.offsets.CustomBusinessDay(3, holidays=hol)
    out = report.map({d: d + lag for d in report.unique()})
    for a, b, known in RELEASE_DELAYS:
        m = report.between(a, b)
        out = out.where(~m, pd.Timestamp(known))
    return out


def fetch_and_stage(settings: Settings | None = None, run_id: str = "", refresh: bool = False) -> int:
    settings = settings or get_settings()
    s, f = PoliteSession(settings), Fetcher(settings, run_id)
    urls = [HIST] + [YEAR.format(y=y) for y in range(2017, dt.date.today().year + 1)]
    frames = []
    for u in urls:
        path = settings.path("raw") / "mkt_cftc" / u.rsplit("/", 1)[1]
        r = f.run(
            FetchTask("mkt_cftc", "SERIES:cot", u, path),
            lambda x, params=None, headers=None: s.get(x, timeout=180),
            refresh,
            validate=lambda b: b[:2] == b"PK",
        )
        if r.path is None:
            continue
        d = parse_cot(r.path.read_bytes())
        d["raw_path"] = r.path.relative_to(settings.root).as_posix()
        frames.append(d)
    c = pd.concat(frames, ignore_index=True).sort_values(["market", "date"])
    c = c.drop_duplicates(["market", "date"], keep="last")
    c["release_date"] = release_date(c["date"])
    c["mm_net_pct_oi"] = 100 * (c["mm_long"] - c["mm_short"]) / c["open_interest"]
    c["source_id"] = "mkt_cftc"
    stage(c, "cot", "cot", settings)
    return len(c)
