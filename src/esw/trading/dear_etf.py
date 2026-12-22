"""P17: the ETF you hold is dear: sell it, buy the future, keep the cash in T-bills, change back later (H-TRADE).

**Rule (`DearRule`).** The premium is positive and at least `gap_bps` above its usual level, the fund trades at least
Rs 10 lakh a day, and one ETF trade of this size costs at most `max_cost_bps` (known that day). Out at the close of the next
day, back after `hold` trading days. One open trade per fund.

**Money.** Traded closes of the ETF, settlement prices of a contract that fits the order (`CONTRACTS`), charges, spreads,
contract changes. The money from the sale earns the T-bill yield except for the margin, because the seller owns the ETF
and gets the cash. The other side (buy a cheap ETF, sell the future) ties up money and is shown for comparison
only: `side=-1`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from esw.basis.core import near_next
from esw.config import Settings, get_settings
from esw.evaluation.dataset import assert_no_lockbox
from esw.pricing.panel import _cur
from esw.trading.backtest import mean_ci
from esw.trading.costs import CostModel
from esw.trading.labels import LIQUID_INR, _costs, _panel, _rate
from esw.trading.spread import load_model, study_spreads
from esw.trading.trades import held_contract_index

# order size -> (cost column, contract per metal, half-spread of that contract in bps)
CONTRACTS = {
    "Rs 1 lakh": ("small_1L", {"IN_GOLD": "GOLDGUINEA", "IN_SILVER": "SILVERMIC"}, 10.0),
    "Rs 10 lakh": ("central_10L", {"IN_GOLD": "GOLDM", "IN_SILVER": "SILVERM"}, 5.0),
}
MARGIN = 0.07


@dataclass(frozen=True)
class DearRule:
    gap_bps: float = 200.0
    max_cost_bps: float = 30.0
    hold: int = 20
    side: int = 1


def contract_index(symbol: str, settings: Settings, end: pd.Timestamp) -> pd.DataFrame:
    """Log price index of always holding the near contract of `symbol` (changed ROLL_DAYS before expiry), and the days
    on which it is changed."""
    f = _cur(settings, "futures_daily")
    f = f[f["symbol"].eq(symbol) & f["date"].le(end) & f["source"].eq("in_mcx_fut_samco") & f["settle"].gt(0)]
    cal = _cur(settings, "calendar")
    days = pd.DatetimeIndex(cal[cal["market"].eq("XNSE") & cal["is_trading"]]["date"]).sort_values()
    near = near_next(f, days, settings.params_v2.ROLL_DAYS).set_index("date")["contract_id_1"]
    h = held_contract_index(near, f.pivot(index="date", columns="contract_id", values="settle"))
    return pd.DataFrame({"log": np.log(h["index"]), "roll": h["roll"].astype(int)})


def fund_days(size: str, groups=("IN_GOLD",), settings: Settings | None = None) -> list[dict]:
    """One dictionary of daily arrays per fund: what is known on the day, prices, and costs for this order size."""
    settings = settings or get_settings()
    col, symbols, half = CONTRACTS[size]
    cm, model = _costs(settings), load_model(settings)
    tick = _cur(settings, "instrument").set_index("instrument_id")["ticker"]
    out = []
    for group in groups:
        p = _panel(settings, "IN", [group])
        assert_no_lockbox(p, settings)
        fut = contract_index(symbols[group], settings, p["date"].max())
        for iid, g in p.groupby("instrument_id"):
            g = g.set_index("date").loc[fut.index[0] :]
            if len(g) < 60:
                continue
            traded = g["traded_value"].fillna(0).gt(0) & g["lock_class"].ne("confirmed_locked")
            px = np.log(g["close"].where(traded))
            adv = g["traded_value"].fillna(0).rolling(20, min_periods=20).median()
            out.append(
                {
                    "fund": tick[iid], "group": group, "date": g.index.to_numpy(),
                    "gap": g["dev_bps"].where(np.sign(g["prem_bps"]).eq(np.sign(g["dev_bps"]))).to_numpy(float),
                    "liquid": adv.ge(LIQUID_INR).to_numpy(), "etf": px.to_numpy(), "etf_last": px.ffill().to_numpy(),
                    "future": fut["log"].reindex(g.index).ffill().to_numpy(),
                    "rolls": fut["roll"].reindex(g.index).fillna(0).cumsum().to_numpy(),
                    "one_way": study_spreads(iid, g.index, model)[col] / 2,
                    "etf_fee": _fee(cm, "etf", "etf_commodity", g.index),
                    "future_turn": _fee(cm, "future", "commodity_future", g.index) + 2 * half,
                    "bill": _rate(settings, "in_tbill91", g.index),
                }
            )  # fmt: skip
    return out


def _fee(cm: CostModel, kind: str, itype: str, days) -> np.ndarray:
    return np.asarray(sum(cm.turnover_bps("IN", kind, itype, a, days) for a in ("buy", "sell")), float)


def trades(funds: list[dict], rule: DearRule) -> pd.DataFrame:
    """Non-overlapping trades per fund; all amounts in bps of the order."""
    rows, s = [], rule.side
    for f in funds:
        gap, px, last, fut = s * f["gap"], f["etf"], f["etf_last"], f["future"]
        n, t = len(px), 0
        while t < n - rule.hold - 1:
            e = t + 1
            if not (
                f["liquid"][t]
                and gap[t] >= rule.gap_bps
                and f["one_way"][t] <= rule.max_cost_bps
                and np.isfinite(px[e])
                and np.isfinite(fut[e])
            ):
                t += 1
                continue
            x = e + rule.hold
            while x < n - 1 and not np.isfinite(px[x]):
                x += 1
            days = (f["date"][x] - f["date"][e]) / np.timedelta64(1, "D")
            move = s * 1e4 * (np.expm1(fut[x] - fut[e]) - np.expm1(last[x] - px[e]))
            cash = 1e4 * f["bill"][t] * days / 365 * ((1 - MARGIN) if s == 1 else -(1 + MARGIN))
            changes = 1 + f["rolls"][x - 1] - f["rolls"][e]
            cost = f["etf_fee"][t] + 2 * f["one_way"][t] + f["future_turn"][t] * changes
            rows.append(
                (
                    f["fund"],
                    f["group"],
                    f["date"][t],
                    f["date"][x],
                    gap[t],
                    move,
                    cash,
                    cost,
                    move + cash - cost,
                )
            )
            t = x
    cols = ["fund", "group", "date", "exit", "gap", "price_gain", "interest", "cost", "net"]
    return pd.DataFrame(rows, columns=cols)


def describe_trades(b: pd.DataFrame, seed: int, n_rep: int = 1000) -> dict:
    if b.empty:
        return {"trades": 0}
    lo, hi = mean_ci(b["net"], b["date"], n_rep, seed)
    late = b[b["date"].ge("2021-01-01")]
    return {
        "trades": len(b), "months": b["date"].dt.to_period("M").nunique(), "price gain": b["price_gain"].mean(),
        "interest": b["interest"].mean(), "cost": b["cost"].mean(), "after costs": b["net"].mean(),
        "range": f"{lo:.0f} to {hi:.0f}", "won": f"{(b['net'] > 0).mean():.0%}", "trades from 2021": len(late),
        "after costs from 2021": late["net"].mean(),
    }  # fmt: skip
