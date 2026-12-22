# ruff: noqa: B023, E402, E741, F403, F405
"""Round 4 for lasting breakdowns, India: the sets found by forward selection on all horizons, and trees on them."""

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from forecasts_brk_3 import P1
from forecasts_lab import *  # noqa: F403

from esw.models.challenger import Trees, draw_configs
from esw.models.scorecard import Scorecard

F5 = {"x_dist_max5": 1, "x_dist": 1, "x_dist_max60": 1, "f4_edge_spread21_z": 1, "f12_gvz_z": 1}
SETS = {
    "F5": F5,
    "F6": {**F5, "f8_us_credit_chg20": 0},
    "F8": {**F5, "f8_us_credit_chg20": 0, "s_lp_z": 0, "s_ret_px5": 0},
    "F5+big step": {**F5, "x_big_step20": 1},
    "P1+spread": {**P1, "f4_edge_spread21_z": 1},
}
if __name__ == "__main__":
    k = dict(target="y", pool="all")
    for n, fs in SETS.items():
        r = oof(lambda fs=fs: Scorecard(fs, l2=20, min_share=0.02), **k)
        log(f"Y4 card {n}", f"scorecard {fs}", r, **k)
        if n in ("F5", "F8"):
            for c in ("none", "sigmoid"):
                if c != "none":
                    from esw.models.calibrate import Calibrated

                    r2 = oof(
                        lambda fs=fs, c=c: Calibrated(lambda: Scorecard(fs, l2=20, min_share=0.02), c), **k
                    )
                    log(f"Y4 card {n} cal {c}", f"calibration {c}", r2, **k)
    res = []
    for i, c in enumerate(draw_configs(12, S.params.SEED + 1)):
        fs = SETS["F8"] if i % 2 else SETS["P1+spread"]
        o = oof(lambda fs=fs, c=c: Trees(fs, c, seeds=1), **k)
        log(f"Y4 search {i}", f"LightGBM random draw: {c} on {list(fs)}", o, **k)
        res.append((np.mean([quick(x)["tuning"][0] for x in o.values()]), i, c))
    print(max(res, key=lambda t: t[0]))
