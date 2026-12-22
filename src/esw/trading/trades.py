"""P14 T14.4: outcomes of the contra trades (Spec §4.19.1-§4.19.3), one instrument (or pair) at a time.

Timing, counted in rows of the instrument's trading-day index:

    signal t        everything in the condition is known by τ(t), the morning of t+1
    entry  e        close of t + ENTRY_LAG
    exit   x        first close in [e+1, e+HOLD_MAX] on which the exit is triggered, else e+HOLD_MAX

Exit target (REV_FRAC rule of §4.17.2 against the baseline frozen at t): the gap at close j satisfies
direction·(gap_j − base_t) ≤ (1 − REV_FRAC)·|gap_t − base_t|. `exit_exec_lag` sets when that is acted on:

    0 (Spec)       sell at the very close j that is observed. Needs NAV(j) at the close of j, which is not
                   published until that evening in either market: optimistic.
    1 (realistic)  act at the close of j+1. The entry close may already be such a j.

The exit at HOLD_MAX is known in advance and never delayed, so both variants look ahead ENTRY_LAG + HOLD_MAX rows.

P&L is measured on the tradable legs, never on the premium itself. Each leg starts at the same notional; its
gross return is side·(P_x/P_e − 1). Closing charges apply to the leg's value at exit. Prices must be NaN on
days when a leg cannot be executed (no trades, locked at the band). A missing entry price means no trade; a
missing exit price delays the exit to the next close on which every leg can be traded (`exit_delay`). If the full
window [t, e+HOLD_MAX] is not in the data the outcome is null, even if the target was hit earlier; otherwise
only the quick winners would survive at the end of a sample.

Sides (`TRADE_SIDES`), first leg then second leg, for direction = +1 (gap above baseline):

    T-RICH    ETF, near future        −1, +1    only direction +1 (premium)
    T-CHEAP   ETF, near future        +1, −1    only direction −1 (discount)
    T-PEER    rich ETF, cheap ETF     −1, +1    gap = premium difference, base = 0
    T-CARRY   spot proxy, future      +1, −1    reversed when futures are cheap (direction −1)
    T-BUYER   avoided ETF, future     −1, +1    futures route: hold the future now, buy the ETF at the exit. The
                                                ETF purchase cost is paid either way, so that leg is not charged.
                                                The wait and FoF routes are in `buyer_outcomes`.

Costs (bps of entry notional): `entry_cost`, `exit_cost` (charges and half-spread per leg), `roll_cost` (one sale and
one purchase of the future per roll while the position is open), `borrow` (short US ETF legs) and `financing`:
funding rate × calendar days/365 on net cash paid for ETF legs plus futures margin. `credit` is the interest on
cash released by selling an ETF (0 unless CostModel.short_credit_frac is set).
net = gross + credit − cost; `net_2x` doubles every cost and not the credit.

For decisions, net is split in two (P16): `gain_bps` = gross + credit − borrow − financing, what the position earns while
it is open, and the trading cost (entry, exit and roll). `known_cost_bps` is that trading cost as it can be stated on
day t: both sides of both legs at the charges and spreads of day t, plus every roll scheduled before the longest
possible exit. Expiries are fixed long in advance, so it uses nothing from after t. It is an upper estimate, because a
position closed early may not reach the roll.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from esw.trading.costs import DAYS_PER_YEAR, CostModel

TRADE_SIDES = {
    "T-RICH": (-1, 1),
    "T-CHEAP": (1, -1),
    "T-PEER": (-1, 1),
    "T-CARRY": (1, -1),
    "T-BUYER": (-1, 1),
}
REQUIRED_DIRECTION = {"T-RICH": 1, "T-CHEAP": -1, "T-PEER": 1, "T-BUYER": 1}
CAPACITY_WINDOW = 20  # trading days, §4.19.3
NOTIONAL = {"US": 1e6, "IN": 1e7}  # $1 million, ₹1 crore (§4.19.1)


@dataclass
class Leg:
    """One leg; arrays follow the instrument's trading-day index."""

    name: str
    kind: str  # etf | future
    instrument_type: str  # as in the cost schedule
    price: np.ndarray  # executable close, or the index of `held_contract_index`; NaN = cannot trade
    spread_bps: np.ndarray | None = None  # full bid-ask spread estimate known on each day
    traded_value: np.ndarray | None = None  # currency per day; NaN = no trades
    roll: np.ndarray | None = None  # True where the held contract is rolled at that close
    contract_value: np.ndarray | None = None  # currency per contract, for `per_contract` fees


