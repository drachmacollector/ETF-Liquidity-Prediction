"""G3, the money: what buyers of Indian gold and silver ETFs paid too much, and what could have been avoided.

All sums use the day's average traded price (money traded / units traded), not the close. "Too much" = above NAV plus the fund's
own usual premium, counted from 0.5% on. Days whose NAV was not renewed are left out. Every rupee a buyer paid too much went to a seller, so this is money that changed
hands at a wrong price, not money that disappeared.

A premium could be an illusion of an old NAV. So each sum is checked in later prices: how far were these buyers behind metal in
India 5 and 20 trading days later?

**Buying another fund (F60, D-068):** the fund you want is at least 2% dearer than usual (and above its NAV). Buy the fund of the same metal with the
lowest premium plus trading cost instead, among funds that trade at least Rs 1 crore a day (D-073; before: Rs 10 lakh), if it is at least 0.5% cheaper.
Both purchases at the next close, difference after 20 trading days in traded prices, trading costs deducted."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.value.metals import KEY, event_id, wide

FROM_BPS = 50.0
KNOWN_BPS = 100.0  # "visible the evening before": the fund closed at least 1% dearer than usual
LIQUID_CRORE = 1.0  # a day, middle of 10 days: funds that count when funds are compared
SWITCH_BPS, SWITCH_HOLD, SWITCH_GAIN, SWITCH_FLOOR = 200.0, 20, 50.0, 1e7


def paid_off_usual(p: pd.DataFrame, bps: pd.Series) -> pd.Series:
    """Rs crore paid above (+) or below (-) the usual price, for the money traded on each row. `bps` is measured from NAV, so it
    applies to the NAV of the units bought, not to the money spent: Rs 1 lakh at a 10% premium buys units worth Rs 90,909 and
    overpays Rs 9,091, not Rs 10,000 (D-076)."""
    return p["crore"] * p["nav"] / p["avg"] * bps / 1e4


def sums(p: pd.DataFrame, by) -> pd.DataFrame:
    """Rs crore. `p` with `dev_avg`, `dev_bps`, `crore`; rows need money traded and an average price."""
    x = p[p["crore"].gt(0) & p["dev_avg"].notna()].copy()
    v = paid_off_usual(x, x["dev_avg"])
    dear, cheap = x["dev_avg"] >= FROM_BPS, x["dev_avg"] <= -FROM_BPS
    x["overpaid"], x["given_away"] = v.where(dear, 0.0), -v.where(cheap, 0.0)
    x["overpaid_known"] = x["overpaid"].where(x["dev_before"] >= KNOWN_BPS, 0.0)
    if "stage_before" in x:
        on = x["stage_before"].isin(["PRESSURE", "ALARM"])
        x["overpaid_alarm"], x["given_away_alarm"] = (
            x["overpaid"].where(on, 0.0),
            x["given_away"].where(on, 0.0),
        )
    cols = [
        c
        for c in ("crore", "overpaid", "given_away", "overpaid_known", "overpaid_alarm", "given_away_alarm")
        if c in x
    ]
    g = x.groupby(by)[cols].sum()
    g["per_100_rupees"] = 100 * g["overpaid"] / g["crore"]
    return g


def evening_before(p: pd.DataFrame, stage: pd.DataFrame | None = None) -> pd.DataFrame:
    """Adds `dev_before` (the fund's own gap the evening before) and the market stage of the evening before."""
    p = p.sort_values(KEY, ignore_index=True)
    p["dev_before"] = p.groupby("instrument_id")["gap_bps"].shift(1)
    if stage is not None:
        s = stage[["metal", "date", "stage"]].sort_values("date").rename(columns={"stage": "stage_before"})
        # the last stage strictly before the day
        p = pd.merge_asof(
            p.sort_values("date"),
            s,
            on="date",
            by="metal",
            allow_exact_matches=False,
            tolerance=pd.Timedelta(days=10),
        )
        p = p.sort_values(KEY, ignore_index=True)
    return p


def lost_to_metal(p: pd.DataFrame, chain: pd.DataFrame, h: int) -> pd.Series:
    """Rs crore by which the money traded on each row was behind metal in India `h` trading days later, index of `p`. Yardstick: the
    price of metal in India itself. Until D-081 it was multiplied by `k` of the price chain, which is NAV over import cost before April
    2026 and moves with the premium in the NAV: that made the loss a quarter too large."""
    x = (
        p[[*KEY, "close", "avg", "crore"]]
        .reset_index()
        .merge(chain, on=KEY, how="left")
        .sort_values(KEY)
        .set_index("index")
    )
    g = x.groupby("instrument_id")
    etf = np.log(g["close"].ffill(limit=5).groupby(x["instrument_id"]).shift(-h) / x["avg"])
    metal = np.log(g["domestic_spot_inr"].ffill(limit=3).groupby(x["instrument_id"]).shift(-h) / x["domestic_spot_inr"])  # fmt: skip
    return (x["crore"] * (metal - etf)).reindex(p.index)


def behind_metal(p: pd.DataFrame, chain: pd.DataFrame, days_later=(5, 20)) -> pd.DataFrame:
    """Rs crore by which the money traded on dear days (cheap days) fell behind (ran ahead of) metal in India afterwards.
    `chain`: instrument_id, date, domestic_spot_inr."""
    x, rows = p, []
    for h in days_later:
        lost = lost_to_metal(p, chain, h)
        for name, on in (("dear", x["dev_avg"] >= FROM_BPS), ("cheap", x["dev_avg"] <= -FROM_BPS)):
            on &= x["crore"].gt(0) & x["inside"]
            for m, i in x[on].groupby("metal").groups.items():
                rows.append({"metal": m, "days": name, "trading days later": h, "money": x.loc[i, "crore"].sum(),
                             "away from usual": paid_off_usual(x.loc[i], x.loc[i, "dev_avg"]).sum(), "behind metal": lost[i].sum(),
                             "money with a later price": x.loc[i, "crore"][lost[i].notna()].sum()})  # fmt: skip
    return pd.DataFrame(rows)


def against_other_funds(p: pd.DataFrame) -> pd.DataFrame:
    """Adds `over_mid`: the day's average price against the middle liquid fund of the metal that day, both measured from their
    usual premium. Free of any NAV or clock problem, because it compares funds of one metal on one day."""
    usual = p.groupby("instrument_id")["crore"].transform(lambda s: s.rolling(10, min_periods=5).median())
    ok = usual.ge(LIQUID_CRORE) & p["crore"].gt(0) & p["dev_avg"].notna()
    mid = p[ok].groupby(["metal", "date"])["dev_avg"].median().rename("mid").reset_index()
    p = p.merge(mid, on=["metal", "date"], how="left", validate="m:1")
    return p.assign(over_mid=p["dev_avg"] - p["mid"])


def fund_table(p: pd.DataFrame) -> pd.DataFrame:
    """One row per fund: what its buyers overpaid, per Rs 100 traded, and how far its price usually strays from the others."""
    x = p[p["crore"].gt(0) & p["dev_avg"].notna()]
    t = sums(x, ["metal", "fund"]).reset_index()
    g = x.assign(stray=x["over_mid"].abs(), off=x["over_mid"].abs().ge(100)).groupby(["metal", "fund"])
    t = t.merge(g.agg(days=("date", "size"), strays_by=("stray", "mean"), days_1pct_off=("off", "mean"), mirae=("mirae", "first")).reset_index(), on=["metal", "fund"])  # fmt: skip
    return t.sort_values(["metal", "per_100_rupees"], ignore_index=True)


def mirae_against(p: pd.DataFrame, rivals: dict[str, list[str]], least: float = KNOWN_BPS) -> pd.DataFrame:
    """Was Mirae's fund the better buy? How much more metal Rs 1 lakh bought in Mirae's fund at the day's average
    prices, in rupees (above 0: Mirae was the better buy). Three groups of days, because each one alone would favour somebody: after the rival closed at least 1% dearer than
    usual, after Mirae's fund did, and all days."""
    rows = []
    for m, names in rivals.items():
        w = wide(p, m, ["avg", "nav", "gap_bps", "dev_avg"])
        prem = 1e4 * (w["avg"] / w["nav"] - 1).where(w["dev_avg"].notna())
        own = p.loc[p["metal"].eq(m) & p["mirae"], "fund"].iloc[0]
        for f in names:
            d = 1e5 * (1 / (1 + prem[own] / 1e4) - 1 / (1 + prem[f] / 1e4))
            r = {"metal": m, "Mirae": own, "rival": f}
            for name, on in (("rival dear", w["gap_bps"][f].shift(1) >= least), ("Mirae dear", w["gap_bps"][own].shift(1) >= least), ("all days", d.notna())):  # fmt: skip
                x = d[on].dropna()
                r |= {f"{name}: days": len(x), f"{name}: middle": x.median(), f"{name}: average": x.mean()}
            rows.append(r)
    return pd.DataFrame(rows)


def concentration(p: pd.DataFrame, behind: pd.Series, parts: dict[str, pd.Series]) -> pd.DataFrame:
    """The same sums without the big storms. `behind`: rupees each row fell behind metal in India after 20 trading days."""
    rows = []
    for name, on in parts.items():
        x = p[on]
        t = sums(x, "inside").iloc[0]
        dear = x["dev_avg"].ge(FROM_BPS) & x["crore"].gt(0)
        rows.append({"days": name, "traded": t["crore"], "overpaid": t["overpaid"], "fund 1% dear the evening before": t["overpaid_known"], "market signal on the evening before": t["overpaid_alarm"],
                     "given away": t["given_away"], "behind metal 20 days later": behind[x.index][dear].sum()})  # fmt: skip
    return pd.DataFrame(rows)


def other_fund(p: pd.DataFrame, settings: Settings, days: pd.DatetimeIndex, dear: float = SWITCH_BPS, hold: int = SWITCH_HOLD, size_inr: float = 1e5, model=None, floor: float = SWITCH_FLOOR, delay: int = 1) -> pd.DataFrame:  # fmt: skip
    """Every evening on which a fund was dear and another fund at least 0.5% cheaper: gain in bps of the buyer who took the
    other fund, and of the holder who moved to it (pays one more purchase and sale). `model`: trading costs, if not those of
    `settings`. `delay`: both purchases at the close that many trading days after the signal."""
    from esw.trading.spread import load_model

    x = p[p["traded_value"].fillna(0).gt(0) & p["lock_class"].ne("confirmed_locked")].copy()
    x["one_way"] = (
        (model or load_model(settings))
        .estimate(x["instrument_id"], x["date"], size_inr)["central"]
        .to_numpy()
    )
    out = []
    for m in x["metal"].unique():
        w = wide(x, m, ["close", "prem_bps", "dev_bps", "traded_value", "one_way"])
        busy = w["traded_value"].fillna(0).rolling(20, min_periods=20).median() >= floor
        price, later, one = w["close"], w["close"].ffill(limit=5), w["one_way"].ffill(limit=20)
        score = (w["prem_bps"] + 2 * w["one_way"]).where(busy)
        on = w["dev_bps"].ge(dear) & w["prem_bps"].gt(0) & busy
        best = score.fillna(np.inf).idxmin(axis=1)
        n = len(price)
        for i in np.nonzero(on.any(axis=1).to_numpy())[0]:
            t, a = price.index[i], best.iloc[i]
            for f in on.columns[on.iloc[i]]:
                if a == f or not score.at[t, f] - score.at[t, a] >= SWITCH_GAIN:
                    continue
                r = {
                    "date": t,
                    "metal": m,
                    "fund": f,
                    "other": a,
                    "dear": w["dev_bps"].at[t, f],
                    "cheaper by": score.at[t, f] - score.at[t, a],
                }
                if i + delay + hold < n:
                    b, s, c = price.iloc[i + delay], later.iloc[i + delay + hold], one.iloc[i + delay]
                    gross = 1e4 * (s[a] / b[a] - s[f] / b[f])
                    r |= {"gross": gross, "buyer": gross - 2 * (c[a] - c[f]), "holder": gross - 2 * c[a]}
                out.append(r)
    r = pd.DataFrame(out)
    if len(r):
        r["event"] = event_id(r["date"], r["metal"], days)
    return r
