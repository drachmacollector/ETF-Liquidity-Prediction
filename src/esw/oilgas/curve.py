"""P26: prices of the near contracts, NAVs and the calendar of contract changes for USO, BNO and UNG.

Sources (all in the project): NYMEX settlements of contracts 1 to 4 from the US energy agency (WTI, gas; until 5 April 2024),
front contract from Yahoo (`CL=F`, `NG=F`, `BZ=F`; to today), NAVs of the funds from their issuer, T-bill rate from FRED,
last trading days from `reference/expiry_calendar.csv`. All prices are settlements of 2:30 PM New York, the time of the NAV."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from esw.config import Settings

FUNDS = ("USO", "BNO", "UNG", "USL", "UNL")
LEARN_END = pd.Timestamp("2019-12-31")
EIA_END = pd.Timestamp("2024-04-05")
LAST_DAY = pd.Timestamp("2026-11-16")
FRONT = {"CL": "wti_fut", "NG": "hh_fut", "BZ": "brent_fut"}
EIA = {"CL": ("wti_c1", "wti_c2"), "NG": ("hh_c1", "hh_c2")}
ROOT = {"USO": "CL", "UNG": "NG", "BNO": "BZ"}


_KEPT: dict = {}


def _table(settings: Settings, name: str, columns: tuple[str, ...]) -> pd.DataFrame:
    """A curated table, read once per run."""
    p = settings.path("curated") / name
    k = (str(p), columns, p.stat().st_mtime_ns)
    if k not in _KEPT:
        d = pd.read_parquet(p, columns=list(columns))
        if "instrument_id" in columns:
            d = d[d["instrument_id"].isin([f"US:{f}" for f in FUNDS])].assign(fund=lambda x: x["instrument_id"].str[3:])  # fmt: skip
        _KEPT[k] = d.assign(date=pd.to_datetime(d["date"]))
    return _KEPT[k]


def series(settings: Settings, names: list[str]) -> pd.DataFrame:
    s = _table(settings, "series_daily.parquet", ("series_id", "date", "value"))
    s = s[s["series_id"].isin(names)]
    return s.pivot(index="date", columns="series_id", values="value").sort_index()


def expiries(root: str, settings: Settings) -> pd.DatetimeIndex:
    """Last trading day of every contract, in order. Brent by the exchange's rule: until the February 2016 contract the business day
    before the 15th day before the first day of the contract month, from March 2016 on the last business day of the second month before it."""
    if root != "BZ":
        e = pd.read_csv(settings.path("reference") / "expiry_calendar.csv", parse_dates=["expiry_date"])
        return pd.DatetimeIndex(e.loc[e["symbol"].eq(root), "expiry_date"].sort_values().unique())
    bd = pd.offsets.CustomBusinessDay(holidays=london_holidays())
    out = []
    for m in pd.period_range("2010-01", "2027-12", freq="M"):
        first = m.to_timestamp()
        if m <= pd.Period("2016-02"):
            out.append(first - pd.Timedelta(days=15) - bd if (first - pd.Timedelta(days=15)) == bd.rollforward(first - pd.Timedelta(days=15)) else bd.rollback(first - pd.Timedelta(days=15)))  # fmt: skip
        else:
            last = bd.rollback((m - 2).to_timestamp(how="end").normalize())
            # the day before the last business day before New Year does not trade as a last day (February contracts)
            out.append(last - bd if m.month == 2 else last)
    return pd.DatetimeIndex(out).unique().sort_values()


def london_holidays() -> list[pd.Timestamp]:
    """Christmas, Boxing Day and New Year with their substitutes, and Good Friday: the holidays near which Brent contracts end."""
    from dateutil.easter import easter

    out = []
    for y in range(2009, 2028):
        for d in (pd.Timestamp(y, 12, 25), pd.Timestamp(y, 12, 26), pd.Timestamp(y, 1, 1)):
            while d.dayofweek > 4 or d in out:
                d += pd.Timedelta(days=1)
            out.append(d)
        out.append(pd.Timestamp(easter(y)) - pd.Timedelta(days=2))
    return sorted(out)


@dataclass(frozen=True)
class Roll:
    """How a fund moves from the near to the next contract: `days` equal steps at the settlements from `start` on."""

    start: str  # "two weeks" before the last trading day, or "month" = first trading day of the month in which the contract ends
    days: int


MIXED = (
    pd.Timestamp("2020-04-16"),
    pd.Timestamp("2024-01-31"),
)  # USO held several months at once (10-K for 2020 and 2023)


def roll_of(fund: str, expiry: pd.Timestamp) -> Roll:
    """From the annual reports (10-K). For USO between `MIXED` no single rule holds, see `next_share`."""
    if fund == "USO" and expiry > MIXED[1]:
        return Roll("month", 10 if expiry < pd.Timestamp("2026-01-01") else 5)
    return Roll("two weeks", 4 if expiry >= pd.Timestamp("2009-03-15") else 1)


def first_roll_day(expiry: pd.Timestamp, days: pd.DatetimeIndex, roll: Roll) -> int:
    at = expiry - pd.Timedelta(days=14) if roll.start == "two weeks" else expiry.replace(day=1)
    return int(days.searchsorted(at))


def next_share(fund: str, days: pd.DatetimeIndex, ends: pd.DatetimeIndex, late=0) -> pd.Series:
    """Share of the fund in the next contract after the settlement of each day. On the last trading day of the near contract it is 1."""
    out = pd.Series(0.0, index=days)
    for x, more in zip(ends, np.broadcast_to(late, len(ends)), strict=True):
        i = (
            int(days.searchsorted(x, side="right")) - 1
        )  # last day with prices on or before the last trading day
        if i < 0 or x > days[-1] + pd.Timedelta(days=40):
            continue
        r = roll_of(fund, x)
        p = first_roll_day(x, days, r)
        for j in range(p, min(i + 1 + int(more), len(days))):
            out.iloc[j] = min(1.0, (j - p + 1) / r.days)
    if fund == "USO":
        out[(days >= MIXED[0]) & (days <= MIXED[1])] = np.nan
    return out


def last_days(days: pd.DatetimeIndex, ends: pd.DatetimeIndex, late=0) -> np.ndarray:
    """True on days whose near contract is no longer quoted the day after. `late`: more days for which it is still quoted, see `late`."""
    i = days.searchsorted(ends, side="right") - 1 + late
    i = np.where(i >= len(days), -1, i)
    out = np.zeros(len(days), bool)
    out[i[(i >= 0) & (ends <= days[-1])]] = True
    return out


def futures_return(c1: pd.Series, c2: pd.Series, share: pd.Series, last: np.ndarray) -> pd.Series:
    """Daily return of the fund's contracts from their settlements."""
    a, b, w = c1.to_numpy(float), c2.to_numpy(float), share.to_numpy(float)
    near = a[1:] / a[:-1] - 1
    far = np.where(last[:-1], a[1:] / b[:-1] - 1, b[1:] / b[:-1] - 1)
    r = np.where(w[:-1] >= 1, far, np.where(w[:-1] <= 0, near, (1 - w[:-1]) * near + w[:-1] * far))
    return pd.Series(np.r_[np.nan, np.where(np.isnan(w[:-1]), np.nan, r)], c1.index)


