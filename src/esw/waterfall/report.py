"""P13 T13.4-T13.6: "why did India move differently?" -> `reports/pricing/waterfall_report.md`.

Development period only (India to 2023). Written for a reader who sells or buys ETFs, not for a quant.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.plotting import DOWN, INK, MUTED, NEUTRAL, SERIES, UP, pyplot, save
from esw.pricing.panel import _cur
from esw.reporting.wording import DISCLAIMER
from esw.waterfall.core import attribute

NEED = ["close", "nav", "g_usd", "fx", "duty_total_pct", "parity_inr", "domestic_spot_inr"]
# (fund, from, to, title, what happened)
WINDOWS = [
    ("GOLDBEES", "2012-12-31", "2013-12-31", "2013: the world sold gold, India hardly noticed",
     "The rupee fell, import duty went up three times and import limits made gold scarce in India."),
    ("GOLDBEES", "2013-05-31", "2013-08-28", "Summer 2013: a flat world price and a jump in India",
     "The rupee lost about a seventh of its value in three months, and duty rose from 6% to 10%."),
    ("GOLDBEES", "2013-12-31", "2014-12-31", "2014: a flat world price and a fall in India",
     "The scarcity of 2013 ended: import limits were eased and the Indian premium disappeared."),
    ("GOLDBEES", "2017-12-29", "2018-12-31", "2018: the rupee made the difference",
     "World gold ended the year almost unchanged. The weaker rupee alone lifted the Indian price."),
    ("GOLDBEES", "2021-01-29", "2021-02-05", "February 2021: duty cut",
     "The Budget cut the total duty from 12.5% to 10.75%."),
    ("GOLDBEES", "2022-06-29", "2022-07-15", "July 2022: duty rise",
     "Duty rose from 10.75% to 15% overnight and cushioned a sharp fall in the world price."),
    ("SILVERBEES", "2022-03-08", "2022-09-01", "Silver, March to September 2022",
     "World silver fell by almost a third. The weaker rupee took off part of the loss."),
    ("SILVERBEES", "2023-01-31", "2023-02-10", "Silver, February 2023: duty rise",
     "The Budget raised the silver duty from 10.75% to 15%."),
]  # fmt: skip
PLAIN = [
    ("global_price", "World price in dollars"),
    ("rupee", "Rupee against the dollar"),
    ("duty", "Import duty"),
    ("domestic_premium", "Indian price against import cost"),
    ("etf_vs_local", "ETF against Indian gold or silver (fund costs, timing, ETF premium)"),
]


def known_facts(w: pd.DataFrame) -> pd.DataFrame:
    g = w[w["group"].eq("IN_GOLD")].drop_duplicates("date").set_index("date").sort_index()
    g = g["wf_parity_to_spot"]
    s13 = g["2013-09-01":"2013-12-31"]
    calm = g["2017-01-01":"2019-12-31"]
    rows = [
        (
            "Indian gold above import cost, Sep to Dec 2013 (import curbs), bps, median",
            s13.median(),
            300,
            None,
        ),
        ("The same, highest 5-day median", s13.rolling(5).median().max(), 800, None),
        (
            "Indian gold against import cost, 2017 to 2019 (open imports), bps, median",
            calm.median(),
            -100,
            100,
        ),
    ]
    out = pd.DataFrame(rows, columns=["check", "actual", "low", "high"])
    out["ok"] = out["actual"].ge(out["low"]) & out["actual"].le(out["high"].fillna(1e9))
    return out


def explain(d: pd.DataFrame, t0, t1) -> dict:
    """`attribute` between the last complete days on or before t0 and t1, with the fund links joined."""
    ok = d.dropna(subset=NEED)["date"]
    a = attribute(d, *(ok[ok <= pd.Timestamp(t)].max() for t in (t0, t1)))
    p = a["parts_log_pct"]
    a["plain"] = {**{k: p[k] for k in ("global_price", "rupee", "duty", "domestic_premium")},
                  "etf_vs_local": p["nav_vs_spot"] + p["etf_premium"]}  # fmt: skip
    return a


def _points(a: dict) -> dict:
    """Links in points of the ETF's simple return: log shares scaled so that they add up to it exactly."""
    total_log = sum(a["plain"].values())
    k = a["etf_change_pct"] / total_log if abs(total_log) > 1e-9 else 1.0
    return {n: v * k for n, v in a["plain"].items()}


