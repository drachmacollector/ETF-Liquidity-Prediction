# ruff: noqa: B023, E402, E741, F403, F405
"""Other pools with the signals found on Indian gold and silver, no new search: other Indian funds, US funds; metals and
futures with the few signals they have."""

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from forecasts_lab import *  # noqa: F403
from forecasts_rev_4 import SIGNALS
from forecasts_rev_5 import CARD

from esw.models.challenger import Trees
from esw.models.scorecard import Scorecard

W = dict(day_weight=0.5)
if __name__ == "__main__":
    for m, p in (("IN", "other"), ("US", "core"), ("US", "other")):
        k = dict(target="rev", market=m, pool=p)
        print(
            m,
            p,
            [
                (
                    h,
                    best("rev", h, m, p)[0],
                    [
                        tuple(round(float(v), 3) for v in best("rev", h, m, p)[1][r])
                        for r in ("tuning", "confirmation")
                    ],
                )
                for h in (1, 3, 5)
            ],
        )
        have = set(data("rev", 5, m, p).columns)
        full = {a: b for a, b in SIGNALS.items() if a in have}
        card = {a: b for a, b in CARD.items() if a in have}
        r = oof(lambda: Scorecard(card, **W), **k)
        log(f"O1 card8 {m} {p}", f"compact card of Indian gold, {list(card)}", r, **k)
        a = oof(
            lambda: Scorecard(
                {**card, "x_noise_ratio": -1, "x_touch5": 1, "x_ar60": -1, "x_recent_close": 1}, **W
            ),
            **k,
        )
        log(f"O1 card12 {m} {p}", "plus noise ratio, touch5, ar60, recent closing", a, **k)
        a = oof(lambda: Scorecard(full, **W), **k)
        log(f"O1 card all {m} {p}", f"all {len(full)} signals", a, **k)
        t = oof(lambda: Trees(full, **W), **k)
        log(f"O1 trees {m} {p}", f"LightGBM, {len(full)} signals", t, **k)
        log(f"O1 avg {m} {p}", "average of card all and trees", avg(a, t), **k)
    ST = {
        "f1_abs_z": 0,
        "f1_n_absz_gt2_5": -1,
        "s_z_mean5": -1,
        "s_z_slope5": 1,
        "x_recent_close": 1,
        "x_dear": 0,
        "x_silver": 0,
        "x_abs_dev": 0,
    }
    for t, m, p in (("lp_rev", "IN", "metals"), ("bas_rev", "IN", "mcx"), ("bas_rev", "US", "comex")):
        k = dict(target=t, market=m, pool=p)
        print(
            t,
            p,
            [
                (
                    h,
                    best(t, h, m, p)[0],
                    [
                        tuple(round(float(v), 3) for v in best(t, h, m, p)[1][r])
                        for r in ("tuning", "confirmation")
                    ],
                )
                for h in (1, 3, 5)
            ],
        )
        log(f"O1 card {t} {p}", f"state signals only: {list(ST)}", oof(lambda: Scorecard(ST, **W), **k), **k)
