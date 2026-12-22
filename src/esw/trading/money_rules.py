"""P17: `esw study money-rules` -> `reports/trading/money_rules_dev.md`: the dear-ETF trade and the two buyer savings."""

from __future__ import annotations

import itertools
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import pandas as pd

from esw.config import Settings, get_settings
from esw.reporting.wording import DISCLAIMER
from esw.trading import buyers
from esw.trading.dear_etf import CONTRACTS, DearRule, describe_trades, fund_days, trades

MAIN = DearRule()
GRID = [
    DearRule(g, c, h) for g, c, h in itertools.product((100, 150, 200, 250, 300), (15, 30, 1e9), (10, 20, 40))
]
MIN_PAST = 8  # trades needed before a setting may be chosen


def _size_job(size: str) -> dict:
    s = get_settings()
    seed = s.params.SEED
    gold = fund_days(size, ("IN_GOLD",), s)
    silver = fund_days(size, ("IN_SILVER",), s)
    books = {r: trades(gold, r) for r in GRID}
    rows = [{"order": size, "case": "main rule, gold"} | describe_trades(books[MAIN], seed)]
    variants = {
        "main rule, silver": trades(silver, MAIN), "main rule, gold and silver": trades(gold + silver, MAIN),
        "gold, gap of 1% or more": trades(gold, replace(MAIN, gap_bps=100)),
        "gold, gap of 1.5% or more": trades(gold, replace(MAIN, gap_bps=150)),
        "gold, gap of 3% or more": trades(gold, replace(MAIN, gap_bps=300)),
        "gold, all funds, dear ones to trade too": trades(gold, replace(MAIN, max_cost_bps=1e9)),
        "gold, back after 10 days": trades(gold, replace(MAIN, hold=10)),
        "gold, back after 40 days": trades(gold, replace(MAIN, hold=40)),
        "other side: buy a cheap ETF, sell the future": trades(gold, replace(MAIN, side=-1)),
    }  # fmt: skip
    rows += [{"order": size, "case": k} | describe_trades(b, seed) for k, b in variants.items()]
    picked = []
    for y in range(2017, 2024):
        closed = {r: b[b["exit"].lt(f"{y}-01-01")] for r, b in books.items()}
        total = {r: b["net"].sum() for r, b in closed.items() if len(b) >= MIN_PAST}
        if total:
            b = books[max(total, key=total.get)]
            picked.append(b[b["date"].dt.year.eq(y)])
    p = pd.concat(picked)
    rows.append(
        {"order": size, "case": "gold, settings chosen on earlier years only (2017 on)"}
        | describe_trades(p, seed)
    )
    main = books[MAIN]
    yearly = (
        main.groupby(main["date"].dt.year)["net"]
        .agg(["size", "mean"])
        .set_axis([f"trades, {size}", size], axis=1)
    )
    return {
        "rows": rows,
        "yearly": yearly,
        "book": main.assign(order=size),
        "tried": len(GRID) + len(variants),
    }


def _buyer_job(_: int) -> dict:
    s = get_settings()
    seed = s.params.SEED
    w = buyers.wide_panel(s)
    pick, wait = [], []
    for hold, name in ((20, "1 month"), (60, "3 months"), (250, "1 year")):
        x = buyers.cheapest(w, hold)
        for thr in (0, 50, 100):
            y = x[x["fund"].ne(buyers.REFERENCE) & x["quoted"].ge(thr)]
            row = {"held for": name, "at least (bps) cheaper": thr, "share of days": f"{len(y) / len(x):.0%}"}
            pick.append(row | buyers.describe_saving(y, seed))
    b = pd.read_parquet(s.path("derived") / "basis" / "basis_daily.parquet")
    spot = b[b["underlying"].eq("mcx_gold")].set_index("date")["S"]
    for dear, hold in itertools.product((100, 200, 300), (5, 20)):
        x = buyers.waiting(w, spot, dear, hold)
        row = {"dear by (bps)": dear, "wait, days": hold} | buyers.describe_saving(x, seed)
        wait.append(row | {"gold's own move, typical (bps)": x["with_gold"].std()})
    return {"pick": pd.DataFrame(pick), "wait": pd.DataFrame(wait)}


def study(settings: Settings | None = None) -> dict:
    with ProcessPoolExecutor(3) as pool:
        b = pool.submit(_buyer_job, 0)
        sizes = [f.result() for f in [pool.submit(_size_job, k) for k in CONTRACTS]]
        out = b.result()
    out["trades"] = pd.DataFrame([r for x in sizes for r in x["rows"]])
    out["yearly"] = pd.concat([x["yearly"] for x in sizes], axis=1).rename_axis("year").reset_index()
    out["book"] = pd.concat([x["book"] for x in sizes], ignore_index=True)
    out["tried"] = sum(x["tried"] for x in sizes)
    return out


