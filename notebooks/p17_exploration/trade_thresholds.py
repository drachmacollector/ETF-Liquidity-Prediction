"""P17 part 2: no model. Non-overlapping trades by size of the signal, for three signals, both sides, year by year."""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from esw.trading.backtest import mean_ci

P = sys.argv[1]
T = pd.read_parquet(P)
T = T[T.date.ge("2014-01-01")].sort_values(["iid", "date"], ignore_index=True)
T["liq"] = T.adv.ge(1e6)
T["tot"] = T.loc3 + T.cheap3
T["totp"] = T.prem + T.cheap3
T["devc"] = T.dev + T.cheap3
C = [
    "le",
    "F",
    "FM",
    "cash",
    "date",
    "liq",
    "half1",
    "half10",
    "etf_fee",
    "fut_fee",
    "roll",
    "prem",
    "dev",
    "tot",
    "totp",
    "devc",
    "t",
    "E",
    "grp",
]
FD = {i: {c: T[c].to_numpy()[ix] for c in C} for i, ix in T.groupby("iid").indices.items()}
CHEAP = {"GOLDBEES", "HDFCGOLD", "SBIGOLD"}


def book(sig, thr, side, size, hold=20, half=3.0, funds=None, grp=None):
    rows = []
    for g in FD.values():
        tk = g["t"][0]
        if (funds and tk not in funds) or (grp and g["grp"][0] != grp):
            continue
        v, le, lf, fm, r, d, L, hs, ef, ff, ro = (
            side * g[sig],
            g["le"],
            g["F"],
            g["FM"],
            g["cash"],
            g["date"],
            g["liq"],
            g["half" + size],
            g["etf_fee"],
            g["fut_fee"],
            g["roll"],
        )
        ref = pd.Series(le).ffill().to_numpy()
        cr = np.cumsum(ro)
        n = len(d)
        t = 0
        while t < n - hold - 1:
            if not L[t] or not v[t] >= thr or le[t + 1] != le[t + 1] or hs[t] != hs[t]:
                t += 1
                continue
            x = t + 1 + hold
            while x < n - 1 and le[x] != le[x]:
                x += 1
            cd = (d[x] - d[t + 1]) / np.timedelta64(1, "D")
            one = ff[t] + 2 * half
            c = ef[t] + 2 * hs[t] + one * (1 + cr[x - 1] - cr[t + 1])
            gr, gm = (
                side * 1e4 * ((np.exp(q[x] - q[t + 1]) - 1) - (np.exp(ref[x] - le[t + 1]) - 1))
                for q in (lf, fm)
            )
            mo = 1e4 * r[t] * cd / 365 * (0.93 if side == 1 else -1.07)
            rows.append((tk, d[t], gr, gm, mo, c))
            t = x
    return pd.DataFrame(rows, columns=["t", "date", "gross", "gross_mid", "interest", "cost"])


def job(a):
    sig, thr, side, size, fn, hold = a
    b = book(sig, thr, side, size, hold, funds=CHEAP if fn == "3 cheapest" else None, grp="IN_GOLD")
    if len(b) < 10:
        return None
    b["net0"] = b.gross - b.cost
    b["net"] = b.net0 + b.interest
    lo, hi = mean_ci(b.net, b.date, 500, 1)
    y = b.groupby(b.date.dt.year).net.agg(["size", "mean"]).round(0)
    return dict(
        sig=sig,
        thr=thr,
        side=side,
        size=size,
        funds=fn,
        hold=hold,
        n=len(b),
        gross=b.gross.mean(),
        gmid=b.gross_mid.mean(),
        cost=b.cost.mean(),
        net_noint=b.net0.mean(),
        net=b.net.mean(),
        lo=lo,
        hi=hi,
        med=b.net.median(),
        won=100 * (b.net > 0).mean(),
        from21=b[b.date.ge("2021")].net.mean(),
        yrs=" ".join(f"{str(k)[2:]}:{int(v['size'])}/{int(v['mean'])}" for k, v in y.iterrows()),
    )


if __name__ == "__main__":
    J = [
        (s, t, sd, z, f, 20)
        for s in ("dev", "prem", "tot", "totp")
        for t in (100, 150, 200, 250, 300)
        for sd, z in ((1, "1"), (1, "10"), (-1, "1"))
        for f in ("all", "3 cheapest")
    ]
    with ProcessPoolExecutor(3) as p:
        R = pd.DataFrame([r for r in p.map(job, J, chunksize=6) if r])
    pd.set_option("display.width", 330)
    pd.set_option("display.max_colwidth", 140)
    R.round(1).to_csv("notebooks/p17_exploration/trade_thresholds.csv", index=False)
    for k, g in R.groupby(["side", "size", "funds"]):
        print("\nside", k)
        print(g.drop(columns=["side", "size", "funds", "hold"]).round(0).to_string(index=False))
