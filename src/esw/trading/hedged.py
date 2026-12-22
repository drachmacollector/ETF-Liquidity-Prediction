"""T-RICH and T-CHEAP against the near MCX future (Spec §4.19.1): development-period after-cost study.

    T-RICH   ETF premium elevated  -> sell the ETF, buy the near future
    T-CHEAP  ETF discount elevated -> buy the ETF, sell the near future

Entry at the close of t+1; exit one close after the target is seen (D-040) or at HOLD_MAX. ETF legs trade at the
15:30 close, futures at the evening settlement: a zero-mean clock error in single trades. Unlike a pair of ETFs,
this trade also earns or pays the change in the Indian premium over futures, which is what the panel asked about.
ETF costs come from NSE's measured impact cost (`esw.trading.spread`), for orders of INR 1 lakh and 10 lakh.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.dataset import assert_no_lockbox, dev_end
from esw.pricing.panel import _cur
from esw.trading.backtest import mean_ci, one_position_at_a_time
from esw.trading.costs import CostModel
from esw.trading.spread import load_model, study_spreads
from esw.trading.trades import Leg, TradeData, held_contract_index, trade_outcomes


def _future(symbol: str, settings: Settings, end: pd.Timestamp) -> pd.DataFrame:
    fut = _cur(settings, "futures_daily")
    # the near-only silver series cannot be rolled at real prices, so it is not traded (D-046)
    fut = fut[fut["symbol"].eq(symbol) & (fut["date"] <= end) & fut["source"].ne("in_mcx_fut_near")]
    b = pd.read_parquet(settings.path("derived") / "basis" / "basis_daily.parquet")
    name = {"GOLD": "mcx_gold", "SILVER": "mcx_silver"}[symbol]
    near = b[b["underlying"].eq(name) & (b["date"] <= end)].set_index("date")["contract_id_1"]
    settle = fut.pivot(index="date", columns="contract_id", values="settle")
    return held_contract_index(near[near.index.isin(settle.index)], settle)


def outcomes(
    group: str, symbol: str, settings: Settings, costs: CostModel, holds=(5, 10, 20), floor_inr=1e6
) -> pd.DataFrame:
    v2, end = settings.params_v2, dev_end("IN", settings)
    panel = pd.read_parquet(settings.path("derived") / "pricing" / "pricing_panel.parquet")
    panel = panel[panel["group"].eq(group) & (panel["date"] <= end)]
    assert_no_lockbox(panel, settings)
    model = load_model(settings)
    fut = _future(symbol, settings, end)
    r = _cur(settings, "series_daily")
    r = r[r["series_id"].eq("in_tbill91")].set_index("date")["value"].sort_index() / 100
    frames = []
    for iid, g in panel.groupby("instrument_id"):
        g = g[g["date"] >= fut.index[0]].sort_values("date").set_index("date")
        if len(g) < 60:
            continue
        x = fut.reindex(g.index)
        roll = x["roll"].fillna(False).astype(bool).to_numpy()
        rate = r.reindex(r.index.union(g.index)).ffill().reindex(g.index).to_numpy()
        ok = g["traded_value"].fillna(0).gt(0) & g["lock_class"].ne("confirmed_locked")
        adv = g["traded_value"].fillna(0).rolling(20, min_periods=20).median()
        elev = g["z"].abs().ge(v2.ELEV_Z) & g["excess_bps"].fillna(0).ne(0)
        elev &= g["dev_bps"].abs().ge(v2.ELEV_MIN_BPS) & adv.ge(floor_inr)
        elev &= np.sign(g["prem_bps"]).eq(np.sign(g["dev_bps"]))  # the premium itself must agree (D-040)
        for case, spread in study_spreads(iid, g.index, model).items():
            etf = Leg(
                "etf", "etf", "etf_commodity", g["close"].where(ok).to_numpy(), spread, g["traded_value"]
            )
            fl = Leg("fut", "future", "commodity_future", x["index"].to_numpy(), roll=roll)
            for trade, side in (("T-RICH", 1), ("T-CHEAP", -1)):
                td = TradeData(iid, "IN", trade, g.index, g["prem_bps"], g["b_bps"], (etf, fl), rate)
                cond = elev & np.sign(g["dev_bps"]).eq(side)
                for h in holds:
                    o = trade_outcomes(td, cond, costs, h, v2.ENTRY_LAG, v2.REV_FRAC, v2.CAP_FRAC, 1)
                    o["dev_bps"] = g["dev_bps"].to_numpy()[o["signal_pos"]]
                    frames.append(o[o["status"].eq("ok")].assign(spread_case=case))
    return pd.concat(frames, ignore_index=True)


def summarise(o: pd.DataFrame, settings: Settings, min_dev=(30, 100, 200), n_rep: int = 1000) -> pd.DataFrame:
    rows = []
    for (trade, h, case), x in o.groupby(["trade", "hold_max", "spread_case"]):
        for thr in min_dev:
            s = x[x["dev_bps"].abs() >= thr].sort_values(["instrument_id", "date"])
            s = s[one_position_at_a_time(s)]
            if len(s) < 10:
                continue
            lo, hi = mean_ci(s["net_bps"], s["date"], n_rep, settings.params.SEED)
            glo, ghi = mean_ci(s["gross_bps"], s["date"], n_rep, settings.params.SEED)
            rows.append(
                {
                    "trade": trade, "hold": h, "spread": case, "min_gap": thr, "n": len(s),
                    "months": s["date"].dt.to_period("M").nunique(), "gross": s["gross_bps"].mean(),
                    "gross_lo": glo, "gross_hi": ghi, "conv": s["conv_bps"].mean(), "cost": s["cost_bps"].mean(),
                    "net": s["net_bps"].mean(), "net_lo": lo, "net_hi": hi, "hit": (s["net_bps"] > 0).mean(),
                    "cap_lakh": s["capacity"].median() / 1e5,
                }
            )  # fmt: skip
    return pd.DataFrame(rows)


def study(group="IN_GOLD", symbol="GOLD", floor_inr=1e6, settings: Settings | None = None):
    settings = settings or get_settings()
    sched = pd.read_csv(settings.path("reference") / "cost_schedule.csv", dtype=str)
    o = outcomes(group, symbol, settings, CostModel.from_settings(sched, settings), floor_inr=floor_inr)
    return o, summarise(o, settings)