@dataclass
class TradeData:
    """Market data of one trade on one instrument (T-PEER: one rich/cheap pair)."""

    instrument_id: str
    market: str  # US | IN
    trade: str  # key of TRADE_SIDES
    dates: pd.DatetimeIndex
    gap_bps: np.ndarray  # premium, premium difference or mispricing
    base_bps: np.ndarray  # baseline known at each day (0 for T-PEER)
    legs: tuple[Leg, Leg]
    funding_rate: np.ndarray | float  # per year, as a fraction, known on each day
    peer_id: str | None = None
    key: str = field(init=False)

    def __post_init__(self):
        if self.trade not in TRADE_SIDES:
            raise ValueError(f"unknown trade {self.trade}")
        self.key = "|".join([self.trade, self.instrument_id, self.peer_id or ""])
        self.dates = pd.DatetimeIndex(self.dates)
        n = len(self.dates)
        if not (self.dates.is_unique and self.dates.is_monotonic_increasing):
            raise ValueError("dates must be unique and increasing")
        self.gap_bps = np.asarray(self.gap_bps, float)
        self.base_bps = np.broadcast_to(np.asarray(self.base_bps, float), n)
        self.funding_rate = np.broadcast_to(np.asarray(self.funding_rate, float), n)
        for leg in self.legs:
            if leg.kind not in ("etf", "future"):
                raise ValueError(f"unknown leg kind {leg.kind}")
            for name in ("price", "spread_bps", "traded_value", "contract_value"):
                v = getattr(leg, name)
                if v is not None:
                    setattr(leg, name, np.broadcast_to(np.asarray(v, float), n))
            if leg.roll is not None:
                leg.roll = np.asarray(leg.roll, bool)
            if len(leg.price) != n or len(self.gap_bps) != n:
                raise ValueError("arrays must match the dates")


def held_contract_index(near: pd.Series, settle: pd.DataFrame) -> pd.DataFrame:
    """Price index of always holding the near contract, from same-contract prices only.

    `near`: contract id held from the close of each day onwards (the roll is done at the first close on which the
    id changes). `settle`: dates × contracts. Returns `index` (starts at 1) and `roll`. The price jump between two
    contracts is never booked as P&L."""
    near = near.dropna()
    settle = settle.reindex(near.index)
    ids = near.to_numpy()
    starts = [0, *(np.flatnonzero(ids[1:] != ids[:-1]) + 1)] if len(ids) else []
    idx = np.full(len(ids), np.nan)
    roll = np.zeros(len(ids), bool)
    level = 1.0
    for k, a in enumerate(starts):
        z = starts[k + 1] if k + 1 < len(starts) else len(ids) - 1
        px = settle[ids[a]].to_numpy(float)[a : z + 1]
        if not px[0] > 0 or not np.isfinite(px[-1] if k + 1 < len(starts) else 1.0):
            raise ValueError(
                f"{ids[a]}: no usable price on a roll day ({near.index[a]:%Y-%m-%d} or next roll)"
            )
        seg = level * px / px[0]
        idx[a : z + 1] = seg
        level = seg[-1]
        roll[a] = k > 0
    return pd.DataFrame({"index": idx, "roll": roll}, index=near.index)


