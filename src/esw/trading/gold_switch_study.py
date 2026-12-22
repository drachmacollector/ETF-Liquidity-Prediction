"""P17: the metal-or-futures study behind `esw study gold-switch` -> `reports/trading/gold_switch_dev.md`.

Development years only. The rule has no fitted number: change to the future when it is cheaper than metal by more than
both changes cost (in and out), go back when it is no longer cheaper (`cost_rule`). Everything is traded in five equal parts
on five days. The table of all settings and the test with settings chosen on earlier years show how much of the result
is luck of the setting."""

from __future__ import annotations

import itertools
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from esw.config import Settings, get_settings
from esw.pricing.panel import _cur
from esw.reporting.wording import DISCLAIMER
from esw.trading.carry_study import describe, monthly_steps
from esw.trading.gold_switch import (
    Costs,
    Market,
    Rule,
    cost_rule,
    lagged,
    load_market,
    pick_by_past,
    simulate,
    spread,
)

PARTS, YEARS = 5, range(2015, 2024)
FROM = (2015, 2018, 2021)
GRID = [
    Rule(n, e, v, d)
    for n, e, v, d in itertools.product((5, 10, 20), (15, 30, 45, 60), (-40, -20, 0, 15), (5, 8))
    if v < e
]
CASES = {
    "main case": Costs(),
    "cheaper trading: 3 bps a futures leg, 5 bps metal": Costs(half_bps=3, metal_bps=5),
    "dearer trading: 10 bps a futures leg": Costs(half_bps=10),
    "dearer trading: 25 bps metal": Costs(metal_bps=25),
    "both dearer: 10 and 25 bps": Costs(half_bps=10, metal_bps=25),
    "cash earns 0.5% a year less": Costs(haircut=0.005),
    "T-bills accepted as margin": Costs(margin_earns=True),
    "custody of 7 bps a year saved": Costs(custody_pa=0.0007),
}
FUNDS = ("GOLDBEES", "SBIGOLD", "HDFCGOLD")
ETF_ONE_WAY = 17.0  # bps: 7 brokerage and charges, 10 spread of an order of about Rs 10 lakh in the big funds


def summary(x: pd.DataFrame, seed: int) -> dict:
    q = monthly_steps(x["excess"])
    out = {}
    for y in FROM:
        r = describe(q[q.index.year >= y], seed)
        out |= {f"from {y}": r["pct_a_year"], f"range {y}": f"{r['lo']:.1f} to {r['hi']:.1f}"}
    r = describe(q, seed)
    since = x.loc[f"{YEARS[0]}-01-01" :]
    changes = since["position"].diff().abs().sum() / (len(YEARS))
    return out | {
        "years ahead": r["years_ahead"], "worst 12 months": r["worst_12m"],
        "time in futures": f"{since['position'].mean():.0%}", "changes a year": changes,
    }  # fmt: skip


def etf_market(m: Market, ticker: str, settings: Settings) -> Market:
    """The same signal, with the traded price of a gold ETF in place of metal: the view of someone who holds the ETF."""
    iid = _cur(settings, "instrument").set_index("ticker")["instrument_id"][ticker]
    p = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=["date", "close", "traded_value"],
        filters=[("instrument_id", "==", iid), ("date", "<=", m.dates[-1])],
    ).set_index("date")
    px = p["close"].where(p["traded_value"].gt(0)).reindex(m.dates).ffill()
    return replace(m, log_metal=np.log(px.to_numpy(float)))


def per_contract(m: Market, rule: Rule, costs: Costs) -> pd.DataFrame:
    """One line per contract: the signal on the day the old contract is left, what it says, and what followed until the
    next contract change (spread over five days). Rupees are per Rs 100 crore that may switch."""
    x = spread(m, rule, costs, PARTS)
    ref = simulate(m, Rule(always=True), costs)
    at = ref.index[ref["action"].eq("roll")]
    at = at[at >= f"{YEARS[0]}-01-01"]
    sig = simulate(m, replace(rule, always=True), costs)["signal"]
    level, base = x["excess"].cumsum(), ref["excess"].cumsum()

    def smooth(s, d):  # week average around the day: metal and future are priced hours apart
        i = s.index.get_loc(d)
        return s.iloc[max(0, i - 2) : i + 3].mean()

    rows = []
    for a, z in zip(at[:-1], at[1:], strict=True):
        part = x.loc[a:z].iloc[1:]
        rows.append(
            {
                "contract change": a.date(), "contract": ref.at[a, "contract"].split(":")[-1][:7],
                "future cheaper by (bps)": sig[a], "signal": "futures" if x["position"].loc[a:].iloc[0] > 0.5
                or sig[a] > rule.enter else "metal",
                "days in futures": f"{part['position'].mean():.0%}",
                "rule: Rs lakh per 100 crore": 100 * 100 * (smooth(level, z) - smooth(level, a)),
                "always futures: Rs lakh": 100 * 100 * (smooth(base, z) - smooth(base, a)),
            }
        )  # fmt: skip
    return pd.DataFrame(rows)


