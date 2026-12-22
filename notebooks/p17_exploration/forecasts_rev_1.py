# ruff: noqa: B023, E402, E741, F403, F405
"""Round 1: scorecards for "does the Indian gold/silver gap close", one card for all horizons."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from forecasts_lab import *  # noqa: F403

from esw.evaluation.baselines_v2 import Logit
from esw.models.scorecard import Scorecard

for h in (1, 3, 5):
    print(h, best("rev", h, "IN", "core"))
A = {"x_ar60": -1, "x_age": -1, "x_cross20": 1}
B = {**A, "x_noise_ratio": -1, "x_jump_share": 1}
C = {**B, "x_recent_close": 1}
D = {**C, "x_peer_dev": -1, "s_lp_z": -1}
E_ = {**D, "f1_n_absz_gt2_20": -1, "x_mkt_absdev20": -1, "s_z_mean20": -1}
F = {
    **E_,
    "x_local_share": 1,
    "s_ret_px20": 1,
    "x_peer_wide": -1,
    "f13_etf_flow_agg20": -1,
    "f4_edge_spread21": 1,
}
for n, fs in dict(A=A, B=B, C=C, D=D, E=E_, F=F).items():
    log(f"R1 card {n}", f"scorecard stacked horizons, signals {list(fs)}", oof(lambda fs=fs: Scorecard(fs)))
log("R1 card C separate", "as C, one card per horizon", oof(lambda: Scorecard(C), stacked=False))
log("R1 card C day-weight", "as C, each day counts equally", oof(lambda: Scorecard(C, day_weight=1.0)))
log("R1 card C half day-weight", "as C, day weight 0.5", oof(lambda: Scorecard(C, day_weight=0.5)))
for n, fs in dict(B=B, C=C, D=D).items():
    log(
        f"R1 logit {n}",
        f"plain logistic per horizon C=0.01, {list(fs)}",
        oof(lambda fs=fs: Logit(list(fs), 0.01), stacked=False),
    )
