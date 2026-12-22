"""P17: metal or futures? A daily rule for a gold fund that holds metal and may swap part of it for the MCX future (H-FUND).

**Signal.** `cheapness` of a contract = what a holder saves until its expiry if the future ends at the metal price: T-bill
interest to expiry minus the premium of the future over metal, in bps, averaged over the last `n_days` days and known
the day before. The future's price is the middle of the day's range (high + low) / 2: the metal price is polled at
midday and in the afternoon, the settlement is made at night, and the middle of the day halves that clock noise.

**Rule.** In metal: change to the future when cheapness is above `enter`. In the future: go back to metal when cheapness
is below `leave`. `roll_days` trading days before expiry the contract is changed if the next one is still at least
`leave` cheap; otherwise the money goes back to metal. A new position takes the first contract with more than
`fresh_days` trading days left, so that it is not rolled at once.

**Spreading.** A fund does not move everything on one evening. `spread` runs the same rule in equal parts, each part one day
later than the one before; this also averages out the hours between metal price and settlement.

**Money.** Decided on yesterday's numbers, traded at today's settlement and Indian spot price. Every change pays charges, the
half-spread of the future and `metal_cost_bps`; a contract change pays two futures legs. The exchange margin earns
nothing. Results are daily excess returns over holding metal, on the money that may switch.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.pricing.panel import _cur
from esw.trading.carry import METALS, Case, _inputs, study_end


@dataclass(frozen=True)
class Rule:
    n_days: int = 10
    enter: float = 40.0
    leave: float = -20.0
    roll_days: int = 5
    fresh_days: int = 12
    always: bool = False


@dataclass(frozen=True)
class Costs:
    half_bps: float = 5.0  # half-spread of the future, per leg
    metal_bps: float = 10.0  # one purchase or sale of metal
    haircut: float = 0.0  # yearly yield given up against the 91-day T-bill
    margin_earns: bool = False  # T-bills posted as margin
    custody_pa: float = 0.0  # yearly cost of keeping metal that is saved while in the future


@dataclass
class Market:
    """Everything the rule needs, by day; contracts are ordered by expiry."""

    dates: pd.DatetimeIndex
    contracts: list[str]
    log_future: np.ndarray  # days x contracts, settlement
    log_metal: np.ndarray
    cheap: np.ndarray  # days x contracts, bps, of the day itself
    days_left: np.ndarray  # trading days to expiry
    interest: np.ndarray  # yearly T-bill yield known the day before
    margin: np.ndarray
    one_way: np.ndarray  # charges of one futures leg, bps
    gap_days: np.ndarray  # calendar days since the row before
    log_mid: np.ndarray  # days x contracts, middle of the day's range
    signals: dict = field(default_factory=dict, init=False, repr=False)  # filled by `signal`


def load_market(
    metal: str = "gold", settings: Settings | None = None, *, frozen: bool = False, end=None
) -> Market:
    settings = settings or get_settings()
    _, symbol, _ = METALS[metal]
    x = _inputs(metal, settings, study_end(settings, frozen, end), Case())
    d = x["f"].index
    f = _cur(settings, "futures_daily")
    f = f[f["symbol"].eq(symbol) & (f["date"] <= x["end"])]
    # the full daily file wins over the copies that hold the nearest contract only
    f = f.assign(full=f["source"].eq("in_mcx_fut_samco")).sort_values("full")
    f = f.drop_duplicates(["contract_id", "date"], keep="last")
    traded = f["volume"].gt(0) & f["high"].gt(0) & f["low"].gt(0)
    f["mid"] = ((f["high"] + f["low"]) / 2).where(traded, f["settle"].where(~f["volume"].eq(0)))
    expiry = f.groupby("contract_id")["expiry"].first().sort_values()
    ids = list(expiry.index)

    def wide(col):
        return f.pivot(index="date", columns="contract_id", values=col).reindex(index=d, columns=ids)

    cal = _cur(settings, "calendar")
    days = pd.DatetimeIndex(cal[cal["market"].eq("XNSE") & cal["is_trading"]]["date"]).sort_values()
    left = np.column_stack(
        [days.searchsorted(e, side="right") - days.searchsorted(d, side="right") for e in expiry]
    )
    to_expiry = np.column_stack([(e - d).days for e in expiry]).astype(float)
    bill = x["bill"].to_numpy(float)
    s = x["spot"].astype(float)
    premium = np.log(wide("mid").to_numpy(float)) - np.log(s.to_numpy())[:, None]
    cheap = 1e4 * (np.log1p(bill[:, None] * to_expiry / 365) - premium)
    return Market(
        d, ids, np.log(wide("settle").ffill(limit=5).to_numpy(float)), np.log(s.ffill().to_numpy()),
        np.where(to_expiry > 0, cheap, np.nan), left, bill, np.asarray(x["margin"], float),
        np.broadcast_to(np.asarray(x["turn"], float) / 2, len(d)).copy(),
        np.r_[0.0, np.diff(d.to_numpy()) / np.timedelta64(1, "D")],
        np.log(wide("mid").ffill(limit=5).to_numpy(float)),
    )  # fmt: skip


def signal(m: Market, n_days: int) -> np.ndarray:
    """Average cheapness over the last `n_days` days, as known on the morning of each day. Kept per market."""
    if n_days not in m.signals:
        x = pd.DataFrame(m.cheap).rolling(n_days, min_periods=max(1, n_days // 2)).mean()
        m.signals[n_days] = x.shift(1).to_numpy()
    return m.signals[n_days]


def first_live(m: Market, more_than: int) -> np.ndarray:
    ok = (m.days_left > more_than) & np.isfinite(m.log_future)
    return np.where(ok.any(axis=1), ok.argmax(axis=1), -1)


def simulate(m: Market, rule: Rule | None = None, costs: Costs | None = None) -> pd.DataFrame:
    """Daily table: `excess` return over metal, `position` after the close (1 = future), `contract`, `signal` in bps for
    the contract held or offered, `cost`, and `action` (enter, leave, roll)."""
    rule, costs = rule or Rule(), costs or Costs()
    n, rows = len(m.dates), np.arange(len(m.dates))
    sig = signal(m, rule.n_days)
    near, fresh = first_live(m, rule.roll_days), first_live(m, max(rule.fresh_days, rule.roll_days))
    fresh = np.where(fresh < 0, near, fresh)
    s_near, s_fresh = (np.where(k >= 0, sig[rows, k], np.nan).tolist() for k in (near, fresh))
    step = np.diff(m.log_future, axis=0, prepend=np.nan) - np.diff(m.log_metal, prepend=np.nan)[:, None]
    earning = 1.0 if costs.margin_earns else 1 - m.margin
    cash = (earning * (m.interest - costs.haircut) + costs.custody_pa) * m.gap_days / 365
    leg = (m.one_way + costs.half_bps).tolist()
    near_l, fresh_l, expired = near.tolist(), fresh.tolist(), m.days_left <= rule.roll_days
    held, excess, cost = -1, np.zeros(n), np.zeros(n)
    pos, shown, action = np.full(n, -1), np.full(n, np.nan), [""] * n
    for t in range(1, n):
        if held >= 0:
            move = step[t, held]
            excess[t] = (0.0 if move != move else move) + cash[t]
        if held < 0:
            k, c = fresh_l[t], s_fresh[t]
            if k >= 0 and (rule.always or c > rule.enter):
                held, cost[t], action[t] = k, leg[t] + costs.metal_bps, "enter"
        elif expired[t, held]:
            k, c = near_l[t], s_near[t]
            if k >= 0 and (rule.always or c > rule.leave):
                held, cost[t], action[t] = k, 2 * leg[t], "roll"
            else:
                held, cost[t], action[t] = -1, leg[t] + costs.metal_bps, "leave"
        else:
            c = float(sig[t, held])
            if not rule.always and c < rule.leave:
                held, cost[t], action[t] = -1, leg[t] + costs.metal_bps, "leave"
        pos[t], shown[t] = held, c
    out = pd.DataFrame({"excess": excess - cost / 1e4, "position": (pos >= 0).astype(int)}, index=m.dates)
    out["contract"] = [m.contracts[k] if k >= 0 else None for k in pos]
    out["signal"], out["cost"], out["action"] = shown, cost, action
    return out


def cost_rule(m: Market, costs: Costs, n_days: int = 10) -> Rule:
    """Enter when the future is cheaper by more than one change in and one change out cost; leave when it is not cheaper."""
    return Rule(n_days, 2 * (float(np.mean(m.one_way)) + costs.half_bps + costs.metal_bps), 0.0)


def lagged(m: Market, days: int) -> Market:
    """The same market with every signal `days` days older."""
    return m if not days else replace(m, cheap=pd.DataFrame(m.cheap).shift(days).to_numpy())


def spread(m: Market, rule: Rule | None = None, costs: Costs | None = None, parts: int = 5) -> pd.DataFrame:
    """Average of `parts` equal parts that act 0, 1, 2, ... days after the signal. `position` is the share in futures,
    `cost` in bps of all the money that may switch."""
    runs = [simulate(lagged(m, k), rule, costs) for k in range(parts)]
    out = pd.DataFrame({c: sum(r[c] for r in runs) / parts for c in ("excess", "position", "cost")})
    first = runs[0]
    return out.assign(contract=first["contract"], signal=first["signal"], action=first["action"])


def pick_by_past(yearly: pd.DataFrame, first: int) -> pd.DataFrame:
    """`yearly`: settings x years, result of each. For each year from `first` on, the setting with the highest total
    over all earlier years, and what it earned in that year."""
    rows = []
    for y in [c for c in yearly.columns if c >= first]:
        past = yearly[[c for c in yearly.columns if c < y]].sum(axis=1)
        rows.append({"year": y, "setting": past.idxmax(), "result": yearly.loc[past.idxmax(), y]})
    return pd.DataFrame(rows)


__all__ = [
    "cost_rule",
    "first_live",
    "Costs",
    "Market",
    "Rule",
    "lagged",
    "load_market",
    "pick_by_past",
    "replace",
    "signal",
    "simulate",
    "spread",
]