_M: dict = {}


def _init() -> None:
    global _LIMIT
    _LIMIT = threadpool_limits(2)
    m = load_market()
    _M.update({("settle", k): lagged(m, k) for k in range(PARTS)})


def _grid_job(i: int) -> dict:
    ex = sum(simulate(_M["settle", k], GRID[i])["excess"] for k in range(PARTS)) / PARTS
    q = monthly_steps(ex)
    return (100 * q.groupby(q.index.year).sum()).to_dict()


def study(settings: Settings | None = None, workers: int = 3) -> dict:
    settings = settings or get_settings()
    seed = settings.params.SEED
    m = load_market(settings=settings)
    main = Costs()
    rule = cost_rule(m, main)
    tab = [{"case": "always futures"} | summary(simulate(m, Rule(always=True), main), seed)]
    for name, c in CASES.items():
        tab.append({"case": name} | summary(spread(m, cost_rule(m, c), c, PARTS), seed))
    idle = replace(m, margin=np.full(len(m.dates), 0.15))
    late = lagged(m, 3)
    mid = replace(m, log_future=m.log_mid)
    tab += [
        {"case": "15% margin that earns nothing"} | summary(spread(idle, rule, main, PARTS), seed),
        {"case": "everything three days later"} | summary(spread(late, rule, main, PARTS), seed),
        {"case": "all on one day"} | summary(simulate(m, rule, main), seed),
        {"case": "future at the middle of the day's range"} | summary(spread(mid, rule, main, PARTS), seed),
    ]
    x = spread(m, rule, main, PARTS)
    closed = (x.index >= "2020-03-20") & (x.index <= "2020-07-15")
    out = x.assign(excess=x["excess"].where(~closed, 0.0))
    tab.append({"case": "without the lockdown (20 Mar to 15 Jul 2020)"} | summary(out, seed))
    etf_costs = Costs(metal_bps=ETF_ONE_WAY)
    funds = []
    for t in FUNDS:
        e = etf_market(m, t, settings)
        r = summary(spread(e, cost_rule(m, etf_costs), etf_costs, PARTS), seed)
        funds.append({"holder of": t, "version": "rule"} | r)
        r = summary(simulate(e, Rule(always=True), etf_costs), seed)
        funds.append({"holder of": t, "version": "always futures"} | r)
    sm = load_market("silver", settings)
    silver = summary(spread(sm, cost_rule(sm, main), main, PARTS), seed)
    with ProcessPoolExecutor(workers, initializer=_init) as pool:
        grid = pd.DataFrame(list(pool.map(_grid_job, range(len(GRID)), chunksize=8)))[list(YEARS)]
    q = monthly_steps(x["excess"])
    a = monthly_steps(simulate(m, Rule(always=True), main)["excess"])
    yearly = pd.DataFrame(
        {
            "rule": 100 * q.groupby(q.index.year).sum(), "always futures": 100 * a.groupby(a.index.year).sum(),
            "T-bill yield": 100 * pd.Series(m.interest, index=m.dates).groupby(m.dates.year).mean(),
            "future cheaper by, average bps": pd.Series(
                simulate(m, replace(rule, always=True), main)["signal"]
            ).groupby(m.dates.year).mean(),
            "time in futures": x["position"].groupby(m.dates.year).mean(),
        }
    ).loc[list(YEARS)]  # fmt: skip
    contracts = per_contract(m, rule, main)
    on = contracts[contracts["signal"].eq("futures")]
    share = on["rule: Rs lakh per 100 crore"].sum() / on["future cheaper by (bps)"].sum()
    return {
        "share": share, "rule": rule, "cases": pd.DataFrame(tab), "funds": pd.DataFrame(funds), "silver": silver, "grid": grid,
        "unseen": pick_by_past(grid, 2017), "contracts": contracts, "yearly": yearly,
    }  # fmt: skip


def _md(t: pd.DataFrame, digits: int = 1) -> str:
    return t.to_markdown(index=False, floatfmt=f".{digits}f")