def _md(t: pd.DataFrame, digits: int = 0) -> str:
    return t.to_markdown(index=False, floatfmt=f".{digits}f")


def report(r: dict) -> str:
    t = r["trades"].set_index(["order", "case"])
    a, b = t.loc[("Rs 1 lakh", "main rule, gold")], t.loc[("Rs 10 lakh", "main rule, gold")]
    other = "other side: buy a cheap ETF, sell the future"
    o1, o2 = t.loc[("Rs 1 lakh", other)], t.loc[("Rs 10 lakh", other)]
    p = r["pick"].set_index(["held for", "at least (bps) cheaper"]).loc[("1 year", 0)]
    w = r["wait"].set_index(["dear by (bps)", "wait, days"]).loc[(200, 5)]
    k = r["yearly"].assign(year=lambda x: x["year"].astype(str))
    return "\n".join([
        "# Trades on dear gold ETFs, and savings for buyers",
        "",
        f"*{DISCLAIMER}* Development data only, to 2023. Built by `esw study money-rules`. 100 bps = 1% = Rs 1,000 on Rs 1 lakh.",
        "",
        "## 1. In short",
        "",
        f"- **You hold a gold ETF and it is at least 2% dearer than usual:** sell it, buy the gold future, keep the cash in "
        f"T-bills, change back after 20 days. After all costs: Rs 10 lakh {b['after costs']:+.0f} bps a trade ({b['range']}), "
        f"{b['trades']:.0f} trades; Rs 1 lakh {a['after costs']:+.0f} ({a['range']}), {a['trades']:.0f} trades.",
        "- **Few chances:** most trades fall in a few stretches, and very few after 2020. Not proven.",
        f"- **The other side is unreliable:** buying a cheap ETF and selling the future gave {o1['after costs']:+.0f} bps "
        f"at Rs 1 lakh and {o2['after costs']:+.0f} at Rs 10 lakh ({o2['range']}). Not used.",
        f"- **You are buying a gold ETF:** picking the cheapest fund of the day instead of GOLDBEES saved Rs "
        f"{p['Rs per lakh']:.0f} on Rs 1 lakh over a year ({p['from 2021'] * 10:.0f} from 2021).",
        f"- **It is dear and you can wait:** 5 days saved Rs {w['Rs per lakh']:.0f} on Rs 1 lakh on average when it was 2% dear. "
        "Gold itself moves far more in that time, so for one purchase the cheapest fund is the calmer choice.",
        "",
        "## 2. The dear-ETF trade",
        "",
        _md(r["trades"]),
        "",
        "- `price gain`: future against ETF in traded prices. `interest`: T-bill interest on the sale money, less the margin. "
        "`range`: 95% range.",
        "- Contracts that fit the order: 8 g gold and 1 kg silver for Rs 1 lakh (10 bps half-spread assumed), 100 g gold and "
        "5 kg silver for Rs 10 lakh (5 bps). Earlier phases used the 1 kg gold contract, which costs far more than such an order.",
        "- Main rule: gap 2% or more, one ETF trade costs at most 30 bps, 20 days.",
        "- Before tax. Futures gains are taxed every year.",
        "",
        "Year by year, main rule, gold (bps after costs):",
        "",
        _md(k),
        "",
        "## 3. Which fund to buy today",
        "",
        "Premium to NAV plus trading cost there and back, lowest wins, among funds that trade at least Rs 10 lakh a day.",
        "",
        _md(r["pick"]),
        "",
        "## 4. Wait when it is dear",
        "",
        "Saving measured against gold in India.",
        "",
        _md(r["wait"]),
        "",
        "## 5. What did not work",
        "",
        "- Models that predict the gain from several signals (size of the gap, ETF against Indian gold, future against metal, "
        "other funds) and trade what is left after costs. Two of them looked excellent (+87 and +166 bps) and collapsed when the "
        "fit changed slightly or a contract of the right size was used. All trials: `reports/models/trials_money.csv`.",
        "",
    ])  # fmt: skip


def run(settings: Settings | None = None, run_dir: Path | None = None) -> dict:
    settings = settings or get_settings()
    r = study(settings)
    (settings.path("reports") / "trading" / "money_rules_dev.md").write_text(report(r), encoding="utf-8")
    if run_dir:
        for k in ("trades", "yearly", "book", "pick", "wait"):
            r[k].to_csv(run_dir / f"{k}.csv", index=False)
    return r


__all__ = ["GRID", "MAIN", "report", "run", "study"]
