"""Tests E1 to E3 of the afternoon rule (config/afternoon_rule.md). `signals` looks at no outcome; `outcomes` does."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.afternoon.rule import FROZEN, Rule, day_gaps, metal_in_unit, pick
from esw.config import Settings
from esw.value.metals import event_id

HOLD = (1, 5, 20)
STORMS = ("2025-10", "2026-01", "2026-02")
SIGNAL_BAR, BUY_BAR = "13:15", "14:15"  # the bar from 1:15 to 2:15 PM, and the one from 2:15 to 3:15 PM


class Market:
    """Wide tables of one metal: one row per trading day, one column per fund."""

    def __init__(self, p: pd.DataFrame, metal: str, model, rule: Rule = FROZEN):
        q = p[p["metal"].eq(metal)]
        w = lambda c: q.pivot(index="date", columns="fund", values=c)  # noqa: E731
        self.metal, self.rule = metal, rule
        self.close, self.nav, self.avg, self.open = w("close"), w("nav"), w("avg"), w("open")
        self.trades = w("n_trades")
        self.value = w("traded_value").fillna(0)
        self.locked = w("lock_class").eq("confirmed_locked")
        self.usual_value = self.value.rolling(20, min_periods=20).median().shift(1)
        self.busy = self.usual_value.ge(rule.floor)
        self.unit = metal_in_unit(self.nav, rule).shift(1)
        self.later = self.close.ffill(limit=5)
        c = model.estimate(q["instrument_id"], q["date"], 1e5)["central"].to_numpy()
        self.cost = q.assign(c=c).pivot(index="date", columns="fund", values="c").ffill(limit=20)


def sane(price: pd.DataFrame, before: pd.DataFrame) -> pd.DataFrame:
    """A price far from the last close is a unit split or a fault."""
    ratio = price / before.ffill(limit=5).shift(1).reindex(price.index)
    return price.where((ratio >= 0.7) & (ratio <= 1.4))


def signals(m: Market, price: pd.DataFrame, start: str, end: str, rule: Rule | None = None) -> pd.DataFrame:
    r, out = rule or m.rule, []
    price = sane(price.reindex(index=m.close.index, columns=m.close.columns), m.close).where(~m.locked)
    cost = m.cost.shift(1)
    for i, d in enumerate(m.close.index):
        if i < r.usual_days or not start <= str(d.date()) <= end:
            continue
        g = day_gaps(price.iloc[i], m.close.iloc[i - r.usual_days : i], m.unit.iloc[i], m.busy.iloc[i], r)
        out += [{"date": d, "metal": m.metal, **x} for x in pick(g, cost.iloc[i], r)]
    return pd.DataFrame(out, columns=["date", "metal", "fund", "dear", "gap", "other", "less_dear"])


def outcomes(m: Market, s: pd.DataFrame, buy: pd.DataFrame, holds=HOLD) -> pd.DataFrame:
    """Gain in bps of whoever bought the other fund instead of the dear one: `now_h` at `buy` of the day, `next_h` at the
    next close, each sold at the close h trading days later. `open_20`, `avg_20`: bought at the opening or average price of the next day, which
    share no price with the signal, sold like `now_20`. Also the biggest other fund instead (`big_h`), and the holder who switches."""
    days, rows = m.close.index, []
    buy = sane(buy.reindex(index=days, columns=m.close.columns), m.close).where(~m.locked)
    for x in s.dropna(subset=["other"]).itertuples():
        i, f, a = days.get_loc(x.date), x.fund, x.other
        big = m.usual_value.iloc[i].drop(f).idxmax()
        c = m.cost.iloc[i]
        row = {"big": big}

        def gain(b, sell, o, f=f):
            return 1e4 * (sell[o] / b[o] - sell[f] / b[f])

        for h in holds:
            if i + h < len(days):
                g = gain(buy.iloc[i], m.later.iloc[i + h], a)
                row |= {
                    f"now_{h}": g - 2 * (c[a] - c[f]),
                    f"holder_{h}": g - 2 * c[a],
                    f"gross_{h}": g,
                    f"big_{h}": gain(buy.iloc[i], m.later.iloc[i + h], big) - 2 * (c[big] - c[f]),
                }
            if i + 1 + h < len(days):
                n = gain(m.close.iloc[i + 1], m.later.iloc[i + 1 + h], a)
                row |= {f"next_{h}": n - 2 * (c[a] - c[f]), f"holder_next_{h}": n - 2 * c[a]}
        if i + 20 < len(days):
            for k, b in (("open_20", m.open), ("avg_20", m.avg)):
                row[k] = gain(b.iloc[i + 1], m.later.iloc[i + 20], a) - 2 * (c[a] - c[f])
        rows.append(row)
    return pd.concat(
        [s.dropna(subset=["other"]).reset_index(drop=True), pd.DataFrame(rows, dtype=object)], axis=1
    )


def panel(settings: Settings, start: str) -> pd.DataFrame:
    from esw.value.metals import KEY, fund_days

    p = fund_days(settings, start)
    x = pd.read_parquet(settings.path("curated") / "px_daily.parquet", columns=[*KEY, "open", "n_trades"])
    return p.merge(x, on=KEY, how="left", validate="1:1")


def hour_prices(hours: pd.DataFrame, metal: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Last price before 2:15 PM, and the middle of high, low and last price of the hour after it."""
    y = hours[hours["metal"].eq(metal) & hours["volume"].gt(0)]
    y = y.assign(mid=(y["high"] + y["low"] + y["close"]) / 3)
    w = lambda hm, c: y[y["hm"].eq(hm)].pivot(index="date", columns="fund", values=c)  # noqa: E731
    return w(SIGNAL_BAR, "close"), w(BUY_BAR, "mid")


