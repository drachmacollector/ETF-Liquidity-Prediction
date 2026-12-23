"""T-CARRY for owners: the cheapest way to own Indian gold or silver (Spec §4.19.1; D-048).

    ETF route      own the ETF
    futures route  own the near MCX future, keep the cash in 91-day T-bills, roll before expiry

Both routes own the same metal, so the difference between them is not a bet on its price. What drives it: the future
costs `term slope` a year, the cash earns the T-bill yield, and the ETF charges its running cost.

Costs: the futures route pays charges and the half-spread on both legs of every roll; its margin earns nothing; a
change of route pays one sale and one purchase. Before tax. Futures settle in the evening and the ETF closes at
15:30, which adds noise to single days but nothing over months.

`choose` is the rule: on each roll day it takes the route with the lower expected yearly cost, from the term slope
and the T-bill yield of the DAY BEFORE. It has no fitted number. The switch is traded at the close of the roll day, so
the new route earns from the next day on.

`Case` holds everything the stress tests change; its defaults are the headline. Held-out days need `frozen=True`
(P19). The study and its tests are in `esw.trading.carry_study`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from esw.basis.core import near_next
from esw.config import Settings, get_settings
from esw.evaluation.dataset import IN_OPEN_END, LockboxError, assert_no_lockbox, dev_end
from esw.pricing.panel import _cur
from esw.trading.backtest import mean_ci
from esw.trading.costs import CostModel
from esw.trading.hedged import _future
from esw.trading.trades import held_contract_index

METALS = {"gold": ("IN_GOLD", "GOLD", "mcx_gold"), "silver": ("IN_SILVER", "SILVER", "mcx_silver")}
ETF_CHARGES_BPS = 7.0  # one ETF trade: brokerage assumption and charges (reference/cost_schedule.csv)
ROLLS_PER_YEAR = {"gold": 6, "silver": 5}  # MCX contract calendar


@dataclass(frozen=True)
class Case:
    """Assumptions of one run."""

    margin: float | None = (
        None  # share of the money that earns nothing; None = exchange margin of the cost schedule
    )
    future_half_bps: float | None = (
        None  # half-spread per leg of a roll; None = floor of the settings (5 bps)
    )
    roll_cost_mult: float = 1.0  # on charges and spread of the future
    cash_haircut: float = 0.0  # yearly yield given up against the 91-day T-bill
    cash_ladder: bool = False  # cash earns the mean of the last 91 days' yields (bills held to maturity)
    decision_lag: int = 1  # the rule uses numbers this many days old
    roll_days: int | None = None  # trading days before expiry; None = ROLL_DAYS


def study_end(settings: Settings, frozen: bool = False, end=None) -> pd.Timestamp:
    """Last day a study may use. Beyond the Indian development end only with `frozen=True` (after MI-11, P19)."""
    dev = dev_end("IN", settings)
    if not frozen:
        if end is not None and pd.Timestamp(end) > dev:
            raise LockboxError(
                f"{pd.Timestamp(end):%Y-%m-%d} is held out: needs frozen=True (after MI-11 only)"
            )
        return dev if end is None else pd.Timestamp(end)
    cutoff = pd.Timestamp(settings.params.DATA_CUTOFF)
    live = settings.paths.curated.startswith(
        "data/live"
    )  # the daily monitors, which log only the signal (D-063)
    if cutoff > IN_OPEN_END and not live:
        raise LockboxError(f"India is closed after {IN_OPEN_END:%Y-%m-%d}: use the capped store (D-063)")
    return cutoff if end is None else min(pd.Timestamp(end), cutoff)


def _held(symbol: str, settings: Settings, end: pd.Timestamp, roll_days: int | None) -> pd.DataFrame:
    """Held-contract index and roll flags; `roll_days` other than the default rebuilds the contract calendar."""
    if roll_days is None or roll_days == settings.params_v2.ROLL_DAYS:
        return _future(symbol, settings, end)
    f = _cur(settings, "futures_daily")
    f = f[f["symbol"].eq(symbol) & (f["date"] <= end) & f["source"].ne("in_mcx_fut_near")]
    cal = _cur(settings, "calendar")
    days = pd.DatetimeIndex(cal[cal["market"].eq("XNSE") & cal["is_trading"]]["date"])
    near = near_next(f, days, roll_days).set_index("date")["contract_id_1"]
    return held_contract_index(near, f.pivot(index="date", columns="contract_id", values="settle"))


def futures_route(
    index: pd.Series, roll: pd.Series, bill: pd.Series, margin, turn_bps, half_bps
) -> pd.DataFrame:
    """Daily return of holding the future with cash in T-bills. `index`: `held_contract_index`; `bill`: yearly yield
    known the day before; `turn_bps`: charges of one sale plus one purchase; `half_bps`: half-spread per leg."""
    days = np.r_[0.0, np.diff(index.index.to_numpy()) / np.timedelta64(1, "D")]
    out = pd.DataFrame(index=index.index)
    out["future"] = index.ffill().pct_change().fillna(0)
    out["cash"] = (1 - margin) * bill.to_numpy() * days / 365
    out["roll_cost"] = np.where(roll, turn_bps + 2 * half_bps, 0.0) / 1e4
    out["ret"] = out["future"] + out["cash"] - out["roll_cost"]
    return out


def choose(
    slope_pct: pd.Series, bill: pd.Series, roll: pd.Series, etf_cost_pa: float, roll_cost_pa: float, margin,
    lag: int = 1,
) -> pd.Series:  # fmt: skip
    """True = futures route, decided on roll days with the day before's numbers and kept until the next roll.
    The first decision is made on the first day with data."""
    edge = (1 - margin) * bill - slope_pct / 100 + etf_cost_pa - roll_cost_pa
    known = edge.ffill(limit=5).shift(lag)
    first = known.first_valid_index()
    at = pd.Series(np.asarray(roll, bool), index=slope_pct.index)
    if first is not None:
        at.loc[first] = True
    return (known > 0).where(at & known.notna()).ffill()


def _inputs(
    metal: str, settings: Settings, end: pd.Timestamp | None = None, case: Case | None = None
) -> dict:
    """Held-contract index, T-bill yield known the day before, roll charges and margin, up to `end` (from
    `study_end`; default: the development end)."""
    _, symbol, name = METALS[metal]
    case = case or Case()
    end = dev_end("IN", settings) if end is None else end
    cm = CostModel.from_settings(
        pd.read_csv(settings.path("reference") / "cost_schedule.csv", dtype=str), settings
    )
    f = _held(symbol, settings, end, case.roll_days)
    d = f.index
    s = _cur(settings, "series_daily")
    # RBI cut-off yield = (100 / price - 1) x 365 / 91: simple interest, so a day earns yield / 365
    r = s[s["series_id"].eq("in_tbill91") & (s["date"] <= end)].set_index("date")["value"].sort_index() / 100
    r = r.reindex(r.index.union(d)).ffill()
    if case.cash_ladder:
        r = r.rolling("91D").mean()
    turn = sum(cm.turnover_bps("IN", "future", "commodity_future", a, d) for a in ("buy", "sell"))
    b = pd.read_parquet(settings.path("derived") / "basis" / "basis_daily.parquet")
    b = b[b["underlying"].eq(name) & (b["date"] <= end)].set_index("date").reindex(d)
    half = cm.half_spread_bps("IN", np.full(len(d), np.nan))
    if case.future_half_bps is not None:
        half = np.full(len(d), float(case.future_half_bps))
    margin = cm.margin_frac("IN", "commodity_future", d)
    if case.margin is not None:
        margin = np.full(len(d), float(case.margin))
    return {
        "f": f, "bill": r.reindex(d).shift(1).bfill() - case.cash_haircut, "turn": turn * case.roll_cost_mult,
        "half": half * case.roll_cost_mult, "slope": b["slope"], "spot": b["S"], "margin": margin, "end": end,
    }  # fmt: skip


def _etf_against_future(
    ticker: str, f: pd.DataFrame, settings: Settings, end: pd.Timestamp, frozen: bool = False, col: str = "close"
) -> pd.Series:  # fmt: skip
    """Daily log return of the ETF minus the future, from traded closes. A day without trades delays the move, it is
    never lost. `col="nav"` uses the fund's NAV instead of its price."""
    ids = _cur(settings, "instrument").set_index("ticker")["instrument_id"]
    p = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=["instrument_id", "date", col, "traded_value"],
        filters=[("instrument_id", "==", ids[ticker]), ("date", "<=", end)],
    )
    assert_no_lockbox(p, settings, frozen)
    ok = p[col].gt(0) if col == "nav" else p["traded_value"].gt(0)
    px = p[ok].set_index("date")[col].reindex(f.index)
    return (np.log(px) - np.log(f["index"].ffill())).ffill().diff()


