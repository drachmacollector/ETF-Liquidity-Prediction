"""P14 T14.5-T14.6: gates and target card -> `reports/labels/{target_card_v2.md, event_counts_v2.csv, gates_v2.csv}`.

Held-out splits appear with counts of usable rows only, never with rates or outcomes.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.dataset import split_of
from esw.reporting.wording import DISCLAIMER
from esw.trading.backtest import mean_ci, one_position_at_a_time
from esw.trading.carry import cash_and_carry, compare, summarise

CORE = ["US_COMM_PHYS", "US_COMM_FUT", "IN_GOLD", "IN_SILVER"]
GROUP = {
    "US_COMM_PHYS": "US gold and silver", "US_COMM_FUT": "US futures funds", "IN_GOLD": "Indian gold",
    "IN_SILVER": "Indian silver", "US_BOND": "US bonds", "US_INTL": "US-listed foreign shares",
    "US_CTRL": "US shares (control)", "IN_CTRL": "Indian shares (control)", "IN_INTL": "Indian foreign-share funds",
    "IN_DEBT": "Indian debt",
}  # fmt: skip
US_UNDERLYING = ("comex", "nymex")


def _split(x: pd.DataFrame, settings: Settings) -> pd.Series:
    """Split of rows whose id does not start with a market (metals and futures)."""
    us = x["instrument_id"].str.contains("|".join(US_UNDERLYING))
    ids = np.where(us, "US:", "IN:") + x["instrument_id"].str.replace(":", "_")
    return split_of(
        pd.DataFrame({"instrument_id": ids, "date": x["date"].to_numpy()}, index=x.index), settings
    )


def _months(x: pd.DataFrame) -> int:
    return len(x[["instrument_id"]].assign(m=x["date"].dt.to_period("M")).drop_duplicates())


def counts(t: dict[str, pd.DataFrame], settings: Settings) -> pd.DataFrame:
    """One row per target, horizon, group and split. `rate` only for development splits."""
    rows = []

    def add(x, group, target, cols, state=None):
        for (s, g), y in x.groupby(["split", group], observed=True):
            e = y if state is None else y[y[state].eq(True)]
            for h, c in cols.items():
                v = e[c].dropna()
                dev = s.endswith("dev")
                rows.append(
                    {"target": target, "horizon": h, "group": g, "split": s, "rows": len(v),
                     "fund_months": _months(e.loc[v.index]) if len(v) else 0,
                     "events": int(v.sum()) if dev else None, "rate": v.mean() if dev and len(v) else None}
                )  # fmt: skip

    e = t["targets_v2"].assign(split=split_of(t["targets_v2"], settings))
    hs = settings.params_v2.HORIZONS
    add(e, "group", "premium closes by half", {h: f"rev_h{h}" for h in hs}, "E")
    add(e, "group", "premium back in normal band", {h: f"rev_full_h{h}" for h in hs}, "E")
    add(e, "group", "clock-adjusted premium closes by half", {h: f"rev_adj_h{h}" for h in hs}, "E_adj")
    add(e, "group", "breakdown starts", {h: f"y_h{h}" for h in hs})
    add(e, "group", "breakdown or creation stop", {h: f"y_comp_h{h}" for h in hs})
    x = t["targets_layer1"].assign(split=_split(t["targets_layer1"], settings))
    add(x, "metal", "Indian premium (Layer 1) closes by half", {h: f"lp_rev_h{h}" for h in hs}, "E")
    x = t["targets_basis"].assign(split=_split(t["targets_basis"], settings))
    add(x, "underlying", "futures mispricing closes by half", {h: f"bas_rev_h{h}" for h in hs}, "E")
    return pd.DataFrame(rows)


def gates(c: pd.DataFrame, o: pd.DataFrame, settings: Settings) -> pd.DataFrame:
    rows = []

    def add(name, value, need, note=""):
        rows.append({"gate": name, "value": value, "needed": need, "passed": value >= need, "note": note})

    r = c[c["target"].eq("premium closes by half") & c["horizon"].eq(5) & c["group"].isin(CORE)]
    for s, name in (("US_dev", "US"), ("IN_dev", "India")):
        g = r[r["split"].eq(s)]
        add(f"Elevated premium rows, core funds, {name}", int(g["rows"].sum()), 1000)
        add(f"Distinct fund-months, {name}", int(g["fund_months"].sum()), 100)
    b = c[
        c["target"].eq("futures mispricing closes by half")
        & c["horizon"].eq(5)
        & c["split"].str.endswith("dev")
    ]
    # pooled by exchange (user decision D-050); the count per market is in event_counts_v2.csv
    for name, n in b.groupby(b["group"].str.split("_").str[0], sort=False)["rows"].sum().items():
        add(f"Elevated mispricing rows, {name.upper()}", int(n), 200, "pooled by exchange (D-050)")
    y = c[c["target"].eq("breakdown starts") & c["horizon"].eq(5) & c["split"].eq("US_dev")]
    add(
        "Breakdown rows with an onset within 5 days, US", int(y["events"].sum()), 40, "P09 gate counts onsets"
    )
    k = o[o["exit_exec_lag"].eq(1) & o["hold_max"].eq(20) & o["size"].isin(["small_1L", "floor", "any"])]
    k = k[k["status"].eq("ok")]
    for (m, t), x in k.groupby(["market", "trade"]):
        n = int(one_position_at_a_time(x.assign(exit_pos=x["exit_pos"].astype(int))).sum())
        add(f"Separate trades, {t}, {m}", n, 50, "" if n >= 50 else "exploratory only")
    if "T-BUYER" not in set(k["trade"]):
        w = o[o["trade"].eq("T-BUYER") & o["status"].eq("ok") & o["hold_max"].eq(20)]
        for m, x in w.groupby("market"):
            n = int(one_position_at_a_time(x.assign(exit_pos=x["exit_pos"].astype(int))).sum())
            add(f"Separate trades, T-BUYER, {m}", n, 50, "" if n >= 50 else "exploratory only")
    return pd.DataFrame(rows)


def trade_table(o: pd.DataFrame, settings: Settings, holds=(5, 20), min_gap=(0, 200)) -> pd.DataFrame:
    """Development-period averages, one position at a time per fund, exit one close after the target (D-040)."""
    o = o[o["status"].eq("ok") & o["hold_max"].isin(holds) & o["liquid"].eq(True)]
    o = o[o["exit_exec_lag"].eq(1) | o["trade"].eq("T-BUYER")]
    o = o[~o["trade"].isin(["T-RICH", "T-CHEAP"]) | o["sign_agrees"].eq(True)]
    rows = []
    for (g, t, size, h), x in o.groupby(["group", "trade", "size", "hold_max"]):
        for thr in min_gap:
            s = x[x["dev_bps"].abs() >= thr].sort_values(["instrument_id", "date"])
            s = s.assign(exit_pos=s["exit_pos"].astype(int), peer_id=None)
            s = s[one_position_at_a_time(s)]
            if len(s) < 20:
                continue
            lo, hi = mean_ci(s["net_bps"], s["date"], 1000, settings.params.SEED)
            rows.append(
                {"group": GROUP[g], "trade": t, "order": size, "days_held_max": h, "gap_at_least_bps": thr,
                 "trades": len(s), "before_costs": s["gross_bps"].mean(), "costs": s["cost_bps"].mean(),
                 "after_costs": s["net_bps"].mean(), "low": lo, "high": hi, "won": (s["net_bps"] > 0).mean()}
            )  # fmt: skip
    return pd.DataFrame(rows)


def carry_table(settings: Settings) -> pd.DataFrame:
    rows = {}
    for t in ("GOLDBEES", "HDFCGOLD", "SBIGOLD", "GOLD1"):
        x = compare("gold", t, settings).loc["2015":]
        rows[f"Gold: future and T-bills instead of {t}"] = summarise(x["excess"], settings)
        rows[f"Gold: the better route at each roll, against {t}"] = summarise(x["rule_excess"], settings)
    rows["Silver: own metal, sell the future, above T-bills"] = summarise(
        cash_and_carry("silver", None, settings)["excess"], settings
    )
    rows["Silver: own SILVERBEES, sell the future, above T-bills"] = summarise(
        cash_and_carry("silver", "SILVERBEES", settings)["excess"], settings
    )
    return pd.DataFrame(rows).T.rename_axis("strategy").reset_index()


def _pivot(c: pd.DataFrame, target: str) -> str:
    x = c[c["target"].eq(target)]
    x = x.assign(group=x["group"].map(lambda g: GROUP.get(g, g)))
    p = x.pivot(index=["split", "group"], columns="horizon", values=["rows", "rate"])
    out = pd.DataFrame(index=p.index)
    out["usable rows (5 days)"] = p[("rows", 5)].astype(int)
    for h in (1, 3, 5):
        r = p[("rate", h)].astype(float)
        out[f"within {h} day{'s' if h > 1 else ''}"] = [
            f"{v:.1%}" if np.isfinite(v) else "held out" for v in r
        ]
    return out[out.iloc[:, 0] > 0].reset_index().to_markdown(index=False)


def target_card(settings: Settings | None = None) -> dict[str, pd.DataFrame]:
    settings = settings or get_settings()
    d = settings.path("derived") / "labels"
    t = {k: pd.read_parquet(d / f"{k}.parquet") for k in ("targets_v2", "targets_layer1", "targets_basis")}
    o, ep = pd.read_parquet(d / "trade_outcomes.parquet"), pd.read_parquet(d / "episodes_v2.parquet")
    c = counts(t, settings)
    g, tr, ca = gates(c, o, settings), trade_table(o, settings), carry_table(settings)
    out = settings.path("reports") / "labels"
    c.to_csv(out / "event_counts_v2.csv", index=False)
    g.to_csv(out / "gates_v2.csv", index=False)
    tr.round(1).to_csv(out / "trade_outcomes_dev.csv", index=False)

    e = t["targets_v2"]
    e = e[split_of(e, settings).str.endswith("dev") & e["E"].eq(True) & e["group"].isin(CORE)]
    ch = e.assign(change=e["direction"] * -e["dprem_h5"], gap=e["dev_bps"].abs(), group=e["group"].map(GROUP))
    q = ch.groupby("group").agg(
        elevated_days=("gap", "size"), typical_gap_bps=("gap", "median"), closed_10pct=("change", lambda s: s.quantile(0.1)),
        closed_median=("change", "median"), closed_90pct=("change", lambda s: s.quantile(0.9)),
    )  # fmt: skip
    epd = ep.assign(split=_split(ep.rename(columns={"onset": "date"}), settings))
    epc = epd.groupby(["layer", "instrument_id", "split"]).size().rename("episodes").reset_index()
    big = ~(tr["group"].str.startswith("US") | tr["trade"].eq("T-CARRY"))
    show = tr[tr["days_held_max"].eq(20) & tr["gap_at_least_bps"].eq(np.where(big, 200, 0))]
    pct = ca.assign(**{k: ca[k].astype(float).round(1) for k in ("mean_pct", "lo", "hi", "worst_12m_pct")})
    lines = [
        "# Target card v2 (P14)",
        "",
        f"*{DISCLAIMER}* Built by `esw build targets` and `esw report targets`. Results are for the development "
        "periods (US to 2019, India to 2023). For the held-out years only the number of usable rows is shown.",
        "",
        "## 1. What we try to predict",
        "",
        "| Target | Plain meaning |",
        "|---|---|",
        "| `rev_h` | The premium is unusual today. Does at least half of it close within 1, 3 or 5 trading days? |",
        "| `rev_full_h` | Does it return to its normal range? |",
        "| `dprem_h` | By how many basis points does the premium change? |",
        "| `rev_adj_h` | As `rev_h`, for the premium without the clock effect (P13 fair NAV) |",
        "| `lp_rev_h`, `dlp_h` | The same for Indian gold and silver against import cost |",
        "| `bas_rev_h`, `dmispr_h` | The same for the future against its fair value; never across a contract change |",
        "| `y_h`, `y_comp_h` | Does a lasting breakdown between price and NAV start? With and without creation stops |",
        "| `trade_outcomes` | What each contra trade earned, before and after costs, in traded prices |",
        "",
        '"Unusual" (elevated): at least 2 units from normal, outside the usual range of the last year, and at least '
        "30 bps (§4.17.1).",
        "",
        "## 2. Is there enough data?",
        "",
        g.assign(passed=g["passed"].map({True: "yes", False: "**no**"})).to_markdown(index=False),
        "",
        "## 3. How often does an unusual premium close by half?",
        "",
        _pivot(c, "premium closes by half"),
        "",
        "Without the clock effect, where it can be measured:",
        "",
        _pivot(c[c["group"].isin(CORE)], "clock-adjusted premium closes by half"),
        "",
        "How far the gap closed in 5 days (bps; negative = it widened):",
        "",
        q.round(2).reset_index().to_markdown(index=False),
        "",
        "The two measures of 'unusual' (distance from normal, and the range of the last year) pointed in opposite "
        f"directions on {int(e['dir_conflict'].sum())} of these days.",
        "",
        "## 4. Indian premium over import cost, and futures mispricing",
        "",
        _pivot(c, "Indian premium (Layer 1) closes by half"),
        "",
        _pivot(c, "futures mispricing closes by half"),
        "",
        "Most unusual days in the futures mispricing are clock noise: spot and future are priced hours apart, so the "
        "gap is gone the next day. High rates here do not mean money.",
        "",
        "Lasting episodes (counts):",
        "",
        epc.to_markdown(index=False),
        "",
        "## 5. Lasting breakdowns",
        "",
        _pivot(c, "breakdown starts"),
        "",
        "With creation, subscription and trading stops counted as well:",
        "",
        _pivot(c, "breakdown or creation stop"),
        "",
        "## 6. What the trades earned (development period, descriptive, not a backtest)",
        "",
        "Basis points per trade. Signal on day t, entry at the next close, exit one close after half the gap has "
        "closed or after 20 days. One trade at a time per fund, funds trading at least Rs 10 lakh ($1 million) a day, "
        "gaps of at least 200 bps in India (US and T-CARRY: every unusual gap). `low` and `high`: 95% range. All cases: "
        "`trade_outcomes_dev.csv`.",
        "",
        show.round(1).to_markdown(index=False),
        "",
        "Order sizes: `small_1L` Rs 1 lakh, `central_10L` Rs 10 lakh, `floor` lowest plausible US cost, `any` no cost "
        "applies (the buyer only chooses the day).",
        "",
        "## 7. The cheapest way to own the metal (T-CARRY for owners)",
        "",
        "Percent a year, after costs, before tax. Gold from 2015; silver metal from 2015, SILVERBEES from 2022.",
        "",
        pct.to_markdown(index=False),
        "",
        "`mean_pct`: average yearly gain. `lo`, `hi`: 95% range. `years_positive`: calendar years ahead. The rule has "
        "no fitted number: at each contract change it compares yesterday's futures slope with yesterday's T-bill yield.",
        "",
        "**Reading.** The future with the cash in T-bills was a cheaper way to own gold than the ETF in most years, "
        "because the futures curve rises by less than the interest rate and the ETF charges a yearly cost. It needs "
        "margin, daily cash settlement and a roll every two months, and tax is not included.",
        "",
        "## 8. Limits",
        "",
        "- Trades above Rs 10 lakh are not costed: no evidence exists for larger orders in thin funds (D-048).",
        "- ETF legs trade at 15:30 and futures settle in the evening, so single trades contain a few hours of price "
        "moves. The error averages out.",
        "- US trades are hedged with the fund's own basket (its NAV) and the lowest plausible cost, so the US figures "
        "are upper bounds.",
        "- Silver ETFs have less than two development years.",
        "",
    ]
    (out / "target_card_v2.md").write_text("\n".join(lines), encoding="utf-8")
    return {"counts": c, "gates": g, "trades": tr, "carry": ca}
