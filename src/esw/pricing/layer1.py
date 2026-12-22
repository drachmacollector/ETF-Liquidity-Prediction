"""India Layer 1 (Spec §4.4): domestic spot vs import parity, and the total investor gap.

parity(t) = G(t-1 US close) x FX(t-1) x (1 + duty(t)) converted to the domestic quote unit:
gold per 10 g of 995 purity, silver per kg of 999 purity (MCX spot units; purity assumed, OQ-24).
D(t) = MCX polled spot at the ETF close (interpolated between the polls around it, D-047); IBJA where MCX is frozen.
Inputs dated t-1 are known before the Indian close; the timing mismatch is acknowledged and dampened
by the 5-day median `lp_bps_med5`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

TROY_OZ_G = 31.1034768
UNIT = {"gold": (10.0, 0.995), "silver": (1000.0, 0.999)}  # grams per quote unit, purity


def daily_spot(polls: pd.DataFrame, close_hhmm: str = "15:15") -> pd.DataFrame:
    """One domestic price per metal and day, at the ETF close.

    MCX polls about 13:00 and 17:00. The ETF close is an average of 15:00 to 15:30, so the price is interpolated (in
    logs, by the clock) between the polls around 15:15; with polls on one side only, the nearest one is taken (D-047).
    The late poll is known the same evening, before the decision time.

    A poll that repeats the previous poll to the rupee is not a price of that moment (MCX repeats the last value when
    it cannot poll: jewellers' strikes of 2012 and 2016, lockdowns of 2020 and 2021, holidays; D-045) and is not used.
    `stale`: every poll of the day is such a repeat. Only earlier polls are used, so the flag is known on the day."""
    p = polls.sort_values(["metal", "polled_at_ist"]).copy()
    p["repeat"] = p.groupby("metal")["price_inr"].diff().eq(0)
    p["min"] = p["polled_at_ist"].dt.hour * 60 + p["polled_at_ist"].dt.minute
    at = int(close_hhmm[:2]) * 60 + int(close_hhmm[3:])
    key = ["metal", "date"]
    day = p.groupby(key).agg(unit=("unit", "first"), stale=("repeat", "all"))
    use = p[~p["repeat"] | p.set_index(key).index.map(day["stale"])]
    cols = ["price_inr", "min"]
    lo = use[use["min"] <= at].groupby(key)[cols].last().reindex(day.index)
    hi = use[use["min"] > at].groupby(key)[cols].first().reindex(day.index)
    w = ((at - lo["min"]) / (hi["min"] - lo["min"])).where(~day["stale"])
    mid = np.exp((1 - w) * np.log(lo["price_inr"]) + w * np.log(hi["price_inr"]))
    day["domestic_spot_inr"] = mid.fillna(lo["price_inr"]).fillna(hi["price_inr"])
    minute = lo["min"].fillna(hi["min"]).where(mid.isna(), at).astype(int)
    day["spot_time_local"] = [f"{m // 60:02d}:{m % 60:02d}" for m in minute]
    out = day.reset_index().sort_values(key, ignore_index=True)
    return out[["metal", "date", "domestic_spot_inr", "unit", "spot_time_local", "stale"]]


def street_price(street: pd.DataFrame | None, metal: str) -> pd.Series:
    """IBJA PM rate on the purity of the MCX spot, by date. Gold 995 is sparse before 2020, so missing days use
    the 999 rate times 0.996 (IBJA's own ratio; about 0.994 before 2018, an error of at most 20 bps)."""
    if street is None:
        return pd.Series(dtype=float)
    s = street[street["metal"].eq(metal) & street["session"].eq("PM")]
    w = s.assign(purity=s["purity"].astype(int)).pivot(index="date", columns="purity", values="price_inr")
    return w[995].fillna(w[999] * 0.996) if metal == "gold" else w[999]


def fill_from_street(
    spot: pd.DataFrame, street: pd.DataFrame | None, win: int = 60, min_obs: int = 20
) -> pd.DataFrame:
    """Replace frozen or absent MCX prices by the IBJA PM rate where IBJA published a new one (D-047).

    The IBJA rate is moved to MCX's level with the median MCX/IBJA ratio of the last `win` common days before the
    gap, so a level difference (silver before 2017) does not enter. IBJA PM is known at 17:30 IST, before the
    decision time. Adds `spot_source`: `mcx`, or `ibja` for filled days (which are then not `stale`)."""
    out = []
    for metal, s in spot.groupby("metal", sort=False):
        ib = street_price(street, metal).dropna()
        s = s.set_index("date").sort_index()
        if len(ib):
            s = s.reindex(s.index.union(ib.index))
        live = s["domestic_spot_inr"].where(s["stale"].eq(False))
        ib = ib.reindex(s.index)
        fresh = ib.dropna().diff().ne(0).reindex(s.index, fill_value=False)  # IBJA repeats itself too
        ratio = (live / ib).dropna().rolling(win, min_periods=min_obs).median()
        level = ratio.reindex(s.index).ffill().shift(1)
        use = live.isna() & fresh & level.notna()
        s["spot_source"] = np.where(use, "ibja", "mcx")
        s["domestic_spot_inr"] = (ib * level).where(use, s["domestic_spot_inr"])
        s["stale"] = s["stale"].eq(True) & ~use
        s["metal"] = metal
        out.append(s[s["domestic_spot_inr"].notna()].rename_axis("date").reset_index())
    return pd.concat(out, ignore_index=True)


def duty_on(dates: pd.Series, duty: pd.DataFrame, metal: str) -> pd.DataFrame:
    d = duty[duty["metal"] == metal].sort_values("effective_from")
    out = pd.DataFrame(
        {"date": dates.values, "duty_total_pct": np.nan, "duty_specific_inr": np.nan, "duty_verified": False}
    )
    for r in d.itertuples(index=False):
        end = r.effective_to if pd.notna(r.effective_to) else pd.Timestamp("2100-01-01")
        m = (out["date"] >= r.effective_from) & (out["date"] <= end)
        out.loc[m, "duty_total_pct"] = r.total_pct
        out.loc[m, "duty_specific_inr"] = getattr(r, "specific_inr", np.nan)
        out.loc[m, "duty_verified"] = r.verified == "y"
    return out


def layer1(
    metal: str, dates: pd.Series, spot: pd.DataFrame, g_usd: pd.Series, fx: pd.Series, duty: pd.DataFrame
) -> pd.DataFrame:
    """g_usd and fx: series indexed by date (US/London dates); the previous available value is used."""
    df = pd.DataFrame({"date": pd.to_datetime(dates.values)})
    s = spot[spot["metal"] == metal]
    frozen = set(s.loc[s["stale"], "date"]) if "stale" in s else set()
    df = df.merge(s[["date", "domestic_spot_inr"]], on="date", how="left")
    stale = df["date"].isin(frozen)
    df.loc[stale, "domestic_spot_inr"] = np.nan
    prev = df["date"] - pd.Timedelta(days=1)
    gi = g_usd.sort_index()
    fi = fx.sort_index()
    df["g_usd"] = gi.reindex(gi.index.union(prev)).ffill().reindex(prev).values
    df["fx"] = fi.reindex(fi.index.union(prev)).ffill().reindex(prev).values
    du = duty_on(df["date"], duty, metal)
    grams, purity = UNIT[metal]
    base = df["g_usd"] * df["fx"] / TROY_OZ_G * grams * purity
    # before 17 Jan 2012 the duty was rupees per 10 g (gold) or per kg (silver): shown as its percentage of the day
    specific = 100 * du["duty_specific_inr"].astype(float).values / base
    df["duty_total_pct"] = du["duty_total_pct"].fillna(specific).values
    df["parity_inr"] = base * (1 + df["duty_total_pct"] / 100)
    df["lp_bps"] = 1e4 * (df["domestic_spot_inr"] / df["parity_inr"] - 1)
    reason = np.select(
        [
            stale,
            df["domestic_spot_inr"].isna(),
            df["g_usd"].isna() | df["fx"].isna(),
            ~du["duty_verified"].values,
            df["duty_total_pct"].isna(),
        ],
        [
            "stale_domestic_spot",
            "no_domestic_spot",
            "no_global_or_fx",
            "duty_unverified",
            "duty_unknown",
        ],
        default="",
    )
    df["lp_null_reason"] = reason
    df.loc[reason != "", "lp_bps"] = np.nan
    df["lp_bps_med5"] = df["lp_bps"].rolling(5, min_periods=3).median()
    return df


def total_gap(prem_bps: pd.Series, lp_nav_bps: pd.Series) -> pd.Series:
    return 1e4 * ((1 + prem_bps / 1e4) * (1 + lp_nav_bps / 1e4) - 1)
