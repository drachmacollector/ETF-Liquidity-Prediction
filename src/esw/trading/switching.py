"""Switching between same-metal Indian ETFs (T-PEER, Spec §4.19): development-period after-cost study.

A signal on day t: the rich fund's premium exceeds that of the cheapest liquid same-metal fund by at least the
threshold. The switch is done at the close of t+1 on both funds and valued at traded closes. Two views:

    holder      already owns the rich fund: one sale and one purchase, no trade back (that is the cost of switching)
    round_trip  a desk that opens the pair and closes it after the holding period: four trades

`liquid` = median 20-day traded value through t >= the floor, on both funds. Each rich fund has at most one open
switch at a time. Spread cases: `edge` (daily-price estimate, tends to be too high for busy funds) and `floor`
(MIN_HALF_SPREAD_BPS a side, too low for thin funds); the truth lies between them.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.dataset import assert_no_lockbox, dev_end
from esw.pricing.panel import _cur
from esw.trading.backtest import mean_ci, one_position_at_a_time
from esw.trading.costs import CostModel
from esw.trading.trades import Leg, TradeData, peer_condition, trade_outcomes

NEVER = 1e6  # rev_frac so large that the target exit is never met: hold for the full period


def load_wide(group: str, settings: Settings) -> dict[str, pd.DataFrame]:
    cols = ["instrument_id", "date", "group", "prem_bps", "close", "traded_value", "lock_class"]
    p = pd.read_parquet(settings.path("derived") / "pricing" / "pricing_panel.parquet", columns=cols)
    p = p[p["group"].eq(group) & (p["date"] <= dev_end("IN", settings))]
    assert_no_lockbox(p, settings)
    f = pd.read_parquet(
        settings.path("derived") / "features" / "features_in.parquet",
        columns=["instrument_id", "date", "f4_edge_spread21"],
    )
    p = p.merge(f, on=["instrument_id", "date"], how="left")
    traded = p["traded_value"].fillna(0).gt(0) & p["lock_class"].ne("confirmed_locked")
    p["px"] = p["close"].where(traded)
    out = {
        c: p.pivot(index="date", columns="instrument_id", values=c).sort_index()
        for c in ("prem_bps", "px", "traded_value", "f4_edge_spread21")
    }
    r = _cur(settings, "series_daily")
    r = r[r["series_id"].eq("in_tbill91")].set_index("date")["value"].sort_index() / 100
    idx = out["px"].index
    out["funding"] = r.reindex(r.index.union(idx)).ffill().reindex(idx)
    return out


def outcomes(
    w: dict[str, pd.DataFrame],
    costs: CostModel,
    settings: Settings,
    holds=(5, 10, 20),
    min_gap: float = 50,
    floor_inr: float = 1e6,
) -> pd.DataFrame:
    """Every signal with its gross, cost and net result for each holding period and spread case."""
    v2 = settings.params_v2
    adv = w["traded_value"].fillna(0).rolling(20, min_periods=20).median()
    liq = adv >= floor_inr
    cond = peer_condition(w["prem_bps"].where(liq), liq, min_gap)
    cond = cond[cond["instrument_id"] != cond["peer_id"]]
    dates, frames = w["px"].index, []
    for (rich, cheap), g in cond.groupby(["instrument_id", "peer_id"]):
        flag = dates.isin(g["date"])
        gap = (w["prem_bps"][rich] - w["prem_bps"][cheap]).to_numpy()
        for case in ("edge", "floor"):
            legs = tuple(
                Leg(
                    k,
                    "etf",
                    "etf_commodity",
                    w["px"][k].to_numpy(),
                    w["f4_edge_spread21"][k].to_numpy() if case == "edge" else None,
                    w["traded_value"][k].to_numpy(),
                )
                for k in (rich, cheap)
            )
            td = TradeData(rich, "IN", "T-PEER", dates, gap, 0.0, legs, w["funding"].to_numpy(), cheap)
            for h in holds:
                o = trade_outcomes(td, flag, costs, h, v2.ENTRY_LAG, NEVER, v2.CAP_FRAC)
                o["gap_bps"] = gap[o["signal_pos"]]
                frames.append(o[o["status"].eq("ok")].assign(spread_case=case))
    out = pd.concat(frames, ignore_index=True)
    out["net_holder"] = out["gross_bps"] - out["entry_cost_bps"]
    out["net_round_trip"] = out["net_bps"]
    return out


def summarise(
    o: pd.DataFrame, settings: Settings, gaps=(50, 100, 150, 200), n_rep: int = 2000
) -> pd.DataFrame:
    rows = []
    for (h, case), x in o.groupby(["hold_max", "spread_case"]):
        for thr in gaps:
            s = x[x["gap_bps"] >= thr].sort_values(["instrument_id", "date"]).copy()
            s["key"] = s["instrument_id"]  # one open switch per rich fund, whichever peer it goes to
            s = s[one_position_at_a_time(s)]
            if len(s) < 10:
                continue
            row = {"hold": h, "spread": case, "min_gap": thr, "n": len(s)}
            row["months"] = s["date"].dt.to_period("M").nunique()
            row["gross"], row["switch_cost"] = s["gross_bps"].mean(), s["entry_cost_bps"].mean()
            for v in ("net_holder", "net_round_trip"):
                lo, hi = mean_ci(s[v], s["date"], n_rep, settings.params.SEED)
                row |= {v: s[v].mean(), f"{v}_lo": lo, f"{v}_hi": hi, f"{v}_hit": (s[v] > 0).mean()}
            row["capacity_lakh"] = s["capacity"].median() / 1e5
            rows.append(row)
    return pd.DataFrame(rows)


def study(group: str = "IN_GOLD", floor_inr: float = 1e6, settings: Settings | None = None):
    settings = settings or get_settings()
    sched = pd.read_csv(settings.path("reference") / "cost_schedule.csv", dtype=str)
    costs = CostModel.from_settings(sched, settings)
    o = outcomes(load_wide(group, settings), costs, settings, floor_inr=floor_inr)
    assert np.isfinite(o["net_bps"]).all()
    return o, summarise(o, settings)
