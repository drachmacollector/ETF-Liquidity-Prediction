"""P17 part 2, reality check: the same trade with contracts a small order can really buy, with and without interest.
Rs 1 lakh: GOLDGUINEA / GOLDPETAL (8 g, 1 g); Rs 10 lakh: GOLDM (100 g). Signal and money from that contract itself."""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from esw.basis.core import near_next
from esw.config import get_settings
from esw.pricing.panel import _cur
from esw.trading.backtest import mean_ci
from esw.trading.trades import held_contract_index

P = sys.argv[1]
UNIT = {"GOLD": 1.0, "GOLDM": 1.0, "GOLDGUINEA": 10 / 8, "GOLDPETAL": 10.0}  # to Rs per 10 g


def series(sym, s, days):
    f = _cur(s, "futures_daily")
    f = f[f.symbol.eq(sym) & f.date.le("2023-12-31") & f.source.eq("in_mcx_fut_samco")]
    f = f.assign(settle=f.settle * UNIT[sym], high=f.high * UNIT[sym], low=f.low * UNIT[sym])
    n = near_next(f[f.volume.gt(0) | f.settle.gt(0)], days, 5).set_index("date")
    h = held_contract_index(n.contract_id_1, f.pivot(index="date", columns="contract_id", values="settle"))
    q = (
        f.set_index(["contract_id", "date"])
        .reindex(pd.MultiIndex.from_arrays([n.contract_id_1, n.index]))
        .reset_index(level=0, drop=True)
    )
    mid = ((q.high + q.low) / 2).where(q.volume.gt(0) & q.low.gt(0), q.settle)
    cr = q.volume * q.settle * {"GOLD": 100, "GOLDM": 10, "GOLDGUINEA": 0.8, "GOLDPETAL": 0.1}[sym] / 1e7
    return pd.DataFrame(
        {
            "F": np.log(h["index"]),
            "roll": h.roll,
            "mid": mid,
            "settle": q.settle,
            "d1": (n.T1 - n.index).dt.days,
            "cr": cr,
        }
    )


def table(sym):
    s = get_settings()
    T = pd.read_parquet(P)
    T = T[T.grp.eq("IN_GOLD") & T.date.ge("2015-05-04")].copy()
    cal = _cur(s, "calendar")
    days = pd.DatetimeIndex(cal[cal.market.eq("XNSE") & cal.is_trading].date).sort_values()
    x = series(sym, s, days)
    b = pd.read_parquet(s.path("derived") / "basis" / "basis_daily.parquet")
    S = b[b.underlying.eq("mcx_gold") & b.date.le("2023-12-31")].set_index("date").S
    r = T.drop_duplicates("date").set_index("date").cash.reindex(x.index).ffill()
    x["cheap1"] = 1e4 * (np.log1p(r * x.d1 / 365) - np.log(x.mid / S.reindex(x.index)))
    x["cheap3"] = x.cheap1.rolling(3, min_periods=2).mean()
    T = T.drop(columns=["F", "roll", "cheap1", "cheap3", "cheap10"]).merge(
        x[["F", "roll", "cheap3"]].rename_axis("date").reset_index(), on="date", how="left"
    )
    T["roll"] = T.roll.eq(True).astype(int)
    T["F"] = T.groupby("iid").F.ffill()
    T["tot"] = T.loc3 + T.cheap3
    T["y"] = T.date.dt.year
    T["liq"] = T.adv.ge(1e6) & T.F.notna()
    g = T.groupby("iid")
    T["gain"] = 1e4 * (
        (np.exp(g.F.shift(-21) - g.F.shift(-1)) - 1)
        - (np.exp(g.le.ffill(limit=3).groupby(T.iid).shift(-21) - g["le"].shift(-1)) - 1)
    )
    return T.sort_values(["iid", "date"], ignore_index=True), x


