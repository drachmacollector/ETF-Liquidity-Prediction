"""P12 T12.4: build `reference/expiry_calendar.csv` from published expiry rules.

US contracts (NYMEX CL and NG, COMEX GC and SI) follow the exchange termination rules on a US business-day
calendar: the regular NYSE holidays from `exchange_calendars`, without its one-off closures (Hurricane Sandy,
days of mourning), because the energy and metals markets stayed open electronically on those days. The rules are
quoted in CFTC and Federal Register documents (`SOURCES`), so these rows are `verified = y`.

* CL: third business day before the 25th of the month before the contract month; if the 25th is not a business
  day, third business day before the last business day preceding the 25th.
* NG: third business day before the first calendar day of the contract month.
* GC, SI: third last business day of the contract month.

MCX GOLD and SILVER (`in_expiry`) follow the contract specification: the 5th of the contract month, or the
preceding working day if the 5th is a holiday. The working-day calendar is the project's preliminary India
calendar (NSE/BSE holidays), which is only a proxy for the MCX calendar, so generated rows are `verified = n`.
Dates printed in an MCX circular that was read (`MCX_SOURCED`) or in the exchange's daily files
(`reference/mcx_printed_expiries.csv`) replace the rule and are `verified = y`.
MCX held Saturday sessions in metals until September 2013, so earlier Saturdays count as working days.

Regenerate with `python -m esw.reference.expiry` (add `--check` to compare with the file without writing).
"""

from __future__ import annotations

import argparse
from functools import lru_cache
from pathlib import Path

import exchange_calendars as xc
import pandas as pd
from pandas.tseries.offsets import CustomBusinessDay

from esw.reference.calendars import india_calendar
from esw.reference.loaders import table_path

US_FIRST, US_LAST = "2005-01", "2027-12"
IN_FIRST, IN_LAST = "2007-01", "2027-12"
IN_CALENDAR_END = pd.Timestamp("2026-12-31")  # last year with recorded Indian holidays
MCX_LAST_SATURDAY = pd.Timestamp("2013-09-18")  # date of the report that FMC ended Saturday metals trading

COLUMNS = [
    "exchange",
    "symbol",
    "contract_month",
    "expiry_date",
    "delivery_start",
    "delivery_end",
    "verified",
    "source_url",
    "notes",
]
US_SYMBOLS = {"CL": "NYMEX", "NG": "NYMEX", "GC": "COMEX", "SI": "COMEX"}
MAIN_MONTHS = {"GC": (2, 4, 6, 8, 10, 12), "SI": (3, 5, 7, 9, 12)}  # the liquid months; the rest are serial
BHAVCOPY_URL = "https://www.samco.in/bhavcopy-nse-bse-mcx"
MCX_MONTHS = {"GOLD": (2, 4, 6, 8, 10, 12), "SILVER": (3, 5, 7, 9, 12)}
# First contract month whose staggered tender period is 3 trading days instead of 5 (MCX/TRD/383/2025)
MCX_TENDER_3D_FROM = {"GOLD": "2026-08", "SILVER": "2026-09"}

