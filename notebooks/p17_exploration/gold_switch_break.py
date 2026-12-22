"""P17 part 1: can the cost-based metal-or-future rule be broken? Enter = both switching costs, leave = 0, 10 days."""

import dataclasses as dc

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.pricing.panel import _cur
from esw.trading.carry import _etf_against_future, _inputs
from esw.trading.carry_study import describe, monthly_steps
from esw.trading.gold_switch import *


def hurdle(m, c):
    return 2 * (float(np.mean(m.one_way)) + c.half_bps + c.metal_bps)


def row(name, ex, x, part=None):
    q = monthly_steps(ex)
    o = {"case": name}
    for a in (2015, 2018, 2021):
        r = describe(q[q.index.year >= a], 1)
        o |= {f"{a}": r["pct_a_year"], f"lo{a}": r["lo"], f"hi{a}": r["hi"]}
    z = q[(q.index < "2020-03") | (q.index > "2020-12")]
    o["no_Mar-Dec20"] = 1200 * z.mean()
    o["yrs"] = describe(q, 1)["years_ahead"]
    o["w12"] = describe(q, 1)["worst_12m"]
    o["in"] = x.position["2015":].mean()
    o["chg"] = int(x.action["2015":].isin(["enter", "leave"]).sum())
    o["roll"] = int(x.action["2015":].eq("roll").sum())
    return o


def main():
    m = load_market()
    s = get_settings()
    d = m.dates
    out = []
    b = Costs()
    R = Rule(10, hurdle(m, b), 0)
    base = simulate(m, R)
    out.append(row("BASE cost-based rule", base.excess, base))
    a = simulate(m, Rule(always=True))
    out.append(row("always future", a.excess, a))
    for n, c in {
        "half 2": Costs(half_bps=2),
        "half 10": Costs(half_bps=10),
        "half 15": Costs(half_bps=15),
        "metal 5": Costs(metal_bps=5),
        "metal 25": Costs(metal_bps=25),
        "metal 50": Costs(metal_bps=50),
        "half10 metal25": Costs(half_bps=10, metal_bps=25),
        "cash -50bps": Costs(haircut=0.005),
        "T-bills as margin": Costs(margin_earns=True),
    }.items():
        x = simulate(m, Rule(10, hurdle(m, c), 0), c)
        out.append(row(n, x.excess, x))
    x = simulate(dc.replace(m, margin=np.full(len(d), 0.15)), R)
    out.append(row("margin 15% idle", x.excess, x))
    late = dc.replace(m, cheap=pd.DataFrame(m.cheap).shift(1).to_numpy())
    x = simulate(late, R)
    out.append(row("one more day late", x.excess, x))
    late = dc.replace(m, cheap=pd.DataFrame(m.cheap).shift(3).to_numpy())
    x = simulate(late, R)
    out.append(row("three more days late", x.excess, x))
    tr = [
        simulate(dc.replace(m, cheap=pd.DataFrame(m.cheap).shift(k).to_numpy()), R).excess for k in range(5)
    ]
    out.append(row("spread over 5 days", sum(tr) / 5, base))
    # no change of route while metal could not be moved (lockdown): hold whatever was held
    lock = (d >= "2020-03-20") & (d <= "2020-07-15")
    ch = m.cheap.copy()
    pos = base.position.copy()
    z = base.excess.where(~lock, 0.0)
    out.append(row("Mar20-Jul20 left out", z, base))
    # street price (IBJA 999, afternoon) as metal price, for signal and money
    st = _cur(s, "spot_street")
    st = st[st.metal.eq("gold") & st.date.le("2023-12-31")]
    print(st.purity.unique(), st.groupby(st.date.dt.year).date.nunique().to_dict())
    p = (
        st[st.purity.astype(str).isin(["999", "995"])]
        .pivot_table(index=["date", "session"], columns="purity", values="price_inr")
        .reset_index()
    )
    from esw.pricing.layer1 import street_price

    sp = street_price(st, "gold").reindex(d)
    ls = np.log(sp).to_numpy()
    L = m.log_metal
    print(
        "street vs MCX spot, bps by year:",
        pd.Series(1e4 * (ls - L), index=d).groupby(d.year).median().round(0).to_dict(),
    )
    adj = pd.Series(ls - L, index=d)
    ok = adj.notna()
    lm = pd.Series(L, index=d) + adj.rolling(20, min_periods=5).median().ffill(limit=60).fillna(0)
    mm = dc.replace(m, log_metal=lm.to_numpy(), cheap=m.cheap + 1e4 * (lm - L).to_numpy()[:, None])
    x = simulate(mm, R)
    out.append(row("street price level", x.excess, x))
    # real fund instead of metal: the same rule, money measured against GOLDBEES (price and NAV)
    f = _inputs("gold", s)["f"]
    for t in ("GOLDBEES", "HDFCGOLD", "SBIGOLD"):
        for col in ("close", "nav"):
            rel = (
                _etf_against_future(t, f, s, pd.Timestamp("2023-12-31"), col=col).reindex(d).fillna(0)
            )  # fund minus held future
            always = simulate(m, Rule(always=True))
            # base.excess uses metal; replace metal by the fund when in the future (yearly fund cost is then part of the gain)
            fut_vs_metal = pd.Series(np.r_[0, np.diff(m.log_metal)], index=d)
            lf = np.log(f["index"].ffill()).diff().fillna(0)
            swap = base.position.shift(1).fillna(0) * ((fut_vs_metal - lf) - rel)
            out.append(row(f"against {t} {col}", base.excess + swap, base))
    t = pd.DataFrame(out).round(2)
    pd.set_option("display.width", 260)
    pd.set_option("display.max_rows", 99)
    print("hurdle", hurdle(m, b))
    print(t.to_string())
    t.to_csv("notebooks/p17_exploration/gold_switch_break.csv", index=False)
    q = monthly_steps(base.excess)
    print((100 * q.groupby(q.index.year).sum()).round(2).to_dict())
    print(base[base.action.ne("")]["2015":][["action", "contract", "signal", "cost"]].round(0).to_string())


if __name__ == "__main__":
    main()