def bill_return(rate: pd.Series, days: pd.DatetimeIndex) -> pd.Series:
    """Interest from one day to the next on the T-bill rate known the day before (discount basis, 91 days)."""
    d = rate.dropna().reindex(rate.index.union(days)).ffill().reindex(days).shift(1) / 100
    y = 365 / 91 * (1 / (1 - d * 91 / 360) - 1)
    return y * pd.Series(days, days).diff().dt.days / 365


def navs(settings: Settings, end: pd.Timestamp) -> pd.DataFrame:
    n = _table(settings, "nav_daily.parquet", ("instrument_id", "date", "nav"))
    return n.pivot(index="date", columns="fund", values="nav").sort_index().loc[:end]


def prices(settings: Settings, end: pd.Timestamp, col: str = "close") -> pd.DataFrame:
    n = _table(settings, "px_daily.parquet", ("instrument_id", "date", col))
    return n.pivot(index="date", columns="fund", values=col).sort_index().loc[:end]


def fees(settings: Settings) -> pd.DataFrame:
    """Yearly fee ratio after waivers, by fund and year, from the annual reports (`reference/uscf_fees.csv`); the last year is carried on."""
    f = pd.read_csv(settings.path("reference") / "uscf_fees.csv")
    t = f.pivot(index="year", columns="fund", values="net_fee_pct")
    return t.reindex(range(2007, 2027)).ffill().bfill()


