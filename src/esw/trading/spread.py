"""One-way trading cost (half-spread) of Indian ETFs per fund and day, from NSE's published impact cost.

**Source.** NSE Clearing publishes a monthly file (`C_CATG_<MON><YYYY>.T01`) with the *impact cost* of every
share and ETF: the average gap between the mid quote and the price of a ₹1 lakh market order, from four random
order-book snapshots a day over six months, both sides. It is a measured one-way cost, i.e. the half-spread plus
the depth used by ₹1 lakh. The months we could get are in `reference/spread_evidence.csv`.

**Estimate.** Between files the cost moves with the fund's traded value and volatility. Across funds and months

    log cost = a + b_v * log(median daily traded value, 126 days) + b_s * log(daily volatility, 126 days)

explains most of the variation. The estimate on day t is a weighted average (in logs) of
  * the fund's own last published value, moved by b_v and b_s for the change in value traded and volatility since;
  * the formula alone (used for funds without a published value).
The weight of the first halves every `HALF_LIFE_MONTHS`. Nothing below half a price tick is returned.

**Point in time.** A file is used from the first day of the month after the month in its name (it was normally out
earlier). Coefficients are refitted for each file on the files known by then. Days before the first usable file
get the first vintage and `basis = "backcast"`: those rows are NOT point in time. Prices are used through day t,
so an estimate is valid for decisions taken after the close of t.

**Cases.** `central` is the estimate. `low` is the touch only (a small or patient order): `TOUCH_SHARE` of central.
`high` adds the 90th percentile of the walk-forward error and widens when recent volatility is above normal.

**Size.** Above ₹1 lakh the cost grows with (size / ₹1 lakh) ** exponent. The central exponent is -b_v: an order
of ten times the size is treated like the same order in a fund with a tenth of the trading. This is an
extrapolation, no source gives costs for larger orders; below ₹1 lakh the ₹1 lakh cost is kept.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings

CASES = ("low", "central", "high")
BASE_SIZE_INR = 1e5
MEASURE = "nse_impact_cost"
WINDOW, MIN_DAYS, STRESS_WINDOW = 126, 20, 21
MIN_TRADED_VALUE = 1e3  # rupees; keeps the log finite for funds that hardly trade
HALF_LIFE_MONTHS = 12.0
MIN_FIT_ROWS = 30  # with fewer rows the slopes stay at the prior below and only `a` is estimated
PRIOR_SLOPES = (-0.5, 0.5)
# Spread at the touch / published impact cost, 18 ETFs, December 2026 (reports/data/india_etf_spreads.md).
TOUCH_SHARE = 0.43
# 90th percentile of log(actual / estimate) in the walk-forward test, by age of the fund's last published value.
HIGH_ERROR = ((12.0, 0.35), (np.inf, 0.45))
HIGH_ERROR_NO_ANCHOR = 0.55
SIZE_EXPONENT = {"low": 0.33, "high": 0.60}  # central: -b_v


def load_official(path=None, settings: Settings | None = None) -> pd.DataFrame:
    """Published impact cost: `instrument_id, month, bps, window_end, known_from`."""
    if path is None:
        path = (settings or get_settings()).path("reference") / "spread_evidence.csv"
    d = pd.read_csv(path)
    d = d[d["measure"].eq(MEASURE)]
    month = pd.to_datetime(d["date"], format="%Y-%m")
    return official_table(d["instrument_id"], month, d["value_bps"])


def official_table(instrument_id, month, bps) -> pd.DataFrame:
    month = pd.DatetimeIndex(month)
    return (
        pd.DataFrame(
            {
                "instrument_id": np.asarray(instrument_id),
                "month": month,
                "bps": np.asarray(bps, float),
                # six months of snapshots up to the 15th of the month before the one in the file name
                "window_end": month - pd.DateOffset(months=1) + pd.Timedelta(days=14),
                "known_from": month + pd.DateOffset(months=1),
            }
        )
        .query("bps > 0")
        .sort_values(["month", "instrument_id"], ignore_index=True)
    )


def daily_features(px: pd.DataFrame) -> pd.DataFrame:
    """Trailing features per fund and market day, each using data through that day only.

    `px`: `instrument_id, date, close, traded_value` and optionally `open, high, low, split_factor_applied`.
    A market day without a trade counts as zero traded value.
    """
    days = pd.DatetimeIndex(np.sort(px["date"].unique()))
    out = []
    for iid, g in px.groupby("instrument_id"):
        g = g.set_index("date").sort_index()
        g = g.reindex(days[(days >= g.index[0]) & (days <= g.index[-1])])
        ret = np.log(g["close"].ffill()).diff().clip(-0.05, 0.05)
        value = g["traded_value"].fillna(0).rolling(WINDOW, min_periods=MIN_DAYS).median()
        raw = g["close"].ffill() / (g["split_factor_applied"].ffill() if "split_factor_applied" in g else 1.0)
        f = pd.DataFrame(
            {
                "log_value": np.log(value.clip(lower=MIN_TRADED_VALUE)),
                "log_vol": np.log(ret.rolling(WINDOW, min_periods=MIN_DAYS).std().clip(lower=1e-5) * 1e4),
                "log_vol_recent": np.log(
                    ret.rolling(STRESS_WINDOW, min_periods=10).std().clip(lower=1e-5) * 1e4
                ),
                "half_tick_bps": _tick(g) / raw / 2 * 1e4,
            }
        )
        out.append(f.rename_axis("date").reset_index().assign(instrument_id=iid))
    return pd.concat(out, ignore_index=True).dropna(subset=["log_value", "log_vol"])


def _tick(g: pd.DataFrame) -> pd.Series:
    """0.05 when every open, high and low of the last 60 days is a multiple of it, else 0.01."""
    cols = [c for c in ("open", "high", "low") if c in g]
    if not cols:
        return pd.Series(0.01, index=g.index)
    raw = g[cols].div(g["split_factor_applied"], axis=0) if "split_factor_applied" in g else g[cols]
    n = raw * 20
    ok = ((n - n.round()).abs() < 1e-3) | n.isna()
    coarse = ok.all(axis=1).astype(float).rolling(60, min_periods=1).min().eq(1)
    return pd.Series(np.where(coarse, 0.05, 0.01), index=g.index)


class SpreadModel:
    """Fitted on published impact cost (`official`) and prices (`px`). Use `estimate`."""

    def __init__(self, official: pd.DataFrame, px: pd.DataFrame, half_life: float = HALF_LIFE_MONTHS):
        self.half_life = half_life
        self.features = daily_features(px).sort_values("date", ignore_index=True)
        cols = ["instrument_id", "date", "log_value", "log_vol"]
        self.obs = pd.merge_asof(
            official.sort_values("window_end"),
            self.features[cols].rename(columns={"date": "feature_date"}),
            left_on="window_end",
            right_on="feature_date",
            by="instrument_id",
            tolerance=pd.Timedelta(days=31),
        ).dropna(subset=["log_value"])
        self.obs["log_bps"] = np.log(self.obs["bps"])
        if self.obs.empty:
            raise ValueError("no published impact cost matches the price data")
        self.coef = pd.DataFrame(
            [
                (k, *self._fit(self.obs[self.obs["known_from"] <= k]))
                for k in np.unique(self.obs["known_from"])
            ],
            columns=["known_from", "a", "b_v", "b_s", "n"],
        )

    @staticmethod
    def _fit(o: pd.DataFrame) -> tuple[float, float, float, int]:
        y, v, s = o["log_bps"].to_numpy(), o["log_value"].to_numpy(), o["log_vol"].to_numpy()
        if len(o) >= MIN_FIT_ROWS:
            x = np.column_stack([np.ones(len(o)), v, s])
            (a, bv, bs), *_ = np.linalg.lstsq(x, y, rcond=None)
            if bv < 0 < bs:
                return a, bv, bs, len(o)
        bv, bs = PRIOR_SLOPES
        return float(np.mean(y - bv * v - bs * s)), bv, bs, len(o)

    def estimate(
        self, instrument_id, date, size_inr=BASE_SIZE_INR, min_age_months: float = 0
    ) -> pd.DataFrame:
        """One row per (instrument_id, date), in the order given: `low, central, high` in bps, one way, for an
        order of `size_inr` (scalar or one per row), plus

        basis: `published` (own value at most 12 months old), `carried` (older), `formula` (no own value) or
        `backcast` (no file was known yet: not point in time); empty and NaN when the fund lacks price history.
        age_months: age of the fund's last published value.

        `min_age_months` ignores files known for less than that long (used by the validation).
        """
        q = pd.DataFrame({"instrument_id": np.asarray(instrument_id), "date": pd.DatetimeIndex(date)})
        q["size"] = np.broadcast_to(np.asarray(size_inr, float), len(q))
        if not (q["size"] > 0).all():
            raise ValueError("size_inr must be positive")
        q["row"] = np.arange(len(q))
        q["date"] = q["date"].astype(self.features["date"].dtype)
        q = q.sort_values("date")
        q = pd.merge_asof(q, self.features, on="date", by="instrument_id", tolerance=pd.Timedelta(days=31))
        lag = pd.Timedelta(days=round(min_age_months * 30.44))
        coef = self.coef.assign(usable=(self.coef["known_from"] + lag).astype(q["date"].dtype))
        q = pd.merge_asof(q, coef, left_on="date", right_on="usable")
        first = q["a"].isna()
        for c in ("a", "b_v", "b_s"):
            q[c] = q[c].fillna(self.coef[c].iloc[0])
        own = self.obs[["instrument_id", "known_from", "log_bps", "log_value", "log_vol"]].rename(
            columns={"known_from": "own_from", "log_value": "own_value", "log_vol": "own_vol"}
        )
        own["usable"] = (own["own_from"] + lag).astype(q["date"].dtype)
        q = pd.merge_asof(
            q.drop(columns="usable"),
            own.sort_values("usable"),
            left_on="date",
            right_on="usable",
            by="instrument_id",
        )
        age = (q["date"] - q["own_from"]).dt.days / 30.44
        formula = q["a"] + q["b_v"] * q["log_value"] + q["b_s"] * q["log_vol"]
        moved = (
            q["log_bps"]
            + q["b_v"] * (q["log_value"] - q["own_value"])
            + q["b_s"] * (q["log_vol"] - q["own_vol"])
        )
        w = (0.5 ** (age / self.half_life)).fillna(0)
        base = np.exp(w * moved.fillna(0) + (1 - w) * formula)
        err = np.select(
            [age <= HIGH_ERROR[0][0], age.notna()], [HIGH_ERROR[0][1], HIGH_ERROR[1][1]], HIGH_ERROR_NO_ANCHOR
        )
        stress = np.exp(q["b_s"] * (q["log_vol_recent"] - q["log_vol"]).clip(lower=0).fillna(0))
        scale = np.maximum(q["size"] / BASE_SIZE_INR, 1.0)
        out = pd.DataFrame(
            {
                "low": base * TOUCH_SHARE * scale ** SIZE_EXPONENT["low"],
                "central": base * scale ** (-q["b_v"]),
                "high": base * np.exp(err) * stress * scale ** np.maximum(SIZE_EXPONENT["high"], -q["b_v"]),
            }
        )
        out = out.apply(lambda c: np.maximum(c, q["half_tick_bps"]).where(base.notna()))
        out["basis"] = np.select(
            [base.isna(), first, age <= 12, age.notna()], ["", "backcast", "published", "carried"], "formula"
        )
        out["age_months"] = age
        out.index = q["row"].to_numpy()
        return out.sort_index().reset_index(drop=True)


def load_model(settings: Settings | None = None) -> SpreadModel:
    """Model on the curated prices of Indian funds, development period only."""
    from esw.evaluation.dataset import assert_no_lockbox, dev_end

    settings = settings or get_settings()
    cols = ["instrument_id", "date", "open", "high", "low", "close", "traded_value", "split_factor_applied"]
    end = dev_end("IN", settings)
    px = pd.read_parquet(
        settings.path("curated") / "px_daily.parquet", columns=cols, filters=[("date", "<=", end)]
    )
    px = px[px["instrument_id"].str.startswith("IN:")]
    assert_no_lockbox(px, settings)
    return SpreadModel(load_official(settings=settings), px)


def half_spread_bps(
    instrument_id, date, size_inr=BASE_SIZE_INR, case: str = "central", model: SpreadModel | None = None
) -> np.ndarray:
    """One-way cost in bps for each (instrument_id, date). Pass `model` to avoid reloading it."""
    if case not in CASES:
        raise ValueError(f"case must be one of {CASES}")
    return (model or load_model()).estimate(instrument_id, date, size_inr)[case].to_numpy()


# Spread cases for the trade studies: name -> (case, order size in INR)
STUDY_CASES = {"small_1L": ("central", 1e5), "central_10L": ("central", 1e6), "stress_10L": ("high", 1e6)}


def study_spreads(instrument_id: str, dates, model: SpreadModel) -> dict[str, np.ndarray]:
    """Full spread (2 x one-way cost) per study case, as `esw.trading.costs.CostModel` expects it."""
    ids = np.full(len(dates), instrument_id)
    return {
        name: 2 * model.estimate(ids, dates, size)[case].to_numpy()
        for name, (case, size) in STUDY_CASES.items()
    }
