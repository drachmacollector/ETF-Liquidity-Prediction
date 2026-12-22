"""P17 part 2: predict the gain of ETF against future, subtract the known cost, trade what is left. Walk-forward by year."""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from esw.trading.backtest import mean_ci

T = pd.read_parquet(sys.argv[1])
T["y"] = T.date.dt.year
T = T.sort_values(["iid", "date"], ignore_index=True)
T["pos"] = T.groupby("iid").cumcount()
T["liq"] = T.adv.ge(1e6)
T["tot3"] = T.loc3 + T.cheap3
T["tot10"] = T.loc3 + T.cheap10
HB = 5.0
SETS = {
    "size of gap": ["dev"],
    "ETF+future": ["tot3"],
    "ETF,future apart": ["loc3", "cheap3"],
    "four": ["loc3", "cheap3", "cheap10", "dev"],
    "three": ["loc3", "cheap10", "dev"],
}
days = np.array(sorted(T.date.unique()))
FUND = {
    i: {
        c: T[c].to_numpy()[ix]
        for c in ("le", "F", "FM", "cash", "date", "liq", "etf_fee", "fut_fee", "roll", "t")
    }
    for i, ix in T.groupby("iid").indices.items()
}
for g in FUND.values():
    g["ref"] = pd.Series(g["le"]).ffill().to_numpy()


def fit_predict(cols, h):
    """Ridge on clipped signals, all liquid fund days whose outcome was complete before the year began."""
    pred = np.full(len(T), np.nan)
    tgt = T[f"g{h}m"]
    for y in range(2014, 2024):
        first = np.searchsorted(days, np.datetime64(f"{y}-01-01"))
        last = days[max(0, first - h - 3)]
        tr = T.liq & (T.date < last) & tgt.notna() & T[cols].notna().all(axis=1)
        te = T.y.eq(y) & T[cols].notna().all(axis=1)
        if tr.sum() < 300:
            continue
        X = T.loc[tr, cols].clip(-400, 400)
        mu, sd = 0.0, np.sqrt((X**2).mean())
        Z = (X / sd).to_numpy()
        t = tgt[tr].clip(*tgt[tr].quantile([0.01, 0.99]))
        A = Z.T @ Z + np.diag([len(X) * 0.02] * len(cols))
        b = np.linalg.solve(A, Z.T @ t.to_numpy())
        pred[te] = (T.loc[te, cols].clip(-400, 400) / sd).to_numpy() @ b
    return pred


def book(pred, h, M, size, hold=20, interest=True, exit_at=0.0, sides=(1, -1), half_f=HB, px="s"):
    """One open trade per fund. In at t+1; out one day after the predicted gain falls below exit_at x cost, or after `hold` days."""
    rows = []
    half = T["half" + size].to_numpy()
    for iid, ix in T.groupby("iid").indices.items():
        g = FUND[iid]
        p = pred[ix]
        le = g["le"]
        lf = g["F"] if px == "s" else g["FM"]
        r = g["cash"]
        d = g["date"]
        L = g["liq"]
        hs = half[ix]
        ef = g["etf_fee"]
        ff = g["fut_fee"]
        roll = g["roll"]
        ref = g["ref"]
        n = len(d)
        t = 0
        cr = np.cumsum(roll)
        while t < n - 2:
            if not L[t] or p[t] != p[t] or le[t + 1] != le[t + 1] or hs[t] != hs[t]:
                t += 1
                continue
            end = min(t + 1 + hold, n - 1)
            base = ef[t] + 2 * hs[t] + ff[t] + 2 * half_f
            rc = (ff[t] + 2 * half_f) * (cr[end] - cr[t + 1] if end > t + 1 else 0)
            c = base + rc
            intr = 1e4 * r[t] * 0.93 * hold * 1.45 / 365 if interest else 0
            fin = 1e4 * r[t] * 1.07 * hold * 1.45 / 365
            e1 = p[t] + intr - c
            e2 = -p[t] - fin - c
            s = 1 if e1 >= M and 1 in sides else (-1 if e2 >= M and -1 in sides else 0)
            if s == 0:
                t += 1
                continue
            x = end
            for j in range(t + 1, end):
                if p[j] == p[j] and s * p[j] < exit_at * base and le[j + 1] == le[j + 1]:
                    x = j + 1
                    break
            if x == end and end - t - 1 < hold:
                break  # window not complete before the end of development data
            while x < n - 1 and le[x] != le[x]:
                x += 1
            cd = (d[x] - d[t + 1]) / np.timedelta64(1, "D")
            gross = s * 1e4 * ((np.exp(lf[x] - lf[t + 1]) - 1) - (np.exp(ref[x] - le[t + 1]) - 1))
            money = (
                (1e4 * r[t] * 0.93 * cd / 365 if interest else 0) if s == 1 else -1e4 * r[t] * 1.07 * cd / 365
            )
            cost = base + (ff[t] + 2 * half_f) * (cr[x - 1] - cr[t + 1] if x - 1 > t + 1 else 0)
            rows.append((g["t"][0], d[t], s, gross, money, cost, gross + money - cost, cd, d[x]))
            t = x
    return pd.DataFrame(rows, columns=["t", "date", "side", "gross", "money", "cost", "net", "days", "exit"])


def line(b, name):
    if not len(b):
        return dict(rule=name, n=0)
    y = b.date.dt.year
    lo, hi = mean_ci(b.net, b.date, 1000, 1)
    a = b[y >= 2021]
    u = b[y <= 2020]
    return dict(
        rule=name,
        n=len(b),
        gross=b.gross.mean(),
        cost=b.cost.mean(),
        net=b.net.mean(),
        lo=lo,
        hi=hi,
        won=(b.net > 0).mean() * 100,
        total=b.net.sum(),
        tune_n=len(u),
        tune=u.net.mean(),
        conf_n=len(a),
        conf=a.net.mean(),
        days=b.days.mean(),
        rich=b.side.eq(1).mean(),
    )


def job(a):
    nm, h, size, hold, ex = a
    p = fit_predict(SETS[nm], h)
    out = []
    for M in (0, 25, 50, 100):
        out.append(
            line(book(p, h, M, size, hold, exit_at=ex), nm) | dict(h=h, size=size, hold=hold, ex=ex, M=M)
        )
    return out


if __name__ == "__main__":
    print(
        {
            nm: round(
                pd.DataFrame({"p": fit_predict(c, 20), "g": T.g20m})[T.liq & T.y.ge(2014)]
                .corr("spearman")
                .iloc[0, 1],
                3,
            )
            for nm, c in SETS.items()
        }
    )
    J = [(nm, 20, sz, hd, ex) for nm in SETS for sz in ("1", "10") for hd in (20,) for ex in (-9, 0.5)]
    with ProcessPoolExecutor(3) as P:
        R = pd.DataFrame([r for o in P.map(job, J) for r in o])
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 200)
    R.round(2).to_csv("notebooks/p17_exploration/trade_model_second.csv", index=False)
    print(R[R["n"].gt(0)].round(0).drop(columns=["h", "hold"]).to_string())

    for nm in ("ETF+future", "three"):
        p = fit_predict(SETS[nm], 20)
        for sz in ("1", "10"):
            b = book(p, 20, 25, sz, 20, exit_at=-9)
            print(
                nm,
                sz,
                "\n",
                b.groupby([b.date.dt.year, "side"])
                .net.agg(["size", "mean"])
                .round(0)
                .unstack()
                .T.to_string(),
            )
