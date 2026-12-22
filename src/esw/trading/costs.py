"""P14 T14.4: trading cost model (Spec §4.19.2) driven by a dated cost schedule.

The schedule is a DataFrame (normally `reference/cost_schedule.csv`) with the columns
`market, item, instrument_type, effective_from, effective_to, value, unit, side` (`verified` optional).

**market**: `US` or `IN`.

**item** (names expected here; an unknown name raises, so a typo cannot silently drop a cost):

| item | charged on | GST base (India) |
|---|---|---|
| `brokerage` | traded value, assumed | yes |
| `exchange_txn` | traded value | yes |
| `sebi_fee` | traded value | yes |
| `clearing_fee` | traded value | yes |
| `ipft` | traded value (investor protection fund) | no |
| `stamp_duty` | traded value, buy side | no |
| `stt` | traded value, ETF units where applicable | no |
| `ctt` | traded value, commodity futures, sell side | no |
| `commission` | traded value (US; 0) | no |
| `sec_fee` | traded value (US, sell side) | no |
| `futures_fee` | per contract or traded value (US futures) | no |
| `gst` | percentage of the GST base above; no `side` needed | - |
| `margin_rate` | futures margin as a share of notional; earns no interest, so it is funded; no `side` needed | - |

`borrow_fee` and `funding_rate` rows are allowed but not read: the borrow fee is `US_BORROW_BPS` (§4.23) and
the funding rate is a dated series passed with the trade.

**instrument_type**: must equal the `instrument_type` of the trade leg (suggested: `etf_commodity`, `etf_equity`,
`etf_debt`, `commodity_future`) or `all`; an exact match takes precedence over `all`.

**effective_from / effective_to**: first and last date in force, both inclusive; empty `effective_to` = open.

**unit**: `bps`, `pct` (1 = 1%), `frac`, `per_lakh` and `per_crore` (rupees per ₹1 lakh / ₹1 crore of value),
`per_contract` (currency per contract; needs the contract value). **side**: `buy`, `sell` or `both` (charged on
each side it applies to).

Each leg pays its turnover charges once when it is opened and once when it is closed, plus half the quoted
spread each time, floored at `MIN_HALF_SPREAD_BPS`. All results are bps of the traded value.
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import pandas as pd

TURNOVER_ITEMS = (
    "brokerage",
    "exchange_txn",
    "sebi_fee",
    "clearing_fee",
    "ipft",
    "stamp_duty",
    "stt",
    "ctt",
    "commission",
    "sec_fee",
    "futures_fee",
)
GST_BASE = ("brokerage", "exchange_txn", "sebi_fee", "clearing_fee")
RATE_ITEMS = ("gst", "margin_rate")
UNUSED_ITEMS = ("borrow_fee", "funding_rate")
# Absence of these on a trade date is an error; absence of the others means "not in force" (see `missing`).
REQUIRED = {
    ("IN", "etf"): ("brokerage", "exchange_txn"),
    ("IN", "future"): ("brokerage", "exchange_txn"),
    ("US", "etf"): (),
    ("US", "future"): ("futures_fee",),
}
_UNIT_TO_BPS = {"bps": 1.0, "pct": 100.0, "frac": 1e4, "per_lakh": 0.1, "per_crore": 0.001}
DAYS_PER_YEAR = 365.0


class CostScheduleError(ValueError):
    """The schedule is malformed, ambiguous, or lacks a required cost on a trade date."""


class CostModel:
    """Dated trading costs. `schedule` is not modified."""

    def __init__(
        self,
        schedule: pd.DataFrame,
        min_half_spread_bps: Mapping[str, float],
        us_borrow_bps: float,
        margin_frac: float | None = None,
        short_credit_frac: float = 0.0,
    ):
        """`margin_frac` overrides the schedule's `margin_rate`. `short_credit_frac` is the share of the
        funding rate earned on cash released by selling an ETF leg (0 = conservative)."""
        self.schedule = self._clean(schedule)
        self._rows: dict[tuple[str, str, str], list] = {}
        for r in self.schedule.itertuples(index=False):
            self._rows.setdefault((r.market, r.item, r.instrument_type), []).append(r)
        self._edges, self._turnover = None, {}
        self.min_half_spread_bps = dict(min_half_spread_bps)
        self.us_borrow_bps = float(us_borrow_bps)
        self.margin_override = margin_frac
        self.short_credit_frac = float(short_credit_frac)

    @classmethod
    def from_settings(cls, schedule: pd.DataFrame, settings, **kw) -> CostModel:
        v2 = settings.params_v2
        return cls(schedule, v2.MIN_HALF_SPREAD_BPS.model_dump(), v2.US_BORROW_BPS, **kw)

    @staticmethod
    def _clean(schedule: pd.DataFrame) -> pd.DataFrame:
        need = [
            "market",
            "item",
            "instrument_type",
            "effective_from",
            "effective_to",
            "value",
            "unit",
            "side",
        ]
        lacking = [c for c in need if c not in schedule]
        if lacking:
            raise CostScheduleError(f"cost schedule lacks columns {lacking}")
        s = schedule.reset_index(drop=True).copy()
        for c in ("item", "instrument_type", "unit", "side"):
            s[c] = s[c].fillna("").astype(str).str.strip().str.lower()
        s["market"] = s["market"].astype(str).str.strip().str.upper()
        s["effective_from"] = pd.to_datetime(s["effective_from"])
        s["effective_to"] = pd.to_datetime(s["effective_to"]).fillna(pd.Timestamp("2100-01-01"))
        s["value"] = pd.to_numeric(s["value"])
        unknown = set(s["item"]) - set(TURNOVER_ITEMS + RATE_ITEMS + UNUSED_ITEMS)
        if unknown:
            raise CostScheduleError(f"unknown cost items {sorted(unknown)}")
        s = s[~s["item"].isin(UNUSED_ITEMS)]
        bad_unit = set(s["unit"]) - set(_UNIT_TO_BPS) - {"per_contract"}
        if bad_unit:
            raise CostScheduleError(f"unknown units {sorted(bad_unit)}")
        t = s["item"].isin(TURNOVER_ITEMS)
        if not s.loc[t, "side"].isin(["buy", "sell", "both"]).all():
            raise CostScheduleError("turnover items need side = buy, sell or both")
        if s["value"].isna().any() or (s["value"] < 0).any() or s["effective_from"].isna().any():
            raise CostScheduleError("cost rows need a non-negative value and an effective_from date")
        return s

    def unverified(self) -> pd.DataFrame:
        """Rows whose `verified` flag is not set: used in the calculation, to be disclosed with the results."""
        if "verified" not in self.schedule:
            return self.schedule
        ok = self.schedule["verified"].astype(str).str.strip().str.lower().isin(["y", "yes", "true", "1"])
        return self.schedule[~ok]

    def _lookup(self, market, item, itype, dates: np.ndarray, action=None, contract_value=None) -> np.ndarray:
        """bps in force on each date; NaN where no row applies."""
        out = np.full(len(dates), np.nan)
        for kind in ("all", itype):  # the exact type overwrites `all`
            count = np.zeros(len(dates), int)
            for r in self._rows.get((market, item, kind), ()):
                if action is not None and r.side not in (action, "both"):
                    continue
                on = (dates >= r.effective_from.to_datetime64()) & (dates <= r.effective_to.to_datetime64())
                if not on.any():
                    continue
                if r.unit == "per_contract":
                    if contract_value is None:
                        raise CostScheduleError(f"{item} is per contract: the leg needs `contract_value`")
                    out[on] = 1e4 * r.value / np.broadcast_to(contract_value, len(dates))[on]
                else:
                    out[on] = r.value * _UNIT_TO_BPS[r.unit]
                count += on
            if (count > 1).any():
                raise CostScheduleError(
                    f"overlapping rows for {market}/{item}/{kind} on {dates[count > 1][0]}"
                )
        return out

    def turnover_breakdown(
        self, market: str, kind: str, instrument_type: str, action: str, dates, contract_value=None
    ) -> pd.DataFrame:
        """bps of traded value per item for one side (`action` = buy or sell) of one leg, one row per date.
        `kind` is `etf` or `future`. Items not in force are 0. The spread is not included."""
        if action not in ("buy", "sell"):
            raise ValueError("action must be buy or sell")
        d = pd.DatetimeIndex(dates).to_numpy()
        itype = instrument_type.lower()
        out = {}
        for item in TURNOVER_ITEMS:
            v = self._lookup(market, item, itype, d, action, contract_value)
            if item in REQUIRED[(market, kind)] and np.isnan(v).any():
                raise CostScheduleError(f"no {market} {item} for {itype} ({action}) on {d[np.isnan(v)][0]}")
            out[item] = np.nan_to_num(v)
        gst = np.nan_to_num(self._lookup(market, "gst", itype, d)) / 1e4
        out["gst"] = gst * sum(out[i] for i in GST_BASE)
        return pd.DataFrame(out)

    def turnover_bps(self, market, kind, instrument_type, action, dates, contract_value=None) -> np.ndarray:
        """Total of `turnover_breakdown`. Charges are flat between schedule dates, so they are computed once per
        interval and looked up (fees per contract depend on the price and are not cached)."""
        d = pd.DatetimeIndex(dates).to_numpy()
        if contract_value is not None or not len(d):
            b = self.turnover_breakdown(market, kind, instrument_type, action, dates, contract_value)
            return b.sum(axis=1).to_numpy()
        if self._edges is None:
            s = self.schedule
            self._edges = np.unique(
                np.r_[s["effective_from"].to_numpy(), (s["effective_to"] + pd.Timedelta(days=1)).to_numpy()]
            )
        key = (market, kind, instrument_type, action)
        known = self._turnover.setdefault(key, {})
        interval = np.searchsorted(self._edges, d, side="right")
        ids, first, back = np.unique(interval, return_index=True, return_inverse=True)
        new = [i for i, k in enumerate(ids) if k not in known]
        if new:
            b = self.turnover_breakdown(market, kind, instrument_type, action, d[first[new]])
            known.update(zip(ids[new].tolist(), b.sum(axis=1).tolist(), strict=True))
        return np.array([known[k] for k in ids.tolist()])[back]

    def half_spread_bps(self, market: str, spread_bps) -> np.ndarray:
        """Half of a full bid-ask spread in bps, floored; a missing estimate gets the floor."""
        half = np.asarray(spread_bps, float) / 2
        return np.fmax(half, self.min_half_spread_bps[market])

    def margin_frac(self, market: str, instrument_type: str, dates) -> np.ndarray:
        d = pd.DatetimeIndex(dates).to_numpy()
        if self.margin_override is not None:
            return np.full(len(d), float(self.margin_override))
        v = self._lookup(market, "margin_rate", instrument_type.lower(), d) / 1e4
        if np.isnan(v).any():
            raise CostScheduleError(f"no {market} margin_rate for {instrument_type} on {d[np.isnan(v)][0]}")
        return v

    def borrow_bps(self, market: str, calendar_days) -> np.ndarray:
        """Borrow fee on a short US ETF leg. India: a sale by a holder, so no borrow (§4.19.1)."""
        rate = self.us_borrow_bps if market == "US" else 0.0
        return rate * np.asarray(calendar_days, float) / DAYS_PER_YEAR

    def missing(self, market: str, instrument_type: str, items, dates) -> dict[str, int]:
        """Number of dates without a row (either side) per item: a coverage check for the schedule."""
        d = pd.DatetimeIndex(dates).to_numpy()
        itype = instrument_type.lower()
        out = {}
        for item in items:
            on = np.zeros(len(d), bool)
            for r in self._rows.get((market, item, itype), []) + self._rows.get((market, item, "all"), []):
                on |= (d >= r.effective_from.to_datetime64()) & (d <= r.effective_to.to_datetime64())
            out[item] = int((~on).sum())
        return out
