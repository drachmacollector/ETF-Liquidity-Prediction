"""P16 T16.3: trading backtest engine (Spec §9.2, §9.5).

`run` turns out-of-sample predictions into signals with a frozen rule, looks up each signal's outcome (computed by
`esw.trading.trades`, costs included), keeps one open position per instrument and trade type, and reports.

No look-ahead by construction:
* predictions must carry `oos = True` on every row, and lockbox rows raise unless `frozen=True`;
* the rule sees the predictions only, never the outcomes;
* a new signal is taken only if the previous position was closed at or before the close of the signal day t. A
  position still open at the decision time blocks the signal, even if it happens to close at the entry close;
* before MI-11, signals whose longest possible holding window crosses the development end are dropped.

Conventions: fixed notional per position (₹1 crore or $1 million), no reinvestment. Equity is the running sum of
daily P&L; drawdown is measured from its peak (starting at 0), in bps of one position's notional. Sharpe is
mean/std of daily P&L over all trading days of the test period, idle days included, times √252.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.bootstrap import ci, mean_boot
from esw.evaluation.dataset import assert_no_lockbox, dev_end
from esw.trading.trades import NOTIONAL, TradeData, trade_path

TRADING_DAYS_PER_YEAR = 252
PNL_VARIANTS = {"net": "net_bps", "gross": "gross_bps", "net_2x": "net_2x_bps"}


@dataclass
class BacktestResult:
    trades: pd.DataFrame  # one row per executed signal
    daily: pd.DataFrame  # trade, date, gross_bps, net_bps, open_positions, equity_bps, equity_ccy
    metrics: pd.DataFrame  # one row per trade type
    skipped: pd.DataFrame  # signals not traded, with `skip_reason`


def rule_always(predictions: pd.DataFrame) -> pd.Series:
    """B-ALWAYS: trade every row offered."""
    return pd.Series(True, index=predictions.index)


def rule_threshold(p_col: str, thr: float, edge_col: str, edge_min_bps: float) -> Callable:
    """§4.21 rule: probability ≥ threshold and expected net edge ≥ minimum. Missing values give no signal."""

    def rule(predictions: pd.DataFrame) -> pd.Series:
        return (predictions[p_col] >= thr) & (predictions[edge_col] >= edge_min_bps)

    return rule


def one_position_at_a_time(signals: pd.DataFrame) -> np.ndarray:
    """True for the signals taken, in date order, per (instrument_id, trade): signal_pos ≥ last exit_pos."""
    s = signals.reset_index(drop=True)
    taken = np.zeros(len(s), bool)
    sig, ext = s["signal_pos"].to_numpy(int), s["exit_pos"].to_numpy(int)
    for idx in s.groupby(["instrument_id", "trade"], sort=False).indices.values():
        free_from = -1
        for i in idx[np.argsort(sig[idx], kind="stable")]:
            if sig[i] >= free_from:
                taken[i] = True
                free_from = ext[i]
    return taken


def max_drawdown(pnl: np.ndarray) -> float:
    """Largest fall of the running sum from its peak, the start (0) included. Non-negative."""
    eq = np.concatenate([[0.0], np.cumsum(pnl)])
    return float(np.max(np.maximum.accumulate(eq) - eq))


def sharpe(pnl: np.ndarray) -> float:
    sd = np.std(pnl, ddof=1) if len(pnl) > 1 else 0.0
    return float(np.mean(pnl) / sd * np.sqrt(TRADING_DAYS_PER_YEAR)) if sd > 1e-12 else float("nan")


def mean_ci(x: pd.Series, dates: pd.Series, n_rep: int, seed: int) -> tuple[float, float]:
    """Month-block bootstrap 95% interval of the mean, blocks = calendar month of the signal."""
    if x.empty:
        return float("nan"), float("nan")
    months = pd.Series(pd.DatetimeIndex(dates).to_period("M").astype(str))
    return ci(mean_boot(x.to_numpy(float), months, n_rep, seed)[:, 0])


def _daily(tr: pd.DataFrame, data: Mapping[str, TradeData], days: pd.DatetimeIndex) -> pd.DataFrame:
    """Daily P&L summed over positions; a trade without market data is booked at its exit."""
    pnl = pd.DataFrame(0.0, index=days, columns=["gross_bps", "net_bps"])
    opened = np.zeros(len(days) + 1)
    first, last = days.get_indexer(tr["entry_date"]), days.get_indexer(tr["exit_date"])
    if (first < 0).any() or (last < 0).any():
        raise ValueError("`days` does not cover every day of the traded positions")
    np.add.at(opened, first, 1)  # held from the entry close to the exit close
    np.add.at(opened, last, -1)
    known = tr["key"].isin(list(data)).to_numpy(bool)
    values = pnl.to_numpy(copy=True)
    np.add.at(values, last[~known], tr.loc[~known, ["gross_bps", "net_bps"]].to_numpy(float))
    for o in tr[known].itertuples(index=False):
        p = trade_path(data[o.key], o).set_index("date")
        at = days.get_indexer(p.index)
        if (at < 0).any():
            raise ValueError("`days` does not cover every day of the traded positions")
        values[at] += p.to_numpy()
    pnl[:] = values
    pnl["open_positions"] = np.cumsum(opened)[:-1].round().astype(int)
    pnl["equity_bps"] = pnl["net_bps"].cumsum()
    return pnl.rename_axis("date").reset_index()


def _metrics(tr: pd.DataFrame, daily: pd.DataFrame, notional: float, n_rep: int, seed: int) -> dict:
    n, net = len(tr), tr["net_bps"]
    years = len(daily) / TRADING_DAYS_PER_YEAR
    cap = tr["capacity"].astype(float)
    cap_pnl = net * cap / 1e4
    out = {
        "n_signals": n,
        "n_instruments": tr["instrument_id"].nunique(),
        "n_months": pd.DatetimeIndex(tr["date"]).to_period("M").nunique(),
        "hit_rate": float((net > 0).mean()) if n else float("nan"),
    }
    for name, col in PNL_VARIANTS.items():
        out[f"mean_{name}_bps"] = float(tr[col].mean())
        out[f"median_{name}_bps"] = float(tr[col].median())
        out[f"mean_{name}_lo"], out[f"mean_{name}_hi"] = mean_ci(tr[col], tr["date"], n_rep, seed)
    out |= {
        "mean_cost_bps": float(tr["cost_bps"].mean()),
        "total_net_ccy": float(net.sum() / 1e4 * notional),
        "sharpe": sharpe(daily["net_bps"].to_numpy()),
        "max_drawdown_bps": max_drawdown(daily["net_bps"].to_numpy()),
        # value traded per year (both legs, both sides) as a multiple of one position's notional
        "turnover_per_year": 4 * n / years if years else float("nan"),
        "exposure": float((daily["open_positions"] > 0).mean()),
        "mean_open_positions": float(daily["open_positions"].mean()),
        "max_open_positions": int(daily["open_positions"].max()) if len(daily) else 0,
        "median_hold_days": float((tr["exit_pos"] - tr["entry_pos"]).astype(float).median()),
        "share_target_exit": float((tr["exit_reason"] == "target").mean()) if n else float("nan"),
        "median_capacity_ccy": float(cap.median()),
        "total_net_at_capacity_ccy": float(cap_pnl.sum()) if cap.notna().any() else float("nan"),
        "n_without_capacity": int(cap.isna().sum()),
    }
    return out


def run(
    predictions: pd.DataFrame,
    signal_rule: Callable[[pd.DataFrame], pd.Series],
    outcomes: pd.DataFrame,
    trade_data: Mapping[str, TradeData] | None = None,
    days: pd.DatetimeIndex | None = None,
    settings: Settings | None = None,
    frozen: bool = False,
    n_rep: int | None = None,
    seed: int | None = None,
    notional: float | None = None,
) -> BacktestResult:
    """Backtest one market and one HOLD_MAX.

    `predictions`: `instrument_id`, `date` (signal day t), `oos` (all True) and what the rule needs; with a `trade`
    column a prediction applies to that trade type only. `outcomes`: rows of `trade_outcomes`/`buyer_outcomes`.
    `trade_data`: `TradeData` by `key`, for daily mark-to-market. `days`: trading days of the test period (default:
    the dates of predictions and trades, which understates idle days if predictions are sparse). `notional`: money per
    position (default §4.19.1); it only scales the amounts in currency."""
    settings = settings or get_settings()
    n_rep = n_rep or settings.params.BOOT_N
    seed = settings.params.SEED if seed is None else seed
    trade_data = trade_data or {}
    if "oos" not in predictions or not predictions["oos"].eq(True).all():
        raise ValueError("predictions need a column `oos` that is True on every row (out-of-sample only)")
    for col in ("market", "hold_max", "exit_exec_lag"):
        if outcomes[col].nunique() > 1:
            raise ValueError(f"one {col} per backtest")
    if not frozen:
        assert_no_lockbox(predictions, settings)
    join = ["instrument_id", "date"] + (["trade"] if "trade" in predictions else [])
    if predictions.duplicated(join).any() or outcomes.duplicated(["key", "date"]).any():
        raise ValueError("duplicate predictions or outcomes")
    fires = pd.Series(signal_rule(predictions), index=predictions.index).fillna(False).astype(bool)
    sig = predictions.loc[fires, join].merge(outcomes, on=join, how="inner")
    if sig.duplicated(["instrument_id", "trade", "date"]).any():
        raise ValueError("several outcomes for one signal (e.g. two T-BUYER routes): run them separately")
    sig = sig.sort_values(["date", "instrument_id", "trade"]).reset_index(drop=True)
    sig["skip_reason"] = sig["status"].where(sig["status"] != "ok")
    if not frozen and len(sig):
        end = dev_end(sig["market"].iloc[0], settings)
        # by window, not by realised exit: keeping only the early exits would select winners
        cross = (sig["window_end"] > end) | (sig["exit_date"] > end)
        sig.loc[cross, "skip_reason"] = "crosses_development_end"
    good = sig["skip_reason"].isna()
    taken = one_position_at_a_time(sig[good])
    sig.loc[good[good].index[~taken], "skip_reason"] = "position_open"
    tr = sig[sig["skip_reason"].isna()].drop(columns="skip_reason").reset_index(drop=True)
    skipped = sig[sig["skip_reason"].notna()].reset_index(drop=True)

    if days is None:
        parts = [predictions["date"], tr["entry_date"], tr["exit_date"]]
        parts += [pd.Series(trade_data[k].dates) for k in tr["key"].unique() if k in trade_data]
        days = pd.DatetimeIndex(pd.concat(parts).dropna().unique())
        last = max(predictions["date"].max(), tr["exit_date"].max() if len(tr) else pd.Timestamp.min)
        days = days[(days >= predictions["date"].min()) & (days <= last)]
    days = pd.DatetimeIndex(days).unique().sort_values()
    if notional is None:
        notional = NOTIONAL[outcomes["market"].iloc[0]] if len(outcomes) else float("nan")
    daily, metrics = [], []
    for trade in sorted(outcomes["trade"].unique()):
        x = tr[tr["trade"] == trade]
        d = _daily(x, trade_data, days)
        d["equity_ccy"] = d["equity_bps"] / 1e4 * notional
        d.insert(0, "trade", trade)
        daily.append(d)
        n_skip = skipped[skipped["trade"] == trade]["skip_reason"].value_counts().to_dict()
        metrics.append({"trade": trade} | _metrics(x, d, notional, n_rep, seed) | {"skipped": n_skip})
    return BacktestResult(tr, pd.concat(daily) if daily else pd.DataFrame(), pd.DataFrame(metrics), skipped)
