# ruff: noqa: B023, E402, E741, F403, F405
"""Round 2 for the change in bps: the compact closing card as score, blends with trees and with B-AR."""

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from forecasts_chg_1 import CardThenTable
from forecasts_lab import *  # noqa: F403
from forecasts_rev_5 import CARD

from esw.models.quantile import ShareTrees

if __name__ == "__main__":
    for h in (5, 3, 1):
        r = {}
        for b in (6, 10, 15):
            r[b] = oof_change(lambda b=b: CardThenTable(CARD, h, bins=b), h)
            log_change(f"C2 card8 table {b}", f"share table, {b} groups of the compact card", r[b])
        r["r"] = oof_change(lambda: CardThenTable(CARD, h, bins=10, smooth=150.0), h)
        log_change("C2 card8 table 10 smooth 150", "as before, more smoothing", r["r"])
        r["t"] = oof_change(lambda: ShareTrees(CARD, {"rounds": 100}), h)
        log_change("C2 trees8 100", "LightGBM quantiles on the compact signals", r["t"])
        b = baseline("dprem_e", h, "IN", "core").rename(columns={f"{c}_B-AR": c for c in Q})
        log_change("C2 card8 table 10 + B-AR", "average", avg_change(r[10], {h: b}))
        log_change("C2 card8 table 10 + trees8", "average", avg_change(r[10], r["t"]))
        log_change("C2 card8 table 10 + trees8 + B-AR", "average", avg_change(r[10], r["t"], {h: b}))