def _yearly(d: pd.DataFrame) -> pd.DataFrame:
    ok = d.dropna(subset=NEED)
    ends = ok.groupby(ok["date"].dt.year)["date"].max().tolist()
    rows = []
    for a, b in zip(ends, ends[1:], strict=False):
        r = explain(d, a, b)
        rows.append({"year": b.year, "World price %": r["global_change_pct"], "GOLDBEES %": r["etf_change_pct"],
                     "Difference, points": r["disconnect_pct_points"],
                     **{name.split(" (")[0]: r["plain"][k] for k, name in PLAIN[1:]}})  # fmt: skip
    return pd.DataFrame(rows).set_index("year")


def _bridge(a: dict, title: str, path) -> None:
    plt = pyplot()
    keys = ["global_price", "rupee", "duty", "domestic_premium", "etf_vs_local"]
    names = [
        "World price\n(USD)",
        "Rupee",
        "Import duty",
        "Indian price vs\nimport cost",
        "ETF vs\nIndian gold",
    ]
    v = np.array([a["plain"][k] for k in keys])
    start = np.r_[0, np.cumsum(v)[:-1]]
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    ax.bar(range(5), v, bottom=start, width=0.55, color=[UP if x > 0 else DOWN for x in v])
    ax.bar(5, v.sum(), width=0.55, color=NEUTRAL)
    top = np.maximum(start, start + v)
    for i, (x, t) in enumerate(zip([*v, v.sum()], [*top, max(v.sum(), 0)], strict=True)):
        ax.text(i, t + 0.6, f"{x:+.1f}", ha="center", color=INK)
    ax.axhline(0, color=MUTED, lw=0.8)
    lo, hi = min(0, np.minimum(start, start + v).min()), max(top.max(), 0)
    ax.set_ylim(lo - 1.5, hi + 3.5)
    ax.set_xticks(range(6), [*names, "ETF price"])
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("Contribution, log points (%)")
    ax.set_title(title)
    save(fig, path)


def _grams(w: pd.DataFrame, path) -> pd.DataFrame:
    """ETF price and NAV against Indian gold, funds listed before 2011, 2008 = 100."""
    g = w[w["group"].eq("IN_GOLD") & w["valid"]].copy()
    first = g.groupby("instrument_id")["date"].transform("min")
    g = g[first < "2009-01-01"]
    y = g["date"].dt.year
    for c in ("close", "nav"):
        r = g[c] / g["domestic_spot_inr"]
        base = r.where(y.eq(2008)).groupby(g["instrument_id"]).transform("median")
        g[c + "_idx"] = 100 * r / base
    q = g.groupby(pd.PeriodIndex(g["date"], freq="Q"))[["close_idx", "nav_idx"]].median()["2008":]
    plt = pyplot()
    fig, ax = plt.subplots(figsize=(8.5, 3.4))
    t = q.index.to_timestamp()
    ax.plot(t, q["close_idx"], color=SERIES[0], label="ETF price")
    ax.plot(t, q["nav_idx"], color=SERIES[1], label="NAV")
    ax.set_title("ETF price and NAV measured in Indian gold (2008 = 100)")
    ax.legend(labelcolor=MUTED)
    save(fig, path)
    a = g.groupby(y)[["close_idx", "nav_idx"]].median().loc[2008:].round(1)
    return a.rename(columns={"close_idx": "ETF price in gold", "nav_idx": "NAV in gold"})


