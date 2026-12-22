"""T-CARRY for owners: the cheapest way to own Indian gold or silver (Spec §4.19.1; D-048).

    ETF route      own the ETF
    futures route  own the near MCX future, keep the cash in 91-day T-bills, roll before expiry

Both routes own the same metal, so the difference between them is not a bet on its price. What drives it: the future
costs `term slope` a year, the cash earns the T-bill yield, and the ETF charges its running cost.

Costs: the futures route pays charges and the half-spread on both legs of every roll; its margin earns nothing; a
change of route pays one sale and one purchase. Before tax. Futures settle in the evening and the ETF closes at
15:30, which adds noise to single days but nothing over months.

`choose` is the rule: on each roll day it takes the route with the lower expected yearly cost, from the term slope
and the T-bill yield of the DAY BEFORE. It has no fitted number.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.dataset import assert_no_lockbox, dev_end
from esw.pricing.panel import _cur
from esw.trading.backtest import mean_ci
from esw.trading.costs import CostModel
from esw.trading.hedged import _future

METALS = {"gold": ("IN_GOLD", "GOLD", "mcx_gold"), "silver": ("IN_SILVER", "SILVER", "mcx_silver")}
ETF_CHARGES_BPS = 7.0  # one ETF trade: brokerage assumption and charges (reference/cost_schedule.csv)
ROLLS_PER_YEAR = {"gold": 6, "silver": 5}  # MCX contract calendar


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
    slope_pct: pd.Series, bill: pd.Series, roll: pd.Series, etf_cost_pa: float, roll_cost_pa: float, margin
) -> pd.Series:
    """True = futures route, decided on roll days with the day before's numbers and kept until the next roll.
    The first decision is made on the first day with data."""
    edge = (1 - margin) * bill - slope_pct / 100 + etf_cost_pa - roll_cost_pa
    known = edge.ffill(limit=5).shift(1)
    first = known.first_valid_index()
    at = pd.Series(np.asarray(roll, bool), index=slope_pct.index)
    if first is not None:
        at.loc[first] = True
    return (known > 0).where(at & known.notna()).ffill()


def _inputs(metal: str, settings: Settings) -> dict:
    """Held-contract index, T-bill yield known the day before, roll charges and margin, development period."""
    _, symbol, name = METALS[metal]
    end = dev_end("IN", settings)
    cm = CostModel.from_settings(
        pd.read_csv(settings.path("reference") / "cost_schedule.csv", dtype=str), settings
    )
    f = _future(symbol, settings, end)
    d = f.index
    s = _cur(settings, "series_daily")
    r = s[s["series_id"].eq("in_tbill91")].set_index("date")["value"].sort_index() / 100
    turn = sum(cm.turnover_bps("IN", "future", "commodity_future", a, d) for a in ("buy", "sell"))
    b = pd.read_parquet(settings.path("derived") / "basis" / "basis_daily.parquet")
    b = b[b["underlying"].eq(name) & (b["date"] <= end)].set_index("date").reindex(d)
    return {
        "f": f, "bill": r.reindex(r.index.union(d)).ffill().reindex(d).shift(1).bfill(), "turn": turn,
        "half": cm.half_spread_bps("IN", np.full(len(d), np.nan)), "slope": b["slope"], "spot": b["S"],
        "margin": cm.margin_frac("IN", "commodity_future", d), "end": end,
    }  # fmt: skip


def _etf_against_future(ticker: str, f: pd.DataFrame, settings: Settings, end: pd.Timestamp) -> pd.Series:
    """Daily log return of the ETF minus the future, from traded closes. A day without trades delays the move, it is
    never lost."""
    ids = _cur(settings, "instrument").set_index("ticker")["instrument_id"]
    p = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=["instrument_id", "date", "close", "traded_value"],
        filters=[("instrument_id", "==", ids[ticker]), ("date", "<=", end)],
    )
    assert_no_lockbox(p, settings)
    px = p[p["traded_value"].gt(0)].set_index("date")["close"].reindex(f.index)
    return (np.log(px) - np.log(f["index"].ffill())).ffill().diff()


def compare(
    metal: str = "gold", ticker: str = "GOLDBEES", settings: Settings | None = None,
    etf_cost_pa: float = 0.008, etf_half_bps: float = 10.0,
) -> pd.DataFrame:  # fmt: skip
    """Daily returns of both routes and of the rule, development period."""
    settings = settings or get_settings()
    x = _inputs(metal, settings)
    f, d = x["f"], x["f"].index
    out = futures_route(f["index"], f["roll"], x["bill"], x["margin"], x["turn"], x["half"])
    out["etf"] = np.exp(np.log1p(out["future"]) + _etf_against_future(ticker, f, settings, x["end"])) - 1
    out["excess"] = out["ret"] - out["etf"]  # futures route minus ETF route
    out["slope_pct"], out["bill_pct"] = x["slope"], 100 * x["bill"]
    roll_pa = ROLLS_PER_YEAR[metal] * float(np.mean(x["turn"] + 2 * x["half"])) / 1e4
    out["use_future"] = choose(x["slope"], x["bill"], f["roll"], etf_cost_pa, roll_pa, x["margin"])
    use = out["use_future"].astype(float)
    switch = use.diff().abs().eq(1) * (x["turn"] / 2 + x["half"] + etf_half_bps + ETF_CHARGES_BPS) / 1e4
    out["rule_excess"] = (out["excess"] * use - switch).where(use.notna() & out["excess"].notna())
    out.index = pd.DatetimeIndex(d)
    return out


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
