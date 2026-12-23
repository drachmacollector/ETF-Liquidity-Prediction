"""P18: where in the price chain does the gap sit? One text per Indian gold or silver ETF and day, from the waterfall of P13.

Levels (bps) come from `waterfall_daily`; the moves over five trading days split the change of the ETF price into world
price, rupee, duty, Indian premium, NAV and ETF premium. The parts add up exactly.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.explain.reasons import templates

LINKS = ["world", "rupee", "duty", "india", "nav", "etf"]
WEEK = 5
LEVELS = ["wf_parity_to_spot", "wf_spot_to_nav", "wf_nav_to_price", "wf_total"]
NEED = ["close", "nav", "g_usd", "fx", "duty_total_pct", "parity_inr", "domestic_spot_inr"]


def week_parts(w: pd.DataFrame, days: int = WEEK) -> pd.DataFrame:
    """Percent moves (log) over `days` rows of each fund, one column per link and `price`."""
    w = w.sort_values(["instrument_id", "date"])
    x = w[NEED].astype(float)
    logs = pd.DataFrame(
        {"world": np.log(x["g_usd"]), "rupee": np.log(x["fx"]), "duty": np.log1p(x["duty_total_pct"] / 100),
         "india": np.log(x["domestic_spot_inr"] / x["parity_inr"]), "nav": np.log(x["nav"] / x["domestic_spot_inr"]),
         "etf": np.log(x["close"] / x["nav"]), "price": np.log(x["close"])}
    )  # fmt: skip
    return 100 * logs.groupby(w["instrument_id"]).diff(days).reindex(w.index)


def _against(bps: float, tail: str = "") -> str:
    if abs(bps) < 5:
        return f"level with{tail}"
    return f"{abs(bps) / 100:.1f}% {'above' if bps > 0 else 'below'}{tail}"


def _signed(x: float) -> str:
    return "0.0%" if abs(x) < 0.05 else f"{x:+.1f}%"


def tell(r, fund: str) -> str:
    """The text of one row (namedtuple with waterfall levels and `m_<link>` moves)."""
    t = templates()["waterfall"]
    low = "gold" if r.group == "IN_GOLD" else "silver"
    out = t["level"].format(
        fund=fund, date=f"{r.date:%d %b %Y}", metal=low.capitalize(), metal_low=low, spot=_against(r.wf_parity_to_spot),
        nav=_against(r.wf_spot_to_nav), etf=_against(r.wf_nav_to_price), total=_against(r.wf_total),
    )  # fmt: skip
    if np.isfinite(r.wf_spot_to_future):
        out += " " + t["future"].format(future=_against(r.wf_spot_to_future), metal_low=low)
    moves = [getattr(r, f"m_{k}") for k in LINKS]
    if np.isfinite(moves).all() and np.isfinite(r.m_price):
        names = [t["links"][k].format(metal_low=low) for k in LINKS]
        show = [(n, m) for n, m in zip(names, moves, strict=True) if abs(m) >= 0.05]
        if show:
            moved = (
                "did not change"
                if abs(r.m_price) < 0.05
                else f"{'rose' if r.m_price > 0 else 'fell'} {abs(r.m_price):.1f}%"
            )
            big = max(show, key=lambda q: abs(q[1]))[0]
            out += " " + t["week"].format(
                moved=moved, parts=", ".join(f"{n} {_signed(m)}" for n, m in show), largest=big
            )
    return out


def narratives(w: pd.DataFrame, names: pd.Series) -> pd.DataFrame:
    """Every fund and day with a complete waterfall -> `instrument_id`, `date`, `text`, `largest`."""
    w = w.sort_values(["instrument_id", "date"], ignore_index=True)
    w = w.join(week_parts(w).add_prefix("m_"))
    d = w[w["wf_null_reason"].fillna("").eq("") & w[LEVELS].notna().all(axis=1)]
    text = [tell(r, names.get(r.instrument_id, r.instrument_id)) for r in d.itertuples(index=False)]
    return d[
        [
            "instrument_id",
            "date",
            "group",
            *LEVELS,
            "wf_spot_to_future",
            *[f"m_{k}" for k in [*LINKS, "price"]],
        ]
    ].assign(text=text)