def late(root: str, ends: pd.DatetimeIndex) -> np.ndarray:
    """Trading days for which the quoted price still shows a contract after its last trading day. Only Yahoo's Brent series, and only
    for contracts that ended before February 2019: one day (measured against the NAV of BNO, contract by contract; I-049)."""
    return ((root == "BZ") & (ends < pd.Timestamp("2019-02-01"))).astype(int)


def rebuild_next(
    front: pd.Series, nav: pd.Series, carry: pd.Series, fund: str, ends: pd.DatetimeIndex
) -> pd.Series:
    """Price of the next contract from the change of contracts to the last trading day of the near one, read from the fund itself:
    the day after, the next contract is the quoted one; before, the NAV (less interest and fee) says how it moved. For days after
    April 2024 (no free prices of single contracts) and for Brent. `carry`: daily interest less fee."""
    days = front.index.intersection(nav.dropna().index)
    q, n, k = (
        front.reindex(days).to_numpy(float),
        nav.reindex(days).to_numpy(float),
        carry.reindex(days).fillna(0).to_numpy(float),
    )
    more = late(ROOT[fund], ends)
    share = next_share(fund, days, ends, more).to_numpy(float)
    out = np.full(len(days), np.nan)
    for i in np.flatnonzero(last_days(days, ends, more)):
        if i + 1 >= len(days) or not np.isfinite(share[i]):
            continue
        r = n[i + 1] / n[i] - 1 - k[i + 1]
        out[i] = q[i + 1] / (1 + r)
        j = i - 1
        while j >= 0 and share[j] > 0:
            r = n[j + 1] / n[j] - 1 - k[j + 1]
            far = (r - (1 - share[j]) * (q[j + 1] / q[j] - 1)) / share[j]
            out[j] = out[j + 1] / (1 + far)
            j -= 1
    return pd.Series(out, days)


def carry(settings: Settings, rate: pd.Series, days: pd.DatetimeIndex, fund: str) -> pd.DataFrame:
    """Daily interest (+) and fee (-) as shares of the fund's value."""
    f = fees(settings)[fund]
    fee = pd.Series([f.loc[d.year] for d in days], days) / 100 * pd.Series(days, days).diff().dt.days / 365
    return pd.DataFrame({"interest": bill_return(rate, days), "fee": -fee})


def faulty_nav_days(settings: Settings, end: pd.Timestamp, limit: float = 0.0030) -> pd.DatetimeIndex:
    """Days on which the issuer's file holds a wrong NAV (mostly that of the day before): USO or UNG stands more than 0.3% off the
    path of its own contracts, against the middle of the 21 days around, and comes back. Only up to 5 April 2024, and not for USO
    while it held several months. The same days are left out for all five funds, because they come from the same file."""
    k = ("faulty", str(settings.path("curated")), end, limit)
    if k in _KEPT:
        return _KEPT[k]
    out: set = set()
    n = navs(settings, end)
    s = series(settings, [*EIA["CL"], *EIA["NG"], "ust3m"]).loc["2008-12-01" : min(end, EIA_END)]
    for f in ("USO", "UNG"):
        a, b = EIA[ROOT[f]]
        c = s[[a, b]].dropna()
        c = c[c.index.isin(n[f].dropna().index)]
        ends = expiries(ROOT[f], settings)
        paid = carry(settings, s["ust3m"], c.index, f).sum(axis=1)
        r = futures_return(c[a], c[b], next_share(f, c.index, ends), last_days(c.index, ends))
        seg = r.isna().cumsum()
        x = np.log(n[f].reindex(c.index)) - np.log1p(r + paid).fillna(0).cumsum()
        off = x - x.groupby(seg).transform(lambda v: v.rolling(21, center=True, min_periods=8).median())
        out |= set(off.index[off.abs().gt(limit)])
    _KEPT[k] = pd.DatetimeIndex(sorted(out))
    return _KEPT[k]
