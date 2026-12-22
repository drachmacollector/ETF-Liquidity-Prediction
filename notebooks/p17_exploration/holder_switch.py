"""P17: the metal-or-future rule for someone who holds a gold ETF: the ETF's own dearness is added to the future's cheapness."""

import dataclasses as dc
import itertools
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.trading.carry_study import describe, monthly_steps
from esw.trading.gold_switch import *


def job(a):
    t, add_dear = a
    s = get_settings()
    m = load_market()
    d = m.dates
    from esw.pricing.panel import _cur

    iid = _cur(s, "instrument").set_index("ticker").instrument_id[t]
    p = (
        pd.read_parquet(
            s.path("derived") / "pricing" / "pricing_panel.parquet",
            columns=["instrument_id", "date", "close", "traded_value"],
            filters=[("instrument_id", "==", iid), ("date", "<=", pd.Timestamp("2023-12-31"))],
        )
        .set_index("date")
        .reindex(d)
    )
    le = np.log(p.close.where(p.traded_value.gt(0))).ffill()
    loc = 1e4 * (le - m.log_metal)
    loc = (loc - loc.rolling(60, min_periods=40).median()).fillna(0).clip(-500, 500)
    mm = dc.replace(m, log_metal=le.to_numpy(), cheap=m.cheap + (loc.to_numpy()[:, None] if add_dear else 0))
    out = []
    for half, etf in ((5, 17), (5, 27)):
        for N, e, l in ((10, None, 0), (5, None, 0), (10, 60, 0), (10, None, -20), (10, None, 20)):
            c = Costs(half_bps=half, metal_bps=etf)
            h = 2 * (float(np.mean(m.one_way)) + half + etf)
            r = Rule(N, e or h, l)
            for parts in (1, 5):
                x = spread(mm, r, c, parts)
                q = monthly_steps(x.excess)
                f = {y: describe(q[q.index.year >= y], 1) for y in (2015, 2018, 2021)}
                out.append(
                    dict(
                        fund=t,
                        dear=add_dear,
                        etf_cost=etf,
                        N=N,
                        enter=round(e or h),
                        leave=l,
                        parts=parts,
                        **{f"{k}{y}": v[k] for y, v in f.items() for k in ("pct_a_year", "lo", "hi")},
                        inn=x.position["2015":].mean(),
                        w12=f[2015]["worst_12m"],
                        yrs=f[2015]["years_ahead"],
                    )
                )
    a = simulate(mm, Rule(always=True), Costs(metal_bps=17))
    q = monthly_steps(a.excess)
    out.append(
        dict(
            fund=t,
            dear="always",
            pct_a_year2015=q.mean() * 1200,
            pct_a_year2018=q[q.index.year >= 2018].mean() * 1200,
            pct_a_year2021=q[q.index.year >= 2021].mean() * 1200,
        )
    )
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as P:
        t = pd.DataFrame(
            [
                r
                for o in P.map(job, itertools.product(("GOLDBEES", "SBIGOLD", "HDFCGOLD"), (False, True)))
                for r in o
            ]
        )
    pd.set_option("display.width", 260)
    pd.set_option("display.max_rows", 200)
    t.round(3).to_csv("notebooks/p17_exploration/holder_switch.csv", index=False)
    print(t.round(2).to_string(index=False))
