"""The split of USO, BNO and UNG up to the last US trading day, for the dashboard: `data/desk/oilgas_split.parquet`.

Up to 16 November 2026 the rows of `data/derived/oilgas/split_daily.parquet`, unchanged. After it the same code on the live store: NAV and
closing price are refreshed every evening, the quoted prices come from the downloads of the oil and gas log (`esw.oilgas.live`, the last
60 days each morning), because the store's own series ends in November. Nothing is downloaded here."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

from esw.config import Settings, get_settings
from esw.oilgas import curve as C
from esw.oilgas import split
from esw.oilgas.live import FRONT, NY

FILE = Path("data") / "desk" / "oilgas_split.parquet"


def settled(asked: pd.Timestamp, day: pd.Timestamp) -> bool:
    """Was the settlement of `day` out for sure (6:00 PM New York) when the prices were asked for?"""
    return asked >= (day + pd.Timedelta(hours=18)).tz_localize(NY)


def quotes(settings: Settings, root: str) -> pd.Series:
    """Settlements of the near contract from all saved downloads; the newest download of a day wins."""
    out: dict[pd.Timestamp, float] = {}
    for f in sorted((settings.path("raw") / "mkt_yf" / "oilgas_live").glob(f"*/{FRONT[root].replace('=', '_')}.csv")):  # fmt: skip
        asked = pd.to_datetime(f.parent.name, format="%Y-%m-%d_%H%M%S").tz_localize("Asia/Kolkata")
        x = pd.read_csv(f, index_col=0)
        for t, v in zip(pd.to_datetime([str(i)[:10] for i in x.index]), x["Close"], strict=True):
            if settled(asked, t) and v > 0:
                out[t] = float(v)
    return pd.Series(out, dtype=float).sort_index()


def build(settings: Settings | None = None, live: Settings | None = None) -> pd.DataFrame:
    from esw.monitors.live import live_settings

    s = settings or get_settings()
    live = live or live_settings(s)
    old = pd.read_parquet(s.path("derived") / "oilgas" / "split_daily.parquet")
    end = old["date"].max()
    parts = [old]
    for fund, root in C.ROOT.items():
        q = quotes(s, root)
        if q.empty or q.index.max() <= end or end not in q.index:  # the first new day needs the last old one
            continue
        x = split.daily(live, fund, q.index.max(), q)
        x = x[x.index > end].rename_axis("date").reset_index().assign(fund=fund)
        parts.append(x)
    return pd.concat(parts, ignore_index=True).sort_values(["fund", "date"], ignore_index=True)


def write(settings: Settings | None = None) -> Path:
    s = settings or get_settings()
    p = s.root / FILE
    p.parent.mkdir(parents=True, exist_ok=True)
    build(s).to_parquet(p.with_name("new_oilgas_split.parquet"), index=False)
    os.replace(p.with_name("new_oilgas_split.parquet"), p)
    return p


def load(settings: Settings | None = None) -> pd.DataFrame:
    """The file of the last run; without it the research table."""
    s = settings or get_settings()
    p = s.root / FILE
    return pd.read_parquet(p if p.exists() else s.path("derived") / "oilgas" / "split_daily.parquet")


if __name__ == "__main__":
    print(write())
