# ruff: noqa: B023, E402, E741, F403, F405
"""Round 1 for the change in bps of unusual premiums (India gold and silver)."""

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from forecasts_lab import *  # noqa: F403
from forecasts_rev_4 import SIGNALS

from esw.models.quantile import ShareTable, ShareTrees
from esw.models.scorecard import Scorecard


class CardThenTable:
    """Chance of closing from a scorecard fitted on the same training rows, then shares per group of chances."""

    def __init__(self, feats, h, **k):
        self.card, self.h, self.k = Scorecard(feats, day_weight=0.5), h, k

    def fit(self, tr):
        r = tr[tr[f"rev_h{self.h}"].notna()].drop(columns="horizon")
        self.card.fit(r.assign(y=r[f"rev_h{self.h}"].astype(float)))
        self.t = ShareTable("score", **self.k).fit(self._s(tr))
        return self

    def _s(self, x):
        return x.assign(score=self.card.predict(x.drop(columns="horizon")))

    def predict(self, te):
        return self.t.predict(self._s(te))


if __name__ == "__main__":
    for h in (5, 3, 1):
        r = {}
        log_change(
            "C1 one group",
            "weighted quantiles of the share, no signal",
            oof_change(lambda: ShareTable("x_ar60", bins=1), h),
        )
        for c in ("x_ar60", "x_age", "x_noise_ratio", "x_touch5"):
            sign = SIGNALS[c]
            log_change(
                f"C1 table {c}",
                f"share table by {c}",
                oof_change(lambda c=c, sign=sign: ShareTable(c, trend=False), h),
            )
        for b in (4, 6, 10):
            r[b] = oof_change(lambda b=b: CardThenTable(SIGNALS, h, bins=b), h)
            log_change(f"C1 card table {b}", f"share table with {b} groups of the closing card", r[b])
        for rounds in (100, 200):
            r["t"] = oof_change(lambda rounds=rounds: ShareTrees(SIGNALS, {"rounds": rounds}), h)
            log_change(f"C1 trees {rounds}", f"LightGBM quantiles of the share, {rounds} rounds", r["t"])
        log_change("C1 card table 6 + trees", "average", avg_change(r[6], r["t"]))
