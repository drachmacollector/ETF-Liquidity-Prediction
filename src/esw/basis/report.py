"""P13 T13.2/T13.5: basis report -> `reports/pricing/basis_report.md` (development periods only).

Known-fact ranges are fixed in `KNOWN`; a miss is explained in the report, never tuned away.
"""

from __future__ import annotations

import pandas as pd

from esw.config import Settings, get_settings
from esw.plotting import MUTED, SERIES, pyplot, save
from esw.reporting.wording import DISCLAIMER

NAMES = {
    "mcx_gold": "MCX gold", "mcx_silver": "MCX silver", "comex_gold": "COMEX gold",
    "comex_silver": "COMEX silver", "nymex_wti": "WTI crude", "nymex_natgas": "Natural gas",
}  # fmt: skip


def development(b: pd.DataFrame, settings: Settings) -> pd.DataFrame:
    """Rows inside the development period of each underlying's market."""
    end = pd.Series(pd.Timestamp(settings.params.DEV_END), index=b.index)
    end[b["underlying"].str.startswith("mcx")] = pd.Timestamp(settings.params_v2.INDIA_DEV_END)
    return b[b["date"] <= end]


def known_facts(b: pd.DataFrame) -> pd.DataFrame:
    def x(u, lo, hi):
        return b[b["underlying"].eq(u) & b["date"].between(lo, hi)]

    cg = x("comex_gold", "2005-01-01", "2019-12-31")
    cg_year = (100 * cg["basis_pct"]).groupby(cg["date"].dt.year).median().abs().max()
    mg = x("mcx_gold", "2015-01-01", "2019-12-31")
    h13 = x("mcx_gold", "2013-09-01", "2013-12-31")
    rows = [
        ("WTI term slope, Dec 2008 to Feb 2009 (super-contango), % a year, median",
         x("nymex_wti", "2008-12-01", "2009-02-28")["slope"].median(), 50, None),
        ("WTI term slope, Jan to Mar 2016 (oil glut), % a year, median",
         x("nymex_wti", "2016-01-01", "2016-03-31")["slope"].median(), 20, None),
        ("MCX gold future against local spot, Sep to Dec 2013 (import curbs), %, median",
         h13["basis_pct"].median(), None, -1.0),
        ("COMEX gold front month against London, largest yearly median 2005 to 2019, bps", cg_year, None, 20),
        ("MCX gold term slope minus T-bill, 2015 to 2019, % a year, median (textbook: about 0)",
         (mg["slope"] - mg["r"]).median(), -1.5, 1.5),
    ]  # fmt: skip
    out = pd.DataFrame(rows, columns=["check", "actual", "low", "high"])
    out["ok"] = out["actual"].ge(out["low"].fillna(-1e9)) & out["actual"].le(out["high"].fillna(1e9))
    return out


def yearly(b: pd.DataFrame) -> pd.DataFrame:
    g = b.groupby(["underlying", b["date"].dt.year.rename("year")])
    t = g.agg(
        days=("F1", "count"), basis_pct=("basis_pct", "median"), mispricing_bps=("mispr_med5", "median"),
        term_slope=("slope", "median"), t_bill=("r", "median"), india_only_bps=("gap_in_us_bps", "median"),
    )  # fmt: skip
    t["slope_minus_t_bill"] = t["term_slope"] - t["t_bill"]
    return t.reset_index()


def _figure(b: pd.DataFrame, path) -> None:
    plt = pyplot()
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.4), sharey=True)
    for ax, u in zip(axes, ("mcx_gold", "mcx_silver"), strict=True):
        x = b[b["underlying"].eq(u) & b["date"].ge("2015-05-01")].set_index("date")
        q = x[["slope", "r"]].resample("QE").median()
        ax.plot(q.index, q["slope"], color=SERIES[0], label="Yield built into the futures curve")
        ax.plot(q.index, q["r"], color=SERIES[1], label="91-day T-bill")
        ax.set_title(NAMES[u])
        ax.axhline(0, color=MUTED, lw=0.8)
    axes[0].set_ylabel("% a year, quarterly median")
    axes[1].legend(loc="lower left", fontsize=8, labelcolor=MUTED)
    save(fig, path)


