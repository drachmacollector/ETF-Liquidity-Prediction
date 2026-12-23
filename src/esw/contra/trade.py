"""P24 T24.4: sell the dear ETF, buy the MCX future, change back later, both prices of the same half hour (3:00 to 3:30 PM).

Written beside the frozen `esw.trading.dear_etf` (H-TRADE), whose funds, contracts, costs, interest and contract changes are used as
they are. New is only the price of the future (`esw.contra.clock`), the day of the entry and the exit. With `clock="night"` rule A
gives the trades of H-TRADE exactly (tested). Rules and pass marks: `config/contra_rule.md`."""

from __future__ import annotations

from dataclasses import dataclass
from functools import partial

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.contra.clock import IST, World, factor, hm, share_of_day
from esw.trading import dear_etf
from esw.trading.dear_etf import MARGIN
from esw.value.metals import KEY, METAL, event_id, fund_days

CLOSING_SHARE = 0.35  # of the day's money that is taken to have been traded in the closing half hour (F96)
SIGNAL_HOURS = ("09:15", "15:00")


@dataclass(frozen=True)
class ContraRule:
    name: str
    same_day: bool = False  # entry on the day of the signal, else at the next close
    half: bool = False  # out the day after half of the gap is gone
    gap_bps: float = 200.0
    max_cost_bps: float = 30.0
    hold: int = 20


RULES = {
    r.name: r
    for r in (ContraRule("A"), ContraRule("B", same_day=True), ContraRule("C", same_day=True, half=True))
}


def nav_minute(days: pd.DatetimeIndex, metal: str) -> np.ndarray:
    """Minute after midnight in India at which the NAV of each day was struck (`esw.afternoon.value_now.nav_time`)."""
    from esw.afternoon.value_now import nav_time

    t = nav_time(days, metal).tz_convert(IST)
    return (t.hour * 60 + t.minute).to_numpy()


def fund_value_move(
    fut: pd.DataFrame, w: World, r: pd.DataFrame, metal: str, day: pd.Series, base: pd.Series
) -> np.ndarray:
    """Log move of the future from the time at which the NAV of `base` was struck to the hours of `day` before 3:00 PM. Of `day` only the
    opening price of the future and world metal enter; `base` is known in full. Always the same contract on both days. Missing when MCX
    did not trade on one of the two days."""
    i = r.index
    now = pd.Series(w.mean(i, hm(SIGNAL_HOURS[0]), hm(SIGNAL_HOURS[1])), i) + r["k0"]
    m = nav_minute(i, metal)
    # world metal at the time of the NAV, and how far the ratio stood from that of the settlement
    at_nav = pd.Series(w.mean(i, m - 5, m + 5), i) + (share_of_day(r, m) - 1) * (r["k1"] - r["k0"]).fillna(0)
    f = fut[fut["source"].eq("in_mcx_fut_samco") & fut["settle"].gt(0)].drop_duplicates(
        ["contract_id", "date"]
    )
    settle = np.log(f.set_index(["contract_id", "date"])["settle"])
    contract = r["contract_id"].reindex(day).to_numpy()
    k1 = settle.reindex(pd.MultiIndex.from_arrays([contract, base])).to_numpy(float) - r["w1"].reindex(
        base
    ).to_numpy(float)
    k0 = np.where(
        contract == r["contract_id"].reindex(base).to_numpy(), r["k0"].reindex(base).to_numpy(float), np.nan
    )
    k1 = np.where(np.isfinite(k1), k1, k0)  # a night without a world price
    return now.reindex(day).to_numpy(float) - at_nav.reindex(base).to_numpy(float) - k1


def early_signal(p: pd.DataFrame, move, share: float = CLOSING_SHARE) -> pd.DataFrame:
    """Adds `gap_early`: gap before 3:00 PM = day's average price without the closing half hour, against the fund's last NAV moved with the
    future from that NAV's own day (`move(day, base)`), less the usual premium. Missing when that NAV was old or MCX closed on one of
    the days."""
    p = p.sort_values(KEY, ignore_index=True)
    g = p.groupby("instrument_id")
    price = (p["avg"] - share * p["close"]) / (1 - share)
    nav, stale = g["nav"].shift(1), g["nav_old"].shift(1).eq(True)
    value = nav * np.exp(move(p["date"], g["date"].shift(1)))
    ok = (price > 0) & (price / g["close"].shift(1)).between(0.7, 1.4) & ~stale
    prem = 1e4 * (price / value - 1).where(ok)
    dev = prem - p["b_bps"]
    adv = g["traded_value"].transform(lambda v: v.fillna(0).rolling(20, min_periods=20).median())
    return p.assign(gap_early=dev.where(prem > 0), value_early=value, adv=adv)


