"""P11 T11.3: probabilistic and ranking metrics. All accept optional row weights (used by the bootstrap)."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import roc_auc_score

EPS = 1e-6


def _w(y, w):
    return np.ones(len(y)) if w is None else np.asarray(w, float)


def pr_auc(y, p, w=None) -> float:
    """Average precision, sklearn definition (step-wise, ties grouped), with optional weights."""
    y, p, w = np.asarray(y, float), np.asarray(p, float), _w(y, w)
    order = np.argsort(-p, kind="mergesort")
    return _ap_sorted(y[order], p[order], w[order])


def _ap_sorted(ys, ps, ws) -> float:
    tp = np.cumsum(ws * ys)
    fp = np.cumsum(ws * (1 - ys))
    last = np.r_[np.nonzero(np.diff(ps))[0], len(ps) - 1]  # last index of each tie group
    tp, fp = tp[last], fp[last]
    if tp[-1] <= 0:
        return float("nan")
    prec = tp / np.maximum(tp + fp, 1e-300)
    rec = tp / tp[-1]
    return float(np.sum(np.diff(np.r_[0.0, rec]) * prec))


def brier(y, p, w=None) -> float:
    y, p, w = np.asarray(y, float), np.asarray(p, float), _w(y, w)
    return float(np.sum(w * (p - y) ** 2) / np.sum(w))


def bss(y, p, p_ref, w=None) -> float:
    return 1.0 - brier(y, p, w) / brier(y, p_ref, w)


def log_loss(y, p, w=None) -> float:
    y, w = np.asarray(y, float), _w(y, w)
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return float(-np.sum(w * (y * np.log(p) + (1 - y) * np.log(1 - p))) / np.sum(w))


def ece(y, p, bins: int = 10) -> float:
    """Expected calibration error with equal-count bins."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    order = np.argsort(p, kind="mergesort")
    parts = np.array_split(order, bins)
    n = len(y)
    return float(sum(len(b) / n * abs(p[b].mean() - y[b].mean()) for b in parts if len(b)))


def reliability(y, p, bins: int = 10) -> list[tuple[float, float, int]]:
    y, p = np.asarray(y, float), np.asarray(p, float)
    order = np.argsort(p, kind="mergesort")
    return [(float(p[b].mean()), float(y[b].mean()), len(b)) for b in np.array_split(order, bins) if len(b)]


def calibration_slope_intercept(y, p) -> tuple[float, float]:
    """Logistic recalibration of y on logit(p): returns (slope, intercept). Unpenalised Newton fit."""
    y = np.asarray(y, float)
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    x = np.log(p / (1 - p))
    X = np.c_[np.ones_like(x), x]
    beta = np.array([0.0, 1.0])
    for _ in range(100):
        eta = np.clip(X @ beta, -35, 35)
        mu = 1 / (1 + np.exp(-eta))
        W = mu * (1 - mu)
        H = X.T @ (X * W[:, None]) + 1e-9 * np.eye(2)
        step = np.linalg.solve(H, X.T @ (y - mu))
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            break
    return float(beta[1]), float(beta[0])


def roc_auc(y, p) -> float:
    y = np.asarray(y)
    return float(roc_auc_score(y, p)) if 0 < y.sum() < len(y) else float("nan")


QUANTILES = (0.1, 0.5, 0.9)


def pinball_rows(y, q: np.ndarray, taus=QUANTILES) -> np.ndarray:
    """Pinball loss of each row, averaged over the quantiles. `q`: rows x quantiles."""
    e = np.asarray(y, float)[:, None] - np.asarray(q, float)
    t = np.asarray(taus)
    return np.maximum(t * e, (t - 1) * e).mean(axis=1)


def quantile_summary(y, q: np.ndarray, q_ref: np.ndarray, taus=QUANTILES) -> dict:
    """Pinball loss, skill against a reference, share of outcomes inside the 10-90% range, error and direction of the
    median forecast (rows whose median forecast is 0 have no direction)."""
    y, q = np.asarray(y, float), np.asarray(q, float)
    loss, ref = pinball_rows(y, q, taus).mean(), pinball_rows(y, q_ref, taus).mean()
    mid = q[:, taus.index(0.5)]
    has = (mid != 0) & (y != 0)
    return {
        "pinball": float(loss),
        "skill": float(1 - loss / ref),
        "coverage": float(((y >= q[:, 0]) & (y <= q[:, -1])).mean()),
        "mae": float(np.abs(y - mid).mean()),
        "direction": float((np.sign(mid[has]) == np.sign(y[has])).mean()) if has.any() else float("nan"),
        "n_rows": int(len(y)),
    }


def summary(y, p, p_ref=None) -> dict:
    slope, icpt = calibration_slope_intercept(y, p)
    out = {
        "pr_auc": pr_auc(y, p),
        "brier": brier(y, p),
        "log_loss": log_loss(y, p),
        "ece": ece(y, p),
        "cal_slope": slope,
        "cal_intercept": icpt,
        "roc_auc": roc_auc(y, p),
        "mean_p": float(np.mean(p)),
        "base_rate": float(np.mean(y)),
        "n_rows": int(len(y)),
        "n_pos": int(np.sum(y)),
    }
    if p_ref is not None:
        out["bss"] = bss(y, p, p_ref)
    return out
