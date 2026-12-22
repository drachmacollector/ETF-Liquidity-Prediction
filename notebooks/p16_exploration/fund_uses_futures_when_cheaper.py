"""First look (P16, 22 Dec 2026, development years only): a gold fund that holds metal, and swaps it for the MCX future with
T-bills only when the quoted price of the next contract makes that cheaper.

At each contract change the T-bill yield and both futures prices are known, so the saving of the coming period is known
too. Switching between metal and future is assumed to cost 10 or 25 bps, at MCX prices in line with the metal. A positive
result is partly built in, because dear periods are skipped: what needs testing is whether the switch can be made at
those prices. Not a backtest.

REPLACED the same day by `esw.trading.carry.fund_switch`, which trades the switch in real prices and finds less.
"""

import numpy as np

from esw.config import get_settings
from esw.trading.carry import Case, holding_cost_advantage
from esw.trading.carry_study import cost_interval

s = get_settings()
for half in (5, 2):
    a = holding_cost_advantage("gold", s, 0.0, start="2014-11-01", case=Case(future_half_bps=half))
    x, days = a["advantage"].to_numpy(), a["days"].to_numpy()
    for switch in (None, 0.0010, 0.0025):
        use = np.ones(len(x), bool)
        if switch is not None:
            for i in range(len(x)):
                use[i] = x[i] > (0 if i and use[i - 1] else switch)
        moves = np.abs(np.diff(np.r_[0, use.astype(int)])) if switch else np.zeros(len(x))
        v = np.where(use, x, 0) - moves * (switch or 0)
        for year in (2014, 2018, 2021):
            k = a.index.year >= year
            per_year = k.sum() / (days[k].sum() / 365.25)
            m = 100 * per_year * v[k].mean()
            h = 100 * per_year * float(cost_interval(v[k], s.params.SEED)[0])
            name = "always futures" if switch is None else f"only when cheaper, switch {switch * 1e4:.0f} bps"
            print(
                f"spread {half} bps, {name}, from {year}: {m:.2f}% a year ({m - h:.2f} to {m + h:.2f}), {use[k].mean():.0%}"
            )