def peer_condition(prem: pd.DataFrame, liquid: pd.DataFrame, peer_gap_bps: float) -> pd.DataFrame:
    """T-PEER condition: for each day and ETF, the cheapest liquid same-metal ETF and the premium gap to it.
    `prem`, `liquid`: dates × instruments of one metal. Rows with gap ≥ `peer_gap_bps` only."""
    p = prem.where(liquid.reindex_like(prem).fillna(False).astype(bool))
    p = p[p.notna().any(axis=1)]
    if p.empty:
        return pd.DataFrame(columns=["date", "instrument_id", "peer_id", "gap_bps"])
    gap = prem.loc[p.index].sub(p.min(axis=1), axis=0)
    long = gap.rename_axis(index="date", columns="instrument_id").stack().rename("gap_bps").reset_index()
    long["peer_id"] = long["date"].map(p.idxmin(axis=1))
    long = long[long["gap_bps"] >= peer_gap_bps]
    return long[["date", "instrument_id", "peer_id", "gap_bps"]].reset_index(drop=True)


def carry_condition(z, elev_z: float, exclude=None) -> np.ndarray:
    """T-CARRY condition |z| ≥ ELEV_Z on the mispricing z-score, not on excluded (expiry) days."""
    c = np.nan_to_num(np.abs(np.asarray(z, float))) >= elev_z
    return c if exclude is None else c & ~np.asarray(exclude, bool)


def capacity(td: TradeData, cap_frac: float) -> np.ndarray:
    """§4.19.3: cap_frac × median 20-day traded value (through t) of the thinner leg. Legs without traded-value
    data are skipped; NaN if no leg has any or the history is shorter than 20 days."""
    caps = [
        cap_frac * pd.Series(leg.traded_value).fillna(0).rolling(CAPACITY_WINDOW).median().to_numpy()
        for leg in td.legs
        if leg.traded_value is not None
    ]
    return np.minimum.reduce(caps) if caps else np.full(len(td.dates), np.nan)


def lot_rounded(notional, lot_value) -> np.ndarray:
    """Largest whole number of lots that fits in `notional`."""
    lot_value = np.asarray(lot_value, float)
    return np.floor(np.asarray(notional, float) / lot_value) * lot_value


def _next_true(mask: np.ndarray) -> np.ndarray:
    """Index of the first True at or after each position; len(mask) if none."""
    n = len(mask)
    at = np.where(mask, np.arange(n), n)
    return np.minimum.accumulate(at[::-1])[::-1]


def _take(x: np.ndarray, i: np.ndarray, ok: np.ndarray) -> np.ndarray:
    out = np.full(len(i), np.nan)
    out[ok] = x[i[ok]]
    return out


OUTCOME_COLUMNS = [
    "instrument_id",
    "peer_id",
    "market",
    "trade",
    "key",
    "hold_max",
    "exit_exec_lag",
    "date",
    "direction",
    "entry_date",
    "exit_date",
    "window_end",
    "signal_pos",
    "entry_pos",
    "exit_pos",
    "exit_reason",
    "exit_delay",
    "status",
    "gross_bps",
    "conv_bps",
    "entry_cost_bps",
    "exit_cost_bps",
    "roll_cost_bps",
    "borrow_bps",
    "financing_bps",
    "credit_bps",
    "cost_bps",
    "gain_bps",
    "known_cost_bps",
    "net_bps",
    "net_2x_bps",
    "capacity",
]


