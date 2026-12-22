"""P17 forecasts: shared helpers of the exploration scripts (development rows only).

`oof` = out-of-fold forecasts of a model for one or several horizons; `log` = one line per configuration and task in
reports/models/trials_forecasts.csv (every configuration, failures too).
"""

from __future__ import annotations

import csv
import time
from functools import lru_cache

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from esw.config import get_settings
from esw.evaluation import metrics, splits, tasks
from esw.models import inputs

threadpool_limits(2)
S = get_settings()
BASE = S.path("runs") / "20261222-165043_baselines_dev_v2" / "oof"
TRIALS = S.path("reports") / "models" / "trials_forecasts.csv"
COLS = ["trial", "target", "market", "pool", "what_changed", "tuning_metric", "tuning_value", "confirm_value",
        "baseline_tuning", "baseline_confirm", "kept", "note"]  # fmt: skip


@lru_cache(maxsize=64)
def data(target, h, market, pool):
    return inputs.load(tasks.Task(target, h, market, pool), S).copy().assign(horizon=h)


@lru_cache(maxsize=64)
def folds(target, h, market, pool):
    t = tasks.Task(target, h, market, pool)
    days, d = splits.market_days(market, S), data(target, h, market, pool)
    out = []
    for f in splits.folds_for(market, "dev", S):
        tr, te = splits.split(d, f, S, days, t.lookahead(S))
        if len(tr) and len(te):
            out.append((f, tr, te))
    return out


def oof(make, target="rev", hs=(1, 3, 5), market="IN", pool="core", stacked=True, prep=None, cols=None):
    """`make()` -> model with fit(rows) and predict(rows). stacked: one model for all horizons. `cols`: signals needed
    (default: read from the model); fewer columns make it much faster."""
    if cols is None:
        cols = list(getattr(make(), "features", []))
    need = [*dict.fromkeys([*cols, "y", "horizon", "date", "group", "asset_class"])]
    parts = {h: [] for h in hs}
    fs = {h: {f.year: (f, tr, te) for f, tr, te in folds(target, h, market, pool)} for h in hs}
    for year in sorted(set.union(*[set(v) for v in fs.values()])):
        have = [h for h in hs if year in fs[h]]
        groups = [have] if stacked else [[h] for h in have]
        for g in groups:
            tr = pd.concat([fs[h][year][1][need] for h in g], ignore_index=True)
            if prep:
                tr = prep(tr)
            m = make().fit(tr)
            for h in g:
                f, _, te = fs[h][year]
                keep = ["instrument_id", "date", "group", "month", "pos", "y"]
                keep += [c for c in ("onset_episode_id", "days_to_onset") if c in te]
                parts[h].append(te[keep].assign(fold=year, role=f.role, p=m.predict(te)))
    return {h: pd.concat(v, ignore_index=True) for h, v in parts.items()}


@lru_cache(maxsize=64)
def baseline(target, h, market, pool):
    return pd.read_parquet(BASE / f"{target}_h{h}_{market}_{pool}.parquet")


def quick(o, col="p"):
    r = {}
    for role in ("tuning", "confirmation"):
        g = o[o["role"].eq(role)]
        if not len(g):  # not computed during a search
            r[role] = (np.nan,) * 3
            continue
        r[role] = (
            metrics.pr_auc(g["y"], g[col]),
            metrics.roc_auc(g["y"], g[col]),
            metrics.brier(g["y"], g[col]),
        )
    return r


BEST = {}


def best(target, h, market, pool):
    """Best simple method on the tuning folds by PR-AUC, and its figures."""
    k = (target, h, market, pool)
    if k not in BEST:
        b = baseline(*k)
        q = {m: quick(b, f"p_{m}") for m in ("B1", "B2", "B3", "B-RULE")}
        m = max(q, key=lambda n: q[n]["tuning"][0])
        BEST[k] = (m, q[m])
    return BEST[k]