def compare(
    metal: str = "gold", ticker: str | tuple[str, ...] = "GOLDBEES", settings: Settings | None = None,
    etf_cost_pa: float = 0.008, etf_half_bps: float = 10.0, *, case: Case | None = None, etf_col: str = "close",
    frozen: bool = False, start=None, end=None,
) -> pd.DataFrame:  # fmt: skip
    """Daily returns of both routes and of the rule. Several tickers = their equal-weight average (log returns).
    `etf_col="nav"` compares with the fund's NAV. Development period only, unless `frozen` (P19)."""
    settings = settings or get_settings()
    case = case or Case()
    x = _inputs(metal, settings, study_end(settings, frozen, end), case)
    f, d = x["f"], x["f"].index
    out = futures_route(f["index"], f["roll"], x["bill"], x["margin"], x["turn"], x["half"])
    tickers = (ticker,) if isinstance(ticker, str) else tuple(ticker)
    rel = [_etf_against_future(t, f, settings, x["end"], frozen, etf_col) for t in tickers]
    out["etf"] = np.exp(np.log1p(out["future"]) + pd.concat(rel, axis=1).mean(axis=1, skipna=False)) - 1
    out["excess"] = out["ret"] - out["etf"]  # futures route minus ETF route
    out["slope_pct"], out["bill_pct"] = x["slope"], 100 * x["bill"]
    roll_pa = ROLLS_PER_YEAR[metal] * float(np.mean(x["turn"] + 2 * x["half"])) / 1e4
    use = choose(x["slope"], x["bill"], f["roll"], etf_cost_pa, roll_pa, x["margin"], case.decision_lag)
    out["use_future"] = use
    # a change of route sells one and buys the other: half a roll of the future plus one ETF trade
    out["switch_cost"] = (x["turn"] / 2 + x["half"] + etf_half_bps + ETF_CHARGES_BPS) / 1e4
    out["rule_excess"] = rule_excess(out)
    out.index = pd.DatetimeIndex(d)
    return out if start is None else out[out.index >= pd.Timestamp(start)]