def trade_outcomes(
    td: TradeData,
    condition,
    costs: CostModel,
    hold_max: int,
    entry_lag: int,
    rev_frac: float,
    cap_frac: float,
    exit_exec_lag: int = 0,
) -> pd.DataFrame:
    """One row per day on which `condition` holds, as if each were traded on its own (§4.19.5).

    `status`: `ok`; `no_signal_data` (gap or baseline undefined at t); `wrong_direction` (e.g. a discount for
    T-RICH); `window_incomplete`; `no_entry_price`; `no_exit_price` (never tradable again). P&L is null unless
    `ok`. `conv_bps` is the part of the gross P&L explained by the gap closing between entry and exit; the rest is
    hedge error (Δbasis, clock mismatch). `window_end` is the date of t + ENTRY_LAG + HOLD_MAX."""
    if entry_lag < 1 or hold_max < 1 or exit_exec_lag not in (0, 1):
        raise ValueError("entry_lag and hold_max must be at least 1, exit_exec_lag 0 or 1")
    n = len(td.dates)
    dates = td.dates.to_numpy()
    t = np.flatnonzero(np.asarray(condition, bool))
    m = len(t)
    gap, base = td.gap_bps, td.base_bps[t]
    dev = gap[t] - base
    direction = np.sign(np.nan_to_num(dev)).astype(int)
    e = t + entry_lag
    end = e + hold_max
    priced = np.logical_and.reduce([np.isfinite(leg.price) for leg in td.legs])
    enterable = np.logical_and.reduce([np.nan_to_num(leg.price) > 0 for leg in td.legs])

    status = np.full(m, "ok", dtype=object)
    has_entry = np.zeros(m, bool)
    inside = end < n
    has_entry[inside] = enterable[e[inside]]
    status[~has_entry] = "no_entry_price"
    status[~inside] = "window_incomplete"
    want = REQUIRED_DIRECTION.get(td.trade)
    if want is not None:
        status[direction != want] = "wrong_direction"
    status[~np.isfinite(dev) | (direction == 0)] = "no_signal_data"
    ok = status == "ok"

    # first close at which the exit is executed: e+k with the target observed at e+k-exit_exec_lag
    planned = np.where(ok, end, 0)
    target = np.zeros(m, bool)
    level = (1 - rev_frac) * np.abs(dev) + 1e-9
    for k in range(1, hold_max + 1):
        g = _take(gap, e + k - exit_exec_lag, ok)
        with np.errstate(invalid="ignore"):
            hit = ok & ~target & (direction * (g - base) <= level)
        planned[hit] = (e + k)[hit]
        target |= hit
    nxt = _next_true(priced)
    x = np.where(ok, nxt[planned] if n else 0, 0)
    status[ok & (x >= n)] = "no_exit_price"
    ok = status == "ok"

    cal_days = np.zeros(m)
    cal_days[ok] = (dates[x[ok]] - dates[e[ok]]) / np.timedelta64(1, "D")
    io, eo, xo, to = np.flatnonzero(ok), e[ok], x[ok], t[ok]
    acc = {c: np.zeros(len(io)) for c in ("gross", "entry", "exit", "roll", "borrow", "financing", "credit")}
    known = np.zeros(len(io))
    rate = td.funding_rate[to]
    if np.isnan(rate).any():
        raise ValueError(f"{td.key}: funding rate missing on a signal day")
    per_year = cal_days[ok] / DAYS_PER_YEAR
    net_cash = np.zeros(len(io))
    flip = direction[ok] if td.trade == "T-CARRY" else np.ones(len(io), int)
    for j, leg in enumerate(td.legs):
        side = TRADE_SIDES[td.trade][j] * flip
        ratio = leg.price[xo] / leg.price[eo]
        acc["gross"] += side * (ratio - 1) * 1e4
        if leg.kind == "etf":
            net_cash += side
        if td.trade == "T-BUYER" and j == 0:
            continue  # the ETF is bought either way: no incremental charge

        def charge(action, i, leg=leg):
            cv = None if leg.contract_value is None else leg.contract_value[i]
            return costs.turnover_bps(td.market, leg.kind, leg.instrument_type, action, td.dates[i], cv)

        spread = np.full(n, np.nan) if leg.spread_bps is None else leg.spread_bps
        half = costs.half_spread_bps(td.market, spread)
        opening = np.where(side > 0, charge("buy", eo), charge("sell", eo))
        closing = np.where(side > 0, charge("sell", xo), charge("buy", xo))
        acc["entry"] += opening + half[to]
        acc["exit"] += (closing + half[to]) * np.abs(ratio)
        both = charge("buy", to) + charge("sell", to) + 2 * half[to]
        known += both
        if leg.kind == "future" and leg.roll is not None:
            sched = np.cumsum(leg.roll)
            known += both * (sched[end[ok] - 1] - sched[eo])
        if leg.kind == "etf":
            acc["borrow"] += np.where(side < 0, costs.borrow_bps(td.market, cal_days[ok]), 0.0)
        elif len(io):
            mf = costs.margin_frac(td.market, leg.instrument_type, td.dates[eo])
            acc["financing"] += mf * rate * per_year * 1e4
            if leg.roll is not None and leg.roll.any():
                r = np.flatnonzero(leg.roll & np.isfinite(leg.price))
                per_day = np.zeros(n)
                per_day[r] = (charge("buy", r) + charge("sell", r) + 2 * half[r]) * np.abs(leg.price[r])
                cum = np.cumsum(per_day)
                acc["roll"] += (cum[xo - 1] - cum[eo]) / leg.price[eo]
    acc["financing"] += np.maximum(net_cash, 0) * rate * per_year * 1e4
    acc["credit"] += np.maximum(-net_cash, 0) * costs.short_credit_frac * rate * per_year * 1e4
    cost = acc["entry"] + acc["exit"] + acc["roll"] + acc["borrow"] + acc["financing"]

    def full(v) -> np.ndarray:
        out = np.full(m, np.nan)
        out[io] = v
        return out

    nat = np.datetime64("NaT", "ns")
    ns = dates.astype("datetime64[ns]")

    def on(i, mask) -> np.ndarray:
        out = np.full(m, nat, dtype="datetime64[ns]")
        out[mask] = ns[i[mask]]
        return out

    reason = np.where(target, "target", "time").astype(object)
    reason[~ok] = None
    return pd.DataFrame(
        {
            "instrument_id": td.instrument_id,
            "peer_id": td.peer_id,
            "market": td.market,
            "trade": td.trade,
            "key": td.key,
            "hold_max": hold_max,
            "exit_exec_lag": exit_exec_lag,
            "date": ns[t],
            "direction": direction,
            "entry_date": on(e, e < n),
            "exit_date": on(x, ok),
            "window_end": on(end, inside),
            "signal_pos": t,
            "entry_pos": e,
            "exit_pos": pd.Series(x, dtype="Int64").where(pd.Series(ok)),
            "exit_reason": reason,
            "exit_delay": full((x - planned)[ok]),
            "status": status,
            "gross_bps": full(acc["gross"]),
            "conv_bps": full((direction * (_take(gap, e, ok) - _take(gap, x, ok)))[ok]),
            "entry_cost_bps": full(acc["entry"]),
            "exit_cost_bps": full(acc["exit"]),
            "roll_cost_bps": full(acc["roll"]),
            "borrow_bps": full(acc["borrow"]),
            "financing_bps": full(acc["financing"]),
            "credit_bps": full(acc["credit"]),
            "cost_bps": full(cost),
            "gain_bps": full(acc["gross"] + acc["credit"] - acc["borrow"] - acc["financing"]),
            "known_cost_bps": full(known),
            "net_bps": full(acc["gross"] + acc["credit"] - cost),
            "net_2x_bps": full(acc["gross"] + acc["credit"] - 2 * cost),
            "capacity": capacity(td, cap_frac)[t],
        }
    )[OUTCOME_COLUMNS]


