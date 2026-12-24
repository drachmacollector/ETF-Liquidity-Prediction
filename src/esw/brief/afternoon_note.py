"""The new block of the evening brief (P27): what the afternoon said and what became of it by the evening. Older evenings have no block, so
their brief stays as it was. Only lines and prices up to the evening shown are read."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.afternoon.live import FIRST_DAY, read_log
from esw.brief.now import number
from esw.config import Settings, get_settings

RESULTS = "afternoon_results.csv"
SHOW = 2  # dear funds told one by one, Mirae first as in the log; the brief stays on one page


def _clock(row: pd.Series) -> str:
    t = pd.to_datetime(row["written_at"], format="%Y-%m-%d %I:%M:%S %p", errors="coerce")
    return "In the afternoon" if pd.isna(t) else "At " + f"{t:%I:%M %p}".lstrip("0")


def _off(bps: float) -> str:
    if not np.isfinite(bps):
        return "had no new NAV"
    return "stood at its usual premium" if abs(bps) < 10 else f"stood {abs(bps) / 100:.1f}% {'above' if bps > 0 else 'below'} its usual premium"  # fmt: skip


def said(rows: pd.DataFrame, funds: pd.DataFrame) -> list[str]:
    """`rows`: the lines of one afternoon. `funds`: the evening's table of gold and silver funds."""
    out, when = [], _clock(rows.iloc[0])
    late = "" if rows["in_time"].astype(str).eq("True").all() else " (written after 2:45 PM, does not count)"
    quiet = rows.loc[rows["kind"].eq("nothing dear"), "metal"].tolist()
    if quiet:
        f = funds[funds["metal"].isin(quiet)]
        calls = f[f["call"].astype(bool)].groupby("metal").size()
        # a metal without a new NAV tonight cannot be judged at the close
        known = [m for m in quiet if f.loc[f["metal"].eq(m), "gap_bps"].notna().any()]
        text = f"{when} no {' and no '.join(f'{m} ETF' for m in quiet)} was dear against the others{late}."
        high = [m for m in known if calls.get(m, 0)]
        if high:
            text += " At the close " + " and ".join(f"{calls[m]} {m} ETF{'' if calls[m] == 1 else 's'}" for m in high) + f" stood unusually far above {'its' if calls[high].sum() == 1 else 'their'} own usual premium, see above."  # fmt: skip
        if low := [m for m in known if m not in high]:
            text += f" At the close no {' and no '.join(f'{m} ETF' for m in low)} stood unusually far above its own usual premium{'' if high else ' either'}."  # fmt: skip
        out.append(text)
    gap = funds.set_index("fund")["gap_bps"] if len(funds) else pd.Series(dtype=float)
    dear = rows[rows["kind"].eq("dear")]
    for _, r in dear.head(SHOW).iterrows():
        text = f"{when} {r['fund']} was {number(r['dearer_pct']):.1f}% dearer than usual against the other {r['metal']} ETFs{late}"  # fmt: skip
        text += (f"; buy candidate instead: {r['other']}." if r["metal"] == "gold" else f"; less dear: {r['other']} (information only, not proven in silver).") if r["other"] else "; no other fund was clearly less dear."  # fmt: skip
        text += f" At the close {r['fund']} {_off(float(gap.get(r['fund'], np.nan)))}"
        text += f", {r['other']} {_off(float(gap.get(r['other'], np.nan)))}." if r["other"] else "."
        out.append(text)
    if len(dear) > SHOW:
        out.append(f"{len(dear) - SHOW} more dear in the afternoon: {', '.join(dear['fund'].iloc[SHOW:])}.")
    for m in rows.loc[rows["kind"].eq("not possible"), "metal"]:
        out.append(f"{when} no answer was possible for {m}.")
    return out


def values(rows: pd.DataFrame, funds: pd.DataFrame) -> str:
    """NSE's live fund value of Mirae's two funds against the NAV of the evening."""
    nav, parts = funds.set_index("fund")["nav"] if len(funds) else pd.Series(dtype=float), []
    for _, r in rows.drop_duplicates("metal").iterrows():
        v, n = number(r["mirae_inav"]), float(nav.get(r["mirae_fund"], np.nan))
        if v > 0 and np.isfinite(n):
            d = round(100 * (v / n - 1), 1) + 0.0
            parts.append(f"{r['mirae_fund']} Rs {v:.2f}, NAV tonight Rs {n:.2f}{'' if d == 0 else f', {abs(d):.1f}% ' + ('lower' if d > 0 else 'higher')}")  # fmt: skip
    return (
        "Fund value shown live by NSE at that hour: "
        + "; ".join(parts)
        + ". The metal moves until the hour of the NAV."
        if parts
        else ""
    )


def finished(settings: Settings, day: pd.Timestamp) -> str:
    """Signals whose 20 trading days are over, as known on the evening shown."""
    p = settings.path("reports") / "forward" / RESULTS
    if not p.exists():
        return ""
    x = pd.read_csv(p, parse_dates=["date", "until"])
    x = x[x["in_time"].astype(str).eq("True") & x["gain"].notna() & x["until"].lt(day)]
    if x.empty:
        return ""
    e = x.groupby("event")["gain"].mean()
    return f"Afternoon signals finished so far: {len(e)} episode{'' if len(e) == 1 else 's'}, the other fund did better in {int((e > 0).sum())}, on average {'-' if e.mean() < 0 else '+'}Rs {abs(10 * e.mean()):,.0f} on Rs 1 lakh after costs."  # fmt: skip


def note(day: pd.Timestamp, funds: pd.DataFrame, settings: Settings | None = None, log: pd.DataFrame | None = None) -> list[str]:  # fmt: skip
    """Sentences of the block; empty before the first live afternoon. `funds`: gold and silver rows of `evening.fund_rows`."""
    s = settings or get_settings()
    day = pd.Timestamp(day)
    if day < FIRST_DAY:
        return []
    x = read_log(s) if log is None else log
    rows = x[x["date"].eq(str(day.date()))]
    if rows.empty:
        return ["No signal was written this afternoon."] + [t for t in (finished(s, day),) if t]
    return [t for t in (*said(rows, funds), values(rows, funds), finished(s, day)) if t]
