"""Prices of single contracts after 5 April 2024, when the US energy agency stopped: `python -m esw.oilgas.archive [CL BZ NG]`.

oilprice.com lists every contract of WTI, Brent and gas with its last price and its change since the settlement before. The Internet
Archive keeps copies of these pages. For every change of contracts we take the last copy of the ten days up to the decision day.
Last price less change = settlement of the day before, for all contracts at once. Raw pages: `data/raw/mkt_oilprice_archive/`."""

from __future__ import annotations

import json
import re
import sys
import time

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.ingest.base import Fetcher, FetchTask
from esw.ingest.http import PoliteSession
from esw.oilgas import curve as C

PAGE = {"CL": "https://oilprice.com/futures/wti/", "BZ": "https://oilprice.com/futures/brent/", "NG": "https://oilprice.com/futures/natural-gas/"}  # fmt: skip
CDX = "http://web.archive.org/cdx/search/cdx?url={u}&output=json&filter=statuscode:200&fl=timestamp,original,length&from=20230701"
COPY = "http://web.archive.org/web/{ts}id_/{u}"
FOLDER = "mkt_oilprice_archive"
PER_CHANGE = 1  # copies per change of contracts


def copies(root: str, f: Fetcher, http: PoliteSession) -> pd.DataFrame:
    p = f.settings.path("raw") / FOLDER / f"list_{root}.json"
    f.run(
        FetchTask(FOLDER, f"SERIES:{root}", CDX.format(u=PAGE[root]), p),
        http.get,
        validate=lambda b: b[:2] == b"[[",
    )
    j = json.loads(p.read_text())
    d = pd.DataFrame(j[1:], columns=j[0]).drop_duplicates("timestamp")
    d["at"] = pd.to_datetime(d["timestamp"], format="%Y%m%d%H%M%S", utc=True).dt.tz_convert(
        "America/New_York"
    )
    return d


def wanted(d: pd.DataFrame, root: str, settings) -> pd.DataFrame:
    """The last copies of the ten days up to the evening of each decision day."""
    out = []
    for x in C.expiries(root, settings):
        day = x - pd.Timedelta(days=14)
        if not pd.Timestamp("2023-08-01") <= day <= C.LAST_DAY:
            continue
        end = (day + pd.Timedelta(hours=24)).tz_localize("America/New_York")
        k = d[d["at"].le(end) & d["at"].gt(end - pd.Timedelta(days=10))]
        out.append(k.tail(PER_CHANGE).assign(expiry=x))
    return pd.concat(out)


ROW = re.compile(r"([A-Z][a-z]{2} 20\d\d) ([A-Z]{2,3}\d{2}) ([\d.]+) ([+-][\d.]+|0)\b")


def read(raw: bytes) -> pd.DataFrame:
    x = re.sub(r"(?s)<(script|style).*?</\1>", " ", raw.decode("utf-8", errors="replace"))
    x = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))
    k = x.find("Contract Last Change")
    rows = [(m[0], m[1], float(m[2]), float(m[3])) for m in ROW.findall(x[k:])] if k >= 0 else []
    d = pd.DataFrame(rows, columns=["month", "code", "last", "change"]).drop_duplicates("code")
    return d.assign(
        settle=(d["last"] - d["change"]).round(4), delivery=pd.to_datetime(d["month"], format="%b %Y")
    )


def settlement_day(at: pd.Timestamp, days: pd.DatetimeIndex) -> pd.Timestamp:
    """Day of the settlement that "change" refers to: a new trading session begins at 6:00 PM New York."""
    day = at.tz_localize(None).normalize()
    i = int(days.searchsorted(day, side="right" if at.hour >= 18 else "left")) - 1
    return days[i]


def table(settings, root: str) -> pd.DataFrame:
    """One row per copy: the settlements of the near and the next contract, chosen by their month, and the day they belong to. The day is
    the last one, at most three trading days back, on which Yahoo's near contract settled at the same price; without such a day the copy is
    not confirmed and not used (found by the reviewer: a Brent copy of 8 December 2024)."""
    front = C.series(settings, [C.FRONT[root]])[C.FRONT[root]]
    days = C.navs(settings, C.LAST_DAY)["USO"].dropna().index
    ends = C.expiries(root, settings)
    out = []
    for p in sorted((settings.path("raw") / FOLDER / root).glob("*.html")):
        at = pd.Timestamp(p.stem, tz="UTC").tz_convert("America/New_York")
        d = read(p.read_bytes()).set_index("delivery")
        day = settlement_day(at, days)
        end = ends[ends.searchsorted(day)]
        near = (end.to_period("M") + (2 if root == "BZ" else 1)).to_timestamp()
        far = (near.to_period("M") + 1).to_timestamp()
        ok = near in d.index and far in d.index
        same = [x for x in days[: days.get_loc(day) + 1][-4:] if ok and abs(front.get(x, np.nan) - d.at[near, "settle"]) < 0.0051]  # fmt: skip
        ok, day = ok and bool(same), same[-1] if same else day
        out.append({"copy": p.stem, "taken": at, "date": day, "end": end, "near": d.at[near, "settle"] if ok else None, "next": d.at[far, "settle"] if ok else None, "code": d.at[near, "code"] if ok else ""})  # fmt: skip
    return pd.DataFrame(out)


def distances(settings, root: str) -> pd.Series:
    """Distance between the first two contracts (log %) on every decision day with a copy of the ten days before it."""
    t = table(settings, root).dropna(subset=["near"])
    days = C.navs(settings, C.LAST_DAY)["USO"].dropna().index
    out = {}
    for x in C.expiries(root, settings):
        i = int(days.searchsorted(x - pd.Timedelta(days=14)))
        k = t[t["end"].eq(x) & t["date"].le(days[min(i, len(days) - 1)])]
        if len(k) and i < len(days):
            out[days[i]] = 100 * np.log(float(k["next"].iloc[-1]) / float(k["near"].iloc[-1]))
    return pd.Series(out, dtype=float).sort_index()


def main(roots: list[str] | None = None) -> None:
    s = get_settings()
    f, http = Fetcher(s, "p26_archive"), PoliteSession(s, min_seconds=3.0)
    for root in roots or PAGE:
        w = wanted(copies(root, f, http), root, s)
        ok = 0
        for ts in w["timestamp"].unique():
            p = s.path("raw") / FOLDER / root / f"{ts}.html"
            if p.exists():
                ok += 1
                continue
            for _ in range(3):
                r = f.run(FetchTask(FOLDER, f"SERIES:{root}", COPY.format(ts=ts, u=PAGE[root]), p), http.get, validate=lambda b: b"Contract" in b and len(b) > 20000)  # fmt: skip
                if r.status == "ok":
                    ok += 1
                    break
                time.sleep(20)
        print(
            root,
            "copies wanted",
            w["timestamp"].nunique(),
            "here",
            ok,
            "changes with a copy",
            w["expiry"].nunique(),
            flush=True,
        )


if __name__ == "__main__":
    main(sys.argv[1:])
