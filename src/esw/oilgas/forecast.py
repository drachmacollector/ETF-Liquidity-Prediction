"""P26: how far an oil or gas ETF falls behind the quoted price in the next 20 trading days (config/oilgas_rule.md, part B).

Said = distance today between the contract quoted now and the one quoted in 20 trading days, less T-bill interest, plus the fee.
Nothing is estimated. True = change of the quoted price less change of the fund's NAV, both in log %."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.oilgas import curve as C

HORIZON = 20


def quoted(settings: Settings, root: str) -> pd.Series:
    q = C.series(settings, [C.FRONT[root]])[C.FRONT[root]].dropna()
    return q[q > 0]


def contracts(settings: Settings, root: str) -> pd.DataFrame:
    """Settlements of the first four contracts from the energy agency."""
    names = [f"{'wti' if root == 'CL' else 'hh'}_c{k}" for k in (1, 2, 3, 4)]
    s = C.series(settings, names)[names].loc[: C.EIA_END].dropna()
    s.columns = [1, 2, 3, 4]
    return s[(s > 0).all(axis=1)]


def cases(settings: Settings, fund: str, start: pd.Timestamp, end: pd.Timestamp, every_day: bool = False, distance: pd.Series | None = None, horizon: int = HORIZON) -> pd.DataFrame:  # fmt: skip
    """`distance`: distances in log % between contracts 1 and 2 by day from another source than the agency (then only decision days)."""
    root = C.ROOT[fund]
    nav = C.navs(settings, end)[fund].dropna()
    days = nav.index
    ok = ~days.isin(C.faulty_nav_days(settings, end))
    q = quoted(settings, root).reindex(days)
    good = pd.Series(ok & q.notna().to_numpy(), days)
    k = C.carry(settings, C.series(settings, ["ust3m"])["ust3m"], days, fund)
    ends = C.expiries(root, settings)
    curve = contracts(settings, root).reindex(days) if root in C.EIA and distance is None else None
    first = days.searchsorted(ends - pd.Timedelta(days=14))
    idx = range(len(days)) if every_day else sorted({int(i) for i in first if 0 < i < len(days)})
    late = C.LATE[root]
    last = np.flatnonzero(C.last_days(days, ends, late))
    rows = []
    for i in idx:
        if not start <= days[i] or i + horizon >= len(days):
            continue
        t = i + horizon
        if not (good.iloc[i] and good.iloc[t]):  # a faulty day at one end: the next good day within three
            nxt = [x for x in range(t, min(t + 4, len(days))) if good.iloc[x]]
            if not good.iloc[i] or not nxt:
                continue
            t = nxt[0]
        n = int(((last >= i) & (last < t)).sum())
        if distance is None:
            c = curve.iloc[i]
            d = 100 * np.log(c[1 + n] / c[1]) if c.notna().all() and n <= 3 else np.nan
        else:
            d = distance.get(days[i], np.nan) if n == 1 else np.nan
        # interest known today: today's rate for the days ahead
        rate = k["interest"].iloc[max(i, 1)] / max(1, (days[i] - days[i - 1]).days)
        fee = k["fee"].iloc[i] / max(1, (days[i] - days[i - 1]).days)
        ahead = 100 * (rate + fee) * (days[t] - days[i]).days
        oil, val = 100 * np.log(q.iloc[t] / q.iloc[i]), 100 * np.log(nav.iloc[t] / nav.iloc[i])
        rows.append({"fund": fund, "date": days[i], "until": days[t], "changes": n, "distance": d, "said": d - ahead, "oil": oil, "nav": val, "behind": oil - val})  # fmt: skip
    return pd.DataFrame(rows)


def add_simple(d: pd.DataFrame, history: pd.DataFrame) -> pd.DataFrame:
    """What simple methods would have said on the same days: the fund's average so far, and last month's figure. Only finished months."""
    out = d.copy()
    for c, f in (("average", lambda h: h["behind"].mean()), ("last month", lambda h: h["behind"].iloc[-1])):
        out[c] = [f(h) if len(h := history[history["until"] <= x]) else np.nan for x in d["date"]]
    return out
