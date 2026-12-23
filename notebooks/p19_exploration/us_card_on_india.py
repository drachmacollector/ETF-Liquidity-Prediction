"""P19 scope, not pre-registered (exploratory): does a breakdown card fitted on US funds alone rank Indian fund-days?

The US card (frozen signals and settings) is fitted on US rows up to 2019 only and applied to the Indian test rows of a lockbox run;
compared with the Indian card of that run. Argument: run folder, and the opening (`dev` or a name of `held_out.OPENINGS`)."""

import sys
import warnings
from pathlib import Path

import pandas as pd

from esw.config import get_settings
from esw.evaluation import held_out, metrics, tasks, verdicts
from esw.models import inputs
from esw.models.train import ID, _stack, make_card, read_configs

warnings.filterwarnings("ignore")
run, name = Path(sys.argv[1]), sys.argv[2]
base = get_settings()
there = base if name == "dev" else held_out.settings_for(name, base)
c = read_configs(base)["y_US_all"]
rows = [inputs.load(tasks.Task("y", h, "US", "all"), base).assign(horizon=h) for h in (1, 3, 5)]
card = make_card(c).fit(_stack(rows, c["card"]["signals"]))
d = inputs.load(tasks.Task("y", 5, "IN", "all"), there).assign(horizon=5)
o = verdicts.oof(run, "y", 5, "IN", "all").merge(
    d[ID].assign(p_us=card.predict(d)), on=ID, how="left", validate="1:1"
)
for who, col in (("Indian card", "p_final"), ("US card", "p_us"), ("small model B3", "p_B3")):
    print(
        f"{who}: ROC-AUC {metrics.roc_auc(o['y'], o[col]):.3f}, PR-AUC {metrics.pr_auc(o['y'], o[col]):.3f}"
    )
r = verdicts.against(o, "p_us", "p_final", "roc_auc", base)
print(
    f"US card minus Indian card, ROC-AUC: {r['diff']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}); {r['rows']} rows, {r['events']} events"
)
print(
    "signals:",
    ", ".join(c["card"]["signals"]),
    "| last US training day",
    max(x["date"].max() for x in rows).date(),
)
print(pd.Timestamp(d["date"].max()).date())