def log(name, what, res, target="rev", market="IN", pool="core", kept="", note="", show=True):
    TRIALS.parent.mkdir(parents=True, exist_ok=True)
    new = not TRIALS.exists()
    with open(TRIALS, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(COLS)
        line = f"{name:34s}"
        for h, o in res.items():
            q = quick(o)
            m, b = best(target, h, market, pool)
            for j, metric in enumerate(("pr_auc", "roc_auc", "brier")):
                w.writerow([name, f"{target}_h{h}", market, pool, what, metric, round(q["tuning"][j], 4),
                            round(q["confirmation"][j], 4), round(b["tuning"][j], 4), round(b["confirmation"][j], 4),
                            kept, note or f"baseline {m}"])  # fmt: skip
            line += f" h{h} T {q['tuning'][0]:.3f}/{q['tuning'][1]:.3f}/{q['tuning'][2]:.3f}"
            line += f" C {q['confirmation'][0]:.3f}/{q['confirmation'][1]:.3f}/{q['confirmation'][2]:.3f} |"
    if show:
        print(line, flush=True)


def timed(f, *a, **k):
    t = time.time()
    r = f(*a, **k)
    print(f"{time.time() - t:.1f}s")
    return r


def avg(*res):
    """Average of forecasts on the log-odds scale."""
    out = {}
    for h in res[0]:
        o = res[0][h].copy()
        z = [
            np.log(np.clip(r[h]["p"], 1e-5, 1 - 1e-5) / (1 - np.clip(r[h]["p"], 1e-5, 1 - 1e-5))) for r in res
        ]
        o["p"] = 1 / (1 + np.exp(-np.mean(z, axis=0)))
        out[h] = o
    return out


class Eliminate:
    """Backward elimination for scorecards. The bins of a signal do not depend on the other signals of the card, so they
    are cut once per fold; only the weights are fitted again for every set."""

    def __init__(self, feats, card, target="rev", hs=(1, 3, 5), market="IN", pool="core", tuning_only=False):
        self.feats, self.key, self.hs = feats, dict(target=target, market=market, pool=pool), hs
        self.folds, need = [], [*feats, "y", "horizon", "date", "group", "asset_class"]
        fs = {h: {f.year: (f, tr, te) for f, tr, te in folds(target, h, market, pool)} for h in hs}
        for year in sorted(set.union(*[set(v) for v in fs.values()])):
            have = [h for h in hs if year in fs[h]]
            if tuning_only and fs[have[0]][year][0].role != "tuning":
                continue
            tr = pd.concat([fs[h][year][1][need] for h in have], ignore_index=True)
            m = card(feats).fit(tr)
            at = {b.feature: j for j, b in enumerate(m.bins)}
            keep = ["instrument_id", "date", "group", "month", "pos", "y"]
            keep += [c for c in ("onset_episode_id", "days_to_onset") if c in fs[have[0]][year][2]]
            te = [(h, m.horizons.index(h), fs[h][year][2][keep].assign(fold=year, role=fs[h][year][0].role),
                   m._x(fs[h][year][2])) for h in have]  # fmt: skip
            self.folds.append((m._x(tr), tr["y"].to_numpy(float), m._level(tr), m._weights(tr), m.l2, at, te))

    def score(self, names):
        from esw.models.scorecard import _sigmoid, fit_nonneg_logit

        parts = {h: [] for h in self.hs}
        for x, y, lev, w, l2, at, te in self.folds:
            j = [at[n] for n in names if n in at]
            a, b = fit_nonneg_logit(x[:, j], y, lev, w, l2)
            for h, k, rows, xt in te:
                parts[h].append(rows.assign(p=_sigmoid(a[k] + xt[:, j] @ b)))
        return {h: pd.concat(v, ignore_index=True) for h, v in parts.items()}

    def run(self, tag, down_to=3, value=None):
        value = value or (lambda r: np.mean([quick(o)["tuning"][0] for o in r.values()]))
        cur = tuple(self.feats)
        r = self.score(cur)
        log(f"{tag} {len(cur)}", f"backward elimination, start: {list(cur)}", r, show=False, **self.key)
        path = [(float(value(r)), cur, "")]
        while len(cur) > down_to:
            res = []
            for gone in cur:
                names = tuple(k for k in cur if k != gone)
                r = self.score(names)
                log(
                    f"{tag} {len(names)} -{gone}", f"without {gone}: {list(names)}", r, show=False, **self.key
                )
                res.append((float(value(r)), names, gone))
            best_ = max(res, key=lambda t: t[0])
            cur = best_[1]
            path.append(best_)
            print(len(cur), round(best_[0], 4), "without", best_[2], flush=True)
        return path


# ---------------------------------------------------------------- changes in bps
Q = ["q10", "q50", "q90"]


def oof_change(make, h=5, market="IN", pool="core", target="dprem_e"):
    out = []
    for f, tr, te in folds(target, h, market, pool):
        q = make().fit(tr).predict(te)
        o = te[["instrument_id", "date", "group", "month", "pos", "d"]].assign(fold=f.year, role=f.role)
        out.append(o.assign(**dict(zip(Q, q.T, strict=True))))
    return {h: pd.concat(out, ignore_index=True)}


def quick_change(o, cols=Q):
    r = {}
    for role in ("tuning", "confirmation"):
        g = o[o["role"].eq(role)]
        q = g[cols].to_numpy(float)
        y = g["d"].to_numpy(float)
        r[role] = (metrics.pinball_rows(y, q).mean(), ((y >= q[:, 0]) & (y <= q[:, 2])).mean())
    return r


def log_change(name, what, res, target="dprem_e", market="IN", pool="core", kept="", show=True):
    line = f"{name:34s}"
    with open(TRIALS, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        for h, o in res.items():
            q, b = quick_change(o), quick_change(baseline(target, h, market, pool), [f"{c}_B-AR" for c in Q])
            for j, metric in enumerate(("pinball", "coverage")):
                w.writerow([name, f"{target}_h{h}", market, pool, what, metric, round(q["tuning"][j], 4),
                            round(q["confirmation"][j], 4), round(b["tuning"][j], 4), round(b["confirmation"][j], 4),
                            kept, "baseline B-AR"])  # fmt: skip
            line += f" h{h} T {q['tuning'][0]:.2f} ({b['tuning'][0]:.2f}) cov {q['tuning'][1]:.2f}"
            line += (
                f" C {q['confirmation'][0]:.2f} ({b['confirmation'][0]:.2f}) cov {q['confirmation'][1]:.2f} |"
            )
    if show:
        print(line, flush=True)


def avg_change(*res):
    out = {}
    for h in res[0]:
        o = res[0][h].copy()
        o[Q] = np.mean([r[h][Q].to_numpy() for r in res], axis=0)
        out[h] = o
    return out
