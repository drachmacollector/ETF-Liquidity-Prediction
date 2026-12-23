"""G2, the market alarm: is the whole Indian gold or silver ETF market about to come apart?

Two stages per metal, read every evening:

* **Pressure:** ETF trading is heavy AND the metal is dear in India against import cost. Demand is high and metal is scarce,
  which is what drives premiums in India (panel, 30:26). Heavy = money traded in all funds of the metal, 5-day average
  against the middle value of the 60 days that ended 5 days earlier. Dear = distance of the Indian premium from its usual level
  in units of its usual swing. Each must be in the top tenth of all earlier evenings of both metals since 2010, so the limits move with the
  market and nothing is fitted.
* **Alarm:** at least half of the metal's funds are at HIGH on the frozen breakdown card of P17.

Break (what we warn of): the middle fund of the metal is 2% or more away from its usual premium, the project's own limit.

**What was known when the rule was made (D-072).** The card is frozen since before 2024 was opened. The two pressure signals
were chosen on 23 December 2026, after October 2025 and January 2026 had been looked at; only their limits come from earlier
evenings. So the pressure stage has no exam behind it: its proof is the live log from 24 December 2026 on."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.value.metals import KEY

TOP = 0.9  # place among all earlier evenings
LEAST = 250  # earlier evenings needed
BREAK_BPS = 200.0
MIN_FUNDS = 3
AHEAD, QUIET = 10, 10  # trading days
SHARE_HIGH = 0.5


def pressure_inputs(p: pd.DataFrame, features: pd.DataFrame) -> pd.DataFrame:
    """One row per metal and day. `p`: `metals.fund_days`; `features`: instrument_id, date, f6_lp_z."""
    x = p[p["traded_value"].fillna(0).gt(0)].merge(features, on=KEY, how="left", validate="1:1")
    x = x.assign(size=x["gap_bps"].abs())  # missing on days with an old NAV: such a day is no break
    g = x.groupby(["metal", "date"])
    d = g.agg(funds=("dev_bps", "count"), gap=("size", "median"), side=("gap_bps", "median"), traded=("traded_value", "sum"), india_z=("f6_lp_z", "median"))  # fmt: skip
    out = []
    for _, y in d.reset_index().groupby("metal"):
        y = y.sort_values("date", ignore_index=True)
        usual = y["traded"].shift(5).rolling(60, min_periods=30).median()
        y["busy"] = y["traded"].rolling(5, min_periods=3).mean() / usual
        y["india_z"] = y["india_z"].ffill(limit=3)  # the local price is missing on some days
        out.append(y)
    d = pd.concat(out, ignore_index=True)
    return d[d["funds"] >= MIN_FUNDS].reset_index(drop=True)


def place(value: pd.Series, date: pd.Series, least: int = LEAST) -> np.ndarray:
    """Share of all values of earlier dates that are lower."""
    o = np.argsort(date.to_numpy(), kind="stable")
    v, d = value.to_numpy(float)[o], date.to_numpy()[o]
    first = np.searchsorted(d, d)  # rows of strictly earlier dates
    res, past, k = np.full(len(v), np.nan), np.empty(0), 0
    for i in range(len(v)):
        if first[i] > k:
            new = v[k : first[i]]
            past, k = np.sort(np.r_[past, new[np.isfinite(new)]]), first[i]
        if np.isfinite(v[i]) and len(past) >= least:
            res[i] = np.searchsorted(past, v[i]) / len(past)
    out = np.empty(len(v))
    out[o] = res
    return out


def pressure(d: pd.DataFrame, top: float = TOP) -> pd.DataFrame:
    d = d.assign(busy_place=place(d["busy"], d["date"]), india_place=place(d["india_z"], d["date"]))
    return d.assign(pressure=(d["busy_place"] >= top) & (d["india_place"] >= top))


def fund_chances(settings: Settings, table: pd.DataFrame, card) -> pd.DataFrame:
    """Chance of a lasting breakdown within 5 days for every fund and evening of `table` (all signals of the market), also for days
    the exam leaves out because a breakdown turned out to be running."""
    x = table[table["x_abs_dev"].notna() & table["x_dist"].notna()]
    return x[KEY].assign(chance=card.predict(x.assign(horizon=5)))


def year_fold(year: int, days: pd.DatetimeIndex, embargo: int):
    """`splits.make_fold`, also for a year the stored calendar does not cover yet."""
    from esw.evaluation.splits import Fold

    i = days.searchsorted(pd.Timestamp(f"{year}-01-01"))
    start = days[i] if i < len(days) else pd.Timestamp(f"{year}-01-01")
    return Fold(year, days[i - embargo], start, pd.Timestamp(f"{year}-12-31"), "live")


def yearly_card(settings: Settings, year: int):
    """The frozen breakdown card fitted on everything before `year` (last rows before the year left out, as in the exam)."""
    from esw.evaluation import splits, tasks
    from esw.models import inputs
    from esw.models.train import _stack, make_card, read_configs

    c = read_configs(settings)["y_IN_all"]
    days = splits.market_days("IN", settings)
    rows = []
    for h in settings.params_v2.HORIZONS:
        t = tasks.Task(c["target"], h, "IN", c["pool"])
        d = inputs.load(t, settings).assign(horizon=h)
        f = year_fold(year, days, settings.params.EMBARGO)
        rows.append(splits.split(d, f, settings, days, t.lookahead(settings))[0])
    return make_card(c).fit(_stack(rows, c["card"]["signals"]))


def alarm(chances: pd.DataFrame, p: pd.DataFrame, high: float) -> pd.DataFrame:
    """Share of the metal's funds at HIGH, per metal and day."""
    x = chances.merge(p.loc[p["traded_value"].fillna(0).gt(0), [*KEY, "metal"]], on=KEY)
    g = x.assign(h=x["chance"] >= high).groupby(["metal", "date"])["h"].agg(["mean", "size"]).reset_index()
    g = g.rename(columns={"mean": "share_high"})
    return g.loc[g["size"] >= MIN_FUNDS, ["metal", "date", "share_high"]]


