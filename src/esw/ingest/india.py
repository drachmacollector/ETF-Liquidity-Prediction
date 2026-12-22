"""P05: Indian ETF data -> `data/staged/in_*`.

* Bhavcopies (`esw.ingest.nse_bhav.BhavStore`, 2007+): `stage_bhav()` keeps rows whose ISIN or (pre-2011,
  ISIN-less) symbol maps to an instrument lineage in `symbol_history`, plus a per-day row count for
  the bhavcopy-derived calendar.
* NAV: AMFI `nav-history` API in <= 5-year windows (gives the **upload timestamp** used as `known_at`,
  D-008), mfapi.in full history as fallback and cross-check. Schemes that changed AMFI code (AMC
  transfers, mergers) are joined through `reference/amfi_code_history.csv` (I-003, D-037); NAVs before
  2010 (outside the AMFI API) come from AMFI's daily NAV history report.
* Domestic spot: MCX polled spot (MI-05 manual file).
* India VIX: yfinance `^INDIAVIX`.
"""

from __future__ import annotations

import datetime as dt
import json

import pandas as pd

from esw.config import Settings, get_settings
from esw.ingest import parsers as P
from esw.ingest.base import Fetcher, FetchTask, stage
from esw.ingest.http import PoliteSession
from esw.reference import load

AMFI_API = "https://www.amfiindia.com/api/nav-history"
MFAPI = "https://api.mfapi.in/mf/{code}"
AMFI_REPORT = "https://portal.amfiindia.com/DownloadNAVHistoryReport_Po.aspx"
# Public mirror of the same daily report files, unmodified (github.com/captn3m0/historical-mf-data)
AMFI_REPORT_MIRROR = (
    "https://raw.githubusercontent.com/captn3m0/historical-mf-data/main/data/{yyyy}/{mm}/{dd}.csv"
)
AMFI_API_START = dt.date(2010, 1, 1)
IN_DATA_START = dt.date(2007, 1, 1)


