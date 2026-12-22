"""P17 part 2: 'the ETF you hold is dear: sell it, buy the future, cash in T-bills'. Contracts that fit the order, fund cost
cap known that day, holding times, and every choice made on earlier years only."""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

sys.path.insert(0, "notebooks/p17_exploration")
sys.argv = [sys.argv[0], sys.argv[1]]
import trade_small_contracts as K

from esw.trading.backtest import mean_ci

K.P = sys.argv[1]


def book(FD, thr, cap, hold, size, half, exit_half=False, side=1):
    rows = []
    for g in FD:
        v, le, lf, r, d, L, hs, ef, ff, cr, ref = (
            side * g["dev"],
            g["le"],
            g["F"],
            g["cash"],
            g["date"],
            g["liq"],
            g["half" + size],
            g["etf_fee"],
            g["fut_fee"],
            g["cr"],
            g["ref"],
        )
        n = len(d)
        t = 0
        while t < n - hold - 1:
            if (
                not L[t]
                or not v[t] >= thr
                or not hs[t] <= cap
                or le[t + 1] != le[t + 1]
                or lf[t + 1] != lf[t + 1]
            ):
                t += 1
                continue
            x = t + 1 + hold
            if exit_half:
                for j in range(t + 1, x):
                    if v[j] <= thr * 0 and le[j + 1] == le[j + 1]:
                        x = j + 1
                        break
            while x < n - 1 and le[x] != le[x]:
                x += 1
            cd = (d[x] - d[t + 1]) / np.timedelta64(1, "D")
            one = ff[t] + 2 * half
            c = ef[t] + 2 * hs[t] + one * (1 + max(0, cr[x - 1] - cr[t + 1]))
            gr = side * 1e4 * ((np.exp(lf[x] - lf[t + 1]) - 1) - (np.exp(ref[x] - le[t + 1]) - 1))
            mo = 1e4 * r[t] * cd / 365 * (0.93 if side == 1 else -1.07)
            rows.append((g["t"], d[t], gr, mo, c, gr + mo - c, cd))
            t = x
    return pd.DataFrame(rows, columns=["t", "date", "gross", "interest", "cost", "net", "days"])


def load(sym):
    T, _ = K.table(sym) if sym != "GOLD13" else (None, None)
    T = T[T.date.ge("2015-05-04")]
    FD = []
    for i, ix in T.groupby("iid").indices.items():
        g = T.iloc[ix]
        q = {
            c: g[c].to_numpy()
            for c in ("dev", "le", "F", "cash", "date", "liq", "half1", "half10", "etf_fee", "fut_fee")
        }
        q["t"] = g["t"].iloc[0]
        q["cr"] = np.cumsum(g.roll.to_numpy())
        q["ref"] = g["le"].ffill().to_numpy()
        FD.append(q)
    return FD


def job(a):
    sym, size, half = a
    FD = load(sym)
    G = [
        (t, c, h, e)
        for t in (100, 150, 200, 250, 300)
        for c in ((15, 30, 1e9) if size == "10" else (10, 15, 1e9))
        for h in (10, 20, 40)
        for e in (False, True)
    ]
    B = {g: book(FD, *g[:3], size, half, g[3]) for g in G}
    rows = []
    for g, b in B.items():
        if len(b) >= 8:
            lo, hi = mean_ci(b.net, b.date, 400, 1)
            rows.append(
                dict(
                    sym=sym,
                    size=size,
                    thr=g[0],
                    cap=g[1],
                    hold=g[2],
                    early=g[3],
                    n=len(b),
                    months=b.date.dt.to_period("M").nunique(),
                    gross=b.gross.mean(),
                    interest=b.interest.mean(),
                    cost=b.cost.mean(),
                    net=b.net.mean(),
                    lo=lo,
                    hi=hi,
                    won=100 * (b.net > 0).mean(),
                    total=b.net.sum(),
                    n21=int(b.date.ge("2021").sum()),
                    net21=b[b.date.ge("2021")].net.mean(),
                )
            )
    pick = []
    for y in range(2017, 2024):  # choice = highest total on earlier years with at least 8 trades
        past = {g: b[b.date < f"{y - 1}-11-25"] for g, b in B.items()}
        past = {g: b.net.sum() for g, b in past.items() if len(b) >= 8}
        if past:
            g = max(past, key=past.get)
            q = B[g]
            pick.append(q[q.date.dt.year.eq(y)].assign(rule=str(g)))
    w = pd.concat(pick)
    lo, hi = mean_ci(w.net, w.date, 1000, 1)
    ch = book(FD, 200, (30 if size == "10" else 1e9), 20, size, half, side=-1)
    return rows, (
        sym,
        size,
        len(w),
        round(w.net.mean(), 1),
        round(lo),
        round(hi),
        round(100 * (w.net > 0).mean()),
        w.groupby(w.date.dt.year)
        .agg(n=("net", "size"), net=("net", "mean"), rule=("rule", "first"))
        .round(0)
        .to_dict("index"),
        "| cheap side at 200:",
        len(ch),
        round(ch.net.mean(), 0),
    )


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as p:
        R = list(
            p.map(
                job,
                [("GOLD", "10", 5.0), ("GOLDM", "10", 5.0), ("GOLDGUINEA", "1", 10.0), ("GOLDM", "1", 5.0)],
            )
        )
    t = pd.DataFrame([r for a, _ in R for r in a])
    t.round(2).to_csv("notebooks/p17_exploration/trade_dear_side.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 300)
    print(t[t.hold.eq(20) & ~t.early].round(0).to_string(index=False))
    print("\nby holding time / early exit (thr 150-250)")
    print(
        t[t.thr.between(150, 250)]
        .groupby(["sym", "size", "hold", "early"])[["n", "net", "total", "net21"]]
        .mean()
        .round(0)
        .to_string()
    )
    for _, w in R:
        print("\nchosen on earlier years only:", *w)
