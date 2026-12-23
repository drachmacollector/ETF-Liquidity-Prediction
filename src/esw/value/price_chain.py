"""G4, the price chain: why did gold or silver move differently in India than in the world? Any two dates, any fund.

Built on `esw.waterfall.core.attribute` (exact in logs). For people the six links are shown as what each did to Rs 100, one after
the other from the world price to the exchange. The first is the world's own return, and all six add up to the ETF's return."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.waterfall.core import attribute

NAMES = {
    "global_price": "World price\nin dollars", "rupee": "Rupee against\nthe dollar", "duty": "Import duty",
    "domestic_premium": "Price in India\nagainst import cost", "nav_vs_spot": "NAV against\nmetal in India", "etf_premium": "ETF price\nagainst NAV",
}  # fmt: skip
NEED = ["close", "nav", "g_usd", "fx", "duty_total_pct", "parity_inr", "domestic_spot_inr"]


def load(settings: Settings, fund: str) -> pd.DataFrame:
    inst = pd.read_parquet(settings.path("curated") / "instrument.parquet")
    i = inst.loc[inst["ticker"].eq(fund), "instrument_id"].iloc[0]
    d = pd.read_parquet(
        settings.path("derived") / "waterfall" / "waterfall_daily.parquet",
        filters=[("instrument_id", "==", i)],
    )
    return d.dropna(subset=NEED).sort_values("date", ignore_index=True)


def between(d: pd.DataFrame, start, end) -> dict:
    """The chain between the last complete days on or before `start` and `end`. `points`: what each link did to Rs 100, taken in
    the order of the chain from the world to the exchange, so the first is the world's own return and all add up to `etf`."""
    a, b = (d.loc[d["date"] <= pd.Timestamp(t), "date"].max() for t in (start, end))
    r = attribute(d, a, b)
    value, points = 100.0, {}
    for n in NAMES:
        after = value * float(np.exp(r["parts_log_pct"][n] / 100))
        points[n], value = after - value, after
    return {"from": a, "to": b, "world": r["global_change_pct"], "etf": r["etf_change_pct"], "points": points}


def table(d: pd.DataFrame, periods) -> pd.DataFrame:
    rows = []
    for a, b in periods:
        c = between(d, a, b)
        rows.append({"from": c["from"].date(), "to": c["to"].date(), "world %": c["world"], "ETF %": c["etf"], **{NAMES[n].replace("\n", " "): v for n, v in c["points"].items()}})  # fmt: skip
    return pd.DataFrame(rows)


def picture(c: dict, title: str, path: Path) -> None:
    """Steps from the world price to the ETF price."""
    from esw.plotting import DOWN, INK, MUTED, NEUTRAL, UP, pyplot, save

    plt = pyplot()
    v = np.array([c["points"][n] for n in NAMES])
    start = np.r_[0, np.cumsum(v)[:-1]]
    top, low = np.maximum(start, start + v), np.minimum(start, start + v)
    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    ax.bar(range(6), v, bottom=start, width=0.6, color=[UP if x > 0 else DOWN for x in v])
    ax.bar(6, v.sum(), width=0.6, color=NEUTRAL)
    for i, x in enumerate(v[:-1]):  # thin line from step to step
        ax.plot([i + 0.3, i + 0.7], [start[i] + x] * 2, color=MUTED, lw=0.8)
    pad = 0.03 * (max(top.max(), 0) - min(low.min(), 0))
    for i, x in enumerate(v):
        ax.text(i, top[i] + pad, f"{x:+.1f}", ha="center", color=INK)
    ax.text(6, max(v.sum(), 0) + pad, f"{v.sum():+.1f}%", ha="center", color=INK, weight="bold")
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.set_ylim(min(low.min(), 0) - 2 * pad, max(top.max(), 0) + 5 * pad)
    ax.set_xticks(range(7), [*NAMES.values(), "ETF price"])
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("Points of the ETF's return")
    ax.set_title(title)
    save(fig, path)