def _street(w: pd.DataFrame) -> pd.DataFrame:
    x = w.assign(year=w["date"].dt.year, metal=w["group"].map({"IN_GOLD": "gold", "IN_SILVER": "silver"}))
    x = x[x["spot_source"].ne("ibja")].drop_duplicates(["metal", "date"])
    t = x.groupby(["metal", "year"]).agg(
        days_with_street=("wf_street_vs_mcx", "count"), street_vs_mcx_bps=("wf_street_vs_mcx", "median"),
        typical_size_bps=("wf_street_vs_mcx", lambda s: s.abs().median()),
        future_vs_mcx_bps=("wf_spot_to_future", "median"),
    )  # fmt: skip
    return t[t["days_with_street"].gt(0) | t["future_vs_mcx_bps"].notna()].round(0)


def _street_from_basis(settings: Settings, end: pd.Timestamp) -> pd.DataFrame:
    """Silver before the first silver ETF (2022): the same comparison from the market tables alone."""
    from esw.pricing.layer1 import daily_spot, street_price

    spot = daily_spot(_cur(settings, "in_spot_polls"))
    spot = spot[spot["metal"].eq("silver") & ~spot["stale"] & (spot["date"] <= end)].set_index("date")
    ib = street_price(_cur(settings, "spot_street"), "silver").reindex(spot.index)
    r = (1e4 * (ib / spot["domestic_spot_inr"] - 1)).dropna()
    return r.groupby(r.index.year).agg(days="count", street_vs_mcx_bps="median").round(0)


def _street_error(settings: Settings, end: pd.Timestamp) -> dict[str, float]:
    """Median absolute error (bps) of the street price as a stand-in for MCX, on days with both prices, with the
    level taken from days at least 20 earlier (a long outage)."""
    from esw.pricing.layer1 import daily_spot, street_price

    spot = daily_spot(_cur(settings, "in_spot_polls"))
    spot = spot[~spot["stale"] & (spot["date"] <= end)]
    out = {}
    for m, s in spot.groupby("metal"):
        d = s.set_index("date")["domestic_spot_inr"]
        r = (d / street_price(_cur(settings, "spot_street"), m)).dropna()
        out[m] = float((1e4 * (r.rolling(60, min_periods=20).median().shift(20) / r - 1)).abs().median())
    return out