def stages(d: pd.DataFrame, share_high: pd.DataFrame) -> pd.DataFrame:
    """`d` from `pressure`; adds `alarm`, `break_` and the stage shown to people."""
    d = d.merge(share_high, on=["metal", "date"], how="left", validate="1:1")
    d["alarm"], d["break_"] = d["share_high"].ge(SHARE_HIGH), d["gap"].ge(BREAK_BPS)
    d["stage"] = np.where(d["alarm"], "ALARM", np.where(d["pressure"], "PRESSURE", "calm"))
    return d.sort_values(["metal", "date"], ignore_index=True)


# ---------------------------------------------------------------- the record
def starts(on: np.ndarray, quiet: int = QUIET) -> np.ndarray:
    """First day of every spell; a new spell needs more than `quiet` trading days without the signal."""
    i = np.nonzero(on)[0]
    return i[np.r_[True, np.diff(i) > quiet]] if len(i) else i


def spells(d: pd.DataFrame, on: pd.Series, lo: str, hi: str) -> pd.DataFrame:
    """Every spell of a signal. `outcome`: "right" if a break day came after its first evening, while it was on or within
    10 trading days after its last evening; "same day" if a break only started together with it; else "false"."""
    rows = []
    for m, x in d.assign(on=on).groupby("metal"):
        x = x.sort_values("date", ignore_index=True)
        a, b, t = x["on"].to_numpy(bool), x["break_"].to_numpy(bool), x["date"]
        for k in starts(a):
            if not pd.Timestamp(lo) <= t[k] <= pd.Timestamp(hi):
                continue
            later = np.nonzero(a[k:])[0]
            end = later[np.r_[np.diff(later) > QUIET, True]][0] + k
            running = bool(
                b[max(0, k - QUIET) : k].any()
            )  # the tail of an earlier break is not a new warning
            hit = np.nonzero(b[k + 1 : end + AHEAD + 1])[0]
            right = len(hit) > 0 and not running and not b[k]
            rows.append({"metal": m, "first evening": t[k], "last evening": t[end], "evenings on": int(a[k : end + 1].sum()),
                         "days to the break": int(hit[0]) + 1 if right else np.nan, "largest middle gap": x["gap"][k : end + AHEAD + 1].max(),
                         "outcome": "right" if right else "same day" if b[k] else "after a break" if running else "false"})  # fmt: skip
    return pd.DataFrame(rows)


def breaks(d: pd.DataFrame, on: pd.Series, lo: str, hi: str) -> pd.DataFrame:
    """Every break, and on how many of the ten evenings before it the signal was on."""
    rows = []
    for m, x in d.assign(on=on).groupby("metal"):
        x = x.sort_values("date", ignore_index=True)
        a, b, t = x["on"].to_numpy(bool), x["break_"].to_numpy(bool), x["date"]
        s = starts(b)
        for k in s:
            if not pd.Timestamp(lo) <= t[k] <= pd.Timestamp(hi):
                continue
            j = np.nonzero(b[k:])[0]
            end = j[np.r_[np.diff(j) > QUIET, True]][0] + k
            w = a[max(0, k - AHEAD) : k]
            rows.append({"metal": m, "first day": t[k], "last day": t[end], "days at 2% or more": int(b[k : end + 1].sum()), "largest middle gap": x["gap"][k : end + 1].max(),
                         "evenings on before": int(w.sum()), "warned days before": int(len(w) - np.argmax(w)) if w.any() else 0})  # fmt: skip
    return pd.DataFrame(rows)


def score(d: pd.DataFrame, on: pd.Series, lo: str, hi: str) -> dict:
    s, b = spells(d, on, lo, hi), breaks(d, on, lo, hi)
    per = d["date"].between(lo, hi)
    ok = d["break_soon"].notna() & per
    n = s["outcome"].value_counts() if len(s) else {}
    before = b.loc[b["evenings on before"] > 0, "warned days before"].tolist() if len(b) else []
    return {"evenings on": int((on & per).sum()), "of evenings": int(per.sum()), "times on": len(s),
            **{k: int(n.get(k, 0)) for k in ("right", "same day", "after a break", "false")},
            "breaks": len(b), "warned": len(before), "days before": before,
            "break within 10 days, on": d.loc[ok & on, "break_soon"].mean(), "off": d.loc[ok & ~on, "break_soon"].mean()}  # fmt: skip


def break_soon(d: pd.DataFrame, h: int = AHEAD) -> pd.Series:
    """1 if a break day comes within the next `h` trading days; missing while that is not known."""
    out = pd.Series(np.nan, index=d.index)
    for _, i in d.groupby("metal").groups.items():
        b = d.loc[i, "break_"].to_numpy(float)
        w = np.column_stack([np.r_[b[k:], np.full(k, np.nan)][: len(b)] for k in range(1, h + 1)])
        out[i] = np.where(np.isnan(w).any(axis=1), np.nan, np.fmax.reduce(w, axis=1))
    return out
