"""P16 T16.1: every v2 target as one evaluation task, with the inputs the baselines need (Spec §4.17-§4.18, §4.22).

A task is a target, a market and a pool of instruments that share one model. Rows come through
`esw.evaluation.dataset.select_period`, so the lockbox guard and the purge at the end of the development period apply to
all of them. Each market keeps its own development end (cross-market rule).

| source | targets | pools |
|---|---|---|
| ETF, days with an unusual premium | `rev_h`, `rev_full_h`, `rev_adj_h` (without the clock effect) | core funds; all others |
| ETF, eligible days | `y_h`, `y_comp_h` (breakdown starts) | all funds of the market |
| ETF, all scorable days | `dprem_h`; on unusual days only: `dprem_e_h` | core funds; all others |
| Indian metal against import cost | `lp_rev_h`, `lp_rev_full_h`, `dlp_h`, `dlp_e_h` | gold and silver together |
| futures mispricing | `bas_rev_h`, `bas_rev_full_h`, `dmispr_h`, `dmispr_e_h` | one per exchange (D-050) |

NYMEX mispricing uses US energy agency prices that appear about ten days after the date they describe. A forecast for
the next 1 to 5 days is therefore already history when it can be made: `usable = False`, results are shown but cannot
support a claim.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import wraps

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation.baselines import B3_FEATURES
from esw.evaluation.dataset import MARKETS, LockboxError, _onset_links, dev_end, select_period

CORE = ("US_COMM_PHYS", "US_COMM_FUT", "IN_GOLD", "IN_SILVER")
TIER = {
    **dict.fromkeys(CORE, "core"), "US_BOND": "contrast", "US_INTL": "contrast", "US_CTRL": "control",
    "IN_CTRL": "control", "IN_INTL": "monitor", "IN_DEBT": "monitor",
}  # fmt: skip
EXCHANGE = {"mcx": "IN", "comex": "US", "nymex": "US"}
STATE_FEATURES = ["f1_abs_z", "f1_z_mean5", "f1_n_absz_gt2_5", "f1_z_slope5"]
VOLUME_WINDOW = 20


@dataclass(frozen=True)
class Task:
    target: str  # rev, rev_full, rev_adj, y, y_comp, dprem, dprem_e, lp_rev, dlp, bas_rev, dmispr, ...
    horizon: int
    market: str  # US | IN
    pool: str  # core | other | all | metals | mcx | comex | nymex
    usable: bool = True

    @property
    def key(self) -> str:
        return f"{self.target}_h{self.horizon}|{self.market}|{self.pool}"

    @property
    def column(self) -> str:
        return f"{self.target.removesuffix('_e')}_h{self.horizon}"

    @property
    def binary(self) -> bool:
        return not self.target.startswith("d")

    @property
    def source(self) -> str:
        if self.pool == "metals":
            return "layer1"
        return "basis" if self.pool in EXCHANGE else "etf"

    @property
    def closing(self) -> bool:
        """True if the event is "the gap closes" (the question the rule-based score answers)."""
        return "rev" in self.target

    def lookahead(self, settings: Settings) -> int:
        s = settings.params
        return self.horizon + (s.PERSIST_MIN + s.GAP_BRIDGE if self.target in ("y", "y_comp") else 0)


def all_tasks(settings: Settings | None = None) -> list[Task]:
    hs = (settings or get_settings()).params_v2.HORIZONS
    out = []
    for h in hs:
        for m in MARKETS:
            out += [
                Task(t, h, m, p) for t in ("rev", "rev_full", "dprem", "dprem_e") for p in ("core", "other")
            ]
            out += [Task("rev_adj", h, m, "core"), Task("y", h, m, "all"), Task("y_comp", h, m, "all")]
        out += [Task(t, h, "IN", "metals") for t in ("lp_rev", "lp_rev_full", "dlp", "dlp_e")]
        for x, m in EXCHANGE.items():
            out += [Task(t, h, m, x, x != "nymex") for t in ("bas_rev", "bas_rev_full", "dmispr", "dmispr_e")]
    return out


def _cached(f):
    """Keeps a table per process and data folder: many tasks share it. Callers must not change it in place."""
    store: dict = {}

    @wraps(f)
    def g(*args):
        key = (*args[:-1], str(args[-1].path("derived")))
        if key not in store:
            store[key] = f(*args)
        return store[key]

    return g


def _read(settings: Settings, name: str, columns=None, filters=None) -> pd.DataFrame:
    return pd.read_parquet(settings.path("derived") / f"{name}.parquet", columns=columns, filters=filters)


def _pos(x: pd.DataFrame) -> pd.DataFrame:
    x = x.sort_values(["instrument_id", "date"], ignore_index=True)
    return x.assign(pos=x.groupby("instrument_id").cumcount())


def state_features(x: pd.DataFrame, z: str = "z") -> pd.DataFrame:
    """The gap-state signals of `esw.features.f1_gap`, for series without a feature table (metals and futures)."""
    x = _pos(x)
    v = x[z].astype(float)
    g = v.groupby(x["instrument_id"])

    def roll(s, how):
        r = s.groupby(x["instrument_id"]).rolling(5, min_periods=3)
        return getattr(r, how)().reset_index(level=0, drop=True).reindex(x.index)

    x["f1_abs_z"] = v.abs()
    x["f1_z_mean5"] = roll(v, "mean")
    x["f1_n_absz_gt2_5"] = roll((v.abs() > 2).astype(float), "sum")
    x["f1_z_slope5"] = sum((2 - k) * g.shift(k) for k in range(5)) / 10
    return x


@_cached
def _etf_frame(market: str, settings: Settings) -> pd.DataFrame:
    t = _read(settings, "labels/targets_v2", filters=[("market", "==", market)])
    t = t.drop(columns=[c for c in t if c.startswith(("rev_full_adj", "dprem_adj"))])  # not used here
    f = _read(
        settings, f"features/features_{market.lower()}",
        ["instrument_id", "date", "asset_class", *B3_FEATURES, "f11_backw_run", "f6_lp_z"],
    )  # fmt: skip
    p = _read(
        settings, "pricing/pricing_panel", ["instrument_id", "date", "volume", "lock_class", "s_bps"],
        [("market", "==", market)],
    )  # fmt: skip
    p = _pos(p)
    before = p.groupby("instrument_id")["volume"].shift(1)
    med = before.groupby(p["instrument_id"]).rolling(VOLUME_WINDOW, min_periods=10).median()
    p["volume_ratio"] = p["volume"] / med.reset_index(level=0, drop=True).reindex(p.index).where(
        lambda v: v > 0
    )
    x = _pos(t).merge(f, on=["instrument_id", "date"], how="left", validate="1:1")
    x = x.merge(p.drop(columns=["volume", "pos"]), on=["instrument_id", "date"], how="left", validate="1:1")
    x["f1_abs_z"] = x["f1_abs_z"].fillna(x["z"].abs())
    x = x.rename(columns={"f11_backw_run": "backw_run", "f6_lp_z": "local_z"})
    lab = _read(settings, "labels/daily_labels", ["instrument_id", "date", "episode_id"])
    lab = lab[lab["instrument_id"].str.startswith(f"{market}:")]
    links = _onset_links(lab, settings.params.HORIZON)
    keep = ["instrument_id", "date", "onset_episode_id", "days_to_onset"]
    return x.merge(links[keep], on=["instrument_id", "date"], how="left", validate="1:1")


@_cached
def _metal_frame(settings: Settings) -> pd.DataFrame:
    x = _read(settings, "labels/targets_layer1").drop(columns="instrument_id")
    b = _read(settings, "basis/basis_daily", ["underlying", "date", "backw_run"])
    b = b[b["underlying"].str.startswith("mcx_")].assign(metal=lambda t: t["underlying"].str[4:])
    x = x.merge(b[["metal", "date", "backw_run"]], on=["metal", "date"], how="left", validate="1:1")
    x = x.assign(instrument_id="IN:L1_" + x["metal"], group="L1_" + x["metal"], asset_class=x["metal"])
    return state_features(x).assign(local_z=lambda t: t["z"], volume_ratio=np.nan, lock_class=None)


@_cached
def _basis_frame(settings: Settings) -> pd.DataFrame:
    x = _read(settings, "labels/targets_basis").drop(columns="instrument_id")
    b = _read(settings, "basis/basis_daily", ["underlying", "date", "backw_run", "known_at"])
    x = x.merge(b, on=["underlying", "date"], how="left", validate="1:1")
    x["exchange"] = x["underlying"].str.split("_").str[0]
    x["instrument_id"] = x["exchange"].map(EXCHANGE) + ":BAS_" + x["underlying"]
    x = x.assign(group=x["underlying"], asset_class=x["underlying"].str.split("_").str[1])
    m = _metal_frame(settings)[["metal", "date", "local_z"]]
    x = x.assign(metal=x["asset_class"].where(x["exchange"].eq("mcx"))).merge(
        m, on=["metal", "date"], how="left"
    )
    return state_features(x).assign(volume_ratio=np.nan, lock_class=None)


def load(
    task: Task, settings: Settings | None = None, period: str = "dev", frozen: bool = False
) -> pd.DataFrame:
    """Rows of a task: `y` (0/1) or `d` (change in bps), the current gap (`dev_bps`, `z`, scale `s_bps`), the inputs of
    the baselines, `month`, `pos`, `tier`."""
    settings = settings or get_settings()
    if period != "dev" and not frozen:
        raise LockboxError(f"{task.key}: period {period} needs frozen=True (after MI-11 only)")
    if task.source == "etf":
        x = _etf_frame(task.market, settings)
    elif task.source == "layer1":
        x = _metal_frame(settings)
    else:
        x = _basis_frame(settings)
        x = x[x["exchange"].eq(task.pool)]
    positions = x[["instrument_id", "date", "pos"]]
    keep = x[task.column].notna() & x["lock_class"].ne("confirmed_locked")
    if task.pool in ("core", "other"):
        keep &= x["group"].isin(CORE) == (task.pool == "core")
    if task.closing:
        keep &= x["E_adj" if task.target == "rev_adj" else "E"].eq(True)
    elif task.target in ("y", "y_comp"):
        keep &= x["eligible"].eq(True)
    else:
        keep &= x["scorable"].eq(True)
        if task.target.endswith("_e"):
            keep &= x["E"].eq(True)
    x = select_period(x[keep], positions, period, task.lookahead(settings), settings, frozen).copy()
    if not frozen and len(x) and x["date"].max() > dev_end(task.market, settings):
        raise LockboxError(f"{task.key}: rows after the development end")
    if task.target == "rev_adj":  # the same signals, measured on the premium without the clock effect
        x["f1_abs_z"], x["z"], x["dev_bps"] = x["z_adj"].abs(), x["z_adj"], x["dev_bps_adj"]
    if "onset_episode_id" in x:
        near = x["days_to_onset"].le(task.horizon)
        x["onset_episode_id"] = x["onset_episode_id"].where(near)
        x["days_to_onset"] = x["days_to_onset"].where(near)
    scale = (x["dev_bps"] / x["z"]).where(x["z"].ne(0))
    x["s_bps"] = x["s_bps"].fillna(scale) if "s_bps" in x and task.target != "rev_adj" else scale
    if task.binary:
        x["y"] = x[task.column].astype(int)
    else:
        x["d"] = x[task.column].astype(float)
        x = x[x["s_bps"].gt(0) & x["dev_bps"].notna()]
    x["month"] = x["date"].dt.to_period("M").astype(str)
    x["tier"] = x["group"].map(TIER).fillna("core")
    return x.sort_values(["date", "instrument_id"], ignore_index=True)