def waterfall_report(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    out = settings.path("reports") / "pricing"
    end = pd.Timestamp(settings.params_v2.INDIA_DEV_END)
    w = pd.read_parquet(settings.path("derived") / "waterfall" / "waterfall_daily.parquet")
    w = w[w["date"] <= end].copy()
    w["ticker"] = w["instrument_id"].map(_cur(settings, "instrument").set_index("instrument_id")["ticker"])
    facts = known_facts(w)
    facts.to_csv(out / "waterfall_known_facts.csv", index=False)
    fund = {t: w[w["ticker"].eq(t)] for t in ("GOLDBEES", "SILVERBEES")}
    ex = [(x, explain(fund[x[0]], x[1], x[2])) for x in WINDOWS]
    _bridge(ex[0][1], "GOLDBEES in 2013: from the world price to the ETF price", out / "waterfall_2013.png")
    grams = _grams(w, out / "nav_vs_local_gold.png")
    ok = w["wf_null_reason"].eq("")
    cover = w.assign(ok=ok, y=w["date"].dt.year, st=w["spot_source"].eq("ibja")).groupby(["group", "y"])
    cover = cover.agg(fund_days=("ok", "size"), complete=("ok", "mean"), street_price_used=("st", "sum"))
    err = _street_error(settings, end)
    lines = [
        "# Why did Indian gold and silver ETFs move differently from the world price? (P13)",
        "",
        f"*{DISCLAIMER}* Development data only (to 2023). Built by `esw report chain`.",
        "",
        "**The idea.** The price of a gold ETF is a chain. The world price is set in dollars. The rupee turns it into "
        "Indian money. Import duty is added. Then comes what buyers in India pay above or below import cost. At the "
        "end stands the ETF, which follows Indian gold minus the fund's yearly cost. Every link can be measured, and "
        "the links add up exactly to the change in the ETF price.",
        "",
        "![2013](waterfall_2013.png)",
        "",
        "## 1. Eight examples",
        "",
        "Points are shares of the ETF's change. They add up to it.",
        "",
    ]
    for (t, _, _, title, text), a in ex:
        p = _points(a) if abs(a["etf_change_pct"]) >= 3 else a["plain"]
        metal = "gold" if t == "GOLDBEES" else "silver"
        lines += [
            f"### {title}",
            "",
            f"{a['from']:%d %b %Y} to {a['to']:%d %b %Y}. World {metal}: **{a['global_change_pct']:+.1f}%**. "
            f"{t}: **{a['etf_change_pct']:+.1f}%**. {text}",
            "",
            "| Link | Points |",
            "|---|---:|",
            *[f"| {name.replace('gold or silver', metal)} | {p[k]:+.1f} |" for k, name in PLAIN],
            f"| **{t}** | **{sum(p.values()):+.1f}** |",
            "",
        ]
    lines += [
        "## 2. Every year, GOLDBEES",
        "",
        "First three columns: change over the year. The rest: contribution of each link, in log points.",
        "",
        _yearly(fund["GOLDBEES"]).round(1).to_markdown(),
        "",
        "**Reading.** The rupee explains most of the difference in most years. Duty matters only on the days it "
        "changes. The Indian premium is small except when imports are restricted, as in 2013.",
        "",
        "## 3. Why gold ETFs stood 2 to 3% below their NAV in 2015 and 2016",
        "",
        "![NAV and price in Indian gold](nav_vs_local_gold.png)",
        "",
        "A gold ETF starts with a fixed weight of gold and loses its yearly cost, so its value in gold should fall in a "
        "smooth line. The **ETF price** nearly did. The **NAV** did not: it stood far below the line at the end of 2013 and above it in 2015 and 2016. Until March "
        "2026 the NAV was built from the London price, the rupee, duty and an add-on, not from the price of gold in "
        "India. After 2014 Indian gold lost its premium over import cost, but the NAV kept its old level against import "
        "cost. So the ETF looked cheap without being cheap (and dear at the end of 2013, for the opposite reason). The "
        "World Gold Council reported the same weakness, with a record local discount of USD 53 an ounce (about 4%) in "
        "July 2016 ([source](https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-q3-2016/"
        "key-themes)); our series shows up to 3% below import cost in that month. **A discount to NAV was then not a "
        "bargain.** Since April 2026 the NAV uses the Indian exchange price, "
        "which should remove this effect.",
        "",
        grams.to_markdown(),
        "",
        "## 4. Street price, MCX spot and MCX future",
        "",
        "Medians by year. Street = IBJA afternoon rate. `future_vs_mcx_bps` = near MCX future against the MCX spot.",
        "",
        _street(w).reset_index().to_markdown(index=False),
        "",
        "Silver before the first silver ETF, street against MCX spot:",
        "",
        _street_from_basis(settings, end).to_markdown(),
        "",
        "In gold the two spot prices agree closely. In silver the street price stood 1.5 to 2% above MCX until 2017, "
        "so silver levels before and after that must not be mixed. On days when the MCX price was frozen or missing, "
        "the street price, moved to MCX's level, takes its place (D-047). Tested on days with both prices, it is "
        f"typically within {err['gold']:.0f} bps (gold) and {err['silver']:.0f} bps (silver) of the MCX price.",
        "",
        "## 5. Checks and coverage",
        "",
        facts.round(0).to_markdown(index=False),
        "",
        f"The links multiply back to the total within {w.loc[ok, 'wf_residual_bps'].abs().max():.1e} bps on "
        f"{int(ok.sum()):,} complete fund-days ({ok.mean():.0%} of all).",
        "",
        cover.round(2).reset_index().to_markdown(index=False),
        "",
        "Limits: the world price and the rupee are the last values before the Indian day, so a one-day comparison "
        "holds some timing noise. The duty of 2007 to 2012 was a fixed rupee amount per 10 g and is shown as a "
        "percentage of the day's price.",
        "",
    ]
    (out / "waterfall_report.md").write_text("\n".join(lines), encoding="utf-8")
    return facts
