"""D-060, F44: trading every Indian gap of 2% or more on the terms of our main trade (B3), development years.
Argument: "Rs 1 lakh" or "Rs 10 lakh"."""

import sys
from dataclasses import replace

import pandas as pd

from esw.config import get_settings
from esw.trading.dear_etf import DearRule, describe_trades, fund_days, trades

s, size = get_settings(), sys.argv[1]
f, rule = fund_days(size, ("IN_GOLD", "IN_SILVER"), s), DearRule()
every = replace(rule, max_cost_bps=1e9)
dear, cheap = trades(f, every), trades(f, replace(every, side=-1))
for name, x in (("main trade", trades(f, rule)), ("every gap, dear side", dear), ("every gap, cheap side", cheap),
                ("every gap", pd.concat([dear, cheap]))):  # fmt: skip
    print(size, "|", name, "|", describe_trades(x, s.params.SEED))