def rule_excess(x: pd.DataFrame) -> pd.Series:
    """Daily excess of the rule over the ETF. The route chosen on a day is entered at its close and earns from the
    next day; on the day the future is left, the roll is not paid, only the switch."""
    use = x["use_future"].astype(float)
    held = use.shift(1)
    switch = use.diff().abs().eq(1)
    leaves = switch & use.eq(0)
    out = x["excess"] * held + leaves * x["roll_cost"] - switch * x["switch_cost"]
    return out.where(held.notna() & x["excess"].notna())


def fund_switch(
    metal: str = "gold", settings: Settings | None = None, metal_cost_bps: float = 10.0, *, case: Case | None = None,
    frozen: bool = False, start=None, end=None,
) -> pd.DataFrame:  # fmt: skip
    """For a fund that holds the metal itself (H-FUND, D-053): daily excess over holding metal at the Indian spot price of
    always using the future (`excess`) and of using it only when it is quoted cheaper (`rule_excess`). Decided on roll
    days with the day before's curve and T-bill yield, traded at the roll day's prices. `metal_cost_bps`: cost of buying
    or selling the metal at each change. No fund expense is counted, because the fund charges it either way."""
    settings = settings or get_settings()
    case = case or Case()
    x = _inputs(metal, settings, study_end(settings, frozen, end), case)
    f, d = x["f"], x["f"].index
    out = futures_route(f["index"], f["roll"], x["bill"], x["margin"], x["turn"], x["half"])
    rel = (np.log(x["spot"]) - np.log(f["index"].ffill())).ffill().diff()
    out["metal"] = np.exp(np.log1p(out["future"]) + rel) - 1
    out["excess"] = out["ret"] - out["metal"]
    roll_pa = ROLLS_PER_YEAR[metal] * float(np.mean(x["turn"] + 2 * x["half"])) / 1e4
    out["use_future"] = choose(x["slope"], x["bill"], f["roll"], 0.0, roll_pa, x["margin"], case.decision_lag)
    out["switch_cost"] = (x["turn"] / 2 + x["half"] + metal_cost_bps) / 1e4
    out["rule_excess"] = rule_excess(out)
    out.index = pd.DatetimeIndex(d)
    return out if start is None else out[out.index >= pd.Timestamp(start)]


def roll_premiums(symbol: str, settings: Settings, end: pd.Timestamp, near: pd.Series) -> pd.Series:
    """log(new contract / old contract) at the settlement of each roll day: what the next holding period is charged.
    Both prices are of the same moment, so there is no clock noise."""
    f = _cur(settings, "futures_daily")
    f = f[f["symbol"].eq(symbol) & (f["date"] <= end) & f["source"].ne("in_mcx_fut_near")]
    px = f.set_index(["date", "contract_id"])["settle"]
    old = near.shift(1)
    at = near.index[near.ne(old) & old.notna()]
    return pd.Series([np.log(px[(d, near[d])] / px[(d, old[d])]) for d in at], index=at, dtype=float)


