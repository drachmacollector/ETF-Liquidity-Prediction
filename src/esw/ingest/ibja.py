"""P12 T12.5: IBJA street bullion rates -> `data/staged/in_spot_street/ibja.parquet`.

IBJA publishes gold (INR per 10 g) and silver (INR per kg) twice each working day, excluding GST, and sells
its own history. The free route is Internet Archive copies of the ibjarates.com home page plus archived
"Previous 30 Days" PDFs. Every price is tied to a date printed by the page itself:

| origin | where on the page | date used |
|---|---|---|
| history | 2015-2021 pages: rows `28 Apr 2017 (Friday) | gold AM | gold PM | silver AM | silver PM` (999) | the row's own |
| block1 | first Purity/AM/PM table (last complete day, purities 999-585) | the calendar box above it (`txtRatedate`) |
| block2 | second Purity/AM/PM table (today, may lack the PM price) | the history row with the same prices; on pages without history, the "Last updated time" day if it is also the snapshot's own day in India |
| tabs | mid-2025 on: separate AM and PM tables of earlier days | the row's own |
| today | 2026: today's cells, served only after publication | the snapshot's day in India, if later than every tab row |
| chart | 2025 on: JSON behind the PM gold 999 chart | the label |
| pdf | 30-day PDFs (need the `pdftotext` program) | the row's own |

HTML comments (which hold a stale `05 Feb 2020`) are ignored. A price is never dated by guesswork.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import quote, urljoin

import pandas as pd
from lxml import html as lxml_html

from esw.config import Settings, get_settings
from esw.ingest.base import Fetcher, FetchTask, stage
from esw.ingest.http import PoliteSession
from esw.runlog import sha256_file

CDX = "https://web.archive.org/cdx/search/cdx"
HOME = "https://www.ibjarates.com/"
WAYBACK = "https://web.archive.org/web/{ts}id_/{original}"
SOURCE_HTML, SOURCE_PDF = "in_ibja_wayback", "in_ibja_wayback_pdf"
MIN_SECONDS = 4.0  # the archive answers 503 when hurried

CDX_QUERIES = {
    "home": {
        "url": "ibjarates.com",
        "output": "json",
        "filter": "statuscode:200",
        "collapse": "timestamp:8",
        "fl": "timestamp,original,length",
    },
    "home_all": {
        "url": "ibjarates.com",
        "output": "json",
        "filter": "statuscode:200",
        "fl": "timestamp,original,length",
    },
    "pdf": {
        "url": "ibjarates.com*",
        "output": "json",
        "filter": ["statuscode:200", "mimetype:application/pdf"],
        "fl": "timestamp,original,length",
    },
}


def _raw_dir(settings: Settings) -> Path:
    return settings.path("raw") / "in_ibja"


def _wanted(kind: str, rows: list[list[str]]) -> list[tuple[str, str]]:
    """(timestamp, original url) of the listed files worth downloading."""
    if kind == "home":
        return [(ts, url) for ts, url, _ in rows]
    if kind == "home_all":  # the day's last copy, when it is at least an hour newer than the day's first
        days: dict[str, list] = {}
        for ts, url, _ in sorted(rows):
            days.setdefault(ts[:8], []).append((ts, url))
        hour = pd.Timedelta(hours=1)
        return [d[-1] for d in days.values() if pd.Timestamp(d[-1][0]) - pd.Timestamp(d[0][0]) >= hour]
    out: dict[str, tuple[str, str]] = {}
    for ts, url, _ in rows:
        name = url.split("?")[0]
        if "30DaysPdf" in name:  # every issue has its own name
            out.setdefault(name, (ts, url))
        elif "/ratespdf/" in name:  # one name, overwritten by IBJA twice a day until 2025: take every copy
            out[ts] = (ts, url)
    return list(out.values())


def fetch(
    settings: Settings | None = None, run_id: str = "", kinds: tuple[str, ...] = ("home", "home_all", "pdf")
) -> dict:
    """Download the snapshot lists and every wanted page or 30-day PDF once. Returns counts per status."""
    settings = settings or get_settings()
    s, f = PoliteSession(settings, timeout=120, min_seconds=MIN_SECONDS), Fetcher(settings, run_id)
    raw, out = _raw_dir(settings), {}

    def get(url, params=None, headers=None):
        return s.get(url, params=params, headers=headers)

    for kind in kinds:
        listing = raw / f"cdx_{kind}.json"
        f.run(
            FetchTask(SOURCE_HTML, None, CDX, listing, params=CDX_QUERIES[kind]),
            get,
            validate=lambda b: b.startswith(b"[["),
        )
        if not listing.exists():
            out[(kind, "no_listing")] = 1
            continue
        sid, folder, ext = (SOURCE_PDF, "pdf", "pdf") if kind == "pdf" else (SOURCE_HTML, "home", "html")
        for ts, url in _wanted(kind, json.loads(listing.read_text(encoding="utf-8"))[1:]):
            task = FetchTask(sid, None, WAYBACK.format(ts=ts, original=url), raw / folder / f"{ts}.{ext}")
            status = (
                "skipped_cached" if task.path.exists() else f.run(task, get, validate=_is_file[ext]).status
            )
            out[(kind, status)] = out.get((kind, status), 0) + 1
            print(kind, ts, status, flush=True)
    return out


_is_file = {
    "html": lambda b: b"</html" in b.lower(),
    "pdf": lambda b: b.startswith(b"%PDF"),
}


# ----------------------------------------------------------------------------- parsing
PURITIES = (999, 995)
UNITS = {"gold": "per_10g", "silver": "per_kg"}
ROW_COLS = ["metal", "date", "session", "price_inr", "purity", "origin"]
COLS = ["metal", "date", "session", "price_inr", "unit", "purity", "source_id", "raw_path"]
KEY = ["metal", "purity", "date", "session"]

_DAY = re.compile(r"^(\d{1,2}) ([A-Z][a-z]{2}) (\d{4})(?: ?\([A-Z][a-z]+\))?$")
_SLASH = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
_UPDATED = re.compile(r"([A-Z][a-z]{2}) +(\d{1,2}) +(\d{4}) +(\d{1,2}):(\d{2}) ?([AP]M)")
_PDF_LINE = re.compile(r"^(\d{1,2})-([A-Z][a-z]{2}|\d{2})-(\d{2})\b(.*)$", re.M)
_PDF_PRICES = re.compile(r"(?: (?:\d+|-))+ *")


def _text(e) -> str:
    return re.sub(r"\s+", " ", e.text_content().replace("\xa0", " ")).strip()


def _day(s: str) -> pd.Timestamp | None:
    if m := _DAY.match(s):
        return pd.to_datetime(" ".join(m.groups()), format="%d %b %Y")
    if m := _SLASH.match(s):
        return pd.to_datetime(s, format="%d/%m/%Y")
    return None


def _price(s: str) -> float | None:
    s = s.replace(",", "").strip()
    return float(s) if re.fullmatch(r"\d{4,7}(?:\.\d+)?", s) else None


def _cells(tr) -> list[str]:
    return [_text(c) for c in tr.xpath("./td|./th")]


def _by_id(doc, name: str) -> str:
    e = doc.xpath(f'//*[@id="{name}"]')
    return (e[0].get("value") or _text(e[0])).strip() if e else ""


def _block_rows(table) -> list[tuple[str, int, str, float]]:
    """Rows (metal, purity, session, price) of one Purity/AM/PM table."""
    out = []
    for r in map(_cells, table.xpath(".//tr")):
        if len(r) >= 4 and r[0] in ("Gold", "Silver") and r[1].isdigit() and int(r[1]) in PURITIES:
            for session, cell in zip(("AM", "PM"), r[2:4], strict=True):
                if (v := _price(cell)) is not None:
                    out.append((r[0].lower(), int(r[1]), session, v))
    return out


def _parse_blocks(doc, snap: pd.Timestamp, history: dict) -> tuple[list[tuple], list[str]]:
    """Dated rows of the two Purity/AM/PM tables. `snap` is the snapshot time in India (naive).

    The heading of the second table is a clock, not a price date: a page saved at 04:36 on 19 Jun 2018 shows
    the 18 Jun prices under "19 Jun 2018". So the page's own history table decides when it has one; without
    it, the "Last updated time" day must be the snapshot's day.
    """
    rows, notes = [], []
    tables = []
    for tr in doc.xpath("//tr"):
        if {"Purity", "AM", "PM"} <= set(_cells(tr)) and (
            t := tr.xpath("ancestor::table[1]")[0]
        ) not in tables:
            tables.append(t)
    upd = _UPDATED.search(_by_id(doc, "lbldate"))
    updated = pd.to_datetime(" ".join(upd.groups()[:3]), format="%b %d %Y") if upd else None
    calendar = _day(_by_id(doc, "txtRatedate"))
    for t in tables:
        prices = _block_rows(t)
        if not prices:
            continue
        fine = {(m, s): v for m, p, s, v in prices if p == 999}
        matches = [d for d, h in history.items() if fine and fine.items() <= h.items()]
        if t.xpath('.//*[@id="txtRatedate"]'):
            day, origin = calendar, "block1"
        elif history:
            day, origin = max(matches, default=None), "block2"
        else:
            today = updated is not None and updated == snap.normalize() and updated != calendar
            day, origin = (updated if today else None), "block2"
        clash = origin == "block1" and any(history.get(day, {}).get(k, v) != v for k, v in fine.items())
        if day is None or clash:
            notes.append(f"undated {origin}: snapshot={snap}, updated={updated}, calendar={calendar}, {fine}")
            continue
        rows += [(m, day, s, v, p, origin) for m, p, s, v in prices]
    return rows, notes


def _parse_history(doc) -> list[tuple]:
    out = []
    for r in map(_cells, doc.xpath("//tr[count(td|th)=5]")):
        day = _day(r[0])
        if day is None:
            continue
        for (metal, session), cell in zip(
            [("gold", "AM"), ("gold", "PM"), ("silver", "AM"), ("silver", "PM")], r[1:], strict=True
        ):
            if (v := _price(cell)) is not None:
                out.append((metal, day, session, v, 999, "history"))
    return out


def _parse_tabs(doc) -> list[tuple]:
    out = []
    for session in ("AM", "PM"):
        for tr in doc.xpath(f'//*[@id="tab-{session.lower()}"]//tr'):
            tds = tr.xpath("./td")
            day = _day(_text(tds[0])) if tds else None
            if day is None:
                continue
            for td in tds[1:]:
                m = re.fullmatch(r"(Gold|Silver) (\d{3})", td.get("data-label") or "")
                if m and int(m[2]) in PURITIES and (v := _price(_text(td))) is not None:
                    out.append((m[1].lower(), day, session, v, int(m[2]), "tabs"))
    return out


def _parse_today(doc, snap: pd.Timestamp, newest_tab: pd.Timestamp | None) -> list[tuple]:
    """2026 pages: `lblGold999_AM` cells, served only once today's rates are out; the date is a script clock."""
    day = snap.normalize()
    if newest_tab is None or not 1 <= (day - newest_tab).days <= 5 or snap.hour < 11:
        return []
    out = []
    for metal, purity in (("Gold", 999), ("Gold", 995), ("Silver", 999)):
        for session in ("AM", "PM"):
            if (v := _price(_by_id(doc, f"lbl{metal}{purity}_{session}"))) is not None:
                out.append((metal.lower(), day, session, v, purity, "today"))
    return out


