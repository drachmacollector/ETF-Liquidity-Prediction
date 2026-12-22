"""Closes the trial list: marks the configurations that were kept and adds those that were only run by `esw models dev`
(changes in bps of the other pools, challengers of the pools without a search). Usage: forecasts_finish.py <run id>"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "reports" / "models" / "trials_forecasts.csv"
KEPT = {
    ("R5 card8 cal none", "rev", "IN", "core"), ("O1 card8 IN other", "rev", "IN", "other"),
    ("O1 card12 US core", "rev", "US", "core"), ("O1 card12 US other", "rev", "US", "other"),
    ("C2 card8 table 10", "dprem_e", "IN", "core"), ("Y4 card F8", "y", "IN", "all"), ("Y3 card P1 US", "y", "US", "all"),
    ("O1 card lp_rev metals", "lp_rev", "IN", "metals"), ("O1 card bas_rev mcx", "bas_rev", "IN", "mcx"),
    ("O1 card bas_rev comex", "bas_rev", "US", "comex"),
}  # fmt: skip

run = ROOT / "runs" / sys.argv[1]
t = pd.read_csv(PATH)
t = t[~t["trial"].astype(str).str.startswith("final run")]
fam = t["target"].str.replace(r"_h\d$", "", regex=True)
key = list(zip(t["trial"], fam, t["market"], t["pool"], strict=True))
t["kept"] = ["yes" if k in KEPT else "no" for k in key]
missing = KEPT - set(key)
if missing:
    raise SystemExit(f"not in the trial list: {missing}")
rows = []
c = pd.read_csv(run / "change_against.csv")
for (m, p, h), g in c[~(c["market"].eq("IN") & c["pool"].eq("core"))].groupby(["market", "pool", "horizon"]):
    g = g.set_index("period")
    rows.append(["final run, share table", f"dprem_e_h{h}", m, p, "share table of the pool's own card, 10 groups", "pinball",
                 g.loc["tuning", "value"], g.loc["confirmation", "value"], g.loc["tuning", "reference"],
                 g.loc["confirmation", "reference"], "yes", "baseline B-AR"])  # fmt: skip
s = pd.read_csv(run / "scores.csv")
s = s[s["model"].isin(["trees", "card"]) & s["metric"].eq("pr_auc")]
for (tg, m, p, h), g in s.groupby(["target", "market", "pool", "horizon"]):
    v = g.pivot(index="period", columns="model", values="value")
    if "trees" in v:
        rows.append(["final run, trees", f"{tg}_h{h}", m, p, "LightGBM with the settings of config/model_configs", "pr_auc",
                     v.loc["tuning", "trees"], v.loc["confirmation", "trees"], v.loc["tuning", "card"],
                     v.loc["confirmation", "card"], "no", "compared with the scorecard"])  # fmt: skip
out = pd.concat([t, pd.DataFrame(rows, columns=t.columns)], ignore_index=True)
out.to_csv(PATH, index=False)
n = out.assign(f=out["target"].str.replace(r"_h\d$", "", regex=True)).drop_duplicates(
    ["trial", "what_changed", "f", "market", "pool"]
)
print(len(n), "configurations;", n["kept"].eq("yes").sum(), "kept")
