"""P26: "Oil rose 10%, why did USO rise only 4%?" The exact split of an oil or gas ETF between any two days (config/oilgas_rule.md, part A).

$100 go through six steps, each a factor, so the last one is always the ETF's own price:
quoted price -> change of contracts -> interest -> fee -> rest -> price against value.
Where prices of single contracts exist (`contracts` = "prices"), the change of contracts is computed from them and the rest shows what is
not explained. Elsewhere (`"fund"`: Brent; WTI and gas after 5 April 2024; USO while it held several months) the change of contracts is what
the NAV leaves after quoted price, interest and fee, so there is no rest."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.oilgas import curve as C

STEPS = ("oil", "contracts_change", "interest", "fee", "rest", "gap")
NAMES = {"oil": "Quoted price of oil or gas", "contracts_change": "Change of contracts", "interest": "Interest on T-bills", "fee": "Fee and costs of the fund", "rest": "Rest", "gap": "ETF price against its value"}  # fmt: skip


def daily(settings: Settings, fund: str, end: pd.Timestamp, quoted: pd.Series | None = None) -> pd.DataFrame:  # fmt: skip
    """One row per usable day: the six steps since the usable day before, as logarithms. Left out: days on which the issuer's NAV is
    wrong, days without a quoted price, and 20 April 2020, when the quoted price of oil was below zero. `quoted`: quoted prices from
    elsewhere than the store (`esw.oilgas.now`)."""
    root = C.ROOT[fund]
    nav = C.navs(settings, end)[fund].dropna()
    nav = nav[~nav.index.isin(C.faulty_nav_days(settings, end))]
    px = C.prices(settings, end)[fund].dropna()
    q = (C.series(settings, [C.FRONT[root]])[C.FRONT[root]] if quoted is None else quoted).dropna()
    q = q[q > 0]
    days = nav.index.intersection(px.index).intersection(q.index)
    nav, px, q = nav.reindex(days), px.reindex(days), q.reindex(days)
    k = C.carry(settings, C.series(settings, ["ust3m"])["ust3m"], days, fund)
    out = pd.DataFrame({"oil": np.log(q).diff(), "interest": np.log1p(k["interest"]), "fee": np.log1p(k["fee"]), "gap": np.log(px / nav).diff()}, index=days)  # fmt: skip
    own = (
        np.log(nav).diff() - out["interest"] - out["fee"]
    )  # what the fund's contracts earned, read from the NAV
    out["contracts"] = "fund"
    model = pd.Series(np.nan, days)
    if root in C.EIA:
        # the agency's prices on every day of its own calendar, so that a missing day of the other sources does not break the path
        s = C.series(settings, list(C.EIA[root])).dropna()
        s = s.loc[(s > 0).all(axis=1)].loc[: min(end, C.EIA_END)]
        s.columns = ["a", "b"]
        s["a"] = (
            C.series(settings, [C.FRONT[root]])[C.FRONT[root]]
            .reindex(s.index)
            .where(lambda x: x > 0)
            .fillna(s["a"])
        )
        ends = C.expiries(root, settings)
        r = C.futures_return(s["a"], s["b"], C.next_share(fund, s.index, ends), C.last_days(s.index, ends))
        known = r.notna()
        path = np.log1p(r).fillna(0).cumsum()
        gone = (~known).cumsum()
        x, g = path.reindex(days), gone.reindex(days)
        model = x.diff().where(g.eq(g.shift(1)))
    have = model.notna()
    out["contracts_change"] = np.where(have, model, own) - out["oil"]
    out["rest"] = np.where(have, own - model, 0.0)
    out.loc[have, "contracts"] = "prices"
    out["price"], out["nav"], out["quoted"] = px, nav, q
    return out


def split(d: pd.DataFrame, start, end, money: float = 100.0) -> pd.DataFrame:
    """The way of `money` from one day to the other. Both days must be in the table."""
    a, b = pd.Timestamp(start), pd.Timestamp(end)
    for x in (a, b):
        if x not in d.index:
            raise KeyError(f"no usable prices on {x.date()}")
    if a >= b:
        raise ValueError("the first day must be before the last one")
    w = d.loc[a:b].iloc[1:]
    rows, now = [], money
    for s in STEPS:
        new = now * float(np.exp(w[s].sum()))
        rows.append(
            {"step": s, "name": NAMES[s], "money": new - now, "after": new, "pct": 100 * np.expm1(w[s].sum())}
        )
        now = new
    t = pd.DataFrame(rows)
    t.attrs = {
        "price_change": 100 * (d.at[b, "price"] / d.at[a, "price"] - 1),
        "from_prices": float(w["contracts"].eq("prices").mean()),
    }
    return t


def printed(t: pd.DataFrame, digits: int = 1) -> tuple[dict[str, float], float]:
    """The steps in rounded dollars so that they add up to the rounded end. What is over goes to the step that was rounded
    most, never to the quoted price, which is also shown by itself."""
    end = round(float(t["after"].iloc[-1]) - 100, digits)
    v = {s: round(float(m), digits) for s, m in zip(t["step"], t["money"], strict=True)}
    exact, unit = dict(zip(t["step"], t["money"], strict=True)), 10.0**-digits
    while abs(rest := round(end - sum(v.values()), digits)) >= unit / 2:
        up = 1 if rest > 0 else -1
        k = max(
            (k for k in v if k != "oil" and (k != "rest" or exact["rest"])),
            key=lambda k: (exact[k] - v[k]) * up,
        )
        v[k] = round(v[k] + up * unit, digits)
    return {k: x + 0.0 for k, x in v.items()}, end + 0.0


def table(settings: Settings, end: pd.Timestamp) -> pd.DataFrame:
    out = []
    for f in C.ROOT:
        x = daily(settings, f, end)
        out.append(x.rename_axis("date").reset_index().assign(fund=f))
    return pd.concat(out, ignore_index=True)


def main() -> None:
    s = get_settings()
    p = s.path("derived") / "oilgas" / "split_daily.parquet"
    p.parent.mkdir(parents=True, exist_ok=True)
    t = table(s, C.LAST_DAY)
    t.to_parquet(p, index=False)
    print(p, len(t))


if __name__ == "__main__":
    main()
