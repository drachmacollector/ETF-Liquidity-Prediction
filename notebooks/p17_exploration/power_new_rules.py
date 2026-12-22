"""P17: chance that the held-out years confirm the two money rules, simulated from development years."""

import numpy as np
import pandas as pd

from esw.trading.carry_study import interval, monthly_steps
from esw.trading.gold_switch import *

rng = np.random.default_rng(1)
m = load_market()
q = monthly_steps(spread(m, cost_rule(m, Costs()), Costs(), 5).excess).to_numpy()
v = q - q.mean()
n = 34
S = 400
for true in (0, 0.5, 1, 1.5, 2, 2.5):
    k = 0
    for _ in range(S):
        i = (rng.integers(0, len(v), 6)[:, None] + np.arange(6)).ravel()[:n] % len(v)
        k += interval(v[i] + true / 1200, 7, n_rep=300)[0] > 0
    print(f"gold rule: true {true}% a year -> confirmed in {100 * k / S:.0f} of 100")
b = pd.read_csv("runs/20261222-184245_study_money_rules/book.csv", parse_dates=["date"])
for o, g in b.groupby("order"):
    mo = [x.net.to_numpy() - g.net.mean() for _, x in g.groupby(g.date.dt.to_period("M"))]
    for months in (12, 18):
        for true in (40, 80, 120):
            k = 0
            c = []
            for _ in range(S):
                s = [mo[j] for j in rng.integers(0, len(mo), months)]
                sums = np.array([x.sum() for x in s])
                cnt = np.array([len(x) for x in s])
                r = rng.integers(0, months, (300, months))
                est = sums[r].sum(1) / cnt[r].sum(1) + true
                k += np.quantile(est, 0.025) > 0
                c.append(cnt.sum())
            print(
                o,
                months,
                "months with trades, about",
                round(np.mean(c)),
                "trades, true",
                true,
                "bps ->",
                round(100 * k / S),
            )
