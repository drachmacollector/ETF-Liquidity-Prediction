"""P12 (OQ-35): ounces of silver per SLV share, from the trust's annual reports.

SLV pays its 0.50% p.a. sponsor fee by selling silver, so the ounces behind each share decay smoothly. The
iShares download has no ounces column, but every 10-K gives two measures, kept in `reference/slv_ounces.csv`:

* `redemption_month`: average ounces of silver paid per redeemed share in October, November and December.
  This is the basket amount, net of accrued fees, so NAV / ounces is the silver price. Dated mid-month (the
  exact redemption days are not given; half a month is worth 2 bps of decay).
* `year_end_balance` (reports from 2014): ounces held / shares outstanding on 31 December. Gross of the
  accrued fee (up to one month, 4 bps), so it is an independent check and is not used in the fit.

`fit_decay` fits ln(ounces) = a + b x years on `redemption_month` rows up to 2019-12-31 (before the US
lockbox); later rows only check the extrapolation.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.ingest.edgar import ARCHIVE, Edgar, html_text

SLV_CIK = 1330568
SPLIT_DATE, SPLIT_RATIO = pd.Timestamp("2008-07-24"), 10.0
FIT_END = pd.Timestamp("2019-12-31")
EPOCH = pd.Timestamp("2006-04-21")  # trust inception

_MONTH_ROW = re.compile(  # \1 and \2: the period starts and ends in the same month (not the total row)
    r"(\d{2})/\d{2}/(\d{2}) to \1/\d{2}/\2\s+([\d,]{5,})\s+\$?\s*(\d{0,2}\.\d{3,6})(?!\d)"
)
_BALANCE = re.compile(r"Ending balance\s+([\d,]{7,}(?:\.\d+)?)\s+\$")
_SHARES = re.compile(r"Shares issued and outstanding\s+(?:\(\w\)\s+)?([\d,]{9,})")


def _num(s: str) -> float:
    return float(s.replace(",", ""))


def parse_10k_ounces(text: str, report_date: pd.Timestamp) -> pd.DataFrame:
    """Rows (date, measure, shares, ounces_reported) from the plain text of one 10-K."""
    rows = []
    start = text.find("Total Number of Shares Redeemed")
    if start >= 0:
        for mm, yy, shares, oz in _MONTH_ROW.findall(text[start : start + 700]):
            rows.append(
                (pd.Timestamp(2000 + int(yy), int(mm), 15), "redemption_month", _num(shares), float(oz))
            )
    bal, shr = _BALANCE.search(text), _SHARES.search(text)
    if bal and shr:
        shares = _num(shr.group(1))
        ounces = _num(bal.group(1))
        ounces *= 1000 if ounces < shares / 100 else 1  # 2014 and 2015 reports are in thousands
        rows.append((report_date, "year_end_balance", shares, ounces / shares))
    return pd.DataFrame(rows, columns=["date", "measure", "shares", "ounces_reported"])


def build_ounces_table(settings: Settings | None = None, run_id: str = "") -> pd.DataFrame:
    """Download every SLV 10-K (cached), parse it and write `reference/slv_ounces.csv`."""
    settings = settings or get_settings()
    edgar = Edgar(settings, run_id)
    subs = edgar.submissions(SLV_CIK)
    frames = []
    for r in subs[subs["form"] == "10-K"].itertuples():
        path = edgar.fetch_document(
            SLV_CIK, r.accessionNumber, r.primaryDocument, "us_iss_ishares/slv_10k", "US:SLV"
        )
        d = parse_10k_ounces(html_text(path.read_bytes()), pd.Timestamp(r.reportDate))
        d["filed_utc"] = r.acceptance_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
        d["source_url"] = ARCHIVE.format(
            cik=SLV_CIK, acc_nodash=r.accessionNumber.replace("-", ""), doc=r.primaryDocument
        )
        frames.append(d)
    out = pd.concat(frames, ignore_index=True)
    out["split_divisor"] = np.where(out["date"] < SPLIT_DATE, SPLIT_RATIO, 1.0)
    out["ounces_per_share"] = (out["ounces_reported"] / out["split_divisor"]).round(7)
    out["ounces_reported"] = out["ounces_reported"].round(7)
    out["shares"] = out["shares"].astype("int64")
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    cols = [
        "date", "measure", "shares", "ounces_reported", "split_divisor", "ounces_per_share", "filed_utc",
        "source_url",
    ]  # fmt: skip
    out = out[cols].sort_values(["date", "measure"]).reset_index(drop=True)
    out.to_csv(settings.root / "reference" / "slv_ounces.csv", index=False, lineterminator="\n")
    return load_ounces(settings)


def load_ounces(settings: Settings | None = None) -> pd.DataFrame | None:
    p = (settings or get_settings()).root / "reference" / "slv_ounces.csv"
    return pd.read_csv(p, parse_dates=["date"]) if p.exists() else None


def _years(dates) -> np.ndarray:
    return (pd.DatetimeIndex(dates) - EPOCH).days.to_numpy() / 365.25


def fit_decay(table: pd.DataFrame, fit_end: pd.Timestamp = FIT_END) -> tuple[float, float]:
    """(a, b) of ln(ounces per share) = a + b x years since inception."""
    d = table[(table["measure"] == "redemption_month") & (table["date"] <= fit_end)]
    b, a = np.polyfit(_years(d["date"]), np.log(d["ounces_per_share"]), 1)
    return float(a), float(b)


def ounces_per_share(dates, params: tuple[float, float]) -> np.ndarray:
    a, b = params
    return np.exp(a + b * _years(dates))


def calibration(table: pd.DataFrame, params: tuple[float, float]) -> pd.DataFrame:
    """Each filing value against the fitted path, in bps (filing / fit - 1)."""
    out = table[["date", "measure", "ounces_per_share"]].copy()
    out["fit"] = ounces_per_share(out["date"], params)
    out["err_bps"] = (out["ounces_per_share"] / out["fit"] - 1) * 1e4
    return out