def _parse_chart(doc) -> list[tuple]:
    e = doc.xpath('//input[@id="Hdn"]/@value')
    if not e or not e[0].strip():
        return []
    d = json.loads(e[0])
    if "purity999" not in d:  # one 2025 layout charts 916 only, under "values"
        return []
    out = []
    for label, v in zip(d["labels"], d["purity999"], strict=True):
        day = _day(label)
        if day is not None and v is not None and (p := _price(str(v))) is not None:
            out.append(("gold", day, "PM", p, 999, "chart"))
    return out


def parse_page(raw: bytes, snapshot_utc: str) -> tuple[pd.DataFrame, list[str]]:
    """One archived home page -> dated prices, and notes on blocks whose date the page does not prove."""
    doc = lxml_html.document_fromstring(raw.decode("utf-8", "replace"))
    snap = pd.to_datetime(snapshot_utc, format="%Y%m%d%H%M%S").tz_localize("UTC").tz_convert("Asia/Kolkata")
    hist = _parse_history(doc)
    by_day: dict = {}
    for metal, day, session, v, _purity, _origin in hist:
        by_day.setdefault(day, {})[(metal, session)] = v
    snap, tabs = snap.tz_localize(None), _parse_tabs(doc)
    rows, notes = _parse_blocks(doc, snap, by_day)
    rows += hist + tabs + _parse_today(doc, snap, max((r[1] for r in tabs), default=None)) + _parse_chart(doc)
    return pd.DataFrame(rows, columns=ROW_COLS), notes


