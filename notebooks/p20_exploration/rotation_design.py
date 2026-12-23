"""P20: stay in the metal, move from the dear fund to the cheap one ("premium rotation"). DESIGN on data to 2023 only (normal store).

Every evening: how far is each fund's premium from its usual level? If the fund held is dearer than the cheapest liquid fund by more
than a limit, sell it and buy that one, both at the NEXT close. Always fully invested in the metal. Costs per switch: measured one-way
trading cost of both funds for the order size plus charges of two ETF trades."""

import itertools
import sys
import warnings

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.trading.carry_study import interval
from esw.trading.dear_etf import _fee
from esw.trading.labels import _costs, _panel
from esw.trading.spread import load_model

warnings.filterwarnings("ignore")
s = get_settings()
SEED = s.params.SEED


def wide(group, size):
    p = _panel(s, "IN", [group])
    ok = p["traded_value"].fillna(0).gt(0) & p["lock_class"].ne("confirmed_locked") & p["volume"].gt(0)
    p["one"] = load_model(s).estimate(p["instrument_id"], p["date"], size)["central"].to_numpy()
    w = {
        c: p.assign(v=p[c].where(ok)).pivot(index="date", columns="instrument_id", values="v")
        for c in ("close", "prem_bps", "dev_bps", "b_bps")
    }
    w["one"] = p.pivot(index="date", columns="instrument_id", values="one").ffill(limit=20)
    w["adv"] = (
        p.pivot(index="date", columns="instrument_id", values="traded_value")
        .fillna(0)
        .rolling(20, min_periods=20)
        .median()
    )
    w["fee"] = pd.Series(_fee(_costs(s), "etf", "etf_commodity", w["close"].index) / 2, w["close"].index)
    return w


def rotate(w, start, limit, floor, signal="dev_bps", smooth=1, hold_min=1, first=None):
    px, sig = w["close"], w[signal].rolling(smooth, min_periods=1).mean() if smooth > 1 else w[signal]
    ok = (w["adv"] >= floor) & sig.notna()
    d = px.index[px.index >= start]
    lp = np.log(px.ffill(limit=10))
    S, OK, PX, ONE, FEE, LP = (
        sig.to_numpy(),
        ok.to_numpy(),
        px.to_numpy(),
        w["one"].to_numpy(),
        w["fee"].to_numpy(),
        lp.to_numpy(),
    )
    i0 = px.index.get_loc(d[0])
    held = (
        first if first is not None else int(np.nanargmax(np.where(OK[i0], w["adv"].to_numpy()[i0], np.nan)))
    )
    out, want, log, since = [], None, [], 99
    for i in range(i0 + 1, len(px)):
        r = LP[i, held] - LP[i - 1, held]
        r = 0.0 if r != r else r
        c = 0.0
        if want is not None and np.isfinite(PX[i, want]) and np.isfinite(PX[i, held]):
            c = (ONE[i - 1, held] + ONE[i - 1, want] + 2 * FEE[i]) / 1e4
            log.append((px.index[i], held, want, 1e4 * c, edge))
            held, since = want, 0
        want, since = None, since + 1
        out.append(r - c)
        z = np.where(OK[i], S[i] + 0 * ONE[i], np.nan)
        if np.isfinite(S[i, held]) and np.isfinite(z).any() and since >= hold_min:
            j = int(np.nanargmin(z))
            edge = S[i, held] - S[i, j]
            if j != held and edge > limit:
                want = j
    return pd.Series(out, px.index[i0 + 1 :]), pd.DataFrame(
        log, columns=["date", "from", "to", "cost", "edge"]
    )


def bench(w, start, fund=None, floor=1e6):
    lp = np.log(w["close"].ffill(limit=10))
    r = lp.diff()
    if fund is not None:
        return r[fund].loc[start:].fillna(0)
    ok = (w["adv"] >= floor).shift(1).fillna(False).astype(bool)
    return r.where(ok).loc[start:].median(axis=1).fillna(0)


def yearly(x):
    m = x.groupby(x.index.to_period("M")).sum()
    lo, hi = interval(m, SEED)
    return 1200 * m.mean(), lo, hi


if __name__ == "__main__":
    group, size = {"gold": "IN_GOLD", "silver": "IN_SILVER"}[sys.argv[1]], float(sys.argv[2])
    w = wide(group, size)
    start = {"IN_GOLD": "2010-01-01", "IN_SILVER": "2022-06-01"}[group]
    print(w["close"].index.max().date(), w["close"].shape)
    big = {"IN_GOLD": "IN:INF204KB17I5", "IN_SILVER": None}[group]
    inst = pd.read_parquet(s.path("curated") / "instrument.parquet").set_index("instrument_id")["ticker"]
    gb = inst[inst.isin(["GOLDBEES", "SILVERBEES"]) & inst.index.isin(w["close"].columns)].index[0]
    rows = []
    for signal, limit, floor, smooth in itertools.product(
        ("dev_bps", "prem_bps"), (50, 75, 100, 150, 200), (1e6, 1e7), (1, 3)
    ):
        x, log = rotate(w, start, limit, floor, signal, smooth, first=w["close"].columns.get_loc(gb))
        for name, b in (("GOLDBEES/SILVERBEES", bench(w, start, gb)), ("middle fund", bench(w, start))):
            e = (x - b.reindex(x.index)).fillna(0)
            y, lo, hi = yearly(e)
            r = {
                "signal": signal,
                "limit": limit,
                "floor": floor / 1e6,
                "smooth": smooth,
                "against": name,
                "pct": y,
                "lo": lo,
                "hi": hi,
                "switches/y": len(log) / (len(x) / 248),
                "cost": log["cost"].mean(),
            }
            for a, z in (("2010", "2014"), ("2015", "2019"), ("2020", "2023")):
                if len(e.loc[a:z]) > 200:
                    r[f"{a}-{z[2:]}"] = yearly(e.loc[a:z])[0]
            rows.append(r)
    t = pd.DataFrame(rows).round(2)
    t.to_csv(sys.argv[3], index=False)
    print(t[t["against"].str.startswith("GOLD")].to_string(index=False))
    print(
        "middle fund as benchmark, middle of all settings:",
        t[t["against"].eq("middle fund")]["pct"].describe().round(2).to_dict(),
    )
