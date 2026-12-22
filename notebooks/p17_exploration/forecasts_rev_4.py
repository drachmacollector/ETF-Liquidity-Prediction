# ruff: noqa: B023, E402, E741, F403, F405
"""Round 4: backward elimination on the tuning folds only: which signals can go without loss? Criterion: mean over the
horizons of the PR-AUC on the tuning folds. Confirmation figures go to the trial list; they are neither printed nor used.
A first, slower version of this script was stopped after 48 configurations; they are in the trial list as "R4 back"."""

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from forecasts_lab import *  # noqa: F403

from esw.models.scorecard import Scorecard

SIGNALS = {
    "x_ar60": -1, "x_age": -1, "x_cross20": 1, "x_noise_ratio": -1, "x_jump_share": 1, "x_recent_close": 1,
    "x_ar20": -1, "x_since_cross": -1, "x_touch5": 1, "x_touch1": 1, "x_peer_ar60": -1, "x_peer_dev": -1, "s_lp_z": -1,
    "f1_n_absz_gt2_20": -1, "x_mkt_absdev20": -1, "s_z_mean20": -1, "x_local_share": 1, "s_ret_px20": 1,
    "x_peer_wide": -1, "f13_etf_flow_agg20": -1, "f4_edge_spread21": 1, "x_nav_share": 1, "f1_n_absz_gt2_5": -1,
    "s_z_mean5": -1,
}  # fmt: skip

if __name__ == "__main__":
    t0 = time.time()
    e = Eliminate(SIGNALS, lambda f: Scorecard(f, day_weight=0.5))
    e.run("R4b")
    print(round(time.time() - t0), "s")