def slope_by_year(T):
    days = np.array(sorted(T.date.unique()))
    out = {}
    for y in range(2016, 2024):
        last = days[np.searchsorted(days, np.datetime64(f"{y}-01-01")) - 23]
        q = T[T.liq & (T.date < last) & T.gain.notna() & T.tot.notna()]
        t = q.gain.clip(*q.gain.quantile([0.01, 0.99]))
        v = q.tot.clip(-400, 400)
        out[y] = float((v * t).sum() / (v * v).sum())
    return out


def book(T, pred, size, M, hold=20, half=5.0, interest=True, only=None):
    rows = []
    for iid, ix in T.groupby("iid").indices.items():
        g = T.iloc[ix]
        tk = g["t"].iloc[0]
        if only and tk not in only:
            continue
        p = pred[ix]
        le, lf, r, d, L, hs, ef, ff, ro = (
            g[c].to_numpy()
            for c in ("le", "F", "cash", "date", "liq", "half" + size, "etf_fee", "fut_fee", "roll")
        )
        ref = pd.Series(le).ffill().to_numpy()
        cr = np.cumsum(ro)
        n = len(g)
        t = 0
        while t < n - hold - 1:
            if not L[t] or p[t] != p[t] or le[t + 1] != le[t + 1] or hs[t] != hs[t]:
                t += 1
                continue
            x = t + 1 + hold
            intr = 1e4 * r[t] * 0.93 * hold * 1.45 / 365 if interest else 0
            one = ff[t] + 2 * half
            c = ef[t] + 2 * hs[t] + one * (1 + cr[x - 1] - cr[t + 1])
            if p[t] + intr - c < M:
                t += 1
                continue
            while x < n - 1 and le[x] != le[x]:
                x += 1
            cd = (d[x] - d[t + 1]) / np.timedelta64(1, "D")
            gross = 1e4 * ((np.exp(lf[x] - lf[t + 1]) - 1) - (np.exp(ref[x] - le[t + 1]) - 1))
            mo = 1e4 * r[t] * 0.93 * cd / 365
            rows.append((tk, d[t], gross, mo, c, gross + (mo if interest else 0) - c))
            t = x
    return pd.DataFrame(rows, columns=["t", "date", "gross", "interest", "cost", "net"])


def job(sym):
    T, x = table(sym)
    sl = slope_by_year(T)
    pred = (T.tot.clip(-400, 400) * T.y.map(sl)).to_numpy()
    out = []
    liq = x.cr.groupby(x.index.year).median().round(1).to_dict()
    for size in ("1", "10"):
        for intr in (True, False):
            for M in (0, 25, 50):
                for nm, only in (("all", None), ("GOLDBEES", ["GOLDBEES"])):
                    if nm != "all" and (M == 50 or not intr):
                        continue
                    b = book(T, pred, size, M, interest=intr, only=only)
                    if len(b) < 5:
                        continue
                    lo, hi = mean_ci(b.net, b.date, 1000, 1)
                    a = b[b.date.ge("2021")]
                    u = b[b.date.lt("2021")]
                    out.append(
                        dict(
                            contract=sym,
                            size=size,
                            funds=nm,
                            interest=intr,
                            M=M,
                            n=len(b),
                            gross=b.gross.mean(),
                            intr=b.interest.mean(),
                            cost=b.cost.mean(),
                            net=b.net.mean(),
                            lo=lo,
                            hi=hi,
                            won=100 * (b.net > 0).mean(),
                            months=b.date.dt.to_period("M").nunique(),
                            n_to20=len(u),
                            to20=u.net.mean(),
                            n_21=len(a),
                            from21=a.net.mean(),
                        )
                    )
    return sym, sl, liq, out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as p:
        R = list(p.map(job, ["GOLD", "GOLDM", "GOLDGUINEA", "GOLDPETAL"]))
    for sym, sl, liq, _ in R:
        print(
            sym,
            "share of the gap earned in 20 days, by training year",
            {k: round(v, 2) for k, v in sl.items()},
            "| Rs crore a day",
            liq,
        )
    t = pd.DataFrame([o for r in R for o in r[3]])
    t.round(2).to_csv("notebooks/p17_exploration/trade_small_contracts.csv", index=False)
    pd.set_option("display.width", 250)
    print(t.round(0).to_string())
