"""P24 part B (T24.7 to T24.9): what a market maker earns on paper by creating units of a dear ETF and selling them, and how many units
would have calmed Mirae's funds. Rules: `config/contra_rule.md`, part B."""

from __future__ import annotations

from functools import partial

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.contra.clock import World, factor, hm
from esw.contra.trade import CLOSING_SHARE, SIGNAL_HOURS, early_signal, fund_value_move
from esw.trading.dear_etf import _fee
from esw.trading.labels import _costs
from esw.trading.spread import load_model
from esw.value.metals import KEY, METAL, event_id, fund_days

SIGNAL_BPS = 100.0
METAL_COST = {"low": 10.0, "high": 28.0}  # bps of the metal bought (F39)
HANDLING = 5.0  # assumed: the documents state no amount
FUTURE_HALF_SPREAD = 5.0
SHARES = (0.05, 0.10)  # of the day's trading
BLOCK = {"gold": 100.0, "silver": 30.0}  # in quote units: 1 kg = 100 x 10 g of gold; 30 x 1 kg of silver
NO_PROOF = ("2025-10-09", "2025-10-27")  # silver
SIZE_FOR_COST = 1e6


def contract_table(fut: pd.DataFrame) -> pd.Series:
    f = fut[fut["source"].eq("in_mcx_fut_samco") & fut["settle"].gt(0)].drop_duplicates(
        ["contract_id", "date"]
    )
    return np.log(f.set_index(["contract_id", "date"])["settle"])


def moves(fut: pd.DataFrame, w: World, r: pd.DataFrame) -> pd.DataFrame:
    """`early`: log move of the future from 3:15 PM of the MCX day before to today's hours before 3:00 PM (of today only the opening price
    and world metal). `ahead`: from today's 3:15 PM to that of the next MCX day. Same contract at both ends."""
    settle, days, f = contract_table(fut), r.index, factor(r, w)
    d = pd.Series(days, days)

    def at_315(contract: pd.Series, when: pd.Series) -> np.ndarray:
        s = settle.reindex(pd.MultiIndex.from_arrays([contract, when])).to_numpy(float)
        return s + f.reindex(when).to_numpy(float)

    now = w.mean(days, hm(SIGNAL_HOURS[0]), hm(SIGNAL_HOURS[1])) + r["k0"].to_numpy()
    c = r["contract_id"]
    return pd.DataFrame({"early": now - at_315(c, d.shift(1)), "ahead": at_315(c, d.shift(-1)) - at_315(c, d),
                         "before": d.shift(1), "after": d.shift(-1)}, days)  # fmt: skip


def day_table(settings: Settings, tables: dict, fut: pd.DataFrame) -> pd.DataFrame:
    """One row per fund and day with everything part B needs; `edge_*` in bps of the metal value, after costs."""
    p = fund_days(settings, "2014-06-01")
    cols = [*KEY, "nav_basis", "parity_inr", "domestic_spot_inr"]
    x = pd.read_parquet(settings.path("derived") / "waterfall" / "waterfall_daily.parquet", columns=cols)
    p = (
        p.drop(columns="nav_basis")
        .merge(x, on=KEY, how="left", validate="1:1")
        .sort_values(KEY, ignore_index=True)
    )
    p["spot"] = p["domestic_spot_inr"]
    base = p["parity_inr"].where(p["nav_basis"].eq("in_import_parity"), p["spot"])
    g = p.groupby("instrument_id")
    p["content"] = (
        (p["nav"] / base)
        .where(~p["nav_old"])
        .groupby(p["instrument_id"])
        .transform(lambda v: v.shift(1).rolling(60, min_periods=20).median())
    )
    p["day_before"], p["spot_before"] = g["date"].shift(1), g["spot"].shift(1)
    p["day_after"], p["spot_after"] = g["date"].shift(-1), g["spot"].shift(-1)
    cm, parts = _costs(settings), []
    for group, metal in METAL.items():
        w, r = tables[metal]
        q = p[p["group"].eq(group)].merge(moves(fut, w, r), left_on="date", right_index=True, how="left")
        q["early"] = q["early"].where(q["before"].eq(q["day_before"]))
        q["ahead"] = q["ahead"].where(q["after"].eq(q["day_after"]))
        q["etf_fee"] = cm.turnover_bps("IN", "etf", "etf_commodity", "sell", q["date"])
        q["future_turn"] = _fee(cm, "future", "commodity_future", q["date"]) + 2 * FUTURE_HALF_SPREAD
        parts.append(q)
    p = pd.concat(parts, ignore_index=True)
    price = (p["avg"] - CLOSING_SHARE * p["close"]) / (1 - CLOSING_SHARE)
    p["signal"] = 1e4 * (price / (p["content"] * p["spot_before"] * np.exp(p["early"])) - 1)
    p["value"] = p["content"] * p["spot"]
    traded = p["traded_value"].fillna(0).gt(0) & p["lock_class"].ne("confirmed_locked")
    p["edge_gross"] = 1e4 * (p["close"].where(traded) / p["value"] - 1)
    p["edge_next_gross"] = (
        p["edge_gross"] - 1e4 * (p["spot_after"] / p["spot"] - 1) + 1e4 * np.expm1(p["ahead"])
    )
    block = p["metal"].map(BLOCK) * p["spot"]
    model = load_model(settings)
    p["cost_1L"] = model.estimate(p["instrument_id"], p["date"], 1e5)["central"].to_numpy()
    p["cost_10L"] = model.estimate(p["instrument_id"], p["date"], SIZE_FOR_COST)["central"].to_numpy()
    for share in SHARES:
        k = f"{share:.0%}".rstrip("%")
        blocks = np.floor(share * p["traded_value"].fillna(0) / block).where(block > 0).fillna(0)
        p[f"blocks_{k}"], p[f"rupees_{k}"] = blocks, blocks * block.fillna(0)
        size = p[f"rupees_{k}"].clip(lower=1e5)
        impact = model.estimate(p["instrument_id"], p["date"], size)["central"].to_numpy()
        for name, metal_cost in METAL_COST.items():
            cost = metal_cost + HANDLING + p["etf_fee"] + impact
            p[f"edge_{k}_{name}"] = p["edge_gross"] - cost
            p[f"edge_next_{k}_{name}"] = p["edge_next_gross"] - cost - p["future_turn"]
    p["no_proof"] = p["metal"].eq("silver") & p["date"].between(*NO_PROOF)
    return add_dearer(p, tables, fut)