def advantage_per_roll(
    premium: pd.Series, daily_interest: pd.Series, roll_cost: pd.Series, etf_cost_pa: float
) -> pd.DataFrame:
    """One row per completed holding period (from one roll to the next): interest earned on the cash and the ETF cost
    saved, minus the premium paid for the new contract and the cost of the roll."""
    at = premium.index
    days = pd.Series(at, index=at).diff().shift(-1).dt.days
    out = pd.DataFrame({"until": pd.Series(at, index=at).shift(-1), "days": days})
    out["interest"] = daily_interest.cumsum().reindex(at).diff().shift(-1)
    out["etf_cost"] = etf_cost_pa * days / 365
    out["premium"] = premium
    out["roll_cost"] = roll_cost.reindex(at)
    out["advantage"] = out["interest"] + out["etf_cost"] - out["premium"] - out["roll_cost"]
    return out.dropna(subset=["until", "advantage"])


def holding_cost_advantage(
    metal: str = "gold", settings: Settings | None = None, etf_cost_pa: float = 0.008, *, case: Case | None = None,
    frozen: bool = False, start=None, end=None,
) -> pd.DataFrame:  # fmt: skip
    """How much cheaper it was to hold the metal through the future than through the ETF, per holding period, if the ETF
    follows gold in India less its yearly cost. Uses quoted prices of both contracts at each roll only, so the drift of
    the ETF price is left out: read it beside `compare`."""
    settings = settings or get_settings()
    case = case or Case()
    if case.roll_days not in (None, settings.params_v2.ROLL_DAYS):
        raise ValueError("only the standard roll day")
    _, symbol, name = METALS[metal]
    x = _inputs(metal, settings, study_end(settings, frozen, end), case)
    d = x["f"].index
    b = pd.read_parquet(settings.path("derived") / "basis" / "basis_daily.parquet")
    b = b[b["underlying"].eq(name) & (b["date"] <= x["end"])].set_index("date")["contract_id_1"].reindex(d)
    days = np.r_[0.0, np.diff(d.to_numpy()) / np.timedelta64(1, "D")]
    out = advantage_per_roll(
        roll_premiums(symbol, settings, x["end"], b),
        (1 - x["margin"]) * x["bill"] * days / 365,
        pd.Series((x["turn"] + 2 * x["half"]) / 1e4, index=d),
        etf_cost_pa,
    )
    return out if start is None else out[out.index >= pd.Timestamp(start)]


def cash_and_carry(
    metal: str = "silver", ticker: str | None = None, settings: Settings | None = None, cost_pa: float = 0.005
) -> pd.DataFrame:
    """Own the metal, sell the near future, roll. `ticker` = the ETF owned; None = metal at the MCX spot price minus
    `cost_pa` a year (storage, or a fund's running cost), for the years before the first silver ETF. `excess` is the
    return on the money tied up (metal plus margin) above T-bills, both legs' costs of the rolls included."""
    settings = settings or get_settings()
    x = _inputs(metal, settings)
    f, d = x["f"], x["f"].index
    days = np.r_[0.0, np.diff(d.to_numpy()) / np.timedelta64(1, "D")]
    if ticker is None:
        rel = (np.log(x["spot"]) - np.log(f["index"].ffill())).ffill().diff() - cost_pa * days / 365
    else:
        rel = _etf_against_future(ticker, f, settings, x["end"])
    fut = f["index"].ffill().pct_change()
    out = pd.DataFrame({"future": fut, "metal": np.exp(np.log1p(fut) + rel) - 1})
    out["roll_cost"] = np.where(f["roll"], x["turn"] + 2 * x["half"], 0.0) / 1e4
    out["bill"] = x["bill"] * days / 365
    out["excess"] = (out["metal"] - out["future"] - out["roll_cost"]) - (1 + x["margin"]) * out["bill"]
    return out


def summarise(x: pd.Series, settings: Settings, n_rep: int = 2000) -> dict:
    """Yearly mean of a daily excess return in %, with a month-block interval and the worst 12 months."""
    x = x.dropna()
    years = (x.index[-1] - x.index[0]).days / 365.25
    per_year = len(x) / years
    lo, hi = mean_ci(x, pd.Series(x.index), n_rep, settings.params.SEED)
    m = x.groupby(x.index.to_period("M")).sum()
    y = x.groupby(x.index.year).sum()
    return {
        "from": str(x.index[0].date()), "years": round(years, 1), "mean_pct": 100 * x.mean() * per_year,
        "lo": 100 * lo * per_year, "hi": 100 * hi * per_year, "years_positive": f"{int((y > 0).sum())}/{len(y)}",
        "worst_12m_pct": 100 * m.rolling(12).sum().min(),
    }  # fmt: skip
