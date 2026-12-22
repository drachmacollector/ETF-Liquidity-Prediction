# ruff: noqa: B023, E402, E741, F403, F405
"""Round 3 for lasting breakdowns: small cards built by thinking instead of searching, day weights, more smoothing, blends
with B3; India and US."""

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from forecasts_lab import *  # noqa: F403

from esw.models.challenger import Trees
from esw.models.scorecard import Scorecard

# how near the limit, how jumpy, what the market does, how lasting
P1 = {
    "x_dist": 1,
    "x_dist_max5": 1,
    "x_dist_max60": 1,
    "x_big_step20": 1,
    "f12_gvz_z": 1,
    "f8_global_vix_z": 1,
}
P2 = {**P1, "s_z_slope5": 1, "f5_absdiv_mean5_z": 1, "f8_breadth_absz_gt2": 1, "f1_n_absz_gt2_5": 1}
P3 = {
    "x_dist": 1,
    "x_dist_max5": 1,
    "x_dist_max60": 1,
    "x_big_step20": 1,
    "f1_abs_z": 1,
    "f1_n_absz_gt2_5": 1,
    "f7_turnover_surge5": 1,
    "f6_nav_rv_ratio": 1,
}
if __name__ == "__main__":
    for m in sys.argv[1:] or ("IN", "US"):
        k = dict(target="y", market=m, pool="all")
        for h in (1, 3, 5):
            print(m, h, best("y", h, m, "all"), flush=True)
        b3 = {h: baseline("y", h, m, "all").assign(p=lambda t: t.p_B3) for h in (1, 3, 5)}
        for n, fs in dict(P1=P1, P2=P2, P3=P3).items():
            fs = {a: b for a, b in fs.items() if a in data("y", 5, m, "all")}
            r = oof(lambda fs=fs: Scorecard(fs, l2=20, min_share=0.02), **k)
            log(f"Y3 card {n} {m}", f"scorecard, chosen by reasoning: {list(fs)}", r, **k)
            log(f"Y3 card {n} + B3 {m}", "average with B3", avg(r, b3), **k)
        r = oof(lambda fs=fs: Scorecard(fs, l2=20, min_share=0.01, max_bins=6, smooth=100), **k)
        log(f"Y3 card P3 bins 1% {m}", "bins of 1%+, smoothing 100", r, **k)
        r = oof(lambda fs=fs: Scorecard(fs, l2=20, min_share=0.02, day_weight=0.5), **k)
        log(f"Y3 card P3 day-weight {m}", "days with many funds count less", r, **k)
        t = oof(
            lambda fs=fs: Trees(fs, {"num_leaves": 2, "min_data_in_leaf": 300, "rounds": 200}, seeds=1), **k
        )
        log(f"Y3 stumps P3 {m}", "LightGBM with 2 leaves", t, **k)
