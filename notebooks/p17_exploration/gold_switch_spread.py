"""P17 part 1: is the gain from spreading a switch over days real? All settings, two price clocks, unseen years."""

import dataclasses as dc
import itertools
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from esw.trading.carry_study import describe, monthly_steps
from esw.trading.gold_switch import *

RULES = [
    Rule(N, e, l, rd)
    for N, e, l, rd in itertools.product((5, 10, 20), (15, 30, 45, 60), (-40, -20, 0, 15), (5, 8))
    if l < e
]
M = None


def init():
    global M
    m = load_market()
    M = {"settle": m, "mid": dc.replace(m, log_future=m.log_mid)}


L = {}


def job(a):
    px, parts, i = a
    for k in range(parts):
        L.setdefault((px, k), lagged(M[px], k))
    ex = sum(simulate(L[px, k], RULES[i]).excess for k in range(parts)) / parts
    q = monthly_steps(ex)
    return px, parts, i, (100 * q.groupby(q.index.year).sum()).to_dict()


if __name__ == "__main__":
    J = [
        (px, k, i)
        for px, k in (("settle", 1), ("settle", 5), ("mid", 1), ("mid", 5))
        for i in range(len(RULES))
    ]
    with ProcessPoolExecutor(3, initializer=init) as p:
        R = list(p.map(job, J, chunksize=8))
    T = pd.DataFrame([{"px": a, "parts": b, "i": i} | y for a, b, i, y in R])
    Y = list(range(2015, 2024))
    pd.set_option("display.width", 220)
    T.round(3).to_csv("notebooks/p17_exploration/gold_switch_spread.csv", index=False)
    for (px, k), g in T.groupby(["px", "parts"]):
        y = g.set_index("i")[Y]
        w = pick_by_past(y, 2017)
        print(
            f"{px:7s}{k:3d} parts | median 2015-23 {y.mean(axis=1).median():.2f}  2018-23 {y[Y[3:]].mean(axis=1).median():.2f}  2021-23 {y[Y[6:]].mean(axis=1).median():.2f} (10%-90%: {y[Y[6:]].mean(axis=1).quantile(0.1):.2f} to {y[Y[6:]].mean(axis=1).quantile(0.9):.2f}) | unseen 2017-23 {w.result.mean():.2f}, 2021-23 {w.result[-3:].mean():.2f} | by year",
            y.median().round(1).tolist(),
        )
    init()
    r = Rule(10, 36.45, 0)
    for px in ("settle", "mid"):
        for k in (1, 5, 10):
            q = monthly_steps(spread(M[px], r, parts=k).excess)
            print(
                px,
                k,
                "cost-based rule",
                {
                    a: tuple(
                        np.round(
                            [describe(q[q.index.year >= a], 1)[c] for c in ("pct_a_year", "lo", "hi")], 2
                        )
                    )
                    for a in (2015, 2018, 2021)
                },
                (100 * q.groupby(q.index.year).sum()).round(1).tolist(),
            )
        q = monthly_steps(spread(M[px], Rule(always=True), parts=1).excess)
        print(px, "always future", round(1200 * q.mean(), 2), round(1200 * q[q.index.year >= 2021].mean(), 2))