# ----------------------------------------------------------------------------- bhavcopy staging
def stage_bhav(settings: Settings | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    settings = settings or get_settings()
    sh = load("symbol_history", settings)
    nse = sh[(sh["exchange"] == "NSE") & sh["instrument_id"].str.startswith("IN:")].copy()
    isin_map = (
        nse.dropna(subset=["isin"]).drop_duplicates("isin").set_index("isin")["instrument_id"].to_dict()
    )
    sym = nse.assign(
        vf=nse["valid_from"].fillna(pd.Timestamp("1900-01-01")),
        vt=nse["valid_to"].fillna(pd.Timestamp("2100-01-01")),
    )
    rows, summary = [], []
    root = settings.root
    for p in sorted((settings.path("raw") / "in_bhav").rglob("*.zip")):
        df = P.parse_nse_bhavcopy(p.read_bytes())
        if df.empty:
            continue
        d = df["date"].iloc[0]
        summary.append(
            {
                "date": d,
                "rows": len(df),
                "schema": df["source_schema"].iloc[0],
                "raw_path": p.relative_to(root).as_posix(),
            }
        )
        hit = df[df["isin"].isin(isin_map)].copy()
        hit["instrument_id"] = hit["isin"].map(isin_map)
        hit["mapped_by"] = "isin"
        if df["isin"].isna().all():  # early legacy files: map by symbol valid on that date
            s = sym[(sym["vf"] <= d) & (sym["vt"] >= d)]
            m = df.merge(s[["symbol", "instrument_id"]], on="symbol", how="inner")
            m["mapped_by"] = "symbol"
            hit = m
        hit["raw_path"] = p.relative_to(root).as_posix()
        rows.append(hit)
    px = pd.concat(rows, ignore_index=True)
    px = px[px["series"].isin(["EQ", "BE"]) | px["series"].isna()]
    px = px.sort_values(["instrument_id", "date", "series"]).drop_duplicates(
        ["instrument_id", "date"], keep="first"
    )
    px["source_id"] = "in_bhav_nse"
    px["ingested_at"] = pd.Timestamp.now(tz="UTC").floor("s")
    stage(px, "in_bhav", "in_bhav_nse", settings)
    summ = pd.DataFrame(summary).sort_values("date")
    stage(summ, "in_bhav", "bhav_day_summary", settings)
    return px, summ


# ----------------------------------------------------------------------------- NAV
def _windows(start: dt.date, end: dt.date, years: int = 4) -> list[tuple[dt.date, dt.date]]:
    out, a = [], start
    while a <= end:
        b = min(dt.date(a.year + years, a.month, 1) - dt.timedelta(days=1), end)
        out.append((a, b))
        a = b + dt.timedelta(days=1)
    return out


def fetch_amfi_nav(
    codes: dict[int, str],
    settings: Settings | None = None,
    run_id: str = "",
    start_default: dt.date = dt.date(2010, 1, 1),
) -> dict:
    """codes: AMFI code -> instrument_id. AMFI history starts 2010-01-01 (P01)."""
    settings = settings or get_settings()
    s = PoliteSession(settings, browser=True, min_seconds=1.0)
    f = Fetcher(settings, run_id)
    out = {}
    end = dt.date.today()
    for code, iid in codes.items():
        st = []
        for a, b in _windows(start_default, end):
            path = settings.path("raw") / "in_amfi_hist" / str(code) / f"{a:%Y%m%d}_{b:%Y%m%d}.json"
            # the last (open) window is re-fetched when stale: name carries today's end date
            task = FetchTask(
                "in_amfi_hist",
                iid,
                AMFI_API,
                path,
                params={
                    "query_type": "historical_period",
                    "from_date": a.isoformat(),
                    "to_date": b.isoformat(),
                    "sd_id": str(code),
                },
            )
            res = f.run(
                task,
                lambda u, params=None, headers=None: s.get(u, params=params, timeout=120),
                validate=lambda c: c[:1] == b"{",
            )
            st.append(res.status)
        out[code] = st
    return out


def fetch_mfapi(codes: dict[int, str], settings: Settings | None = None, run_id: str = "") -> dict:
    settings = settings or get_settings()
    s = PoliteSession(settings, min_seconds=0.5)
    f = Fetcher(settings, run_id)
    out = {}
    for code, iid in codes.items():
        path = settings.path("raw") / "in_mfapi" / f"{code}.json"
        out[code] = f.run(
            FetchTask("in_mfapi", iid, MFAPI.format(code=code), path),
            lambda u, params=None, headers=None: s.get(u),
            validate=lambda c: b'"data"' in c[:4000],
        ).status
    return out


def stage_nav(codes: dict[int, str], settings: Settings | None = None) -> pd.DataFrame:
    """Stage AMFI-API and mfapi NAVs. Each code keeps only the dates on which it was the instrument's
    code (`amfi_code_periods`), so predecessor codes join the instrument without overlaps."""
    settings = settings or get_settings()
    raw, root = settings.path("raw"), settings.root
    now = pd.Timestamp.now(tz="UTC").floor("s")
    periods = amfi_code_periods(settings)
    amfi, mf = [], []
    for code, iid in codes.items():
        for p in sorted((raw / "in_amfi_hist" / str(code)).glob("*.json")):
            df = P.parse_amfi_historical_period(p.read_bytes())
            if df.empty:
                continue
            df["amfi_scheme_code"], df["instrument_id"], df["raw_path"] = (
                code,
                iid,
                p.relative_to(root).as_posix(),
            )
            amfi.append(df)
        for p in (raw / "in_mfapi" / f"{code}.json", raw / "_probes" / "in_mfapi" / f"{code}.json"):
            if p.exists():
                df = P.parse_mfapi(p.read_bytes())
                df["amfi_scheme_code"], df["instrument_id"], df["raw_path"] = (
                    code,
                    iid,
                    p.relative_to(root).as_posix(),
                )
                mf.append(df)
                break
    a = clip_to_periods(pd.concat(amfi, ignore_index=True), periods) if amfi else pd.DataFrame()
    if len(a):
        a = a.sort_values(["instrument_id", "date", "uploaded_at_ist"]).drop_duplicates(
            ["instrument_id", "date"], keep="last"
        )
        a["source_id"], a["ingested_at"] = "in_amfi_hist", now
        stage(a, "in_nav", "in_amfi_hist", settings)
    m = clip_to_periods(pd.concat(mf, ignore_index=True), periods) if mf else pd.DataFrame()
    if len(m):
        m = m.drop_duplicates(["instrument_id", "date"], keep="last")
        m["source_id"], m["ingested_at"] = "in_mfapi", now
        stage(m, "in_nav", "in_mfapi", settings)
    return a


def crosscheck_nav(settings: Settings | None = None, n: int = 50, seed: int = 20261117) -> pd.DataFrame:
    """AMFI vs mfapi on up to n random common dates per scheme (P05 T05.3)."""
    settings = settings or get_settings()
    d = settings.path("staged") / "in_nav"
    a = pd.read_parquet(d / "in_amfi_hist.parquet")[["instrument_id", "date", "nav"]]
    m = pd.read_parquet(d / "in_mfapi.parquet")[["instrument_id", "date", "nav"]]
    j = a.merge(m, on=["instrument_id", "date"], suffixes=("_amfi", "_mfapi"))
    rows = []
    for iid, g in j.groupby("instrument_id"):
        s = g.sample(min(n, len(g)), random_state=seed)
        agree = (s["nav_amfi"].round(4) == s["nav_mfapi"].round(4)).mean()
        rows.append({"instrument_id": iid, "sampled": len(s), "exact_agreement": round(float(agree), 4)})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- spot, VIX
def stage_spot(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    frames = []
    for p in sorted((settings.path("manual_drop") / "in_spot").glob("MCX_*_SPOT*.xls")):
        df = P.parse_mcx_spot(p.read_bytes())
        df["metal"] = df["commodity"].str.lower()
        df["unit"] = df["unit"].map({"10 GRMS": "per_10g", "1 KGS": "per_kg"}).fillna(df["unit"])
        df["series_type"], df["source_id"], df["raw_path"] = (
            "mcx_polled_spot",
            "in_spot_mcx",
            p.relative_to(settings.root).as_posix(),
        )
        frames.append(df.rename(columns={"spot_price": "price_inr"}))
    out = pd.concat(frames, ignore_index=True)
    # the MCX export repeats some polls; conflicting prices at the same timestamp are averaged (median)
    keys = ["metal", "polled_at_ist"]
    n = out.groupby(keys)["price_inr"].transform("size")
    conflict = out.groupby(keys)["price_inr"].transform("nunique") > 1
    out["price_inr"] = out.groupby(keys)["price_inr"].transform("median")
    out["dup_polls"], out["conflicting_polls"] = n, conflict
    out = out.drop_duplicates(keys).reset_index(drop=True)
    out["purity"] = None  # not stated in the file (OQ-24)
    out["spot_time_local"] = out["time"]
    out["ingested_at"] = pd.Timestamp.now(tz="UTC").floor("s")
    stage(
        out[
            [
                "metal",
                "date",
                "polled_at_ist",
                "spot_time_local",
                "price_inr",
                "unit",
                "purity",
                "location",
                "dup_polls",
                "conflicting_polls",
                "series_type",
                "source_id",
                "raw_path",
                "ingested_at",
            ]
        ],
        "in_spot",
        "in_spot_mcx",
        settings,
    )
    return out


def fetch_stage_vix(settings: Settings | None = None, run_id: str = "") -> pd.DataFrame:
    import yfinance as yf

    settings = settings or get_settings()
    p = settings.path("raw") / "in_indiavix" / f"INDIAVIX_{dt.date.today():%Y%m%d}.csv"
    f = Fetcher(settings, run_id)
    task = FetchTask("in_indiavix", "SERIES:india_vix", "yfinance:^INDIAVIX", p)
    if not any(p.parent.glob("INDIAVIX_*.csv")) if p.parent.exists() else True:
        h = yf.Ticker("^INDIAVIX").history(period="max", auto_adjust=False)
        p.parent.mkdir(parents=True, exist_ok=True)
        h.to_csv(p)
        f.log(task, "ok", rows=len(h))
    p = sorted(p.parent.glob("INDIAVIX_*.csv"))[-1]
    h = pd.read_csv(p)
    out = pd.DataFrame(
        {
            "series_id": "india_vix",
            "date": pd.to_datetime(h["Date"].str[:10]),
            "value": h["Close"],
            "unit": "index",
            "source_id": "in_indiavix",
            "raw_path": p.relative_to(settings.root).as_posix(),
        }
    )
    stage(out, "in_misc", "in_indiavix", settings)
    return out


def amfi_codes(
    settings: Settings | None = None, include_only: bool = False, predecessors: bool = True
) -> dict[int, str]:
    """AMFI code -> instrument_id: current codes, plus predecessor codes from `amfi_code_history`."""
    ind = load("instruments_in", settings)
    if include_only:
        ind = ind[ind["include"]]
    ind = ind.dropna(subset=["amfi_scheme_code"])
    out = {int(c): i for c, i in zip(ind["amfi_scheme_code"], ind["instrument_id"], strict=True)}
    if predecessors:
        keep = set(ind["instrument_id"])
        for r in load("amfi_code_history", settings).itertuples(index=False):
            if r.instrument_id in keep:
                out.setdefault(int(r.amfi_scheme_code), r.instrument_id)
    return out


def amfi_code_periods(settings: Settings | None = None) -> pd.DataFrame:
    """One row per (code, instrument) with the dates the code applies: `amfi_code_history` rows, and the
    current code of every other instrument for all dates. Dates before `IN_DATA_START` and before the
    instrument's first `nav_clock` row are cut."""
    settings = settings or get_settings()
    ind = load("instruments_in", settings).dropna(subset=["amfi_scheme_code"])
    hist = load("amfi_code_history", settings)
    nc = load("nav_clock", settings)
    first_clock = nc.groupby("instrument_id")["effective_from"].min()
    h = pd.DataFrame(
        {
            "amfi_scheme_code": hist["amfi_scheme_code"].astype(int),
            "instrument_id": hist["instrument_id"],
            "valid_from": hist["valid_from"],
            "valid_to": hist["valid_to"],
            "from_history": True,
        }
    )
    floor = h["instrument_id"].map(first_clock).fillna(pd.Timestamp(IN_DATA_START))
    floor = floor.where(floor > pd.Timestamp(IN_DATA_START), pd.Timestamp(IN_DATA_START))
    h["valid_from"] = h["valid_from"].where(h["valid_from"] > floor, floor)
    h = h[h["valid_to"].isna() | (h["valid_to"] >= h["valid_from"])]
    # instruments without a history row: their current code applies on every date (no clipping)
    cur = ind[~ind["instrument_id"].isin(set(hist["instrument_id"]))]
    c = pd.DataFrame(
        {
            "amfi_scheme_code": cur["amfi_scheme_code"].astype(int),
            "instrument_id": cur["instrument_id"],
            "valid_from": pd.NaT,
            "valid_to": pd.NaT,
            "from_history": False,
        }
    )
    return pd.concat([h, c], ignore_index=True)


def clip_to_periods(df: pd.DataFrame, periods: pd.DataFrame) -> pd.DataFrame:
    """Keep rows whose (amfi_scheme_code, instrument_id) period contains the date."""
    if df.empty:
        return df
    m = df.merge(periods, on=["amfi_scheme_code", "instrument_id"], how="inner")
    ok = (m["valid_from"].isna() | (m["date"] >= m["valid_from"])) & (
        m["valid_to"].isna() | (m["date"] <= m["valid_to"])
    )
    return m[ok].drop(columns=["valid_from", "valid_to", "from_history"]).reset_index(drop=True)


# later stretches that neither the AMFI API nor mfapi has (IDBI/LIC gold ETF, found in P12)
REPORT_GAPS = [("2018-03-01", "2018-07-06")]


def report_dates(settings: Settings | None = None) -> list[dt.date]:
    """Weekdays on which a predecessor code was valid before the AMFI API starts (2010-01-01), plus REPORT_GAPS."""
    p = amfi_code_periods(settings)
    p = p[p["from_history"] & (p["valid_from"] < pd.Timestamp(AMFI_API_START))]
    days: set[dt.date] = set()
    for r in p.itertuples(index=False):
        end = (
            min(r.valid_to, pd.Timestamp(AMFI_API_START) - pd.Timedelta(days=1))
            if pd.notna(r.valid_to)
            else (pd.Timestamp(AMFI_API_START) - pd.Timedelta(days=1))
        )
        days |= {d.date() for d in pd.bdate_range(r.valid_from, end)}
    for a, b in REPORT_GAPS:
        days |= {d.date() for d in pd.bdate_range(a, b)}
    return sorted(days)


def fetch_amfi_report(
    dates: list[dt.date], settings: Settings | None = None, run_id: str = "", mirror: bool = False
) -> dict:
    """AMFI daily NAV history report (all schemes, one date per file) -> data/raw/in_amfi_report/<yyyy>/.

    `mirror=True` reads the same unmodified files from the public GitHub mirror instead of AMFI."""
    settings = settings or get_settings()
    s = PoliteSession(settings, browser=True, min_seconds=0.5 if mirror else 1.0)
    f = Fetcher(settings, run_id)
    status: dict[str, int] = {}
    for d in dates:
        path = settings.path("raw") / "in_amfi_report" / f"{d:%Y}" / f"{d:%Y%m%d}.txt"
        if mirror:
            url, params = AMFI_REPORT_MIRROR.format(yyyy=f"{d:%Y}", mm=f"{d:%m}", dd=f"{d:%d}"), None
        else:
            url, params = AMFI_REPORT, {"frmdt": f"{d:%d-%b-%Y}"}
        task = FetchTask(
            "in_amfi_report_mirror" if mirror else "in_amfi_report", None, url, path, params=params
        )
        res = f.run(
            task,
            lambda u, params=None, headers=None: s.get(u, params=params, timeout=120),
            validate=lambda c: c[:11] == b"Scheme Code",
        )
        status[res.status] = status.get(res.status, 0) + 1
    return status


def stage_amfi_report(settings: Settings | None = None) -> pd.DataFrame:
    """Rows of predecessor codes from the daily reports, clipped to their periods -> in_nav/in_amfi_report."""
    settings = settings or get_settings()
    root = settings.root
    periods = amfi_code_periods(settings)
    wanted = set(periods.loc[periods["from_history"], "amfi_scheme_code"])
    code_to_iid = dict(zip(periods["amfi_scheme_code"], periods["instrument_id"], strict=True))
    frames = []
    for p in sorted((settings.path("raw") / "in_amfi_report").rglob("*.txt")):
        df = P.parse_amfi_nav_report(p.read_bytes())
        df = df[df["amfi_scheme_code"].isin(wanted)].copy()
        if df.empty:
            continue
        df["instrument_id"] = df["amfi_scheme_code"].map(code_to_iid)
        df["raw_path"] = p.relative_to(root).as_posix()
        frames.append(df)
    out = clip_to_periods(pd.concat(frames, ignore_index=True), periods) if frames else pd.DataFrame()
    if len(out):
        out = out.dropna(subset=["nav"]).sort_values(["instrument_id", "date", "raw_path"])
        out = out.drop_duplicates(["instrument_id", "date"], keep="last")
        out["source_id"], out["ingested_at"] = "in_amfi_report", pd.Timestamp.now(tz="UTC").floor("s")
        stage(out, "in_nav", "in_amfi_report", settings)
    return out


def save_json(obj, path) -> None:
    path.write_text(json.dumps(obj, indent=1, default=str), encoding="utf-8")
