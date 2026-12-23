"""P24 T24.3: how good is the estimated price of the future at 3:15 PM? `python -m esw.contra.check`. No ETF price and no trade is read.

| test | what | why |
|---|---|---|
| morning | yesterday's settlement moved by world metal to 9:00 AM, against MCX's true opening price | as the plan asks (T24.3) |
| both sides | ratio at 9:00 AM read from the nights before and after only, against the true opening price | the way used in the test ("between"), but with a wider hole: 9.5 and 14.5 hours instead of 6 and 8. Upper limit of its error |
| high, low | highest and lowest price of the day by our minutes, against MCX's true ones, on days on which ours falls between 1:30 and 5:00 PM | the only true MCX prices of the early afternoon |
| spot | our future at 3:15 PM against MCX's polled spot of the same time, less the usual distance of the last 20 days | second way, independent of the world price |
| source | HistData against Dukascopy, same half hour | is the world price right? |
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.contra.clock import CLOSE_HOUR, World, factor, hm, ratios

STORMS = ("2025-10", "2026-01", "2026-02")
SHORT = (hm("13:30"), hm("17:00"))


def world_minutes(settings) -> pd.DataFrame:
    return pd.read_parquet(settings.root / "data" / "curated_hours" / "world_filled.parquet")


def future_tables(settings, minutes=None, fut=None) -> dict:
    """metal -> (World, ratios)."""
    minutes = world_minutes(settings) if minutes is None else minutes
    fut = pd.read_parquet(settings.path("curated") / "futures_daily.parquet") if fut is None else fut
    out = {}
    for m in ("gold", "silver"):
        w = World(minutes, m)
        out[m] = (w, ratios(fut, w, m))
    return out


def errors(settings, metal: str, w: World, r: pd.DataFrame) -> pd.DataFrame:
    """One row per day, one column per test, in bps."""
    r = r[r.index >= "2015-05-01"]
    same = r["contract_id"].eq(r["contract_id"].shift())
    e = pd.DataFrame(index=r.index)
    k = r["k1"].shift(1)
    e["morning"] = (k + r["w0"] - np.log(r["F0"])).where(same)
    z0, z1 = r["open_min"] + 1, r["close_min"] - 15
    share = (1440 - z1.shift(1) + z0) / (1440 - z1.shift(1) + z1)
    e["both sides"] = ((1 - share) * k + share * r["k1"] - r["k0"]).where(same)
    a, b = hm("09:00"), hm("23:30")
    p = w.path(r.index, a, b)
    clock = np.arange(a, b)[None, :]
    z0, z1 = z0.to_numpy()[:, None], z1.to_numpy()[:, None]
    s = (clock - z0) / (z1 - z0)
    p = np.where((clock >= z0 - 1) & (clock < z1 + 15), p, np.nan)
    f = p + (1 - s) * r["k0"].to_numpy()[:, None] + s * r["k1"].to_numpy()[:, None]
    enough = np.isfinite(f).sum(axis=1) > 0.9 * np.minimum(b - a, (z1 - z0)[:, 0])
    for name, z, true in (("high", f, r["high"]), ("low", -f, r["low"])):
        z = np.where(np.isfinite(z), z, -np.inf)
        at, top = a + z.argmax(axis=1), z.max(axis=1)
        top = top if name == "high" else -top
        ok = enough & (at >= SHORT[0]) & (at < SHORT[1])
        e[name] = np.where(ok, top - np.log(true), np.nan)
    sp = pd.read_parquet(settings.path("derived") / "waterfall" / "layer1_daily.parquet")
    sp = sp[sp["metal"].eq(metal)].set_index("date")["domestic_spot_inr"].reindex(r.index)
    gap = factor(r, w) + np.log(r["F1"]) - np.log(sp.where(sp.diff().ne(0)))
    roll = ~same
    usual = gap.where(~roll).rolling(20, min_periods=10).median().shift(1)
    e["spot"] = (gap - usual).where(roll.rolling(20, min_periods=1).sum().eq(0))
    return (1e4 * e).replace([np.inf, -np.inf], np.nan)


def table(e: pd.DataFrame) -> pd.DataFrame:
    rows = []
    storm = e["date"].dt.strftime("%Y-%m").isin(STORMS)
    old = e["date"].dt.year.le(2023)
    for metal, g in e.groupby("metal"):
        for name, on in (("2015 to 2023", old), ("2024 to 2026", ~old), ("three storm months", storm)):
            z = g[on[g.index]]
            for t in ("morning", "both sides", "high", "low", "spot"):
                v = z[t].dropna()
                if len(v) > 4:
                    rows.append({"metal": metal, "years": name, "test": t, "days": len(v), "middle error %": v.abs().median() / 100,
                                 "9 of 10 below %": v.abs().quantile(0.9) / 100, "one-sided %": v.median() / 100})  # fmt: skip
    return pd.DataFrame(rows)


def sources(settings) -> pd.DataFrame:
    """HistData against Dukascopy, average of 3:00 to 3:30 PM, on the days drawn by chance."""
    from esw.ingest import dukascopy as D

    raw = pd.read_parquet(settings.path("curated").parent / "curated_hours" / "world_long.parquet")
    rows = []
    for m in ("gold", "silver"):
        d = D.read(settings, m)
        a, b = World(raw, m), World(d, m)
        for day in sorted(set(d["t"].dt.normalize().dt.tz_localize(None))):
            i = pd.DatetimeIndex([day])
            x, y = (float(q.mean(i, hm(CLOSE_HOUR[0]), hm(CLOSE_HOUR[1]))[0]) for q in (a, b))
            rows.append({"metal": m, "date": day, "bps": 1e4 * (x - y)})
    return pd.DataFrame(rows)


def all_errors(settings=None, tables=None) -> pd.DataFrame:
    settings = settings or get_settings()
    tables = tables or future_tables(settings)
    return pd.concat([errors(settings, m, *t).assign(metal=m).reset_index(names="date") for m, t in tables.items()], ignore_index=True)  # fmt: skip


def main() -> None:
    s = get_settings()
    e = all_errors()
    out = s.path("derived") / "contra"
    out.mkdir(parents=True, exist_ok=True)
    e.to_parquet(out / "clock_errors.parquet", index=False)
    t, src = table(e), sources(s)
    t.to_csv(out / "clock_errors.csv", index=False)
    src.to_csv(out / "clock_sources.csv", index=False)
    print(t.round(3).to_string())
    print(
        src.groupby("metal")["bps"]
        .agg(days="count", middle=lambda v: v.abs().median(), worst=lambda v: v.abs().max())
        .round(1)
    )


if __name__ == "__main__":
    main()