def add_dearer(p: pd.DataFrame, tables: dict, fut: pd.DataFrame) -> pd.DataFrame:
    """Added after the result of the rule was seen (D-090): a unit costs the dearer of NAV and Indian metal value, not the metal alone,
    because the fund takes only bars of the London standard and Indian metal was often cheaper than import. `signal_top` needs 1% above
    both; `top_small` = sold in orders of Rs 1 lakh, `top_rule` = sold in one order, both with metal at 0.28%."""
    q = pd.concat(
        [
            early_signal(p[p["metal"].eq(m)].assign(b_bps=0.0), partial(fund_value_move, fut, *tables[m], m))
            for m in tables
        ],
        ignore_index=True,
    )
    price = (q["avg"] - CLOSING_SHARE * q["close"]) / (1 - CLOSING_SHARE)
    q["signal_top"] = np.minimum(q["signal"], 1e4 * (price / q["value_early"] - 1))
    top = q[["nav", "value"]].max(axis=1).where(q["value"].notna() & q["nav"].notna())
    q["top_gross"] = (1e4 * (q["close"] / top - 1)).where(~q["nav_old"] & q["edge_gross"].notna())
    fixed = METAL_COST["high"] + HANDLING + q["etf_fee"]
    q["top_small"] = q["top_gross"] - fixed - q["cost_1L"]
    q["top_rule"] = q["top_gross"] - (q["edge_gross"] - q["edge_10_high"])
    return q.drop(columns=["b_bps", "gap_early"])


def dearer_days(p: pd.DataFrame, start: str = "2015-05-01") -> pd.DataFrame:
    x = p[
        p["signal_top"].ge(SIGNAL_BPS) & p["top_small"].notna() & p["blocks_10"].ge(1) & p["date"].ge(start)
    ].copy()
    return x.assign(event=event_id(x["date"], x["metal"], pd.DatetimeIndex(np.sort(p["date"].unique()))))


def signal_days(p: pd.DataFrame, limit: float = SIGNAL_BPS, start: str = "2015-05-01") -> pd.DataFrame:
    x = p[
        p["signal"].ge(limit) & p["edge_10_high"].notna() & p["blocks_10"].ge(1) & p["date"].ge(start)
    ].copy()
    days = pd.DatetimeIndex(np.sort(p["date"].unique()))
    return x.assign(event=event_id(x["date"], x["metal"], days))


def units_needed(p: pd.DataFrame, target: float = 50.0) -> pd.DataFrame:
    """Dear days of Mirae's two funds: units that bring the gap over the dearer of NAV and metal value to `target` bps."""
    g = p.groupby("instrument_id")
    swing = g["close"].transform(lambda v: 1e4 * np.log(v).diff().shift(1).rolling(20, min_periods=15).std())
    normal = g["traded_value"].transform(lambda v: v.fillna(0).shift(1).rolling(20, min_periods=15).median())
    top = p[["nav", "value"]].max(axis=1).where(p["value"].notna() & p["nav"].notna())
    p = p.assign(gap=1e4 * (p["close"] / top - 1), swing=swing, normal=normal)
    x = p[p["mirae"] & p["gap"].ge(100) & ~p["nav_old"]].copy()
    fall, block = x["gap"] - target, x["metal"].map(BLOCK) * x["spot"]
    grow = np.log10(x["cost_10L"] / x["cost_1L"])
    book = 1e5 * (fall / x["cost_1L"]) ** (1 / grow)
    day = x["normal"] * (fall / x["swing"]) ** 2
    kg = x["metal"].map({"gold": 1.0, "silver": 30.0})
    for k, v in (("book", book), ("day", day)):
        n = np.ceil(v / block)
        x[f"blocks_{k}"], x[f"kg_{k}"], x[f"crore_{k}"] = n, n * kg, n * block / 1e7
    keep = ["fund", "metal", "date", "close", "nav", "value", "gap", "crore", "swing", "no_proof", *(f"{a}_{b}" for b in ("book", "day") for a in ("blocks", "kg", "crore"))]  # fmt: skip
    return x[keep].sort_values(["fund", "date"], ignore_index=True)
