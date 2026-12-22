# ruff: noqa: B023, E402, E741, F403, F405
"""Round 3: penalty, smoothing, day weight, other funds and US rows as extra training data."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from forecasts_lab import *  # noqa: F403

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
t0 = time.time()
for kw in (
    dict(l2=5.0),
    dict(l2=200.0),
    dict(l2=1000.0),
    dict(smooth=100.0),
    dict(max_bins=4),
    dict(min_share=0.1),
    dict(day_weight=1.0),
    dict(day_weight=0.0),
    dict(max_bins=10, min_share=0.03),
):
    k = dict(day_weight=0.5) | kw
    log(f"R3 card H {kw}", f"card H with {kw}", oof(lambda k=k: Scorecard(H, **k)))
print(time.time() - t0)


class Pooled:
    """Adds training rows of other pools (complete before the test year of the fold) with weight `w`."""

    def __init__(self, extra, w, feats, **k):
        self.extra, self.w, self.feats, self.k = extra, w, feats, k


def pooled(extra, w, feats, hs=(1, 3, 5), offset=True):
    """Core rows plus rows of other pools; a base level per pool and horizon."""
    parts = {h: [] for h in hs}
    fs = {h: {f.year: (f, tr, te) for f, tr, te in folds("rev", h, "IN", "core")} for h in hs}
    for year in sorted(fs[5]):
        rows = []
        have = [h for h in hs if year in fs[h]]
        for h in have:
            f, tr, _ = fs[h][year]
            rows.append(tr.assign(src=0, rw=1.0))
            for m, p in extra:
                x = data("rev", h, m, p)
                days = splits.market_days(m, S)
                x = x[x["date"] <= f.train_end]
                x = splits.purge(x, f, days, h)
                rows.append(x.assign(src=1, rw=w))
        tr = pd.concat(rows, ignore_index=True)
        card = Scorecard(feats, **{"day_weight": 0.5})
        dw = card._weights(tr) * tr["rw"].to_numpy()
        card._weights = lambda d, dw=dw: dw
        level = {(h, s): 10 * h + s for h in hs for s in (0, 1)}
        tr["horizon"] = [
            level[(h, s if offset else 0)] for h, s in zip(tr["horizon"], tr["src"], strict=True)
        ]
        card.fit(tr)
        for h in have:
            f, _, te = fs[h][year]
            p = card.predict(te.assign(horizon=level[(h, 0)]))
            parts[h].append(
                te[["instrument_id", "date", "group", "month", "pos", "y"]].assign(
                    fold=year, role=f.role, p=p
                )
            )
    return {h: pd.concat(v, ignore_index=True) for h, v in parts.items()}


for n, fs in dict(G=G, H=H).items():
    for w in (0.3, 1.0):
        log(
            f"R3 card {n} + IN other w{w}",
            f"card {n}, other Indian funds added with weight {w}",
            pooled([("IN", "other")], w, fs),
        )
    log(
        f"R3 card {n} + US w0.3",
        f"card {n}, US funds added with weight 0.3",
        pooled([("US", "core"), ("US", "other")], 0.3, fs),
    )
print(time.time() - t0)
