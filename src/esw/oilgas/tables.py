"""Figures of the P26 page from the case tables (config/oilgas_rule.md)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.evaluation.bootstrap import ci, mean_boot

LEVEL = {"A": 0.95, "B": 1 - 0.05 / 3, "C": 1 - 0.05 / 3}
SPRING = (pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-30"))
SIMPLE = ("average", "last month", "nothing")
N_REP, SEED = 5000, 20261224


def quarters(dates: pd.Series) -> pd.Series:
    return pd.Series(pd.DatetimeIndex(dates).to_period("Q").astype(str))


def mean_range(x: pd.Series, dates: pd.Series, level: float = 0.95) -> tuple[float, float]:
    """Range of an average; whole quarters are drawn again."""
    if len(x) < 8:
        return np.nan, np.nan
    return ci(mean_boot(x.to_numpy(float), quarters(dates), N_REP, SEED)[:, 0], level)


def score(d: pd.DataFrame) -> dict:
    """One line of the forecast table; `d`: cases of one fund."""
    d = d.dropna(subset=["said", "behind", "average", "last month"]).assign(nothing=0.0)
    if d.empty:
        return {"cases": 0}
    err = (d["behind"] - d["said"]).abs()
    simple = {m: float((d["behind"] - d[m]).abs().mean()) for m in SIMPLE}
    best = min(simple, key=simple.get)
    lo, hi = mean_range(err - (d["behind"] - d[best]).abs(), d["date"])
    big = d[d["said"].ge(1.0)]
    return {"cases": len(d), "behind": d["behind"].mean(), "size": d["behind"].abs().mean(), "error": err.mean(), "middle error": err.median(), "best simple": best, "simple error": simple[best],
            "low": lo, "high": hi, "within 0.5": int(err.le(0.5).sum()), "within 1": int(err.le(1.0).sum()), "said 1 or more": len(big), "came true": int(big["behind"].ge(0.5).sum()),
            "said in those": big["said"].mean(), "true in those": big["behind"].mean(), "worst": err.max(), "price up, holder down": int((d["oil"].gt(0) & d["nav"].lt(0)).sum()),
            "mark a": bool(err.mean() <= simple[best] / 2 and hi < 0), "mark b": bool(len(big) and big["behind"].ge(0.5).mean() >= 0.9)}  # fmt: skip


def without_spring(d: pd.DataFrame) -> pd.DataFrame:
    return d[~d["date"].between(*SPRING)]


def pair_line(t: pd.DataFrame, rule: str) -> dict:
    if t.empty:
        return {"months": 0}
    lo, hi = mean_range(t["net"], t["date"], LEVEL[rule])
    ep = t.groupby("episode")["net"].sum()
    return {"months": len(t), "episodes": t["episode"].nunique(), "episodes with a gain": int(ep.gt(0).sum()), "distance": t["distance"].mean(), "gross": t["gross"].mean(), "cost": t["cost"].mean(), "fee": t["fee"].mean(),
            "net": t["net"].mean(), "low": lo, "high": hi, "with a gain": int(t["net"].gt(0).sum()), "worst": t["net"].min(), "thin months": int(t["traded_far"].lt(20_000).sum())}  # fmt: skip


def pair_table(p: pd.DataFrame) -> pd.DataFrame:
    """Every rule, pair and check for the learning years and for 2020 on, with and without spring 2020."""
    rows = []
    learn = p["date"].le("2019-12-31") & p["leave"].le("2020-01-31")
    for (w, r, c), g in p.groupby(["pair", "rule", "check"]):
        early = learn.reindex(g.index)
        cuts = {"learn": g[early], "exam": g[~early], "exam without spring 2020": without_spring(g[~early])}
        rows += [{"pair": w, "rule": r, "check": c, "years": k} | pair_line(v, r) for k, v in cuts.items()]
    return pd.DataFrame(rows)
