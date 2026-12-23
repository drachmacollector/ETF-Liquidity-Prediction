"""P19 T19.5: `reports/evaluation/lockbox_annex_v2.md`: every pre-registered table of the lockbox runs, and the figures. The
short report beside it (`lockbox_report_v2.md`) is written by hand from these tables."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from esw.evaluation.verdicts import tag_verdict
from esw.plotting import INK, MUTED, NEUTRAL, SERIES, pyplot, save
from esw.reporting.wording import DISCLAIMER, assert_output_ok

TARGETS = {
    "rev": "gap closes by half", "rev_adj": "gap closes by half, without the clock effect", "y": "lasting breakdown starts",
    "lp_rev": "Indian premium over import cost closes", "bas_rev": "futures mispricing closes",
}  # fmt: skip
POOL = {
    "core": "commodity funds",
    "other": "other funds",
    "all": "all funds",
    "metals": "gold and silver",
    "mcx": "MCX",
    "comex": "COMEX",
}
MARKET = {"IN": "India", "US": "US"}


def md(t: pd.DataFrame, digits: int = 2) -> str:
    return t.to_markdown(index=False, floatfmt=f".{digits}f").replace("nan", "")


def cell(x, digits: int = 2) -> str:
    if pd.isna(x["diff"]):
        return ""
    if pd.isna(x["lo"]):
        return f"{x['diff']:+.{digits}f}"
    return f"{x['diff']:+.{digits}f} ({x['lo']:.{digits}f} to {x['hi']:.{digits}f})"


def verdict_table(v: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in v.to_dict("records"):
        bps = "bps" in str(r["what"])
        k = 0 if bps else 2 if "%" in str(r["what"]) else 3
        wide = "" if pd.isna(r["lo_983"]) else f"{r['lo_983']:.{k}f} to {r['hi_983']:.{k}f}"
        rows.append(
            {"test": r["test"], "market": MARKET.get(r["market"], r["market"]), "measured": r["what"],
             "compared with": "" if pd.isna(r["compared_with"]) else r["compared_with"], "cases": int(r["rows"]) if pd.notna(r["rows"]) else 0,
             "events": "" if pd.isna(r["events"]) else f"{r['events']:.0f}", "value": f"{r['value']:.{k}f}",
             "reference": "" if pd.isna(r["reference"]) else f"{r['reference']:.{k}f}", "difference (95% range)": cell(r, k),
             "98.3% range": wide, "pass mark": r["pass_mark"], "met": "yes" if r["holds"] else "no"}
        )  # fmt: skip
    return pd.DataFrame(rows)


def slice_table(s: pd.DataFrame, target: str, horizon: int, simple: str) -> pd.DataFrame:
    x = s[s["target"].eq(target) & s["horizon"].eq(horizon)]
    out = pd.DataFrame(
        {"funds": x["pool"].map(POOL), "part": x["slice"], "rows": x["rows"], "events": x["events"], "happened": x["rate"].map("{:.1%}".format),
         "average forecast": x["average_forecast"].map("{:.1%}".format)}
    )  # fmt: skip
    for m, n in (("roc_auc", "ROC-AUC"), ("pr_auc", "PR-AUC")):
        for k, who in (("final", "card"), (simple, simple)):
            if f"{m}_{k}" in x:
                out[f"{n} {who}"] = x[f"{m}_{k}"]
    return out


def fig_calibration(runs: dict[str, Path], path: Path) -> None:
    plt = pyplot()
    fig, ax = plt.subplots(1, len(runs) * 2, figsize=(5 * len(runs), 2.9), squeeze=False)
    k = 0
    for m, d in runs.items():
        c = pd.read_csv(d / "calibration.csv")
        for target, pool, name in (
            ("rev", "core", "gap closes, commodity funds"),
            ("y", "all", "breakdown starts"),
        ):
            x = c[c["target"].eq(target) & c["pool"].eq(pool) & c["horizon"].eq(5) & c["kind"].eq("tenth")]
            a, top = ax[0][k], max(x["forecast"].max(), x["happened"].max(), 0.01) * 1.08
            a.plot([0, top], [0, top], color=NEUTRAL, lw=1)
            a.plot(x["forecast"], x["happened"], "o-", color=SERIES[0], ms=4)
            a.set(
                title=f"{MARKET[m]}: {name}",
                xlabel="forecast",
                ylabel="happened",
                xlim=(0, top),
                ylim=(0, top),
            )
            for z in (a.xaxis, a.yaxis):
                z.set_major_formatter(
                    plt.matplotlib.ticker.PercentFormatter(1, decimals=0 if top > 0.1 else 1)
                )
            k += 1
    save(fig, path)


def fig_warnings(runs: dict[str, Path], path: Path) -> None:
    plt = pyplot()
    fig, ax = plt.subplots(1, len(runs), figsize=(4.6 * len(runs), 2.9), squeeze=False)
    names = {"final": "points card", "B2": "table by size and age (B2)", "B3": "small model (B3)"}
    for a, (m, d) in zip(ax[0], runs.items(), strict=True):
        b = pd.read_csv(d / "budget_curve.csv")
        for (n, x), color in zip(b.groupby("method", sort=False), SERIES, strict=False):
            a.plot(
                x["alert_days_per_quarter"], x["share_warned"], "o-", ms=4, color=color, label=names.get(n, n)
            )
        a.set(
            title=f"{MARKET[m]}: breakdowns warned",
            xlabel="alert days per fund and quarter",
            ylabel="share warned",
            ylim=(0, 1),
        )
        a.yaxis.set_major_formatter(plt.matplotlib.ticker.PercentFormatter(1))
        a.legend(fontsize=7)
    save(fig, path)


def fig_gold(run: Path, path: Path, since: str) -> None:
    plt, g = pyplot(), pd.read_csv(run / "gold_months.csv")
    x = pd.PeriodIndex(g["month"], freq="M").to_timestamp()
    fig, a = plt.subplots(figsize=(6.4, 3))
    for (col, name), color in zip(
        (("rule: main case", "daily metal-or-future rule, against metal"), ("future against GOLDBEES price", "always the future, against GOLDBEES"),
         ("rule: always futures", "always the future, against metal")), SERIES, strict=True,
    ):  # fmt: skip
        a.plot(x, 100 * g[col].fillna(0).cumsum(), color=color, label=name)
    a.axhline(0, color=INK, lw=0.8)
    a.set(title=f"Gold: gain since {since}, after costs, before tax", ylabel="% of the money")
    a.tick_params(axis="x", colors=MUTED)
    a.legend(fontsize=7)
    save(fig, path)


def write(runs: dict[str, Path], out_dir: Path, since: str) -> Path:
    """`runs`: market -> run folder, US first."""
    fig = out_dir / "figures"
    fig_calibration(runs, fig / "lockbox_calibration.png")
    fig_warnings(runs, fig / "lockbox_warnings.png")
    text = [
        "# Annex: every table of the held-out years",
        "",
        f"*{DISCLAIMER}* Built by `esw report lockbox` from the runs "
        + " and ".join(f"`{d.name}` ({MARKET[m]})" for m, d in runs.items())
        + ". Reading guide and results in plain words: `lockbox_report_v2.md`.",
        "",
        "ROC-AUC: 0.5 = guessing, 1 = perfect order. PR-AUC: compare only with the same question. B1 to B3 are the simple methods of the "
        "pre-registration. `lo`, `hi`: 95% range.",
        "",
        "## 1. Tests",
        "",
    ]
    tags = pd.concat([pd.read_csv(d / "incident_tags.csv") for d in runs.values()], ignore_index=True)
    both, agreement = tag_verdict(tags)  # E4: the incidents of both markets together
    v = pd.concat(
        [*[pd.read_csv(d / "verdicts.csv") for d in runs.values()], pd.DataFrame([both])], ignore_index=True
    )
    v.to_csv(out_dir / "lockbox_verdicts.csv", index=False, float_format="%.6g")
    text += [
        verdict_table(v).to_markdown(index=False, disable_numparse=True),
        "",
        "![Forecast against what happened](figures/lockbox_calibration.png)",
        "",
    ]
    text += ["![Breakdowns warned](figures/lockbox_warnings.png)", ""]
    if "IN" in runs and (runs["IN"] / "added_rules.csv").exists():
        text += [
            "## 1b. The two added rules, judged on part 2 alone (D-065)",
            "",
            md(pd.read_csv(runs["IN"] / "added_rules.csv")),
            "",
        ]
    n = 2
    if "IN" in runs:
        d = runs["IN"]
        fig_gold(d, fig / "lockbox_gold.png", since)
        t = pd.read_csv(d / "trades.csv").dropna(subset=["net"])
        cols = [
            "order",
            "test",
            "case",
            "trades",
            "before_costs",
            "cost",
            "net",
            "lo",
            "hi",
            "won",
            "worst_fall",
        ]
        p = pd.read_csv(d / "trades_p16.csv")
        p = p[p["part"].eq("all") & p["trades"].gt(0)]
        keep = [
            "family",
            "size",
            "hold_max",
            "exit_exec_lag",
            "rule",
            "trades",
            "gross_bps",
            "cost_bps",
            "net_bps",
            "low",
            "high",
            "net_2x_bps",
        ]
        text += [
            f"## {n}. Gold through the future (% a year)", "", "![Gold](figures/lockbox_gold.png)", "", md(pd.read_csv(d / "money.csv")), "",
            "Contract by contract (shares of the money):", "", md(pd.read_csv(d / "carry_periods.csv"), 4), "",
            "After tax (illustration):", "", md(pd.read_csv(d / "tax.csv")), "",
            f"## {n + 1}. Trades on dear and cheap ETFs (bps a trade)", "", md(t[cols], 1), "",
            "On the terms of P16 (1 kg contract, no interest). `exit_exec_lag` 0 = exit as first planned:", "", md(p[keep], 1), "",
            f"## {n + 2}. Buyers (reported, not tested)", "", md(pd.read_csv(d / "buyers.csv"), 1), "",
        ]  # fmt: skip
        n += 3
    for m, d in runs.items():
        s, simple = pd.read_csv(d / "slices.csv"), {"IN": "B3", "US": "B2"}[m]
        text += [f"## {n}. Forecasts, {MARKET[m]}", ""]
        for target in s["target"].unique():
            ref = simple if target == "y" else "B2" if target.startswith("rev") else "B3"
            for h in (5, 3, 1):
                x = slice_table(s, target, h, ref)
                x = x if h == 5 else x[x["part"].eq("all")]
                text += [f"**{TARGETS[target]}, {h} day{'s' if h > 1 else ''}**", "", md(x, 3), ""]
        c = pd.read_csv(d / "calibration.csv")
        c = c[c["kind"].eq("band")]
        c = c.assign(pool=c["pool"].map(POOL))[["pool", "horizon", "part", "rows", "forecast", "happened"]]
        w = pd.read_csv(d / "warnings.csv")
        text += [
            "**When the card said ..., how often did the gap close?**",
            "",
            md(c),
            "",
            "**Warnings at the frozen levels**",
            "",
            md(w, 3),
            "",
        ]
        text += ["**Other measures of the card**", "", md(pd.read_csv(d / "quality.csv"), 3), ""]
        text += ["**Change of the gap (H-DPREM and beside it)**: `diff` = how much smaller the error is than that of the simple method", "", md(pd.read_csv(d / "changes.csv").drop(columns=["events", "lo_983", "hi_983"]), 3), ""]  # fmt: skip
        text += ["**Breakdown, or new units stopped**", "", md(pd.read_csv(d / "with_stops.csv"), 4), ""]
        if (d / "label_versions.csv").exists():
            text += ["**27 versions of the breakdown label (5 days, refitted)**", "", md(pd.read_csv(d / "label_versions.csv").drop(columns=["lo_983", "hi_983"], errors="ignore"), 4), ""]  # fmt: skip
        n += 1
    text += [
        f"## {n}. Cause tags against the incident list",
        "",
        md(tags.replace(np.nan, "")),
        "",
        md(agreement),
        "",
    ]
    out = out_dir / "lockbox_annex_v2.md"
    body = "\n".join(text)
    assert_output_ok(body)
    out.write_text(body, encoding="utf-8", newline="\n")
    return out
