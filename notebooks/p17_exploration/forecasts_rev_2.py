# ruff: noqa: B023, E402, E741, F403, F405
"""Round 2: more gap signals, trees with imposed directions, blends."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from forecasts_lab import *  # noqa: F403

from esw.models.challenger import Trees
from esw.models.scorecard import Scorecard

C = {"x_ar60": -1, "x_age": -1, "x_cross20": 1, "x_noise_ratio": -1, "x_jump_share": 1, "x_recent_close": 1}
G = {**C, "x_ar20": -1, "x_since_cross": -1, "x_touch5": 1, "x_touch1": 1}
H = {
    **G,
    "x_peer_ar60": -1,
    "x_peer_dev": -1,
    "s_lp_z": -1,
    "f1_n_absz_gt2_20": -1,
    "x_mkt_absdev20": -1,
    "s_z_mean20": -1,
}
I = {
    **H,
    "x_local_share": 1,
    "s_ret_px20": 1,
    "x_peer_wide": -1,
    "f13_etf_flow_agg20": -1,
    "f4_edge_spread21": 1,
    "x_nav_share": 1,
    "f1_n_absz_gt2_5": -1,
    "s_z_mean5": -1,
    "x_peer_share": 0,
    "x_gold": 0,
    "x_dear": 0,
}
num = [
    c
    for c in data("rev", 5, "IN", "core")
    if c.startswith(("f1", "f3", "f4", "f5", "f6", "f7", "f8", "f11", "f12", "f13", "x_", "s_"))
    and c != "s_bps"
]
ALL = {c: I.get(c, 0) for c in num}
W = dict(day_weight=0.5)
r = {}
for n, fs in dict(G=G, H=H, I=I).items():
    r["card " + n] = oof(lambda fs=fs: Scorecard(fs, **W))
    log(f"R2 card {n}", f"scorecard, half day weight, {list(fs)}", r["card " + n])
r["card I corr"] = oof(lambda: Scorecard(I, **W, min_iv=0.02, max_corr=0.8))
log("R2 card I corr<0.8", "as I, drops signals correlated above 0.8", r["card I corr"])
for n, fs in dict(C=C, G=G, H=H, I=I, ALL=ALL).items():
    r["tree " + n] = oof(lambda fs=fs: Trees(fs, **W))
    log(f"R2 trees {n}", f"LightGBM 4 leaves, directions imposed, {len(fs)} signals", r["tree " + n])
r["tree I free"] = oof(lambda: Trees(dict.fromkeys(I, 0), **W))
log("R2 trees I free", "as trees I without imposed directions", r["tree I free"])
log("R2 card H + trees I", "average on the log-odds scale", avg(r["card H"], r["tree I"]))
b2 = {h: baseline("rev", h, "IN", "core").assign(p=lambda t: t.p_B2) for h in (1, 3, 5)}
log("R2 card H + trees I + B2", "average on the log-odds scale", avg(r["card H"], r["tree I"], b2))
