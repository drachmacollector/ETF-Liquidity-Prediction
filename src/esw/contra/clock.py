"""P24 T24.2: price of the MCX future at any time of the day, from its true opening price (9:00 AM), its true settlement price at
night and the world price of the metal by the minute.

The ratio future / world metal moves slowly: it holds the rupee, the duty and the Indian premium. It is known twice a day, at the
opening and at the settlement, and is put on the straight line between the two by the clock. Future at 3:15 PM = world metal at
3:15 PM x that ratio. Nothing of the ETF enters.

MCX settles at the average price of the last half hour of trading (`SETTLE_MIN` minutes before the close). It closes at 11:30 PM
while New York has summer time, else at 11:55 PM; from 30 March to 22 April 2020 at 5:00 PM (lockdown; Business Standard, 26 March and
21 April 2020). It opened at 10:00 AM until the end of 2018, since then at 9:00 AM (Business Standard, 3 January 2019). Both were found by
the reviewer in the prices (D-091)."""

from __future__ import annotations

import numpy as np
import pandas as pd

IST = "Asia/Kolkata"
SETTLE_MIN = 30
OPEN_MIN = 2  # the opening price is compared with the world price of the first minutes
NINE_FROM = pd.Timestamp("2019-01-01")
LOCKDOWN = (pd.Timestamp("2020-03-30"), pd.Timestamp("2020-04-22"))
MAX_AGE = 15  # minutes without a world price after which there is none
MAIN = {"gold": ("GOLDM", "GOLD"), "silver": ("SILVERM", "SILVER")}
CLOSE_HOUR = ("15:00", "15:30")  # NSE's closing price is the average of this half hour


class World:
    """World price of one metal on a full grid of minutes, with fast averages over any window."""

    def __init__(self, minutes: pd.DataFrame, metal: str):
        x = minutes[minutes["metal"].eq(metal)].sort_values("t")
        t = x["t"].dt.tz_convert("UTC").dt.tz_localize(None).to_numpy("datetime64[m]").astype("int64")
        self.t0, n = int(t[0]), int(t[-1] - t[0]) + 1
        v, last = np.full(n, np.nan), np.full(n, -(10**9), "int64")
        v[t - self.t0] = np.log(x["close"].to_numpy(float))
        last[t - self.t0] = t - self.t0
        last = np.maximum.accumulate(last)
        fresh = np.arange(n) - last <= MAX_AGE
        self.v = np.where(fresh, v[np.maximum(last, 0)], np.nan)
        self.cum = np.r_[0.0, np.cumsum(np.nan_to_num(self.v))]
        self.cnt = np.r_[0, np.cumsum(np.isfinite(self.v))]

    def _pos(self, days: pd.DatetimeIndex, minute: np.ndarray) -> np.ndarray:
        """Grid position of `minute` minutes after midnight in India (330 minutes ahead of UTC)."""
        return days.to_numpy("datetime64[m]").astype("int64") + np.asarray(minute, "int64") - 330 - self.t0

    def mean(self, days: pd.DatetimeIndex, start, end) -> np.ndarray:
        """Mean log price from minute `start` to before minute `end` (minutes after midnight, India). Missing when less than
        half of the window has a price."""
        a = np.clip(self._pos(days, np.broadcast_to(start, len(days))), 0, len(self.v))
        b = np.clip(self._pos(days, np.broadcast_to(end, len(days))), 0, len(self.v))
        n = self.cnt[b] - self.cnt[a]
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where((n * 2 >= b - a) & (b > a), (self.cum[b] - self.cum[a]) / n, np.nan)

    def path(self, days: pd.DatetimeIndex, start: int, end: int) -> np.ndarray:
        """Days x minutes."""
        a = self._pos(days, np.full(len(days), start))[:, None] + np.arange(end - start)
        ok = (a >= 0) & (a < len(self.v))
        return np.where(ok, self.v[np.clip(a, 0, len(self.v) - 1)], np.nan)


def hm(x: str) -> int:
    return int(x[:2]) * 60 + int(x[3:])


def close_minute(days: pd.DatetimeIndex) -> np.ndarray:
    """Minute at which MCX closes: 11:30 PM while New York has summer time, else 11:55 PM; 5:00 PM in the lockdown of 2020."""
    noon = (days + pd.Timedelta(hours=23)).tz_localize(IST).tz_convert("America/New_York")
    summer = np.array([bool(t.dst()) for t in noon])
    late = np.where(summer, hm("23:30"), hm("23:55"))
    return np.where((days >= LOCKDOWN[0]) & (days <= LOCKDOWN[1]), hm("17:00"), late)


def open_minute(days: pd.DatetimeIndex) -> np.ndarray:
    return np.where(days < NINE_FROM, hm("10:00"), hm("09:00"))


def share_of_day(r: pd.DataFrame, minute) -> pd.Series:
    """0 at the opening, 1 at the middle of the settlement half hour, never outside."""
    z0, z1 = r["open_min"] + 1, r["close_min"] - SETTLE_MIN / 2
    return ((minute - z0) / (z1 - z0)).clip(0, 1)


def main_contract(fut: pd.DataFrame, metal: str) -> pd.DataFrame:
    """Per day the contract with the most trading among the 100 g and 1 kg gold (5 and 30 kg silver) contracts that has both an
    opening price and a settlement price; `F0`, `F1` = opening and settlement."""
    f = fut[fut["symbol"].isin(MAIN[metal]) & fut["source"].eq("in_mcx_fut_samco")]
    f = f[f["open"].gt(0) & f["settle"].gt(0) & f["volume"].gt(0)].copy()
    kg = f["symbol"].map({"GOLDM": 0.1, "GOLD": 1.0, "SILVERM": 5.0, "SILVER": 30.0})
    f["kg"] = f["volume"] * kg
    f = f.sort_values(["date", "kg"]).groupby("date").tail(1).set_index("date").sort_index()
    return f.rename(columns={"open": "F0", "settle": "F1"})[["contract_id", "F0", "F1", "high", "low", "kg"]]


def ratios(fut: pd.DataFrame, world: World, metal: str, settle_min: int = SETTLE_MIN) -> pd.DataFrame:
    """One row per MCX day: log ratio future / world metal at the opening (`k0`) and at the settlement (`k1`)."""
    d = main_contract(fut, metal)
    c, o = close_minute(d.index), open_minute(d.index)
    d["w0"] = world.mean(d.index, o, o + OPEN_MIN)
    d["w1"] = world.mean(d.index, c - settle_min, c)
    d["k0"], d["k1"] = np.log(d["F0"]) - d["w0"], np.log(d["F1"]) - d["w1"]
    d["close_min"], d["open_min"] = c, o
    return d


def factor(
    r: pd.DataFrame, world: World, start: str = CLOSE_HOUR[0], end: str = CLOSE_HOUR[1], how: str = "between"
) -> pd.Series:
    """Log of (future in the window / settlement of the same night). `how`: `between` = ratio on the line between opening and
    settlement (best estimate); `night` = ratio of the settlement; `open` = ratio of the opening, which is all that is known in
    the afternoon."""
    a, b = hm(start), hm(end)
    w = world.mean(r.index, a, b)
    s = share_of_day(r, (a + b) / 2)
    line = (1 - s) * r["k0"] + s * r["k1"]
    line = line.fillna(r["k0"]).fillna(
        r["k1"]
    )  # one of the two may be missing (hole of 2023, short sessions)
    k = {"between": line, "night": r["k1"], "open": r["k0"]}[how]
    return pd.Series(w + k - np.log(r["F1"]), r.index)