def buyer_outcomes(
    instrument_id: str,
    market: str,
    dates: pd.DatetimeIndex,
    prem_bps,
    condition,
    hold_max: int,
    entry_lag: int,
    route: str = "wait",
    expense_diff_bps_pa: float = 0.0,
    halted=None,
) -> pd.DataFrame:
    """T-BUYER, routes `wait` (buy `hold_max` days after the entry close) and `fof` (buy the fund of funds at NAV
    at the entry close; `halted` = subscriptions known to be halted, row null). Same columns as `trade_outcomes`.

    gross = premium at the entry close − premium at the later close, i.e. relative to buying the ETF at once; the
    FoF route also pays its extra expense ratio. The NAV move while waiting is market exposure, not counted here.
    Both routes buy once, so no trading cost is incremental. The FoF route assumes its NAV excludes the premium."""
    if route not in ("wait", "fof"):
        raise ValueError("route must be wait or fof (futures route: trade_outcomes with T-BUYER)")
    dates = pd.DatetimeIndex(dates)
    ns = dates.to_numpy().astype("datetime64[ns]")
    prem = np.asarray(prem_bps, float)
    n = len(prem)
    t = np.flatnonzero(np.asarray(condition, bool))
    e, x = t + entry_lag, t + entry_lag + hold_max
    inside = x < n
    a, z = _take(prem, e, inside), _take(prem, x, inside)
    status = np.full(len(t), "ok", dtype=object)
    status[np.isnan(z)] = "no_exit_price"
    status[np.isnan(a)] = "no_entry_price"
    if route == "fof" and halted is not None:
        h = np.asarray(halted, bool)
        blocked = np.zeros(len(t), bool)
        blocked[inside] = h[e[inside]]
        status[blocked] = "fof_halted"
    status[~inside] = "window_incomplete"
    ok = status == "ok"
    days = np.zeros(len(t))
    days[ok] = (ns[x[ok]] - ns[e[ok]]) / np.timedelta64(1, "D")
    cost = expense_diff_bps_pa * days / DAYS_PER_YEAR if route == "fof" else np.zeros(len(t))
    out = pd.DataFrame(index=range(len(t)), columns=OUTCOME_COLUMNS)

    def on(i, mask):
        v = np.full(len(t), np.datetime64("NaT", "ns"))
        v[mask] = ns[i[mask]]
        return v

    out = out.assign(
        instrument_id=instrument_id,
        peer_id=None,
        market=market,
        trade="T-BUYER",
        key=f"T-BUYER|{instrument_id}|{route}",
        hold_max=hold_max,
        exit_exec_lag=0,
        date=ns[t],
        direction=1,
        entry_date=on(e, e < n),
        exit_date=on(x, ok),
        window_end=on(x, inside),
        signal_pos=t,
        entry_pos=e,
        exit_pos=pd.Series(x).astype("Int64").where(pd.Series(ok)),
        exit_reason=np.where(ok, "time", None),
        exit_delay=np.where(ok, 0.0, np.nan),
        status=status,
        gross_bps=np.where(ok, a - z, np.nan),
        conv_bps=np.where(ok, a - z, np.nan),
        cost_bps=np.where(ok, cost, np.nan),
        gain_bps=np.where(ok, a - z - cost, np.nan),
        known_cost_bps=np.where(ok, 0.0, np.nan),
        net_bps=np.where(ok, a - z - cost, np.nan),
        net_2x_bps=np.where(ok, a - z - 2 * cost, np.nan),
        financing_bps=np.where(ok, cost, np.nan),
        capacity=np.nan,
    )
    for c in ("entry_cost_bps", "exit_cost_bps", "roll_cost_bps", "borrow_bps", "credit_bps"):
        out[c] = np.where(ok, 0.0, np.nan)
    return out[OUTCOME_COLUMNS]