def add_events(o: pd.DataFrame, days: pd.DatetimeIndex) -> pd.DataFrame:
    return o.assign(event=event_id(o["date"], o["metal"], days)) if len(o) else o.assign(event="")


def is_storm(event_first_day: pd.Series) -> pd.Series:
    return event_first_day.dt.strftime("%Y-%m").isin(STORMS)


def summary(o: pd.DataFrame, col: str, seed: int, reps: int = 10000) -> dict:
    """Averages per episode, in rupees on Rs 1 lakh, with the 95% range over the months in which episodes began."""
    from esw.evaluation.bootstrap import ci, mean_boot

    y = o[pd.to_numeric(o[col], errors="coerce").notna()]
    if y.empty:
        return {"purchases": 0, "episodes": 0}
    y = y.assign(v=10 * y[col].astype(float))
    e = y.groupby("event").agg(v=("v", "mean"), d=("date", "min"))
    lo, hi = ci(mean_boot(e[["v"]].to_numpy(), e["d"].dt.to_period("M").astype(str), reps, seed)[:, 0])
    return {"purchases": len(y), "episodes": len(e), "better": int((e["v"] > 0).sum()), "rupees": e["v"].mean(), "low": lo, "high": hi, "middle": e["v"].median(),
            "worst episode": e["v"].min(), "worst purchase": y["v"].min(), "purchases better": int((y["v"] > 0).sum())}  # fmt: skip


def first_look(
    m: Market,
    price: pd.DataFrame,
    buy: pd.DataFrame,
    start: str,
    end: str,
    lim: float = 150.0,
    drift_guard: bool = True,
) -> pd.DataFrame:
    """The rule of the first look (F88), as in notebooks/p23_exploration/same_afternoon.py: price against the fund's own NAV of the
    day before, other fund = lowest one, cases left out where the NAVs drift apart by more than 3% later."""
    prem = 1e4 * (m.close / m.nav - 1)
    usual = prem.rolling(20, min_periods=10).median().shift(1)
    before, days, rows = m.nav.shift(1), m.close.index, []
    price, buy = (sane(x.reindex(index=days, columns=m.close.columns), m.close) for x in (price, buy))
    for i, d in enumerate(days):
        if not start <= str(d.date()) <= end or i + 21 >= len(days):
            continue
        r = 1e4 * np.log(price.iloc[i] / before.iloc[i])
        r = r.where(m.busy.iloc[i] & buy.iloc[i].notna())
        if r.notna().sum() < 4:
            continue
        dev = (r - r.median()) - (usual.iloc[i] - usual.iloc[i].median())
        a, c = r.idxmin(), m.cost.iloc[i]
        for f in dev.index[dev >= lim]:
            if f == a or r[f] - r[a] < 150:
                continue
            n = m.nav
            drift = 1e4 * (n.iloc[i + 20][a] / n.iloc[i - 1][a] - n.iloc[i + 20][f] / n.iloc[i - 1][f])
            if drift_guard and abs(drift) > 300:
                continue
            b, s0, s1, nx = buy.iloc[i], m.later.iloc[i + 20], m.later.iloc[i + 21], m.close.iloc[i + 1]
            now, late = 1e4 * (s0[a] / b[a] - s0[f] / b[f]), 1e4 * (s1[a] / nx[a] - s1[f] / nx[f])
            rows.append({"date": d, "metal": m.metal, "fund": f, "other": a, "dear": dev[f], "less_dear": r[f] - r[a], "gross_20": now,
                         "now_20": now - 2 * (c[a] - c[f]), "next_20": late - 2 * (c[a] - c[f]), "holder_20": now - 2 * c[a]})  # fmt: skip
    return pd.DataFrame(rows).dropna(subset=["now_20", "next_20"]) if rows else pd.DataFrame()
