"""Prices of this minute from NSE's own web page (D-085). The page is opened first, as a browser does; then one call returns the
last price of every ETF, and one call per fund the live fund value (iNAV), bid and ask. Used for a few funds a day, seconds apart."""

from __future__ import annotations

import pandas as pd

from esw.config import Settings
from esw.ingest.http import PoliteSession

HOME = "https://www.nseindia.com"
PAGE = f"{HOME}/market-data/exchange-traded-funds-etf"
FUND = f"{HOME}/api/NextApi/apiClient/GetQuoteApi?functionName=getSymbolData&marketType=N&series=EQ&symbol="
MOST = 8  # funds asked one by one in a run


def _number(v) -> float:
    x = pd.to_numeric(str(v).replace(",", ""), errors="coerce")
    return float(x) if pd.notna(x) and x > 0 else float("nan")


def parse_all(j: dict) -> pd.DataFrame:
    rows = [{"symbol": x["symbol"], "last": _number(x.get("ltP")), "value": _number(x.get("trdVal")), "nav_before": _number(x.get("nav"))} for x in j["data"]]  # fmt: skip
    at = pd.to_datetime(j["timestamp"], format="%d-%b-%Y %H:%M:%S")
    return pd.DataFrame(rows).assign(at=at)


def parse_fund(j: dict) -> dict:
    r = j["equityResponse"][0]
    b, p = r["orderBook"], r["priceInfo"]
    return {"inav": _number(p.get("inav")), "bid": _number(b.get("buyPrice1")), "ask": _number(b.get("sellPrice1")), "last": _number(b.get("lastPrice")),
            "units": _number(r.get("tradeInfo", {}).get("issuedSize"))}  # fmt: skip


class NsePage:
    def __init__(self, settings: Settings | None = None):
        self.http = PoliteSession(settings, browser=True, timeout=15)
        self.http.get(PAGE, max_retries=1).raise_for_status()
        self.http.session.headers.update({"Referer": PAGE, "Accept": "*/*"})
        self.asked = 0

    def all_funds(self) -> pd.DataFrame:
        r = self.http.get(f"{HOME}/api/etf", max_retries=1)
        r.raise_for_status()
        return parse_all(r.json())

    def fund(self, symbol: str) -> dict:
        if self.asked >= MOST:
            return {}
        self.asked += 1
        r = self.http.get(FUND + symbol, max_retries=1)
        r.raise_for_status()
        return parse_fund(r.json())