_CFTC = "https://www.cftc.gov/sites/default/files/stellent/groups/public/@rulesandproducts/documents/ifdocs"
_MIRROR = "https://www.steelcitynettrade.com/Circulars"
SOURCES = {
    "CL": "https://www.cftc.gov/media/5296/InterimStaffReportNYMEX_WTICrudeOil/download",
    "NG": "https://www.govinfo.gov/content/pkg/CFR-2012-title17-vol1/pdf/CFR-2012-title17-vol1-part20-appA.pdf",
    "GC": f"{_CFTC}/rul092410xcomex001.pdf",
    "SI": f"{_CFTC}/rul053113nymexandcomex001.pdf",
    "GOLD": "https://www.ventura1.com/Commodity/Circular/636804709689323595_circular-526-2018.pdf",
    "SILVER": f"{_MIRROR}/Commencement%20of%20Silver%20Options%20Contract%20with%20Silver%2030%20Kilograms.pdf",
}
_GOLD_AUG26 = f"{_MIRROR}/Revised%20details%20of%20Gold%20and%20Gold%20Mini%20Options%20Contracts.pdf"
_GOLD_OCT26 = (
    "https://www.smifs.com/files/downloads/638953914147961225_Futures%20and%20Options%20Contract%20Launch"
    "%20Calendar%20for%20the%20month%20of%20October%202025.pdf"
)
# (symbol, contract month) -> (expiry, broker-hosted copy of the MCX circular, circular number)
MCX_SOURCED: dict[tuple[str, str], tuple[str, str, str]] = {
    ("SILVER", "2018-07"): ("2018-07-05", SOURCES["SILVER"], "MCX/TRD/185/2018"),
    ("SILVER", "2018-09"): ("2018-09-05", SOURCES["SILVER"], "MCX/TRD/185/2018"),
    ("SILVER", "2018-12"): ("2018-12-05", SOURCES["SILVER"], "MCX/TRD/185/2018"),
    ("SILVER", "2019-03"): ("2019-03-05", SOURCES["SILVER"], "MCX/TRD/185/2018"),
    ("SILVER", "2019-05"): ("2019-05-03", SOURCES["SILVER"], "MCX/TRD/185/2018"),
    ("GOLD", "2026-08"): ("2026-08-05", _GOLD_AUG26, "MCX/TRD/387/2025"),
    ("GOLD", "2026-10"): ("2026-10-05", _GOLD_OCT26, "MCX/TRD/502/2025"),
}


@lru_cache(maxsize=1)
def us_business_day() -> CustomBusinessDay:
    """US exchange business day: regular NYSE holidays only (see the module docstring)."""
    regular = xc.get_calendar("XNYS").regular_holidays
    return CustomBusinessDay(holidays=list(regular.holidays("2004-01-01", "2028-12-31")))


def us_expiry(symbol: str, contract_month: str) -> pd.Timestamp:
    """Last trading day of a NYMEX/COMEX contract, e.g. `us_expiry("CL", "2020-05")` = 2020-04-21."""
    bd = us_business_day()
    first = pd.Period(contract_month, "M").start_time.normalize()
    if symbol == "CL":
        anchor = bd.rollback(first - pd.DateOffset(months=1) + pd.Timedelta(days=24))
        return anchor - 3 * bd
    if symbol == "NG":
        return first - 3 * bd
    if symbol in ("GC", "SI"):
        return first + pd.DateOffset(months=1) - 3 * bd
    raise KeyError(f"no expiry rule for {symbol!r}")


def us_rows(first: str = US_FIRST, last: str = US_LAST) -> list[dict]:
    bd, out = us_business_day(), []
    for symbol, exchange in US_SYMBOLS.items():
        for m in pd.period_range(first, last, freq="M"):
            start, end = m.start_time.normalize(), m.end_time.normalize()
            note = ""
            if symbol in MAIN_MONTHS:  # metals: business days of the month; energy: the calendar month
                start, end = bd.rollforward(start), bd.rollback(end)
                note = "main month" if m.month in MAIN_MONTHS[symbol] else "serial month"
            out.append(
                {
                    "exchange": exchange,
                    "symbol": symbol,
                    "contract_month": str(m),
                    "expiry_date": us_expiry(symbol, str(m)),
                    "delivery_start": start,
                    "delivery_end": end,
                    "verified": "y",
                    "source_url": SOURCES[symbol],
                    "notes": note,
                }
            )
    return out


def mcx_working_days(reference_dir: Path) -> pd.DatetimeIndex:
    """Proxy for MCX trading days, without special sessions, which the MCX tender rules exclude."""
    cal = india_calendar(reference_dir, IN_CALENDAR_END)
    regular = cal.loc[cal["is_trading"] & (cal["session_type"] != "special"), "date"]
    closed = set(cal.loc[~cal["is_trading"], "date"])
    # A weekday special session (Muhurat) is a holiday; Saturdays were half-day sessions until Sept 2013.
    saturdays = pd.date_range(cal["date"].min(), MCX_LAST_SATURDAY, freq="W-SAT")
    saturdays = [d for d in saturdays if d in closed]
    future = pd.bdate_range(IN_CALENDAR_END + pd.Timedelta(days=1), "2028-01-31")
    return pd.DatetimeIndex(sorted(set(regular) | set(saturdays) | set(future)))