def _pdf_lines(text: str) -> tuple[list[tuple[pd.Timestamp, str]], list[str]]:
    """(date, rest of line) for every calendar day the PDF lists, newest first, weekends included.

    The unbroken day-by-day list proves each date. One date was mistyped at source (`19-Mar-20` between
    `20-Mar-19` and `18-Mar-19`): a day that breaks the order takes the one-day gap it stands in.
    """
    lines, notes = [], []
    for d, m, y, rest in _PDF_LINE.findall(text.replace("\r", "").replace("\f", "")):
        fmt = "%d-%b-%y" if m.isalpha() else "%d-%m-%y"
        lines.append((pd.to_datetime(f"{int(d):02d}-{m}-{y}", format=fmt), rest))
    out, one = [], pd.Timedelta(days=1)
    for k, (day, rest) in enumerate(lines):
        newer = lines[k - 1][0] if k else None
        older = lines[k + 1][0] if k + 1 < len(lines) else None
        if newer is not None and older is not None and newer - older == 2 * one and day != older + one:
            notes.append(f"date {day.date()} corrected to {(older + one).date()} from its place in the list")
            day = older + one
        out.append((day, rest))
    return out, notes


def parse_pdf_text(text: str) -> tuple[pd.DataFrame, list[str]]:
    """`pdftotext -raw` output of a 30/60-day PDF, with notes on corrected dates and unclear rows.

    A row is a date, then AM/PM pairs for gold 999, 995, 916 (750 and 585 from 2018) and silver 999. With one
    session missing the row has half the numbers: in the newest row that is a day before its PM fixing (AM).
    """
    rows = []
    lines, notes = _pdf_lines(text)
    found = [(d, rest) for d, rest in lines if _PDF_PRICES.fullmatch(rest)]
    newest = max((d for d, _ in found), default=None)
    for d, nums in found:
        v = [_price(x) for x in nums.split()]
        if len(v) in (4, 6) and d == newest:
            v = [x for am in v for x in (am, None)]
        if len(v) not in (8, 12):
            notes.append(f"unclear session: {d.date()}{nums}")
            continue
        for metal, purity, i in (("gold", 999, 0), ("gold", 995, 2), ("silver", 999, len(v) - 2)):
            rows += [(metal, d, s, v[i + k], purity, "pdf") for k, s in enumerate(("AM", "PM")) if v[i + k]]
    return pd.DataFrame(rows, columns=ROW_COLS), notes