def report(r: dict) -> str:
    g, u, c = r["grid"], r["unseen"]["result"], r["contracts"]
    main = r["cases"].set_index("case").loc["main case"]
    typical = {y: g[[k for k in YEARS if k >= y]].mean(axis=1) for y in FROM}
    crore = {y: 5 * main[f"from {y}"] for y in FROM}
    on = c[c["signal"].eq("futures")]
    lines = [
        "# Gold fund: hold metal or futures? The daily rule",
        "",
        f"*{DISCLAIMER}* Development data only (2015 to 2023). Built by `esw study gold-switch`. Percent a year on the money "
        "that may switch, compared with simply holding metal, after trading costs.",
        "",
        "## 1. In short",
        "",
        f"- **The rule:** every day, compare the future with metal over the last {r['rule'].n_days} days, T-bill interest "
        f"included. If the future is cheaper by more than {r['rule'].enter:.0f} bps (the cost of going in and out), change to the future. Go "
        "back to metal when it is no longer cheaper. Spread each change over five days.",
        f"- **Result:** {main['from 2015']:.1f}% a year from 2015 ({main['range 2015']}), {main['from 2018']:.1f}% from 2018 "
        f"({main['range 2018']}), {main['from 2021']:.1f}% from 2021 ({main['range 2021']}). The old rule had 0.2% from 2021.",
        f"- **Careful figure:** the middle of all {len(g)} settings gives {typical[2015].median():.1f}% from 2015 and "
        f"{typical[2021].median():.1f}% from 2021. With settings chosen on earlier years only: {u.mean():.1f}% (2017 to 2023) "
        f"and {u[-3:].mean():.1f}% (2021 to 2023). Plan with these, not with the main case.",
        f"- **In rupees:** a fund of Rs 1,000 crore may switch half. {typical[2021].median():.1f}% a year is about Rs "
        f"{5 * typical[2021].median():.0f} crore a year; the main case would be Rs {crore[2021]:.0f} crore.",
        "- **Weak spot:** trading costs. With both costs at the high case little is left in recent years (section 3).",
        "",
        "## 2. Why the recent years were weak",
        "",
        _md(r["yearly"].rename_axis("year").reset_index().astype({"year": str})),
        "",
        "- The future pays when its extra price over metal is less than T-bill interest. In 2021 T-bills paid only about 3.4%, "
        "so there was little to earn, while changing contracts six times a year still cost about 1% a year.",
        "- The old rule looked at the gap between two futures months, and only at a contract change. The new one compares the "
        "future with metal itself, every day, and leaves when the advantage is gone.",
        "- The old signal used the evening price of the future against the afternoon price of metal. Using the middle of the "
        "day's range cuts that noise by more than half.",
        "",
        "## 3. Can it be broken?",
        "",
        _md(r["cases"]),
        "",
        "`range`: 95% range. The costs are assumptions: no official spread for MCX gold was found "
        "(`gold_switch_costs_evidence.md`). Middle case 5 bps a futures leg and 10 bps for each purchase or sale of metal.",
        "",
        "All settings, percent a year:",
        "",
        _md(
            pd.DataFrame({f"from {y}": typical[y].quantile([0.1, 0.5, 0.9]) for y in FROM})
            .rename_axis("share of settings below")
            .reset_index(),
            2,
        ),
        "",
        "## 4. For someone who holds a gold ETF",
        "",
        _md(r["funds"]),
        "",
        "Here the fund's yearly fee is saved as well while in futures. Before tax: a person in the 30% bracket loses most of "
        "it (`futures_route_rules_tax_margin.md`).",
        "",
        "## 5. The signal, contract by contract",
        "",
        f"`Rs lakh` per Rs 100 crore, until the next change. {len(on)} of {len(c)} contracts said futures at the change; "
        f"they saved Rs {on['rule: Rs lakh per 100 crore'].mean():.0f} lakh each on average, "
        f"{(on['rule: Rs lakh per 100 crore'] > 0).mean():.0%} of them ended ahead.",
        "",
        f'**What to expect:** about {r["share"]:.0%} of the quoted gap was kept. So "cheaper by 100 bps" on Rs 100 crore means '
        f"an expected saving of about Rs {100 * r['share']:.0f} lakh until the next contract change, with wide swings.",
        "",
        _md(c, 0),
        "",
        "## 6. Silver",
        "",
        f"The same rule for silver gave {r['silver']['from 2018']:.1f}% a year from 2018 ({r['silver']['range 2018']}). A "
        "silver ETF may hold only 10% in futures, so this is a side note.",
        "",
        "## 7. Limits",
        "",
        "- The metal price is MCX's polled spot price. Whether a fund can really sell or buy bars within 10 bps of it has to "
        "be asked from a dealer.",
        "- The rule was designed after looking at these years. Only later years can confirm it.",
        "- SEBI allows a gold ETF up to 50% in gold futures; using them as a steady policy needs Mirae's compliance.",
        "",
    ]
    return "\n".join(lines)


def run(settings: Settings | None = None, run_dir: Path | None = None) -> dict:
    settings = settings or get_settings()
    r = study(settings)
    out = settings.path("reports") / "trading"
    (out / "gold_switch_dev.md").write_text(report(r), encoding="utf-8")
    if run_dir:
        for k in ("cases", "funds", "grid", "unseen", "contracts", "yearly"):
            r[k].to_csv(run_dir / f"{k}.csv", index=k in ("grid", "yearly"))
    return r


__all__ = ["CASES", "GRID", "etf_market", "per_contract", "report", "run", "study", "summary"]
