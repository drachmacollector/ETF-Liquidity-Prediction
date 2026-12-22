"""P17: inputs of the forecast models: every signal of the feature table plus a few signals about the gap itself.

The extra signals (`x_...`) are computed here from the pricing panel, for all rows of a market up to its development
end (or all rows with `frozen=True`, after MI-11). A row of day t uses prices and NAVs of day t and earlier only.
`x_recent_close` is the one signal built from outcomes: the share of earlier unusual gaps of the same group that
closed. An outcome counts only once its whole window lies before day t.

Signals with a side are turned by the side of the gap: + means "in the direction of today's gap".
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.evaluation import tasks
from esw.evaluation.dataset import LockboxError, assert_no_lockbox, dev_end
from esw.evaluation.splits import market_days
from esw.features.registry import REGISTRY

SIGNED = [
    "f1_z_mean5", "f1_z_mean20", "f1_z_slope5", "f1_local_gap_bps", "f6_lp_z", "f6_lp_med5", "f6_lp_chg20", "f6_und_ret5",
    "f6_wf_spot_to_future", "f6_street_gap", "f7_peer_z_median", "f7_own_minus_peer_z", "f7_peer_gap_bps",
    "f7_prem_peer_bps", "f7_ret_px5", "f7_ret_px20", "f11_mispr_z", "f11_mispr_med5", "f5_div_bps",
]  # fmt: skip
EXTRA = {
    "x_abs_dev": "size of the gap in bps",
    "x_age": "days in a row on which at least half of today's gap was already there",
    "x_jump_share": "share of the gap that appeared today",
    "x_nav_share": "share of the gap that is today's NAV move",
    "x_noise_ratio": "half the gap in units of the premium's usual daily move (20 days)",
    "x_ar60": "how much of a gap was still there the next day, average of 60 days (1 = all of it)",
    "x_peer_dev": "middle gap of the other funds of the group, in the direction of today's gap, bps",
    "x_peer_share": "that middle gap as a share of the own gap",
    "x_peer_wide": "share of the other funds with an unusual gap on the same side",
    "x_local_share": "gap against Indian metal as a share of the gap against NAV",
    "x_mkt_absdev20": "usual size of the gaps in the group over 20 days, bps",
    "x_ar20": "how much of a gap was still there the next day, average of 20 days (1 = all of it)",
    "x_peer_ar60": "middle value of that share among the funds of the group",
    "x_since_cross": "days since the premium last crossed its normal level (at most 60)",
    "x_touch1": "how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day",
    "x_touch5": "how often in the last 60 days the premium moved by half of today's gap towards normal within 5 days",
    "x_cross20": "how often the premium crossed its normal level in 20 days",
    "x_recent_close": "share of the group's earlier gaps (last 60 known) that closed in 5 days",
    "x_dist": "gap as a share of the breakdown limit (200 bps or 3 times its usual size)",
    "x_dist_max5": "highest such share in 5 days",
    "x_dist_max60": "highest such share in 60 days",
    "x_steps_to_limit": "distance to the breakdown limit in units of the premium's usual daily move",
    "x_big_step20": "largest daily move of the premium in 20 days as a share of the breakdown limit",
    "x_step20": "usual daily move of the premium over 20 days as a share of the breakdown limit",
    "x_peer_dist": "middle share of the breakdown limit among the other funds",
    "x_peer_dd": "share of the other funds beyond their breakdown limit today",
    "x_silver": "silver fund",
    "x_gold": "gold fund",
    "x_dear": "ETF dear (1) or cheap (0)",
}
RECENT = 60


def _panel(market: str, settings: Settings, frozen: bool) -> pd.DataFrame:
    keep = [("market", "==", market)]
    if not frozen:
        keep.append(("date", "<=", dev_end(market, settings)))
    p = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=["instrument_id", "date", "group", "prem_bps", "dev_bps", "z", "s_bps", "ret_nav", "valid"],
        filters=keep,
    )
    if not frozen:
        assert_no_lockbox(p, settings)
    return p.sort_values(["instrument_id", "date"], ignore_index=True)


def _loo_median(x: pd.DataFrame, col: str) -> pd.Series:
    """Median of the other funds of the same group on the same day (at least two others)."""
    out = np.full(len(x), np.nan)
    v = x[col].to_numpy(float)
    for i in x.groupby(["group", "date"]).indices.values():
        w = v[i]
        ok = np.isfinite(w)
        if ok.sum() < 3:
            continue
        s = np.sort(w[ok])
        rank = np.searchsorted(s, w[ok])
        n = len(s) - 1  # values left after taking one out
        lo, hi = (n - 1) // 2, n // 2
        a, b = s[lo + (rank <= lo)], s[hi + (rank <= hi)]
        out[i[ok]] = (a + b) / 2
    return pd.Series(out, index=x.index)


def _touch(p: pd.DataFrame, side: np.ndarray, need: np.ndarray, h: int, look: int = 60) -> np.ndarray:
    """Share of the start days s in [t - h - look + 1, t - h] after which the premium moved by at least `need` against
    `side` within h days. The last window ends on day t."""
    out = np.full(len(p), np.nan)
    prem = p["prem_bps"].to_numpy(float)
    for i in p.groupby("instrument_id", sort=False).indices.values():
        v, n = prem[i], len(i)
        if n < h + 21:
            continue
        ahead = np.column_stack([np.r_[v[k:], np.full(k, np.nan)] for k in range(1, h + 1)]) - v[:, None]
        full = np.arange(n) < n - h
        with np.errstate(invalid="ignore"):
            down = np.where(full, np.fmax.reduce(-ahead, axis=1), np.nan)
            up = np.where(full, np.fmax.reduce(ahead, axis=1), np.nan)
        pad = np.full(look + h - 1, np.nan)
        win = {
            1.0: np.lib.stride_tricks.sliding_window_view(np.r_[pad, down], look)[:n],
            -1.0: np.lib.stride_tricks.sliding_window_view(np.r_[pad, up], look)[:n],
        }  # row t of a window view holds the start days t - h - look + 1 ... t - h
        for s, w in win.items():
            j = np.nonzero((side[i] == s) & np.isfinite(need[i]))[0]
            w = w[j]
            cnt = np.isfinite(w).sum(1)
            with np.errstate(invalid="ignore"):
                hit = (w >= need[i][j, None]).sum(1)
            out[i[j]] = np.where(cnt >= 20, hit / np.maximum(cnt, 1), np.nan)
    return out


def gap_signals(p: pd.DataFrame, limits: tuple[float, float] = (200.0, 3.0)) -> pd.DataFrame:
    """The `x_` signals that need only the premium history. `p` sorted by instrument and date. `limits`: ABS_FLOOR_BPS
    and K_MULT of the breakdown label."""
    x = p[["instrument_id", "date", "group"]].copy()
    g = p.groupby("instrument_id", sort=False)
    dev, side = p["dev_bps"], np.sign(p["dev_bps"])
    size = dev.abs().where(dev.ne(0))
    x["x_abs_dev"] = dev.abs()
    age = np.zeros(len(p))
    going = np.ones(len(p), bool)
    for k in range(1, 21):
        going &= ((g["prem_bps"].shift(k) - (p["prem_bps"] - dev)) * side >= 0.5 * size).to_numpy()
        age += going
    x["x_age"] = age
    step = g["prem_bps"].diff()
    x["x_jump_share"] = (step * side / size).clip(-3, 3)
    x["x_nav_share"] = (-p["ret_nav"] * 1e4 * side / size).clip(-3, 3)
    by = p["instrument_id"]

    def roll(s: pd.Series, n: int, least: int, how: str) -> pd.Series:
        r = s.groupby(by, sort=False).rolling(n, min_periods=least)
        return getattr(r, how)().reset_index(level=0, drop=True).reindex(p.index)

    usual = roll(step.abs(), 20, 10, "median").groupby(by, sort=False).shift(1)
    x["x_noise_ratio"] = (0.5 * size / usual.clip(lower=1)).clip(upper=100)
    before = g["dev_bps"].shift(1)
    x["x_ar60"] = (roll(dev * before, 60, 30, "sum") / roll(before**2, 60, 30, "sum")).clip(-1, 1.5)
    x["x_ar20"] = (roll(dev * before, 20, 10, "sum") / roll(before**2, 20, 10, "sum")).clip(-1, 1.5)
    x["x_peer_ar60"] = x["x_ar60"].groupby([p["group"], p["date"]]).transform("median")
    crossed = side * side.groupby(by, sort=False).shift(1) < 0
    x["x_cross20"] = roll(crossed.astype(float), 20, 10, "mean")
    run = crossed.groupby(by, sort=False).cumsum()
    x["x_since_cross"] = run.groupby([by, run], sort=False).cumcount().clip(upper=60)
    for h in (1, 5):
        x[f"x_touch{h}"] = _touch(p, side.to_numpy(float), 0.5 * size.to_numpy(float), h)
    peer = _loo_median(p, "dev_bps")
    x["x_peer_dev"] = peer * side
    x["x_peer_share"] = (peer * side / size).clip(-2, 3)
    wide = pd.DataFrame({"up": (p["z"] >= 2).astype(float), "down": (p["z"] <= -2).astype(float)})
    s = wide.groupby([p["group"], p["date"]]).transform("sum")
    n = p["z"].notna().groupby([p["group"], p["date"]]).transform("sum")
    up = side > 0
    same = pd.Series(np.where(up, s["up"] - wide["up"], s["down"] - wide["down"]), index=p.index)
    x["x_peer_wide"] = (same / (n - 1)).where(n >= 3)
    day = dev.abs().groupby([p["group"], p["date"]]).median().rename("m").reset_index()
    day["x_mkt_absdev20"] = (
        day.groupby("group")["m"].rolling(20, min_periods=5).mean().reset_index(level=0, drop=True)
    )
    x = x.merge(day[["group", "date", "x_mkt_absdev20"]], on=["group", "date"], how="left")
    limit = np.maximum(limits[0], limits[1] * p["s_bps"])
    dist = dev.abs() / limit
    x["x_dist"] = dist
    x["x_dist_max5"], x["x_dist_max60"] = roll(dist, 5, 3, "max"), roll(dist, 60, 20, "max")
    x["x_steps_to_limit"] = ((limit - dev.abs()) / usual.clip(lower=1)).clip(-20, 200)
    x["x_big_step20"] = roll(step.abs(), 20, 10, "max") / limit
    x["x_step20"] = roll(step.abs(), 20, 10, "median") / limit
    x["x_peer_dist"] = _loo_median(p[["group", "date"]].assign(v=dist), "v")
    beyond = (dist >= 1).astype(float).where(dist.notna())
    key, known = [p["group"], p["date"]], beyond.groupby([p["group"], p["date"]]).transform("count")
    x["x_peer_dd"] = ((beyond.groupby(key).transform("sum") - beyond) / (known - 1)).where(known >= 3)
    x["x_side"] = side
    x["x_silver"] = p["group"].str.contains("SILVER").astype(float)
    x["x_gold"] = p["group"].str.contains("GOLD").astype(float)
    x["x_dear"] = (side > 0).astype(float)
    return x


def recent_close(
    d: pd.DataFrame, past: pd.DataFrame, days: pd.DatetimeIndex, window: int, last: int = RECENT
) -> np.ndarray:
    """For each row of `d`: mean outcome of the `last` most recent rows of `past` in the same group whose window
    ended before the row's day, shrunk (strength 10) towards the mean of all rows of `past` known by then."""

    def known(x: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        k = days.searchsorted(x["date"].to_numpy()) + window
        o = np.argsort(k, kind="stable")
        return k[o], np.r_[0.0, np.cumsum(x["y"].to_numpy(float)[o])]

    now = days.searchsorted(d["date"].to_numpy())
    k_all, sum_all = known(past)
    ka = np.searchsorted(k_all, now, side="left")  # strictly before today
    base = np.where(ka > 0, sum_all[ka] / np.maximum(ka, 1), np.nan)
    out = base.copy()
    for name, i in d.groupby("group").indices.items():
        k_g, sum_g = known(past[past["group"].eq(name)])
        k = np.searchsorted(k_g, now[i], side="left")
        a = np.maximum(k - last, 0)
        out[i] = (sum_g[k] - sum_g[a] + 10 * base[i]) / (k - a + 10)
    return out


def numeric_features(market: str) -> list[str]:
    import esw.features.build  # noqa: F401  (registers the features)

    return [k for k, s in REGISTRY.items() if not s.categorical and market in s.markets]


_TABLES: dict = {}


def signal_table(market: str, settings: Settings | None = None, frozen: bool = False) -> pd.DataFrame:
    """All signals of a market, one row per fund and day; signals with a side point in the direction of the gap."""
    settings = settings or get_settings()
    key = (market, str(settings.path("derived")), frozen)
    if key in _TABLES:
        return _TABLES[key]
    names, s = numeric_features(market), settings.params
    lim = (s.ABS_FLOOR_BPS, s.K_MULT)
    keep = None if frozen else [("date", "<=", dev_end(market, settings))]
    f = pd.read_parquet(
        settings.path("derived") / "features" / f"features_{market.lower()}.parquet",
        columns=["instrument_id", "date", *names],
        filters=keep,
    )
    x = gap_signals(_panel(market, settings, frozen), lim).drop(columns="group")
    f = f.merge(x, on=["instrument_id", "date"], how="left", validate="1:1")
    turned = {f"s_{c.split('_', 1)[1]}": f[c] * f["x_side"] for c in SIGNED if c in f}
    f = pd.concat([f, pd.DataFrame(turned)], axis=1)
    if "f1_local_gap_bps" in f:
        f["x_local_share"] = (f["s_local_gap_bps"] / f["x_abs_dev"].where(f["x_abs_dev"] > 0)).clip(-3, 3)
    num = f.columns.difference(["instrument_id", "date"])
    f[num] = f[num].astype("float32")
    _TABLES[key] = f
    return f


def load(task: tasks.Task, settings: Settings | None = None, frozen: bool = False) -> pd.DataFrame:
    """Rows of a task (`esw.evaluation.tasks.load`) with all signals."""
    settings = settings or get_settings()
    d = tasks.load(task, settings) if not frozen else tasks.load(task, settings, "all", True)
    if task.source != "etf":
        side = np.sign(d["z"])
        d = d.assign(x_abs_dev=d["dev_bps"].abs(), x_dear=(side > 0).astype(float), s_z_mean5=d["f1_z_mean5"] * side,
                     s_z_slope5=d["f1_z_slope5"] * side,
                     x_silver=d["asset_class"].eq("silver").astype(float))  # fmt: skip
    else:
        t = signal_table(task.market, settings, frozen)
        new = [c for c in t if c not in d or c in ("instrument_id", "date")]
        d = d.merge(t[new], on=["instrument_id", "date"], how="left", validate="1:1")
    closing = {"dprem_e": "rev", "dlp_e": "lp_rev", "dmispr_e": "bas_rev"}.get(task.target, task.target)
    if "rev" in closing:
        # one definition for every horizon: closed within the longest horizon
        h = max(settings.params_v2.HORIZONS)
        longest = tasks.Task(closing, h, task.market, task.pool)
        past = tasks.load(longest, settings) if not frozen else tasks.load(longest, settings, "all", True)
        known = recent_close(d, past, market_days(task.market, settings), h)
        d = pd.concat([d, pd.Series(known, index=d.index, name="x_recent_close")], axis=1)
    if not frozen:
        assert_no_lockbox(d, settings)
        if len(d) and d["date"].max() > dev_end(task.market, settings):
            raise LockboxError(f"{task.key}: rows after the development end")
    return d.copy()  # one block of memory again after many joins