def in_expiry(contract_month: str, days: pd.DatetimeIndex) -> pd.Timestamp:
    """The 5th of the contract month, or the preceding working day."""
    fifth = pd.Period(contract_month, "M").start_time.normalize() + pd.Timedelta(days=4)
    return days[days.searchsorted(fifth, side="right") - 1]


def in_rows(reference_dir: Path, first: str = IN_FIRST, last: str = IN_LAST) -> list[dict]:
    days, out = mcx_working_days(reference_dir), []
    p = pd.read_csv(reference_dir / "mcx_printed_expiries.csv", dtype=str)
    printed = {(r.symbol, r.contract_month): r.expiry_date for r in p.itertuples(index=False)}
    for symbol, months in MCX_MONTHS.items():
        for m in pd.period_range(first, last, freq="M"):
            if m.month not in months:
                continue
            key = (symbol, str(m))
            fifth = m.start_time.normalize() + pd.Timedelta(days=4)
            expiry, notes = in_expiry(str(m), days), []
            verified, url = "n", SOURCES[symbol]
            if key in MCX_SOURCED:
                date, url, circular = MCX_SOURCED[key]
                expiry, verified = pd.Timestamp(date), "y"
                notes.append(f"expiry printed in {circular}; delivery window by rule")
            elif key in printed:
                expiry, verified, url = pd.Timestamp(printed[key]), "y", BHAVCOPY_URL
                notes.append("expiry printed in the exchange's daily file (D-046); delivery window by rule")
            elif m.start_time > IN_CALENDAR_END:
                notes.append("by rule; 2027 holidays not loaded")
            elif fifth.weekday() == 5 and fifth in days:
                notes.append("by rule; 5th is a Saturday when MCX still held Saturday sessions")
            elif fifth.weekday() < 5 and fifth not in days:
                notes.append("by rule; 5th is an NSE/BSE holiday but MCX may have held an evening session")
            else:
                notes.append("by rule")
            tender = 3 if str(m) >= MCX_TENDER_3D_FROM[symbol] else 5
            i = days.searchsorted(expiry)  # an evening-session expiry may not be an NSE working day
            out.append(
                {
                    "exchange": "MCX",
                    "symbol": symbol,
                    "contract_month": str(m),
                    "expiry_date": expiry,
                    "delivery_start": days[i - tender + 1],
                    "delivery_end": days[i + 1],
                    "verified": verified,
                    "source_url": url,
                    "notes": "; ".join(notes),
                }
            )
    return out


def build_expiry_calendar(reference_dir: Path) -> pd.DataFrame:
    """The whole table as strings, ready to be written or compared with the CSV."""
    df = pd.DataFrame(us_rows() + in_rows(reference_dir), columns=COLUMNS)
    for c in ("expiry_date", "delivery_start", "delivery_end"):
        df[c] = pd.to_datetime(df[c]).dt.strftime("%Y-%m-%d")
    return df.sort_values(["exchange", "symbol", "contract_month"], ignore_index=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build reference/expiry_calendar.csv")
    ap.add_argument("--check", action="store_true", help="compare with the CSV instead of writing it")
    args = ap.parse_args(argv)
    path = table_path("expiry_calendar")
    df = build_expiry_calendar(path.parent)
    if args.check:
        same = df.equals(pd.read_csv(path, dtype=str, keep_default_na=False))
        print("expiry calendar matches the rules" if same else "expiry calendar differs from the rules")
        return 0 if same else 1
    df.to_csv(path, index=False, encoding="utf-8", lineterminator="\n")
    print(f"wrote {len(df)} rows to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
