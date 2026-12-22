# ruff: noqa: B023, E402, E741, F403, F405
"""Round 1 for lasting breakdowns, India: scorecards, logistic and trees against B3."""

import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).parent))
from forecasts_lab import *  # noqa: F403

from esw.models.challenger import Trees
from esw.models.scorecard import Scorecard

A = {
    "x_dist": 1,
    "x_dist_max5": 1,
    "x_dist_max60": 1,
    "x_steps_to_limit": -1,
    "x_big_step20": 1,
    "x_step20": 1,
}
B = {**A, "x_peer_dist": 1, "x_peer_dd": 1, "x_mkt_absdev20": 1, "f8_breadth_absz_gt2": 1}
D = {
    **B,
    "f1_rt_dd_count20": 1,
    "f8_global_vix_z": 1,
    "f7_turnover_surge5": 1,
    "f6_nav_rv_ratio": 1,
    "f4_edge_spread21_z": 1,
    "f5_absdiv_mean5_z": 1,
    "x_ar60": 1,
    "x_age": 1,
}
E_ = {
    **D,
    "f6_nav_rv5": 1,
    "f12_gvz_z": 1,
    "f4_volume_z": 1,
    "f7_peer_z_dispersion": 1,
    "f1_prem_std20_rel": 1,
    "s_lp_z": 0,
    "x_dear": 0,
    "x_silver": 0,
    "x_gold": 0,
    "x_local_share": 0,
    "f10_age_log": -1,
    "f12_inr_ret20": 0,
    "f8_us_credit_chg20": 0,
    "s_ret_px5": 0,
    "x_nav_share": 0,
}
if __name__ == "__main__":
    hs = (1, 3, 5)
    if len(sys.argv) > 1:
        d = data("y", 5, "IN", "all")
        for a, z in ((2007, 2013), (2014, 2020)):
            q = d[d.date.dt.year.between(a, z)]
            print(a, {k: round(metrics.roc_auc(q.y[q[k].notna()], q[k].dropna()), 2) for k in E_})
        sys.exit()
    k = dict(target="y", pool="all")
    log("", "", {}, "y", show=False) if False else None
    for h in hs:
        print(h, best("y", h, "IN", "all"))
    r = {}
    for n, fs in dict(A=A, B=B, D=D, E=E_).items():
        r[n] = oof(lambda fs=fs: Scorecard(fs, l2=20, min_share=0.02), **k)
        log(f"Y1 card {n}", f"scorecard for breakdowns, bins of 2%+, {list(fs)}", r[n], **k)
        t = oof(lambda fs=fs: Trees(fs, {"min_data_in_leaf": 300, "rounds": 200}, seeds=1), **k)
        r["t" + n] = t
        log(f"Y1 trees {n}", f"LightGBM 4 leaves, {list(fs)}", t, **k)
    log("Y1 card D + trees D", "average", avg(r["D"], r["tD"]), **k)
    b3 = {h: baseline("y", h, "IN", "all").assign(p=lambda t: t.p_B3) for h in hs}
    log("Y1 card D + trees D + B3", "average", avg(r["D"], r["tD"], b3), **k)