def markets(
    size: str, settings: Settings, tables: dict, fut: pd.DataFrame, share: float = CLOSING_SHARE
) -> list[dict]:
    """The dictionaries of `dear_etf.fund_days`, with the price of the future at 3:00 to 3:30 PM and the early signal."""
    funds, p = dear_etf.fund_days(size, tuple(METAL), settings), fund_days(settings, "2014-01-01")
    raw = pd.read_parquet(settings.path("curated") / "px_daily.parquet", columns=[*KEY, "n_trades"])
    p, out = p.merge(raw, on=KEY, how="left", validate="1:1"), []
    parts = []
    for group, metal in METAL.items():
        w, r = tables[metal]
        parts.append(early_signal(p[p["group"].eq(group)], partial(fund_value_move, fut, w, r, metal), share))
    by_fund = dict(list(pd.concat(parts).groupby("fund")))
    fac = {
        (m, how): factor(tables[m][1], tables[m][0], how=how)
        for m in tables
        for how in ("between", "night", "open")
    }
    for f in funds:
        i, metal = pd.DatetimeIndex(f["date"]), METAL[f["group"]]
        q = by_fund[f["fund"]].set_index("date").reindex(i)
        f = f | {"metal": metal, "true_night": f["future"]}
        for how in ("between", "night", "open"):
            f[how] = f["future"] + fac[metal, how].reindex(i).to_numpy()
        f |= {"early": q["gap_early"].to_numpy(float), "dev": q["gap_bps"].to_numpy(float), "prem": q["prem_bps"].to_numpy(float),
              "trades": q["n_trades"].to_numpy(float), "adv": q["adv"].fillna(0).to_numpy(float), "known_liquid": np.r_[False, f["liquid"][:-1]], "known_cost": np.r_[np.nan, f["one_way"][:-1]]}  # fmt: skip
        out.append(f)
    return out


def trades(
    funds: list[dict], rule: ContraRule, clock: str = "between", dearer_future: float = 0.0
) -> pd.DataFrame:
    """One open trade per fund; amounts in bps of the order. `clock`: price of the future (`between` = 3:00 to 3:30 PM; `true_night` =
    settlement, as H-TRADE). `dearer_future`: so many bps are lost on the future at the way in and again at the way out."""
    rows = []
    for f in funds:
        px, last, fut = f["etf"], f["etf_last"], f[clock]
        gap, liquid, cost1 = (
            (f["early"], f["known_liquid"], f["known_cost"])
            if rule.same_day
            else (f["gap"], f["liquid"], f["one_way"])
        )
        n, t, lag = len(px), 0, 0 if rule.same_day else 1
        while t < n - rule.hold - 1:
            e = t + lag
            if not (
                liquid[t]
                and gap[t] >= rule.gap_bps
                and cost1[t] <= rule.max_cost_bps
                and np.isfinite(px[e])
                and np.isfinite(fut[e])
            ):
                t += 1
                continue
            x = e + rule.hold
            if rule.half:
                gone = np.flatnonzero(
                    f["dev"][e : x - 1] <= gap[t] / 2
                )  # evenings, the one of the entry included
                x = e + 1 + gone[0] if len(gone) else x
            while x < n - 1 and not (np.isfinite(px[x]) and np.isfinite(fut[x])):
                x += 1
            if not np.isfinite(fut[x]):  # data end
                break
            days = (f["date"][x] - f["date"][e]) / np.timedelta64(1, "D")
            etf, future = np.expm1(last[x] - px[e]), np.expm1(fut[x] - fut[e])
            cash = 1e4 * f["bill"][t] * days / 365 * (1 - MARGIN)
            changes = 1 + f["rolls"][x - 1] - f["rolls"][e]
            cost = f["etf_fee"][t] + 2 * f["one_way"][t] + f["future_turn"][t] * changes + 2 * dearer_future
            move = 1e4 * (future - etf)
            at_night = 1e4 * np.expm1(f["true_night"][x] - f["true_night"][e])
            rows.append({"fund": f["fund"], "metal": f["metal"], "date": f["date"][t], "entry": f["date"][e], "exit": f["date"][x], "gap": gap[t],
                         "etf_move": 1e4 * etf, "future_move": 1e4 * future, "price_gain": move, "interest": cash, "cost": cost, "net": move + cash - cost, "net_night": move + cash - cost + at_night - 1e4 * future,
                         "gap_closed": f["prem"][e] - f["prem"][x], "changes": int(changes), "trades_in": f["trades"][e], "trades_out": f["trades"][x]})  # fmt: skip
            t = x
    return pd.DataFrame(rows)


def add_other_fund(o: pd.DataFrame, funds: list[dict]) -> pd.DataFrame:
    """`net_other`: the same cases, but the money goes into the most traded other ETF of the metal and back again, at the closing
    prices of the same days, after the costs of both funds."""
    if o.empty:
        return o
    by, out = {f["fund"]: f for f in funds}, []
    where = {k: pd.DatetimeIndex(f["date"]) for k, f in by.items()}
    for r in o.itertuples():
        best, size = None, 0.0
        for k, f in by.items():
            if k == r.fund or f["metal"] != r.metal:
                continue
            a, b = where[k].get_indexer([r.entry, r.exit])
            if (
                a > 0
                and b > 0
                and np.isfinite(f["etf"][a])
                and np.isfinite(f["etf_last"][b])
                and f["adv"][a - 1] > size
            ):
                best, size = (f, a, b), f["adv"][a - 1]
        if best is None:
            out.append(np.nan)
            continue
        f, a, b = best
        me = by[r.fund]
        i = where[r.fund].get_loc(r.entry)
        cost = f["etf_fee"][a] + 2 * f["one_way"][a] + me["etf_fee"][i] + 2 * me["one_way"][i]
        out.append(1e4 * np.expm1(f["etf_last"][b] - f["etf"][a]) - r.etf_move - cost)
    return o.assign(net_other=out)


def with_events(o: pd.DataFrame, days: pd.DatetimeIndex) -> pd.DataFrame:
    return o.assign(event=event_id(o["date"], o["metal"], days)) if len(o) else o