def trade_path(td: TradeData, o) -> pd.DataFrame:
    """Daily mark-to-market of one `ok` outcome row `o` (a namedtuple or Series of `trade_outcomes`), in bps of
    entry notional: `gross_bps`, `net_bps` increments by date from entry to exit. They sum to the row's gross and
    net. Opening, roll and closing costs are booked on their day; carry accrues by calendar day. A leg without a
    price is marked at its last one."""
    e, x = int(o.entry_pos), int(o.exit_pos)
    d = td.dates[e : x + 1]
    flip = o.direction if td.trade == "T-CARRY" else 1
    cum = np.zeros(len(d))
    rolls = np.zeros(len(d))
    for side, leg in zip(TRADE_SIDES[td.trade], td.legs, strict=True):
        p = pd.Series(leg.price[e : x + 1]).ffill().to_numpy()
        cum += side * flip * (p / p[0] - 1) * 1e4
        if leg.roll is not None:
            rolls[1:-1] += leg.roll[e + 1 : x]
    gross = np.diff(cum, prepend=0.0)
    cost = np.zeros(len(d))
    cost[0] += o.entry_cost_bps
    cost[-1] += o.exit_cost_bps
    if rolls.sum():
        cost += o.roll_cost_bps * rolls / rolls.sum()
    gaps = np.diff(d.to_numpy(), prepend=d.to_numpy()[:1]) / np.timedelta64(1, "D")
    cost += (o.borrow_bps + o.financing_bps - o.credit_bps) * gaps / gaps.sum()
    return pd.DataFrame({"date": d, "gross_bps": gross, "net_bps": gross - cost})
