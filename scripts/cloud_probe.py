"""Do the data sources answer this computer? One small request per source with the project's own download code (P28, step 1).

Writes only into a temporary folder. Prints one line per source and ends with `{'failed': {...}}`. Needs no key: Tiingo counts as
reached when it answers that the key is missing. "(extra)": known to refuse (Invesco, I-061) or not needed (NSE website)."""

from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("TIINGO_API_KEY", "none")
import pandas as pd  # noqa: E402

from esw.config import get_settings  # noqa: E402
from esw.ingest import ibja, india, market, mcx, nse_bhav, nse_now, rates_in, yf_hours  # noqa: E402
from esw.ingest import us_issuers as ui  # noqa: E402
from esw.ingest.base import Fetcher  # noqa: E402
from esw.ingest.http import PoliteSession  # noqa: E402
from esw.ingest.us_prices import TIINGO  # noqa: E402

DAY = dt.date(2026, 12, 24)
real = get_settings()
tmp = Path(tempfile.mkdtemp())
shutil.copytree(real.path("reference"), tmp / "reference")
s = real.model_copy(update={"root": tmp})
f = Fetcher(s, "probe")
ids = s.path("raw") / "_probes" / "us_iss_ishares" / "product_screener.json"
ids.parent.mkdir(parents=True)
FUNDS = {"IAU": 239561, "SLV": 239855, "GSG": 239757}  # public product numbers
ids.write_text(json.dumps({k: {"localExchangeTicker": k, "portfolioId": v} for k, v in FUNDS.items()}))


def ok(res: dict) -> str:
    bad = {k: v for k, v in res.items() if v not in ("ok", "skipped_cached")}
    if bad:
        raise RuntimeError(f"{bad}")
    return f"{len(res)} files"


def bhav():
    p = nse_bhav.BhavStore(s, "probe").fetch(DAY)
    if p is None:
        raise RuntimeError("no file")
    return f"{p.stat().st_size} bytes"


def tiingo():
    r = PoliteSession(s).get(TIINGO.format(t="gld"), headers={"Authorization": "Token none"}, max_retries=0)
    if r.status_code not in (401, 403) or b"oken" not in r.content[:500]:
        raise RuntimeError(f"HTTP {r.status_code}: {r.content[:80]!r}")
    return f"HTTP {r.status_code}, asks for the key"


def samco():
    sess = PoliteSession(s, timeout=60)
    form = {
        "start_date": f"{DAY:%Y-%m}-01",
        "end_date": str(DAY),
        "show_or_down": "2",
        "bhavcopy_data[]": "MCX",
    }
    r = sess.session.post(mcx.SAMCO, data=form, timeout=60)
    if r.content[:2] != b"PK":
        raise RuntimeError(f"HTTP {r.status_code}: {r.content[:80]!r}")
    p = tmp / "m.zip"
    p.write_bytes(r.content)
    return f"last day {mcx.parse_samco_zip(r.content)['date'].max().date()}"


def yahoo(symbol: str, interval: str):
    def go():
        x = yf_hours._bars(symbol, interval, str(DAY - dt.timedelta(days=3)))
        if x is None:
            raise RuntimeError("no answer")
        return f"{len(x)} bars to {x['t'].max()}"

    return go


def nse_site():
    page = nse_now.NsePage(s)
    return f"{len(page.all_funds())} funds, iNAV {page.fund('GOLDETF').get('inav')}"


JOBS = {
    "NSE day files": bhav,
    "AMFI": lambda: ok(
        {str(k): "ok" if k == "ok" else "failed" for k in india.fetch_amfi_report([DAY], s, "probe")}
    ),
    "IBJA": lambda: f"days to {ibja.fetch_current(s, 'probe')['date'].max().date()}",
    "RBI": lambda: (
        f"{len(rates_in.rbi_auctions(s, 'probe', pd.Timestamp('2026-12-01'), DAY, tmp / 'rbi'))} auctions"
    ),
    "T-bill file": lambda: f"{rates_in.fetch_and_stage(s, 'probe')} rows",
    "Samco (MCX)": samco,
    "Tiingo": tiingo,
    "SPDR Gold": lambda: ok(ui.fetch_spdr_gold(["GLD"], s, f)),
    "iShares": lambda: ok(ui.fetch_ishares(list(FUNDS), s, f)),
    "USCF": lambda: ok(ui.fetch_uscf(["USO"], s, f)),
    "Invesco (extra)": lambda: ok(ui.fetch_invesco(["DBC"], s, f)),
    "Teucrium": lambda: ok({"all": ui.fetch_teucrium(s, f)}),
    "Fed (FRED)": lambda: ok(market.fetch_series(["ust3m"], s, "probe")),
    "Yahoo days": lambda: ok(market.fetch_series(["gold_usd_fut", "usdinr_yf"], s, "probe")),
    "Yahoo 5 min NSE": yahoo("GOLDETF.NS", "5m"),
    "Yahoo 5 min world": yahoo("GC=F", "5m"),
    "Yahoo oil contract": yahoo("CLG27.NYM", "1d"),
    "NSE website (extra)": nse_site,
}


def run(name: str):
    t = time.monotonic()
    try:
        return name, "ok", JOBS[name](), time.monotonic() - t
    except Exception as e:  # noqa: BLE001 - every source gets its line
        return name, "FAILED", f"{type(e).__name__}: {e}"[:220], time.monotonic() - t


with ThreadPoolExecutor(len(JOBS)) as ex:
    rows = list(ex.map(run, JOBS))
for r in rows:
    print(f"{r[0]:<20} {r[1]:<6} {r[3]:5.1f}s  {r[2]}")
bad = {r[0]: r[2] for r in rows if r[1] != "ok"}
print({"failed": bad})
if out := os.environ.get("GITHUB_STEP_SUMMARY"):
    Path(out).write_text("| Source | Answer | |\n|---|---|---|\n" + "".join(f"| {a} | {b} | {c} |\n" for a, b, c, _ in rows), encoding="utf-8")  # fmt: skip
sys.exit(any("(extra)" not in k for k in bad))
