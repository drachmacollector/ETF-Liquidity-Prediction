"""P12 T12.3: Indian funding rate -> `data/staged/in_rates/in_tbill91.parquet`.

91-day Treasury-bill auction cut-off yields since 1993. The file is Measure of India's republication of
RBI DBIE report 307 (open to machine readers). The date is the auction date; the result is public the same
evening (`known_at` = 19:00 IST, System Specification §7).

That file stopped on 23 September 2026 (I-028). The live store therefore reads every later auction from RBI's own press releases
("91-Day, 182-Day and 364-Day T-Bill Auction Result: Cut-off"), found through the monthly archive of rbi.org.in.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import re
from pathlib import Path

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


RBI = "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx"
RELEASE = re.compile(r"prid=(\d+)[^>]*>\s*[^<]*T-Bill Auction Result: Cut-off")
CUT_OFF = re.compile(
    r"Date : (\w{3} \d{1,2}, \d{4}) .{0,40}91-Day.{0,400}?Cut-Off Price ([\d.]+) \(YTM: ([\d.]+)%\)"
)


def parse_release(raw: bytes) -> tuple[pd.Timestamp, float] | None:
    """Auction date and cut-off yield of the 91-day bill (the first tenor of the release); None if no bid was accepted."""
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw.decode("utf-8", "replace"))))
    m = CUT_OFF.search(text)
    if not m:
        return None
    price, ytm = float(m.group(2)), float(m.group(3))
    if abs(100 * (100 / price - 1) * 365 / 91 - ytm) > 0.02:  # price and yield must belong together
        raise ValueError(f"91-day cut-off price {price} does not give a yield of {ytm}")
    return pd.to_datetime(m.group(1), format="%b %d, %Y"), ytm


def rbi_auctions(settings: Settings, run_id: str, after: pd.Timestamp, today: dt.date, keep: Path) -> pd.DataFrame:  # fmt: skip
    """Cut-off yields of all auctions after `after`. The pages of single auctions never change and are kept in `keep`."""
    s, f = PoliteSession(settings, browser=True), Fetcher(settings, run_id)
    form = dict(
        re.findall(r'<input[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', s.get(RBI).text)
    )

    def month(url, params=None, headers=None):
        s._wait_for_host("www.rbi.org.in")
        return s.session.post(url, data=form | params, timeout=s.timeout)

    rows = []
    for m in pd.period_range(after, pd.Timestamp(today), freq="M"):
        path = settings.path("raw") / "in_tbill_rbi" / f"list_{m}.html"
        task = FetchTask("in_tbill_rbi", "SERIES:in_tbill91", RBI, path, params={"hdnYear": str(m.year), "hdnMonth": str(m.month)})  # fmt: skip
        r = f.run(task, month, validate=lambda b: b"prid=" in b)
        if r.path is None:
            raise OSError(f"RBI press releases of {m}: {r.error}")
        for prid in sorted(set(RELEASE.findall(r.path.read_text(encoding="utf-8", errors="replace")))):
            page = FetchTask("in_tbill_rbi", "SERIES:in_tbill91", f"{RBI}?prid={prid}", keep / f"{prid}.html")
            p = f.run(page, lambda u, params=None, headers=None: s.get(u), validate=lambda b: b"T-Bill Auction Result" in b)  # fmt: skip
            got = parse_release(p.path.read_bytes()) if p.path is not None else None
            if got and got[0] > after:
                rows.append({"date": got[0], "value": got[1], "raw_path": p.path.relative_to(settings.root).as_posix()})  # fmt: skip
    return pd.DataFrame(rows, columns=["date", "value", "raw_path"]).drop_duplicates("date")


def fetch_and_stage(settings: Settings | None = None, run_id: str = "", refresh: bool = False, recent: Path | None = None) -> int:  # fmt: skip
    """`recent`: also read the auctions after the last day of the republished file from RBI (live store); folder for its pages."""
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
    if recent is not None:
        new = rbi_auctions(settings, run_id, d["date"].max(), dt.datetime.now().date(), recent)
        d = pd.concat([d, new.assign(series_id="in_tbill91", unit="percent", source_id="in_tbill_rbi")], ignore_index=True)  # fmt: skip
    stage(d, "in_rates", "in_tbill91", settings)
    return len(d)
