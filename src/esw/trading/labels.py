"""P14 T14.4: outcomes of every contra trade (Spec §4.19) -> `data/derived/labels/trade_outcomes.parquet`.

Labels: they look ahead and are read only by the evaluation harness. Development period only; the held-out years are
built in P19 in a capped copy of the data (`esw.evaluation.held_out`).

| trade | condition on day t | legs | markets |
|---|---|---|---|
| T-RICH, T-CHEAP | elevated premium / discount (§4.17.1) | ETF against the near MCX future | India |
| T-RICH, T-CHEAP | same | ETF against its own NAV basket (for futures funds the NAV is the futures position) | US |
| T-PEER | premium at least PEER_GAP_BPS above the cheapest liquid same-metal fund | rich ETF against that fund | India |
| T-CARRY | mispricing z of the near MCX future at least ELEV_Z | GOLDBEES / SILVERBEES against the future | India |
| T-BUYER | elevated premium | buy later instead of now (`wait`) | both |

Order sizes: India Rs 1 lakh and Rs 10 lakh, the sizes for which cost evidence exists (D-048; §4.19.1 says Rs 1 crore,
far above what the thin funds trade). US: the lowest plausible cost (half-spread floor of §4.23).
Every row is stored for both exit rules (`exit_exec_lag` 0 = Spec, 1 = D-040 proposal) and carries the filters as
columns (`liquid`, `sign_agrees`, `dir_conflict`), so a rule can be applied later without rebuilding.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.dataset import assert_no_lockbox, dev_end
from esw.labels.reversion import panel_targets
from esw.pricing.panel import _cur
from esw.trading.costs import CostModel
from esw.trading.hedged import _future
from esw.trading.spread import load_model, study_spreads
from esw.trading.trades import Leg, TradeData, buyer_outcomes, carry_condition, peer_condition, trade_outcomes

WORKERS = 5  # 16 GB of memory
SIZES = ("small_1L", "central_10L")
LIQUID_INR = 1e6  # median 20-day traded value
METAL = {"IN_GOLD": ("GOLD", "mcx_gold", "GOLDBEES"), "IN_SILVER": ("SILVER", "mcx_silver", "SILVERBEES")}
KEEP = [
    "instrument_id", "peer_id", "market", "group", "trade", "route", "size", "hold_max", "exit_exec_lag", "date",
    "direction", "dev_bps", "z", "liquid", "sign_agrees", "dir_conflict", "entry_date", "exit_date", "window_end",
    "signal_pos", "exit_pos", "exit_reason", "status", "gross_bps", "conv_bps", "cost_bps", "gain_bps", "known_cost_bps",
    "net_bps", "net_2x_bps", "net_holder_bps", "capacity",
]  # fmt: skip


def _costs(settings: Settings) -> CostModel:
    return CostModel.from_settings(
        pd.read_csv(settings.path("reference") / "cost_schedule.csv", dtype=str), settings
    )


def _panel(settings: Settings, market: str, groups) -> pd.DataFrame:
    """Development rows of the fund groups with the elevated state of §4.17.1."""
    p = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        filters=[("group", "in", list(groups)), ("date", "<=", dev_end(market, settings))],
    )
    assert_no_lockbox(p, settings)
    p = p.sort_values(["instrument_id", "date"], ignore_index=True)
    st = panel_targets(p, settings.params_v2)[["E", "direction", "dir_conflict"]]
    return p.join(st)


def _rate(settings: Settings, series: str, idx: pd.DatetimeIndex) -> np.ndarray:
    r = _cur(settings, "series_daily")
    r = r[r["series_id"].eq(series)].set_index("date")["value"].sort_index() / 100
    return r.reindex(r.index.union(idx)).ffill().reindex(idx).to_numpy()


def _run(td, cond, cm, settings, group, size, state: pd.DataFrame | None, holds) -> list[pd.DataFrame]:
    v2, out = settings.params_v2, []
    if not np.asarray(cond, bool).any():
        return out
    for h in holds:
        for lag in (0, 1):
            o = trade_outcomes(td, cond, cm, h, v2.ENTRY_LAG, v2.REV_FRAC, v2.CAP_FRAC, lag)
            pos = o["signal_pos"].to_numpy()
            o["dev_bps"] = td.gap_bps[pos] - td.base_bps[pos]
            if state is not None:
                for c in ("z", "liquid", "sign_agrees", "dir_conflict"):
                    o[c] = state[c].to_numpy()[pos]
            # someone who holds the ETF anyway pays to switch and may stay in the other leg
            o["net_holder_bps"] = o["gross_bps"] - o["entry_cost_bps"]
            out.append(o.assign(group=group, size=size, route=None))
    return out


def _state(g: pd.DataFrame, floor: float) -> pd.DataFrame:
    adv = g["traded_value"].fillna(0).rolling(20, min_periods=20).median()
    return pd.DataFrame(
        {"z": g["z"], "liquid": adv.ge(floor), "dir_conflict": g["dir_conflict"],
         "sign_agrees": np.sign(g["prem_bps"]).eq(np.sign(g["dev_bps"]))}
    )  # fmt: skip


def india_hedged(group: str, settings: Settings, part: int = 0, parts: int = 1) -> pd.DataFrame:
    """T-RICH and T-CHEAP against the near MCX future, T-CARRY, and T-BUYER (wait)."""
    v2, cm = settings.params_v2, _costs(settings)
    holds = [*v2.HOLD_MAX, *v2.HOLD_MAX_SENS]
    symbol, under, proxy = METAL[group]
    p, end = _panel(settings, "IN", [group]), dev_end("IN", settings)
    fut, model = _future(symbol, settings, end), load_model(settings)
    ticker = _cur(settings, "instrument").set_index("instrument_id")["ticker"]
    b = pd.read_parquet(settings.path("derived") / "basis" / "basis_daily.parquet")
    b = b[b["underlying"].eq(under) & (b["date"] <= end)].set_index("date")
    frames = []
    for iid, g in list(p.groupby("instrument_id"))[part::parts]:
        g = g.set_index("date")
        st = _state(g, LIQUID_INR)
        prem_side = g["E"] & g["direction"].eq(1)
        for h in holds:
            o = buyer_outcomes(iid, "IN", g.index, g["prem_bps"], prem_side, h, v2.ENTRY_LAG)
            pos = o["signal_pos"].to_numpy(int)
            for c in st:
                o[c] = st[c].to_numpy()[pos]
            o["dev_bps"] = g["dev_bps"].to_numpy()[pos]
            frames.append(o.assign(group=group, size="any", route="wait", net_holder_bps=np.nan))
        g, st = g[g.index >= fut.index[0]], st[g.index >= fut.index[0]]
        if len(g) < 60:
            continue
        x = fut.reindex(g.index)
        roll = x["roll"].fillna(False).astype(bool).to_numpy()
        fl = Leg("fut", "future", "commodity_future", x["index"].to_numpy(), roll=roll)
        ok = g["traded_value"].fillna(0).gt(0) & g["lock_class"].ne("confirmed_locked")
        rate = _rate(settings, "in_tbill91", g.index)
        sp = study_spreads(iid, g.index, model)
        for size in SIZES:
            etf = Leg(
                "etf", "etf", "etf_commodity", g["close"].where(ok).to_numpy(), sp[size], g["traded_value"]
            )
            for trade, side in (("T-RICH", 1), ("T-CHEAP", -1)):
                td = TradeData(iid, "IN", trade, g.index, g["prem_bps"], g["b_bps"], (etf, fl), rate)
                cond = g["E"] & g["direction"].eq(side)
                frames += _run(td, cond, cm, settings, group, size, st, holds)
            if ticker[iid] == proxy:
                m = b.reindex(g.index)
                td = TradeData(iid, "IN", "T-CARRY", g.index, m["mispr_bps"], m["mispr_b"], (etf, fl), rate)
                cond = carry_condition(m["mispr_z"], v2.ELEV_Z, m["expiry_excluded"].eq(True))
                state = st.assign(z=m["mispr_z"], sign_agrees=True, dir_conflict=False)
                frames += _run(td, cond, cm, settings, group, size, state, holds)
    return pd.concat(frames, ignore_index=True)[KEEP] if frames else pd.DataFrame(columns=KEEP)


def india_peer(group: str, settings: Settings, part: int = 0, parts: int = 1) -> pd.DataFrame:
    """T-PEER: rich fund against the cheapest liquid fund of the same metal."""
    v2, cm = settings.params_v2, _costs(settings)
    holds = [*v2.HOLD_MAX, *v2.HOLD_MAX_SENS]
    p, model = _panel(settings, "IN", [group]), load_model(settings)
    traded = p["traded_value"].fillna(0).gt(0) & p["lock_class"].ne("confirmed_locked")
    w = {
        "px": p.assign(v=p["close"].where(traded)).pivot(index="date", columns="instrument_id", values="v"),
        "prem": p.pivot(index="date", columns="instrument_id", values="prem_bps"),
        "tv": p.pivot(index="date", columns="instrument_id", values="traded_value"),
    }
    dates = w["px"].index
    liq = w["tv"].fillna(0).rolling(20, min_periods=20).median() >= LIQUID_INR
    cond = peer_condition(w["prem"], liq, v2.PEER_GAP_BPS)
    cond = cond[cond["instrument_id"] != cond["peer_id"]]
    rate = _rate(settings, "in_tbill91", dates)
    spreads = {k: study_spreads(k, dates, model) for k in w["px"]}
    frames = []
    for (rich, cheap), c in list(cond.groupby(["instrument_id", "peer_id"]))[part::parts]:
        gap = (w["prem"][rich] - w["prem"][cheap]).to_numpy()
        st = pd.DataFrame({"z": np.nan, "liquid": liq[rich], "sign_agrees": True, "dir_conflict": False})
        for size in SIZES:
            legs = tuple(
                Leg(k, "etf", "etf_commodity", w["px"][k].to_numpy(), spreads[k][size], w["tv"][k].to_numpy())
                for k in (rich, cheap)
            )
            td = TradeData(rich, "IN", "T-PEER", dates, gap, 0.0, legs, rate, cheap)
            frames += _run(td, dates.isin(c["date"]), cm, settings, group, size, st, holds)
    return pd.concat(frames, ignore_index=True)[KEEP] if frames else pd.DataFrame(columns=KEEP)


def us_hedged(groups, settings: Settings) -> pd.DataFrame:
    """T-RICH and T-CHEAP against the fund's NAV basket, and T-BUYER (wait). The basket is charged like a future with
    a zero fee and the half-spread floor: a lower bound of the cost."""
    v2 = settings.params_v2
    sched = pd.read_csv(settings.path("reference") / "cost_schedule.csv", dtype=str)
    fee = sched["item"].eq("futures_fee")
    sched.loc[fee, ["unit", "value"]] = ["bps", "0"]
    cm = CostModel.from_settings(sched, settings)
    holds = [*v2.HOLD_MAX, *v2.HOLD_MAX_SENS]
    p, frames = _panel(settings, "US", groups), []
    p["traded_value"] = p["close"] * p["volume"]  # the US price source has no traded value
    for iid, g in p.groupby("instrument_id"):
        g = g.set_index("date")
        st = _state(g, 1e6)
        rate = _rate(settings, "ust3m", g.index)
        ok = g["volume"].fillna(0).gt(0)
        etf = Leg("etf", "etf", "etf_commodity", g["close"].where(ok).to_numpy(), None, g["traded_value"])
        nav = Leg("basket", "future", "commodity_future", g["nav"].where(g["valid"]).to_numpy())
        group = g["group"].iloc[0]
        for trade, side in (("T-RICH", 1), ("T-CHEAP", -1)):
            td = TradeData(iid, "US", trade, g.index, g["prem_bps"], g["b_bps"], (etf, nav), rate)
            frames += _run(td, g["E"] & g["direction"].eq(side), cm, settings, group, "floor", st, holds)
        for h in holds:
            c = g["E"] & g["direction"].eq(1)
            o = buyer_outcomes(iid, "US", g.index, g["prem_bps"], c, h, v2.ENTRY_LAG)
            pos = o["signal_pos"].to_numpy(int)
            for k in st:
                o[k] = st[k].to_numpy()[pos]
            o["dev_bps"] = g["dev_bps"].to_numpy()[pos]
            frames.append(o.assign(group=group, size="any", route="wait", net_holder_bps=np.nan))
    return pd.concat(frames, ignore_index=True)[KEEP]


def build_trade_outcomes(settings: Settings | None = None, markets=("IN", "US")) -> pd.DataFrame:
    settings = settings or get_settings()
    split = {"IN_GOLD": 8, "IN_SILVER": 1}  # gold has ten times the fund pairs
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        jobs = [
            pool.submit(f, g, settings, i, k)
            for f in (india_peer, india_hedged)
            for g, k in split.items()
            for i in range(k)
            if "IN" in markets
        ]
        us = ("US_COMM_FUT", "US_COMM_PHYS") if "US" in markets else ()
        jobs += [pool.submit(us_hedged, (g,), settings) for g in us]
        parts = [x for j in jobs if len(x := j.result())]
    for x in parts:
        for c in ("liquid", "sign_agrees", "dir_conflict"):
            x[c] = x[c].astype("boolean")
        x["exit_pos"] = x["exit_pos"].astype("Int64")
    out = pd.concat(parts, ignore_index=True)
    order = ["trade", "instrument_id", "peer_id", "route", "size", "hold_max", "exit_exec_lag", "date"]
    out = out.sort_values(order, ignore_index=True)
    path = settings.path("derived") / "labels" / "trade_outcomes.parquet"
    out.to_parquet(path, index=False)
    return out
