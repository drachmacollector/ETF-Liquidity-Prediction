"""MI-15: the daily gold rule with the first real quotes (23 Dec 2026): MCX depth and a dealer's list price.

Development years only. Prints and writes `gold_switch_quotes.csv`.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from esw.trading.carry_study import monthly_steps
from esw.trading.gold_switch import Costs, cost_rule, lagged, load_market, simulate, spread
from esw.trading.gold_switch_study import GRID, PARTS, summary

# Rs per 10 g: (bid levels, kg), (ask levels, kg), as in the user's screenshots, 10:58 IST
FEB = ([(123753, 2), (123749, 2), (123742, 1), (123741, 2), (123736, 2)],
       [(123777, 1), (123784, 1), (123793, 1), (123794, 6), (123796, 1)])  # fmt: skip
APR = ([(125281, 1), (125280, 1), (125278, 1), (125272, 1), (125269, 2)],
       [(125358, 1), (125359, 1), (125361, 1), (125363, 1), (125365, 1)])  # fmt: skip
DEALER = (122366, 123066)


def walk(levels: list, mid: float, kg: float) -> float:
    """Average distance from the middle price, bps, of an order of `kg` that eats the visible levels."""
    left, paid = kg, 0.0
    for px, q in levels:
        take = min(left, q)
        paid, left = paid + take * abs(px - mid), left - take
    return np.nan if left > 0 else 1e4 * paid / kg / mid


def main() -> None:
    for name, (bid, ask) in {"Feb 2027": FEB, "Apr 2027": APR}.items():
        mid = (bid[0][0] + ask[0][0]) / 2
        one_way = {kg: round((walk(bid, mid, kg) + walk(ask, mid, kg)) / 2, 2) for kg in (1, 5)}
        print(name, "gap", ask[0][0] - bid[0][0], "Rs; one way, bps, by kg:", one_way)
    print("dealer 995, one way, bps:", round(5e3 * (DEALER[1] - DEALER[0]) / np.mean(DEALER), 1))
    m = load_market()
    parts = [lagged(m, k) for k in range(PARTS)]
    base = cost_rule(m, Costs())
    rows = []
    for half, metal in [(5, 10), (2, 10), (2, 15), (2, 20), (2, 28.5), (3.5, 28.5), (5, 28.5)]:
        c = Costs(half_bps=half, metal_bps=metal)
        for name, rule in {"frozen limits": base, "limits follow costs": cost_rule(m, c)}.items():
            r = summary(spread(m, rule, c, PARTS), 20261117)
            rows.append({"future": half, "metal": metal, "rule": name, "enter": rule.enter} | r)
        if (half, metal) in [(5, 10), (2, 10), (2, 28.5), (5, 28.5)]:
            res = []
            for g in GRID:
                q = 100 * monthly_steps(sum(simulate(p, g, c)["excess"] for p in parts) / PARTS)
                y = q.groupby(q.index.year).sum()
                res.append([y[y.index >= a].mean() for a in (2015, 2018, 2021)])
            med = np.median(res, axis=0)
            rows.append(
                {"future": half, "metal": metal, "rule": f"middle of {len(GRID)} settings"}
                | dict(zip(("from 2015", "from 2018", "from 2021"), med, strict=True))
            )
    out = pd.DataFrame(rows)
    out.to_csv(Path(__file__).with_suffix(".csv"), index=False)
    print(out.drop(columns=["years ahead", "worst 12 months"]).round(2).to_string())


if __name__ == "__main__":
    main()
