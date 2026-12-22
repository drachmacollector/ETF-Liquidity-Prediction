# ruff: noqa: B023, E402, E741, F403, F405
"""Round 5: the compact card of round 4, calibration, and the random search of the challenger (40 draws)."""

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from forecasts_lab import *  # noqa: F403
from forecasts_rev_4 import SIGNALS

from esw.models.calibrate import Calibrated
from esw.models.challenger import Trees, draw_configs
from esw.models.scorecard import Scorecard

CARD = ["x_age", "x_cross20", "x_ar20", "x_jump_share", "x_touch1", "s_lp_z", "x_mkt_absdev20", "x_peer_wide"]
CARD = {k: SIGNALS[k] for k in CARD}
if __name__ == "__main__":
    W = dict(day_weight=0.5)
    r = {}
    for m in ("none", "sigmoid", "isotonic"):
        r[m] = oof(lambda m=m: Calibrated(lambda: Scorecard(CARD, **W), m))
        log(f"R5 card8 cal {m}", f"compact card, calibration {m}: {list(CARD)}", r[m])
    r["sep"] = oof(lambda: Scorecard(CARD, **W), stacked=False)
    log("R5 card8 separate", "compact card, one card per horizon", r["sep"])
    r["t"] = oof(lambda: Trees(CARD, **W))
    log("R5 trees8", "LightGBM on the signals of the compact card", r["t"])
    log("R5 card8 + trees8", "average", avg(r["none"], r["t"]))
    res = []
    for i, c in enumerate(draw_configs(40, S.params.SEED)):
        fs = SIGNALS if i % 2 else CARD
        o = oof(lambda fs=fs, c=c: Trees(fs, c, seeds=1, **W))
        res.append((np.mean([quick(x)["tuning"][0] for x in o.values()]), i, len(fs), c))
        log(f"R5 search {i}", f"LightGBM random draw on {len(fs)} signals: {c}", o, show=False)
    for v in sorted(res, key=lambda t: -t[0])[:6]:
        print(v)
    print("median", np.median([v[0] for v in res]))