def basis_report(settings: Settings | None = None) -> pd.DataFrame:
    settings = settings or get_settings()
    out = settings.path("reports") / "pricing"
    b = pd.read_parquet(settings.path("derived") / "basis" / "basis_daily.parquet")
    b = development(b, settings)
    facts, y = known_facts(b), yearly(b)
    facts.to_csv(out / "basis_known_facts.csv", index=False)
    _figure(b, out / "basis_slope_vs_tbill.png")
    cover = b.groupby("underlying").agg(
        first=("date", "min"), last=("date", "max"), days=("date", "size"), spot=("S", "count"),
        mispricing=("mispr_bps", "count"), slope=("slope", "count"), z=("mispr_z", "count"),
        futures_below_spot=("backw", lambda s: s.eq(True).mean()),
    )  # fmt: skip
    cover["first"], cover["last"] = cover["first"].dt.date, cover["last"].dt.date
    f = facts.assign(
        expected=[
            f"at least {lo:g}" if pd.isna(hi) else f"at most {hi:g}" if pd.isna(lo) else f"{lo:g} to {hi:g}"
            for lo, hi in zip(facts["low"], facts["high"], strict=True)
        ],
        actual=facts["actual"].round(1),
        result=facts["ok"].map({True: "as expected", False: "**not as expected**, see below"}),
    )[["check", "expected", "actual", "result"]]
    lines = [
        "# Spot and futures: what the basis tells us (P13)",
        "",
        f"*{DISCLAIMER}* Development data only: India to 2023, US to 2019. Built by `esw report chain`.",
        "",
        "**In one paragraph.** A future should cost the metal's price today plus the interest saved until delivery. "
        "Indian gold futures cost clearly less than that, and silver futures more. So the cheapest way to own the metal "
        "differs: for gold it was the future with the cash in T-bills, for silver it was the metal or the ETF.",
        "",
        "![Yield in the futures curve against T-bills](basis_slope_vs_tbill.png)",
        "",
        "## 1. Checks against known facts",
        "",
        f.to_markdown(index=False),
        "",
        "**The miss is a finding, not an error.** The textbook says the Indian gold curve should slope up by the Indian "
        "interest rate. It does not: the gap to T-bills shows in the median of every year since 2014, in prices of two contracts taken at the "
        "same moment, so no spot price or clock is involved. A holder of gold could sell it, buy the future and earn "
        "the interest. Why few do so is not settled by our data: many owners do not trade futures, and the futures "
        "need margin and daily cash. The money side is tested in P14 (T-CARRY).",
        "",
        "## 2. Coverage",
        "",
        cover.round(2).to_markdown(),
        "",
        "Prices of days without trades are not used. COMEX has only the front month in free data, so it has no term "
        "slope, and its spot (London) is set 3.5 to 6.5 hours before the futures close: read it over several days, not "
        "one. WTI and gas spot and futures come from the EIA.",
        "",
        "## 3. By year (medians)",
        "",
    ]
    for u, g in y.groupby("underlying", sort=False):
        g = g.drop(columns=["underlying"]).set_index("year").round(1).dropna(axis=1, how="all")
        lines += [f"### {NAMES[u]}", "", g.to_markdown(), ""]
    lines += [
        "`basis_pct`: future against spot. `mispricing_bps`: future against spot plus interest (5-day median). "
        "`term_slope`: next contract against near contract, % a year. `india_only_bps`: MCX mispricing minus the COMEX one.",
        "",
    ]
    (out / "basis_report.md").write_text("\n".join(lines), encoding="utf-8")
    return facts
