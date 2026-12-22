"""First look at `esw.trading.carry` (development data only). Model estimate for internal research. Not investment advice."""

import pandas as pd

from esw.config import get_settings
from esw.trading.carry import cash_and_carry, compare, summarise

pd.set_option("display.width", 200)
st = get_settings()
rows = {}
for t in ("GOLDBEES", "HDFCGOLD", "SBIGOLD", "GOLD1"):
    x = compare("gold", t)
    rows[f"{t}: futures minus ETF"] = summarise(x["excess"], st)
    rows[f"{t}: rule minus ETF"] = summarise(x["rule_excess"], st)
    rows[f"{t}: futures minus ETF, from 2015"] = summarise(x["excess"]["2015":], st)
    rows[f"{t}: rule minus ETF, from 2015"] = summarise(x["rule_excess"]["2015":], st)
    if t == "GOLDBEES":
        y = x.groupby(x.index.year)
        a = (100 * y[["future", "cash", "roll_cost", "etf", "excess", "rule_excess"]].sum()).round(2)
        print(
            a.join(y[["slope_pct", "bill_pct"]].median().round(2))
            .join(y["use_future"].mean().round(2))
            .to_string()
        )
for name, kw in {
    "silver metal minus future": {},
    "SILVERBEES minus future": {"ticker": "SILVERBEES"},
    "gold metal minus future": {"metal": "gold", "cost_pa": 0.0},
}.items():
    x = cash_and_carry(**kw)["excess"]
    rows[name + ", above T-bills"] = summarise(x, st)
    print(name, (100 * x.groupby(x.index.year).sum()).round(2).to_dict())
print(pd.DataFrame(rows).T.to_string())
