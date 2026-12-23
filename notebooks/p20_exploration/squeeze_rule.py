"""P20 G2: "pressure is building" = heavy ETF trading AND metal dear in India against import cost. Limits are places in all earlier
evenings of both metals (from 2010), so they move with the market and need no fitting. All settings, design years and later years."""

import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
z = pd.read_parquet("data/derived/explain/pressure_table.parquet").sort_values(
    ["date", "metal"], ignore_index=True
)
H, QUIET = 10, 10


def place(v):
    """Share of all earlier evenings (both metals) with a lower value; needs 250 earlier values."""
    x, d = v.to_numpy(float), z["date"].to_numpy()
    out = np.full(len(x), np.nan)
    first = np.searchsorted(d, d)  # rows strictly before today's date
    s, k = np.empty(0), 0
    for i in range(len(x)):
        if first[i] > k:
            new = x[k : first[i]]
            s = np.sort(np.r_[s, new[np.isfinite(new)]])
            k = first[i]
        if np.isfinite(x[i]) and len(s) >= 250:
            out[i] = np.searchsorted(s, x[i]) / len(s)
    return out


z["r_vol"], z["r_ind"], z["r_fut"], z["r_run"] = (
    place(z["vol5"]),
    place(z["lp_z"].groupby(z["metal"]).ffill(limit=3)),
    place(z["afut_z"]),
    place(z["arun20"]),
)


def spells(on, quiet=QUIET):
    i = np.nonzero(on)[0]
    return i[np.r_[True, np.diff(i) > quiet]] if len(i) else i


def judge(on, lo, hi, h=H):
    r = dict(days=0, spells=0, right=0, events=0, warned=0, before=[])
    for _, x in z.assign(on=on).groupby("metal"):
        a, now, per = x["on"].to_numpy(bool), x["now"].to_numpy(bool), x["date"].between(lo, hi).to_numpy()
        ev, st = [k for k in spells(now) if per[k]], [k for k in spells(a) if per[k]]
        b = [next((k - j for j in range(max(0, k - h), k) if a[j]), 0) for k in ev]
        r["days"] += int((a & per).sum())
        r["spells"] += len(st)
        r["events"] += len(ev)
        r["right"] += sum(bool(now[k : k + h + 1].any()) for k in st)
        r["warned"] += sum(v > 0 for v in b)
        r["before"] += [int(v) for v in b if v]
    return r


if __name__ == "__main__":
    rows = []
    for a in (0.8, 0.85, 0.9, 0.95):
        for b in (0.8, 0.85, 0.9, 0.95):
            on = (z["r_vol"] >= a) & (z["r_ind"] >= b)
            for n, lo, hi in (("2011-23", "2011", "2023-12-31"), ("2024-26", "2024", "2027")):
                rows.append(
                    {"trading": a, "India": b, "years": n} | judge(on, pd.Timestamp(lo), pd.Timestamp(hi))
                )
    print(pd.DataFrame(rows).to_string(index=False))
    on = (z["r_vol"] >= 0.9) & (z["r_ind"] >= 0.9)
    for m, x in z[on].groupby("metal"):
        x = x.reset_index(drop=True)
        g = (x["date"].diff().dt.days > 16).cumsum()
        print(
            m,
            x.groupby(g)
            .agg(
                start=("date", "min"),
                end=("date", "max"),
                days=("date", "size"),
                vol=("vol5", "max"),
                india=("india5", "max"),
            )
            .round(1)
            .to_string(),
        )
    ok = z["r_vol"].notna() & z["r_ind"].notna() & z["soon"].notna()
    for n, lo, hi in (("2011-23", "2011", "2023-12-31"), ("2024-26", "2024", "2027")):
        x = z[ok & z["date"].between(lo, hi)]
        q = (x["r_vol"] >= 0.9).astype(int) * 2 + (x["r_ind"] >= 0.9).astype(int)
        print(
            n,
            x.groupby(q.map({0: "neither", 1: "India dear", 2: "heavy trading", 3: "both"}))
            .agg(days=("soon", "size"), gap_2pct_in_10_days=("soon", "mean"))
            .round(3)
            .to_string(),
        )
