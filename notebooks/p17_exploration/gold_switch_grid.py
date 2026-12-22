"""P17 part 1: every setting of the daily metal-or-future rule, and the year-by-year test on unseen years."""

import itertools

import pandas as pd

from esw.trading.carry_study import monthly_steps
from esw.trading.gold_switch import *

m = load_market()
Y = range(2015, 2024)
pd.set_option("display.width", 250)


def yr(ex):
    q = monthly_steps(ex)
    return q, 100 * q.groupby(q.index.year).sum()


rows = []
ys = {}
rules = [
    Rule(N, e, l, rd, fr)
    for N, e, l, rd, fr in itertools.product(
        (5, 10, 15, 20), (0, 15, 30, 45, 60, 80), (-60, -40, -20, 0, 15, 30), (5, 8, 12), (12, 20)
    )
    if l < e and fr > rd
]
for c_name, c in {
    "base": Costs(),
    "half 2": Costs(half_bps=2),
    "half 10, metal 25": Costs(half_bps=10, metal_bps=25),
}.items():
    rows = []
    ys = {}
    for i, r in enumerate(rules):
        x = simulate(m, r, c)
        q, y = yr(x.excess)
        ys[i] = y
        rows.append(
            dict(
                N=r.n_days,
                enter=r.enter,
                leave=r.leave,
                rd=r.roll_days,
                fresh=r.fresh_days,
                all=q.mean() * 1200,
                y18=q[q.index.year >= 2018].mean() * 1200,
                y21=q[q.index.year >= 2021].mean() * 1200,
                inn=x.position["2015":].mean(),
                changes=(x.action["2015":].isin(["enter", "leave"])).sum(),
            )
        )
    t = pd.DataFrame(rows)
    y = pd.DataFrame(ys).T
    print("\n=====", c_name, len(t), "settings; quantiles")
    print(t[["all", "y18", "y21"]].quantile([0.05, 0.25, 0.5, 0.75, 0.95]).round(2).to_string())
    a = simulate(m, Rule(always=True), c)
    q, _ = yr(a.excess)
    print("always future", round(q.mean() * 1200, 2), round(q[q.index.year >= 2021].mean() * 1200, 2))
    p = pick_by_past(y, 2017)
    p["rule"] = [tuple(t.loc[i, ["N", "enter", "leave", "rd", "fresh"]]) for i in p.setting]
    print(p.round(2).to_string())
    print("unseen years 2017-23:", p.result.mean().round(2), "2021-23:", p.result[-3:].mean().round(2))
    if c_name == "base":
        t.join(y).round(4).to_csv("notebooks/p17_exploration/gold_switch_grid.csv", index=False)
        for k in ("N", "enter", "leave", "rd", "fresh"):
            print(t.groupby(k)[["all", "y18", "y21", "changes"]].mean().round(2).T.to_string())
        print(y.quantile([0.1, 0.5, 0.9]).round(2).to_string())
