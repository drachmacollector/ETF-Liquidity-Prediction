"""The state of this minute for the first page of the dashboard: the last afternoon signal, the age of its prices, and whether anybody can still
act on it. Reads `outputs/forward_log/afternoon.csv`, computes no signal and downloads nothing."""

from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from esw.afternoon.live import FIRST_DAY, MIRAE

IST = ZoneInfo("Asia/Kolkata")
RUN, LIMIT, CLOSE = dt.time(14, 32), dt.time(14, 45), dt.time(15, 30)


def clock_now() -> dt.datetime:
    """India time without a zone, like the logs."""
    return dt.datetime.now(IST).replace(tzinfo=None)


def number(x) -> float:
    return float(pd.to_numeric(x, errors="coerce"))


def price_time(row: pd.Series) -> pd.Timestamp | None:
    """The hour of the prices of a line ("2:15 PM" of its day)."""
    t = pd.to_datetime(f"{row['date']} {row['price_at']}", format="%Y-%m-%d %I:%M %p", errors="coerce") if row["price_at"] else pd.NaT  # fmt: skip
    return None if pd.isna(t) else t


def age(minutes: int) -> str:
    """ "125 minutes old (2 hours 5 minutes)"."""
    if minutes < 0:
        return "of a later hour than this computer's clock"
    d, rest = divmod(minutes, 1440)
    h, m = divmod(rest, 60)
    n = lambda k, w: f"{k} {w}{'' if k == 1 else 's'}"  # noqa: E731
    long = " ".join(n(k, w) for k, w in ((d, "day"), (h, "hour"), (m, "minute")) if k)
    return f"{minutes:,} minute{'' if minutes == 1 else 's'} old" + (f" ({long})" if minutes >= 60 else "")


def next_day(days: pd.DatetimeIndex, after: pd.Timestamp) -> pd.Timestamp | None:
    x = days[days > after]
    return x[0] if len(x) else None


def state(log: pd.DataFrame, days: pd.DatetimeIndex, now: dt.datetime) -> dict:
    """`rows`: lines of the last afternoon in the log. `kind`: "act" (today's signal, NSE still open), "closed" (today's, too late to act),
    "waiting" (comes later today), "due" (being written), "missed", "no trading". `say`: one sentence for the reader."""
    today, clock = pd.Timestamp(now.date()), now.time()
    trading = today in days and today >= FIRST_DAY
    rows = log[log["date"].eq(log["date"].max())] if len(log) else log
    mine = len(rows) > 0 and rows["date"].iloc[0] == str(today.date())
    late = mine and not rows["in_time"].astype(str).eq("True").all()
    nxt = next_day(days, today)
    coming = f" The next one comes on {nxt:%A}, {nxt.day} {nxt:%B}, at 2:32 PM." if nxt is not None else ""
    if not trading:
        kind, say = "no trading", "NSE is closed today." + coming
    elif mine and rows["kind"].eq("not possible").all():
        kind, say = "missed", "Today no answer was possible." + coming
    elif mine and clock < CLOSE:
        kind, say = "act", "Today's signal. NSE trades until 3:30 PM." + (" It was written after 2:45 PM and does not count in the record." if late else "")  # fmt: skip
    elif mine:
        kind, say = "closed", "Today's signal. NSE is closed since 3:30 PM, so nobody can act on these prices any more." + coming  # fmt: skip
    elif clock < RUN:
        kind, say = "waiting", "Today's signal comes at 2:32 PM."
    elif clock < LIMIT:
        kind, say = "due", "Today's signal is being written. It must be here by 2:45 PM."
    else:
        kind, say = "missed", "No signal was written today: the afternoon counts as missed." + coming
    t = next((x for _, r in rows.iterrows() if (x := price_time(r)) is not None), None)
    return {"kind": kind, "say": say, "rows": rows, "today": mine, "price_time": t, "minutes": None if t is None else int((now - t).total_seconds() // 60)}  # fmt: skip


def headline(s: dict) -> str:
    """The lead of the page."""
    r = s["rows"]
    if not len(r):
        return "No afternoon signal yet."
    if s["kind"] == "missed" and not s["today"]:
        return "No signal today: this afternoon was missed."
    day = pd.Timestamp(r["date"].iloc[0])
    when = "This afternoon" if s["today"] else f"On the afternoon of {day.day} {day:%B %Y}"
    dear = r[r["kind"].eq("dear")]
    if len(dear):
        names = ", ".join(f"{x['fund']} {number(x['dearer_pct']):.1f}%" for _, x in dear.iterrows())
        none = r.loc[r["kind"].eq("not possible"), "metal"].tolist()
        return f"{when} {len(dear)} ETF{' was' if len(dear) == 1 else 's were'} dear against the others: {names}." + (f" No answer was possible for {none[0]}." if none else "")  # fmt: skip
    if r["kind"].eq("not possible").all():
        return f"{when} no answer was possible."
    known, gone = (r.loc[r["kind"].eq(k), "metal"].tolist() for k in ("nothing dear", "not possible"))
    return f"{when} no {' or '.join(known)} ETF was dear against the others." + (f" No answer was possible for {gone[0]}." if gone else "")  # fmt: skip


def own(row: pd.Series) -> dict:
    """Mirae's fund of one metal in the last line: price on NSE, live fund value, distance from the other funds."""
    p, v, d = number(row["mirae_price_nse"]), number(row["mirae_inav"]), number(row["mirae_dearer_pct"])
    e, y = number(row["mirae_value_est"]), number(row["mirae_price"])
    word = "no comparison possible" if not np.isfinite(d) else "as usual against the others" if abs(d) < 0.05 else f"{abs(d):.1f}% {'dearer' if d > 0 else 'less dear'} than usual against the others"  # fmt: skip
    return {"fund": row["mirae_fund"] or MIRAE[row["metal"]], "word": word, "price": p, "value": v, "off": 100 * (p / v - 1) if p > 0 and v > 0 else np.nan, "estimate": e, "price_yahoo": y}  # fmt: skip


def value_check(log: pd.DataFrame, funds: pd.DataFrame) -> pd.DataFrame:
    """NSE's live fund value of about 2:32 PM, and our own estimate for 2:15 PM, against the NAV of the same day: one row per afternoon and
    Mirae fund. Part of the difference is the metal's own move until the hour of the NAV. `nav` is missing until the evening."""
    x = log[log["mirae_fund"].astype(str).ne("")].drop_duplicates(["date", "metal"])
    nav = funds.loc[funds["nav"].notna()].set_index(["fund", "date"])["nav"]
    rows = []
    for _, r in x.iterrows():
        v, e, n = number(r["mirae_inav"]), number(r["mirae_value_est"]), float(nav.get((r["mirae_fund"], pd.Timestamp(r["date"])), np.nan))  # fmt: skip
        rows.append({"date": pd.Timestamp(r["date"]), "fund": r["mirae_fund"], "price": number(r["mirae_price_nse"]), "live": v, "estimate": e, "nav": n, "live_off": 100 * (v / n - 1) if v > 0 else np.nan, "estimate_off": 100 * (e / n - 1) if e > 0 else np.nan})  # fmt: skip
    return pd.DataFrame(rows, columns=["date", "fund", "price", "live", "estimate", "nav", "live_off", "estimate_off"])  # fmt: skip
