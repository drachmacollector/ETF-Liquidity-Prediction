"""P20 G2: a pressure alarm per metal, refitted every year on earlier rows only (as in the exam: last 10 days before the year left
out). Points model with non-negative weights, so every signal can only raise the alarm. Alarm level: the share of earlier evenings
that would have been on alarm (budget), so no level is chosen on 2024 to 2026. Prints alarm spells and warnings before breaks."""

import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize

pd.set_option("display.width", 250)
z = pd.read_parquet("data/derived/explain/pressure_table.parquet")
H, QUIET = 10, 10
SETS = {
    "gap only": ["absgap"],
    "volume, India, swing": ["lv5", "alp_z", "arun20"],
    "volume, India, swing, gap": ["lv5", "alp_z", "arun20", "absgap"],
    "volume, India, future, swing": ["lv5", "alp_z", "arun20", "afut_z"],
    "all pressure": ["lv5", "alp_z", "arun5", "arun20", "wobble", "absgap", "wide"],
    "all pressure, no gap": ["lv5", "alp_z", "arun5", "arun20", "wobble"],
}


def fit(x, y, l2=1.0):
    def f(t):
        s = x @ t[1:] + t[0]
        p = 1 / (1 + np.exp(-s))
        g = p - y
        return (np.logaddexp(0, s) - y * s).sum() + l2 * (t[1:] ** 2).sum(), np.r_[
            g.sum(), x.T @ g + 2 * l2 * t[1:]
        ]

    r = minimize(
        f,
        np.r_[-2.0, np.full(x.shape[1], 0.1)],
        jac=True,
        method="L-BFGS-B",
        bounds=[(None, None)] + [(0, None)] * x.shape[1],
    )
    return r.x


def spells(on, quiet=QUIET):
    i = np.nonzero(on)[0]
    return i[np.r_[True, np.diff(i) > quiet]] if len(i) else i


def scores(cols, first=2014):
    out = pd.Series(np.nan, index=z.index)
    lev = {}
    for y in range(first, 2027):
        cut = pd.Timestamp(f"{y}-01-01")
        tr = z[(z["date"] < cut - pd.Timedelta(days=16)) & z["calm"] & z["soon"].notna()]
        v = tr[cols].fillna(tr[cols].median())
        mu, sd = v.mean(), v.std()
        t = fit(((v - mu) / sd).clip(-3, 3).to_numpy(), tr["soon"].to_numpy())
        te = z["date"].dt.year.eq(y)
        out[te] = (
            t[0] + ((z.loc[te, cols].fillna(tr[cols].median()) - mu) / sd).clip(-3, 3).to_numpy() @ t[1:]
        )
        past = t[0] + ((v - mu) / sd).clip(-3, 3).to_numpy() @ t[1:]
        lev[y] = past
        w = t[1:]
    return out, lev, dict(zip(cols, w.round(2), strict=True))


def judge(on, lo, hi):
    n = {"alarm days": 0, "spells": 0, "right": 0, "events": 0, "before": []}
    for _, i in z.groupby("metal").groups.items():
        x = z.loc[i]
        a, now = on[i].to_numpy(bool), x["now"].to_numpy(bool)
        per = x["date"].between(lo, hi).to_numpy()
        ev = [k for k in spells(now) if per[k]]
        st = [k for k in spells(a) if per[k]]
        n["alarm days"] += int((a & per).sum())
        n["spells"] += len(st)
        n["right"] += sum(bool(now[k : k + H + 1].any()) for k in st)
        n["events"] += len(ev)
        n["before"] += [next((k - j for j in range(max(0, k - H), k) if a[j]), 0) for k in ev]
    return n | {"warned": sum(v > 0 for v in n["before"])}


if __name__ == "__main__":
    for name, cols in SETS.items():
        s, lev, w = scores(cols)
        for budget in (0.02, 0.05):
            on = pd.Series(False, index=z.index)
            for y, past in lev.items():
                te = z["date"].dt.year.eq(y)
                on[te] = s[te] >= np.quantile(past, 1 - budget)
            for per in (("2014", "2023-12-31"), ("2024", "2027")):
                j = judge(on, *map(pd.Timestamp, per))
                print(
                    f"{name:32s} {budget:.2f} {per[0]}: alarm days {j['alarm days']:4d} spells {j['spells']:3d} right {j['right']:3d} | events {j['events']:2d} warned {j['warned']:2d} days before {j['before']}"
                )
            if len(sys.argv) > 1 and sys.argv[1] == name:
                x = z[on & z["date"].ge("2024")]
                print(
                    x[["metal", "date", "absgap", "vol5", "india5", "lp_z", "fut3", "run20", "run5"]]
                    .round(2)
                    .to_string()
                )
        print("   weights last year", w)
