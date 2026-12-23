"""Coming dates that can move Indian gold and silver ETFs, as known on an evening (I-023).

Three of the breaks the alarm missed came in a single day, one of them from the Budget's duty cut of 23 July 2024. No price can
show such a day in advance, but Budget days are known. Import duty can also change on any other day; the table of past changes says how
often that happened."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings

NAMES = {
    "union_budget": "Union Budget", "akshaya_tritiya": "Akshaya Tritiya", "dhanteras": "Dhanteras",
    "holiday": "NSE closed", "expiry_gold": "MCX gold contract ends", "expiry_silver": "MCX silver contract ends",
}  # fmt: skip
LOOK = 50  # calendar days
DUTY_MOVE = 4.0  # percent in one day, both metals the same way: 11 of 733 evenings since 2024, two of them at the Budget of July 2024
HOLIDAYS_FROM = pd.Timestamp(
    "2026-12-22"
)  # NSE's list for 2027; for older evenings we do not know when a holiday was announced
SAME_BUDGET = 1  # a Budget change is in force the day after the speech


def _events(ref) -> pd.DataFrame:
    a = pd.read_csv(ref / "calendar_events_in.csv", parse_dates=["date", "known_at"])
    a["status"] = (
        a["known_basis"].map({"custom": "expected", "assumed": "announced"}).fillna(a["known_basis"])
    )
    b = pd.read_csv(ref / "coming_dates_in.csv", parse_dates=["date", "known_at"])
    x = pd.concat([a, b], ignore_index=True)[["event", "date", "known_at", "status"]]
    return x.sort_values("known_at").drop_duplicates(["event", "date"], keep="last")


def _expiries(ref, day: pd.Timestamp) -> pd.DataFrame:
    e = pd.read_csv(ref / "expiry_calendar.csv", parse_dates=["expiry_date"])
    e = e[e["exchange"].eq("MCX") & e["symbol"].isin(["GOLD", "SILVER"]) & (e["expiry_date"] > day)]
    e = e.sort_values("expiry_date").groupby("symbol").head(1)
    return pd.DataFrame({"event": "expiry_" + e["symbol"].str.lower(), "date": e["expiry_date"], "status": "fixed"})  # fmt: skip


def duty_changes(settings: Settings | None = None, metal: str = "gold", since: str = "2012-01-01") -> pd.DataFrame:  # fmt: skip
    """Every change of the import duty since `since`: first day in force, rate before and after (in %; `before` is missing where
    the duty was a fixed amount in rupees), and whether it came with a Budget. With the surcharge of 2018 to 2021 (I-029)."""
    from esw.brief.desk import SURCHARGE

    ref = (settings or get_settings()).path("reference")
    d = pd.read_csv(ref / "duty_india.csv", parse_dates=["effective_from"])
    d = d[d["metal"].eq(metal)].sort_values("effective_from")
    for a, _, old, new in SURCHARGE:
        d.loc[d["effective_from"].eq(a) & d["total_pct"].eq(old), "total_pct"] = new
    d["before"] = d["total_pct"].shift(1)
    budget = pd.DatetimeIndex(_events(ref).query("event == 'union_budget'")["date"])
    d = d[d["effective_from"].ge(since) & d["total_pct"].ne(d["before"])]
    near = [bool(((t - budget).days.isin(range(0, SAME_BUDGET + 1))).any()) for t in d["effective_from"]]
    return pd.DataFrame({"metal": metal, "from": d["effective_from"], "before": d["before"], "after": d["total_pct"], "budget": near}).reset_index(drop=True)  # fmt: skip


def duty_check(chain: pd.DataFrame, metal: pd.Series, day: pd.Timestamp, settings: Settings | None = None) -> list[str]:  # fmt: skip
    """Questions for the person who runs the system. The duty table is kept by hand; a change that is missing there would distort the
    price chain and the alarm. Prices cannot prove a change (2024 to 2026: wild days look the same), so this only asks.
    `chain`: the desk table; `metal`: instrument_id -> gold or silver."""
    ref, out = (settings or get_settings()).path("reference"), []
    duty = pd.read_csv(ref / "duty_india.csv", parse_dates=["effective_from"])["effective_from"]
    b = _events(ref).query("event == 'union_budget'")["date"]
    for t in b[(b <= day) & (b > day - pd.Timedelta(days=6))]:
        if not duty.between(t, day + pd.Timedelta(days=1)).any():
            out.append(f"Budget of {t:%d %b %Y}: did the import duty change? If so, add it to reference/duty_india.csv")  # fmt: skip
    x = chain[chain["date"].gt(day - pd.Timedelta(days=12)) & chain["date"].le(day)]
    lp = (
        np.log(x["domestic_spot_inr"] / x["parity_inr"])
        .groupby([x["date"], x["instrument_id"].map(metal)])
        .median()
    )
    move = 100 * lp.unstack().sort_index().diff().tail(1)
    if len(move) and move.index[0] == day and move.notna().all(axis=None):
        v = move.iloc[0]
        if v.abs().min() >= DUTY_MOVE and np.sign(v).nunique() == 1:
            out.append(f"Gold and silver in India both moved {v.abs().min():.0f}% or more against import cost on {day:%d %b %Y}: a wild day, or a new import duty?")  # fmt: skip
    return out


def duty_now(day: pd.Timestamp, settings: Settings | None = None, metal: str = "gold") -> float:
    d = pd.read_csv((settings or get_settings()).path("reference") / "duty_india.csv", parse_dates=["effective_from"])  # fmt: skip
    d = d[d["metal"].eq(metal) & (d["effective_from"] <= day)].sort_values("effective_from")
    return float(d["total_pct"].iloc[-1])


def coming(day: pd.Timestamp, days: pd.DatetimeIndex, settings: Settings | None = None, look: int = LOOK) -> pd.DataFrame:  # fmt: skip
    """event, name, date, status, trading days until then. `days`: Indian trading days, also future ones."""
    ref = (settings or get_settings()).path("reference")
    e = _events(ref)
    e = e[(e["known_at"] <= day) & (e["date"] > day)]
    x = pd.concat([e, _expiries(ref, day)], ignore_index=True)
    h = pd.date_range(day + pd.Timedelta(days=1), min(day + pd.Timedelta(days=21), days[-1]), freq="B")
    h = h[~h.isin(days)] if day >= HOLIDAYS_FROM else h[:0]
    x = pd.concat([x, pd.DataFrame({"event": "holiday", "date": h, "status": "fixed"})], ignore_index=True)
    x = x[(x["date"] <= day + pd.Timedelta(days=look)) & (x["date"] > day)].sort_values("date", ignore_index=True)  # fmt: skip
    x["name"] = x["event"].map(NAMES)
    x["trading_days"] = days.searchsorted(x["date"]) - days.searchsorted(day)
    return x[["event", "name", "date", "status", "trading_days"]]
