"""T23.5: value of a fund at 2:15 PM = yesterday's NAV x world metal in rupees now / the same when yesterday's NAV was struck."""

from __future__ import annotations

import numpy as np
import pandas as pd

RULE_CHANGE = pd.Timestamp(
    "2026-04-01"
)  # NAVs follow the Indian price of the afternoon; before: London's morning price
IST = "Asia/Kolkata"


def nav_time(days: pd.DatetimeIndex, metal: str) -> pd.DatetimeIndex:
    """UTC time at which the NAV of each day was struck: London's fixing (gold 10:30 AM, silver 12:00 noon) until March 2026,
    then 4:00 PM in India. The official hour is not known (OQ-10); of twelve clock times 4:00 PM fits both metals best (D-087)."""
    fix = pd.Timedelta(hours=10.5 if metal == "gold" else 12)
    london = (days + fix).tz_localize("Europe/London").tz_convert("UTC")
    india = (days + pd.Timedelta(hours=16)).tz_localize(IST).tz_convert("UTC")
    return london.where(days < RULE_CHANGE, india)


def rupee_price(world: pd.DataFrame, metal: str, at: pd.DatetimeIndex, bar: str = "1h") -> np.ndarray:
    """World metal times rupee at the times `at`, on the straight line between the closes of the bars around each. Missing
    when no bar of the metal ends within 3 hours, or none of the rupee within 18, on both sides (holidays, weekend)."""
    out = np.zeros(len(at))
    for name, hours in ((metal, 3), ("usdinr", 18)):
        x = world[world["name"].eq(name)].sort_values("t")
        t = (x["t"] + pd.Timedelta(bar)).to_numpy("datetime64[ns]").astype("int64")
        q = at.tz_convert("UTC").tz_localize(None).to_numpy("datetime64[ns]").astype("int64")
        v = np.interp(q, t, np.log(x["close"].to_numpy(float)))
        k = np.clip(np.searchsorted(t, q), 1, len(t) - 1)
        far = np.maximum(q - t[k - 1], t[k] - q) > hours * 3600 * 10**9
        out += np.where(far, np.nan, v)
    return np.exp(out)


def test(p: pd.DataFrame, hours: pd.DataFrame, world: pd.DataFrame) -> pd.DataFrame:
    """One row per fund and day since August 2024: `err_nav` = value at the time of today's NAV against today's NAV; `said` = gap at
    2:15 PM by this estimate; `true` = gap at the close against the NAV of the day. All in bps."""
    out = []
    for m in ("gold", "silver"):
        q = p[p["metal"].eq(m) & ~p["nav_old"]]
        nav = q.pivot(index="date", columns="fund", values="nav")
        prem = q.pivot(index="date", columns="fund", values="prem_bps")
        days = nav.index
        x_nav = pd.Series(rupee_price(world, m, nav_time(days, m)), days)
        now = (days + pd.Timedelta(hours=14, minutes=15)).tz_localize(IST)
        x_now = pd.Series(rupee_price(world, m, now), days)
        y = hours[hours["metal"].eq(m) & hours["hm"].eq("13:15") & hours["volume"].gt(0)]
        price = y.pivot(index="date", columns="fund", values="close").reindex(index=days, columns=nav.columns)
        base = nav.shift(1).div(x_nav.shift(1), axis=0)
        d = {
            "err_nav": 1e4 * np.log(base.mul(x_nav, axis=0) / nav),
            "plain": 1e4 * np.log(nav.shift(1) / nav),
            "said": 1e4 * (price / base.mul(x_now, axis=0) - 1),
            "true": prem,
        }
        z = pd.concat({k: v.stack() for k, v in d.items()}, axis=1).reset_index(names=["date", "fund"])
        out.append(z.assign(metal=m))
    return pd.concat(out, ignore_index=True)


def errors(z: pd.DataFrame) -> pd.DataFrame:
    """Middle and 90% error by metal and period, one figure per day (middle fund), so that many funds do not count as many days."""
    z = z.assign(off=z["said"] - z["true"])
    d = z.groupby(["metal", "date"])[["err_nav", "plain", "off"]].median().reset_index()
    d["period"] = np.where(d["date"] < RULE_CHANGE, "until March 2026", "since April 2026")
    storm = d["date"].dt.strftime("%Y-%m").isin(("2025-10", "2026-01", "2026-02"))
    rows = []
    for (m, per), g in [*d.groupby(["metal", "period"]), *(((m, "all"), g) for m, g in d.groupby("metal")), *(((m, "three storm months"), g) for m, g in d[storm].groupby("metal"))]:  # fmt: skip
        r = {"metal": m, "period": per, "days": int(g["err_nav"].notna().sum())}
        for c in ("err_nav", "plain", "off"):
            r |= {f"{c} middle": g[c].abs().median(), f"{c} 9 of 10 below": g[c].abs().quantile(0.9)}
        rows.append(r)
    return pd.DataFrame(rows)


def main() -> None:
    from esw.config import get_settings
    from esw.ingest.yf_hours import store_dir
    from esw.monitors.live import live_settings
    from esw.value.metals import fund_days

    s = get_settings()
    d = store_dir(s)
    z = test(fund_days(live_settings(s), "2024-07-01"), pd.read_parquet(d / "in_hours.parquet"), pd.read_parquet(d / "world_hours.parquet"))  # fmt: skip
    out = s.path("derived") / "afternoon"
    out.mkdir(parents=True, exist_ok=True)
    z.to_parquet(out / "value_now.parquet", index=False)
    e = errors(z)
    e.to_csv(out / "value_now.csv", index=False)
    print(e.round(1).to_string())


if __name__ == "__main__":
    main()
