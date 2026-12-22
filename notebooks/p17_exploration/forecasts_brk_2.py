# ruff: noqa: B023, E402, E741, F403, F405
"""Round 2 for lasting breakdowns, India: backward elimination on the tuning folds, 5 days. Criterion: log loss, because
the PR-AUC of about 100 breakdowns jumps by 10% when one signal goes (seen in a first run with that criterion, stopped
after 2 steps; its configurations are in the trial list as "Y2"). Backward ("Y2b") was too slow with 41 signals and was
stopped at 34; forward selection ("Y2f") adds one signal at a time instead."""

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from forecasts_brk_1 import E_
from forecasts_lab import *  # noqa: F403

from esw.models.scorecard import Scorecard

SIGNALS = {**E_, "s_z_slope5": 1, "f1_abs_z": 1, "f1_z_mean5": 0, "f7_peer_z_median": 0, "f1_absz_max20": 1,
           "f1_prem_bps_abs_level": 1, "f4_edge_spread21": 1, "f1_n_absz_gt2_5": 1}  # fmt: skip
if __name__ == "__main__":
    t0 = time.time()
    e = Eliminate(
        SIGNALS, lambda f: Scorecard(f, l2=20, min_share=0.02), "y", (5,), "IN", "all", tuning_only=True
    )
    print("cut", round(time.time() - t0), flush=True)
    e.score(tuple(SIGNALS))
    print("one", round(time.time() - t0), flush=True)
    cur = ()
    while len(cur) < 12:
        res = []
        for k in SIGNALS:
            if k not in cur:
                r = e.score((*cur, k))
                log(f"Y2f {len(cur) + 1} +{k}", f"with {k}: {[*cur, k]}", r, show=False, **e.key)
                res.append((metrics.log_loss(r[5]["y"], r[5]["p"]) * 100, quick(r[5])["tuning"][:2], k))
        v, q, k = min(res)
        cur = (*cur, k)
        print(len(cur), round(v, 4), np.round(q, 4), "+", k, flush=True)
    print(round(time.time() - t0), "s")
