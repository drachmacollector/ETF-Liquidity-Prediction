"""After part 2 (exploratory): your gold or silver fund is 2% dearer than usual today. Buy another fund of the same metal instead of
waiting? No bet on the metal: both funds hold it. Signal on day t, purchase at the next close, difference after h days in traded
prices, less the difference in trading cost (Rs 1 lakh). Alternative = lowest premium plus trading cost there and back among
funds that trade at least Rs 10 lakh a day, known on day t."""

import sys
import warnings

import numpy as np
import pandas as pd

from esw.config import get_settings, use_settings
from esw.evaluation import held_out
from esw.evaluation.added_rules import episodes
from esw.evaluation.splits import market_days
from esw.trading import buyers
from esw.trading.backtest import mean_ci

warnings.filterwarnings("ignore")
s = held_out.settings_for("in_all", get_settings())
use_settings(s)
SEED, days, real, rows = s.params.SEED, market_days("IN", s), buyers._panel, []
PER = (
    ("2010-23", "2010", "2023-12-31"),
    ("part 1", "2024", "2025-06-30"),
    ("part 2", "2025-07-01", "2027"),
    ("2024 on", "2024", "2027"),
    ("from Apr 2026", "2026-04-01", "2027"),
)
g = {"gold": "IN_GOLD", "silver": "IN_SILVER"}[sys.argv[1]]
buyers._panel = lambda st, mk, _: real(st, mk, [g])
w = buyers.wide_panel(s)
raw, later, one = w["close"], w["close"].ffill(limit=5), w["one_way"].ffill(limit=20)
score = (w["prem_bps"] + 2 * w["one_way"]).where(w["adv"].ge(1e6))
for dear in (100, 200):
    on = w["dev_bps"].ge(dear) & w["prem_bps"].gt(0) & w["adv"].ge(1e6)
    best = score.fillna(np.inf).idxmin(axis=1)
    for h in (5, 20, 60):
        out = []
        for i, t in enumerate(raw.index[: -h - 1]):
            for f in on.columns[on.iloc[i]]:
                a = best.iloc[i]
                if a == f or score.at[t, f] - score.at[t, a] < 50:
                    continue
                p = raw.iloc[i + 1][[f, a]]
                q = later.iloc[i + 1 + h][[f, a]]
                if p.notna().all() and q.notna().all():
                    net = 1e4 * (q[a] / p[a] - q[f] / p[f]) - 2 * (one.iloc[i + 1][a] - one.iloc[i + 1][f])
                    out.append((t, f, a, net))
        x = pd.DataFrame(out, columns=["date", "fund", "alt", "net"])
        r = {"dear by": dear, "held": h}
        for name, lo, hi in PER:
            y = x[x["date"].between(lo, hi)].reset_index(drop=True)
            if len(y) < 3:
                r[name] = f"{len(y)} d"
                continue
            a, b = mean_ci(y["net"], y["date"], 1000, SEED)
            e = y["net"].groupby(episodes(y["date"], days)).mean()
            r[name] = (
                f"{y['net'].mean():.0f} ({a:.0f} to {b:.0f}) {len(y)} d; per episode {e.mean():.0f}, {(e > 0).sum()}/{len(e)}"
            )
        r["better, 2024 on"] = f"{(x.loc[x['date'].ge('2024'), 'net'] > 0).mean():.0%}"
        rows.append(r)
print(sys.argv[1])
print(pd.DataFrame(rows).to_string(index=False))
print(
    "most used alternative, 2024 on:",
    x.loc[x["date"].ge("2024"), "alt"].value_counts().head(4).to_dict(),
    np.round(len(x)),
)