def _pdftotext() -> str | None:
    """The program on the PATH, else the copy that comes with Git for Windows: a scheduled task does not have Git's own
    program folder on its PATH, a Git window does."""
    exe, git = shutil.which("pdftotext"), shutil.which("git")
    if exe or not git:
        return exe
    for folder in Path(git).resolve().parents:
        if (p := folder / "mingw64" / "bin" / "pdftotext.exe").exists():
            return str(p)
    return None


def _pdf_text(path: Path) -> str:
    exe = _pdftotext()
    if exe is None:
        raise FileNotFoundError("pdftotext (poppler or xpdf) is needed to read the IBJA 30-day PDFs")
    return subprocess.run(
        [exe, "-raw", str(path), "-"], capture_output=True, check=True, encoding="utf-8", errors="replace"
    ).stdout


# ----------------------------------------------------------------------------- staging
def collect(settings: Settings | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every observation from every raw file, and one status row per file."""
    settings = settings or get_settings()
    raw, frames, files = _raw_dir(settings), [], []
    manual = settings.path("manual_drop") / "in_spot"
    jobs = [(p, SOURCE_HTML) for p in sorted((raw / "home").glob("*.html"))]
    jobs += [(p, SOURCE_PDF) for p in sorted((raw / "pdf").glob("*.pdf"))]
    jobs += [(p, "in_spot_ibja") for p in sorted(manual.glob("IBJA*.pdf"))]
    # when a copy cannot be served, the archive redirects to a later one, so a file can repeat a newer
    # snapshot under an older timestamp: keep one file per content, under its latest name
    by_content = {sha256_file(p): (p, sid) for p, sid in jobs}
    for p, sid in by_content.values():
        if p.suffix == ".html":
            d, notes = parse_page(p.read_bytes(), p.stem[:14])
        else:
            d, notes = parse_pdf_text(_pdf_text(p))
        rel = p.relative_to(settings.root).as_posix()
        d["source_id"], d["raw_path"] = sid, rel
        frames.append(d)
        files.append({"raw_path": rel, "rows": len(d), "notes": "; ".join(notes)})
    obs = pd.concat([f for f in frames if len(f)], ignore_index=True)
    return obs.astype({"date": "datetime64[ns]"}), pd.DataFrame(files)


def resolve(obs: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """One row per key: the value most files agree on (tie: the newest file). Also returns the conflicts."""
    votes = obs.groupby([*KEY, "price_inr"]).agg(n_files=("raw_path", "nunique"), last=("raw_path", "max"))
    votes = votes.reset_index().sort_values([*KEY, "n_files", "last"])
    best = votes.drop_duplicates(KEY, keep="last")
    first = obs.sort_values("raw_path").drop_duplicates([*KEY, "price_inr"])  # provenance: first file with it
    out = best[[*KEY, "price_inr"]].merge(first, on=[*KEY, "price_inr"], how="left", validate="1:1")
    out["unit"] = out["metal"].map(UNITS)
    clash = votes[votes.duplicated(KEY, keep=False)].copy()
    clash["chosen"] = clash.index.isin(best.index)
    return out[COLS].sort_values(KEY).reset_index(drop=True), clash.reset_index(drop=True)


def stage_ibja(settings: Settings | None = None) -> dict[str, pd.DataFrame]:
    """Parse all raw files and write `ibja.parquet`, plus `ibja_conflicts.parquet` for review."""
    settings = settings or get_settings()
    obs, files = collect(settings)
    df, conflicts = resolve(obs)
    stage(df, "in_spot_street", "ibja", settings)
    stage(conflicts, "in_spot_street", "ibja_conflicts", settings)
    return {"rows": df, "conflicts": conflicts, "observations": obs, "files": files}


# ----------------------------------------------------------------------------- today's site (live store only)
def parse_current_charts(raw: bytes) -> list[tuple]:
    """Closing prices of the last months from the two charts of today's page. Kept apart from `parse_page`, so that
    the frozen store is built from archived pages exactly as before."""
    doc, out = lxml_html.document_fromstring(raw.decode("utf-8", "replace")), []
    for box, metal, key in (("HdnGold", "gold", "purity999"), ("HdnSilver", "silver", "silverRate")):
        v = doc.xpath(f'//input[@id="{box}"]/@value')
        d = json.loads(v[0]) if v and v[0].strip() else {}
        for label, x in zip(d.get("labels", []), d.get(key, []), strict=True):
            day = _day(label)
            if day is not None and x is not None and (price := _price(str(x))) is not None:
                out.append((metal, day, "PM", price, 999, "chart"))
    return out


def fetch_current(settings: Settings, run_id: str = "") -> pd.DataFrame:
    """Prices on ibjarates.com now: the page and the 30-day sheet it links to. The site is open to scripts (no login,
    no block); two requests with the project's own user agent."""
    s, f = PoliteSession(settings, timeout=60, min_seconds=MIN_SECONDS), Fetcher(settings, run_id)
    now = pd.Timestamp.now(tz="UTC")
    folder = _raw_dir(settings) / "current"

    def get(url, params=None, headers=None):
        return s.get(url, params=params, headers=headers)

    page = folder / "home.html"
    if f.run(FetchTask("in_ibja_site", None, HOME, page), get, validate=_is_file["html"]).path is None:
        raise RuntimeError("ibjarates.com did not answer")
    raw = page.read_bytes()
    stamp = pd.Timestamp(page.stat().st_mtime, unit="s", tz="UTC") if page.exists() else now
    obs = [pd.concat([parse_page(raw, f"{stamp:%Y%m%d%H%M%S}")[0],
                      pd.DataFrame(parse_current_charts(raw), columns=ROW_COLS)])]  # fmt: skip
    obs[0]["raw_path"] = page.relative_to(settings.root).as_posix()
    link = lxml_html.document_fromstring(raw.decode("utf-8", "replace")).xpath(
        '//a[contains(@href,"30DaysPdf")]/@href'
    )
    if link:
        sheet = folder / "last_30_days.pdf"
        url = quote(urljoin(HOME, link[0]), safe=":/")
        if f.run(FetchTask("in_ibja_site", None, url, sheet), get, validate=_is_file["pdf"]).path is not None:
            d = parse_pdf_text(_pdf_text(sheet))[0]
            obs.append(d.assign(raw_path=sheet.relative_to(settings.root).as_posix()))
    out = pd.concat([x for x in obs if len(x)], ignore_index=True).assign(source_id="in_ibja_site")
    return resolve(out.astype({"date": "datetime64[ns]"}))[0]
