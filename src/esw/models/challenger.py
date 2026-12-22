"""P17 T17.2: the gradient-boosted challenger (Spec §8.2), LightGBM with settings for small data.

Few leaves, many rows per leaf, strong penalties; the direction of a signal is imposed where the scorecard imposes it.
Several copies with different seeds are averaged. Deterministic for a given seed.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import lightgbm as lgb
import numpy as np
import pandas as pd

BASE = {
    "verbosity": -1, "num_threads": 2, "deterministic": True, "force_row_wise": True, "bagging_freq": 1,
    "feature_pre_filter": False,
}  # fmt: skip
SMALL = {
    "learning_rate": 0.03, "num_leaves": 4, "min_data_in_leaf": 100, "lambda_l2": 20.0, "feature_fraction": 0.6,
    "bagging_fraction": 0.6, "rounds": 200,
}  # fmt: skip


def draw_configs(n: int, seed: int) -> list[dict]:
    """Random search space (at most 40 draws, Spec §8.2)."""
    if n > 40:
        raise ValueError("at most 40 configurations")
    r = np.random.default_rng(seed)
    pick = {
        "learning_rate": [0.02, 0.03, 0.05], "num_leaves": [2, 3, 4, 6, 8], "min_data_in_leaf": [50, 100, 200, 300],
        "lambda_l2": [5.0, 20.0, 50.0, 100.0], "feature_fraction": [0.4, 0.6, 0.8, 1.0],
        "bagging_fraction": [0.5, 0.7, 0.9], "rounds": [80, 150, 250, 400],
    }  # fmt: skip
    return [{k: v[int(r.integers(len(v)))] for k, v in pick.items()} for _ in range(n)]


@dataclass
class Trees:
    """Yes/no model. `features`: signal -> direction (+1, -1, 0). With a column `horizon`, the horizon is one more
    signal whose effect can only rise, so longer horizons never get a lower probability."""

    features: dict[str, int]
    params: dict = field(default_factory=dict)
    seeds: int = 3
    seed: int = 20261117
    day_weight: float = 0.0

    objective = "binary"

    def _x(self, d: pd.DataFrame) -> np.ndarray:
        cols = list(self.features) + (["horizon"] if self.stacked else [])
        return d[cols].astype(float).to_numpy()

    def _fit(self, d: pd.DataFrame, y: np.ndarray, w: np.ndarray | None, extra: dict) -> list[lgb.Booster]:
        p = {**BASE, **SMALL, **self.params, **extra}
        rounds = p.pop("rounds")
        mono = list(self.features.values()) + ([1] if self.stacked else [])
        if any(mono) and p.get("objective", self.objective) != "quantile":
            p |= {"monotone_constraints": mono, "monotone_constraints_method": "basic"}
        x = self._x(d)
        return [
            lgb.train(
                p | {"seed": self.seed + k}, lgb.Dataset(x, y, weight=w, params={"verbosity": -1}), rounds
            )
            for k in range(self.seeds)
        ]

    def fit(self, d: pd.DataFrame) -> Trees:
        self.stacked = "horizon" in d and d["horizon"].nunique() > 1
        w = None
        if self.day_weight:
            n = d.groupby(["group", "date"])["y"].transform("size").to_numpy(float)
            w = n**-self.day_weight
            w *= len(w) / w.sum()
        self.models = self._fit(d, d["y"].to_numpy(float), w, {"objective": "binary"})
        return self

    def predict(self, d: pd.DataFrame) -> np.ndarray:
        x = self._x(d)
        raw = np.mean([m.predict(x, raw_score=True) for m in self.models], axis=0)
        return 1 / (1 + np.exp(-raw))

    def importance(self) -> pd.Series:
        """Share of the total gain per signal."""
        g = np.mean([m.feature_importance("gain") for m in self.models], axis=0)
        names = list(self.features) + (["horizon"] if self.stacked else [])
        return pd.Series(g / max(g.sum(), 1e-12), index=names)
