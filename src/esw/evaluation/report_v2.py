"""P16 T16.5: `reports/evaluation/baselines_dev_v2.md` (what matters) and `baselines_dev_v2_all.md` (every target, horizon
and metric) from the tables of a baseline run."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from esw.config import Settings
from esw.evaluation.baselines_run_v2 import HEADLINE_HOLD, HEADLINE_LAG
from esw.reporting.wording import DISCLAIMER, assert_output_ok

NAMES = {
    "rev": "Unusual premium closes by half", "rev_full": "Unusual premium returns to its normal range",
    "rev_adj": "Same, without the clock effect", "y": "Lasting breakdown starts",
    "y_comp": "Breakdown or creation stop", "lp_rev": "Indian premium over import cost closes by half",
    "lp_rev_full": "Indian premium returns to its normal range", "bas_rev": "Futures mispricing closes by half",
    "bas_rev_full": "Futures mispricing returns to its normal range", "dprem": "Change of the premium, all days",
    "dprem_e": "Change of the premium, unusual days", "dlp": "Change of the Indian premium, all days",
    "dlp_e": "Change of the Indian premium, unusual days", "dmispr": "Change of the futures mispricing, all days",
    "dmispr_e": "Change of the futures mispricing, unusual days",
}  # fmt: skip
POOLS = {
    "core": "gold, silver, commodity funds", "other": "all other funds", "all": "all funds", "metals": "gold and silver",
    "mcx": "MCX", "comex": "COMEX", "nymex": "NYMEX (not usable)",
}  # fmt: skip
SIZES = {"small_1L": "Rs 1 lakh", "central_10L": "Rs 10 lakh", "floor": "lowest cost", "any": "any"}


def _range(x: pd.DataFrame, digits: int = 2) -> pd.Series:
    return x.apply(lambda r: f"{r.value:.{digits}f} ({r.low:.{digits}f} to {r.high:.{digits}f})", axis=1)


def classification_table(s: pd.DataFrame, metric: str = "roc_auc", slice_: str = "all") -> pd.DataFrame:
    x = s[s["metric"].eq(metric) & s["slice"].eq(slice_)].copy()
    x["cell"] = _range(x)
    key = ["target", "market", "pool", "horizon", "rows", "events", "rate"]
    w = x.pivot(index=key, columns="model", values="cell").reset_index()
    order = {k: i for i, k in enumerate(NAMES)}
    w = w.sort_values(
        ["target", "market", "pool", "horizon"], key=lambda c: c.map(order) if c.name == "target" else c
    )
    w["target"], w["pool"] = w["target"].map(NAMES), w["pool"].map(POOLS)
    w["rate"] = w["rate"].map("{:.1%}".format)
    w[["rows", "events"]] = w[["rows", "events"]].astype(int)
    return w[
        ["target", "market", "pool", "horizon", "rows", "events", "rate", "B0", "B1", "B2", "B3", "B-RULE"]
    ]


def change_table(s: pd.DataFrame) -> pd.DataFrame:
    x = s[s["target"].str.startswith("d") & s["slice"].eq("all")]
    key = ["target", "market", "pool", "horizon", "rows"]
    ar = x[x["model"].eq("B-AR")]
    k = ar[ar["metric"].eq("skill_vs_B-PERS")].set_index(key)
    out = pd.DataFrame({"skill of B-AR over no change": _range(k)})
    for m in ("coverage", "direction"):
        out[m] = ar[ar["metric"].eq(m)].set_index(key)["value"].map("{:.0%}".format)
    for n in ("B-PERS", "B-AR"):
        y = x[x["model"].eq(n) & x["metric"].eq("pinball")].set_index(key)["value"]
        out[f"error {n} (bps)"] = y.round(2)
    out = out.reset_index()
    out["target"], out["pool"] = out["target"].map(NAMES), out["pool"].map(POOLS)
    return out.astype({"rows": int})


def trade_table(t: pd.DataFrame, **where) -> pd.DataFrame:
    x = t.copy()
    for k, v in where.items():
        x = x[x[k].isin(v) if isinstance(v, (list, tuple)) else x[k].eq(v)]
    x = x[x["trades"] > 0]
    out = pd.DataFrame(
        {
            "market": x["market"], "trade": x["family"].where(x["part"].eq("all"), x["family"] + ": " + x["part"]),
            "order": x["size"].map(SIZES), "held up to": x["hold_max"], "rule": x["rule"], "trades": x["trades"].astype(int),
            "months": x["months"].astype(int), "before costs": x["gross_bps"], "costs": x["cost_bps"], "after costs": x["net_bps"],
            "low": x["low"], "high": x["high"], "won": x["won"].map("{:.0%}".format), "costs doubled": x["net_2x_bps"],
        }
    )  # fmt: skip
    return out.round(1)


MAIN = ["rev", "rev_adj", "y", "lp_rev", "bas_rev"]


def write_report(settings: Settings, run_dir: Path, out_dir: Path) -> Path:
    s, a, t, b = (pd.read_csv(run_dir / f"{k}.csv") for k in ("scores", "alerts", "trades", "best"))
    binary = s[~s["target"].str.startswith("d")]
    main = binary[binary["target"].isin(MAIN) & binary["horizon"].eq(5) & binary["pool"].ne("nymex")]
    changes = s[s["target"].eq("dprem_e") & s["horizon"].eq(5)]
    head = dict(hold_max=HEADLINE_HOLD, exit_exec_lag=HEADLINE_LAG, part="all")
    al = a[a["slice"].eq("all") & a["target"].eq("y") & a["horizon"].eq(5)]
    al = al[["market", "level", "model", "onsets", "warned", "recall", "low", "high", "median_lead"]]
    piv = b.pivot(
        index=["target", "market", "pool", "horizon"], columns="metric", values="best"
    ).reset_index()
    piv = piv.sort_values(["target", "market", "pool", "horizon"]).fillna("")
    piv["pool"] = piv["pool"].map(POOLS)
    lag = t[t["part"].eq("all") & t["hold_max"].eq(HEADLINE_HOLD) & t["family"].eq("ETF against future")]
    lag = lag[lag["rule"].isin(["B-ALWAYS", "B-BIG"])].pivot(
        index=["market", "size", "rule"], columns="exit_exec_lag", values="net_bps"
    )
    lag.columns = [
        "sell at the close that shows the target (planned rule)",
        "sell one close later (proposed rule)",
    ]
    lag = lag.reset_index().replace({"size": SIZES})
    wait = t[t["family"].eq("buyer waits") & t["part"].eq("all") & t["hold_max"].isin([5, HEADLINE_HOLD])]
    md = lambda x, f=".2f": x.to_markdown(index=False, floatfmt=f)  # noqa: E731
    lines = [
        "# Baselines on the development years (P16)",
        "",
        f"*{DISCLAIMER}* Run `{run_dir.name}`. US test years 2010 to 2019, Indian test years 2014 to 2023. Each year is "
        "predicted from earlier years of the same market only. Ranges are 95% intervals that resample whole months. No "
        "held-out row was read. These are the simple methods the models of P17 have to beat. Every target, horizon and "
        "measure: `baselines_dev_v2_all.md`.",
        "",
        "## 1. The simple methods",
        "",
        "| Name | What it does |",
        "|---|---|",
        "| B0 | Always says the average of past years |",
        '| B1 | Looks only at how big today\'s gap is ("alert when the gap is already big") |',
        "| B2 | Table of past results by size of the gap and by how many of the last 5 days were unusual |",
        "| B3 | Small statistical model on 10 signals (4 for metals and futures) |",
        "| B-RULE | Points for four signals, fixed before results were seen (`config/b_rule_annex.md`) |",
        "| B-PERS, B-AR | For changes in bps: no change; or a fixed share of the gap closes |",
        "| B-ALWAYS, B-BIG | Trade every unusual gap; trade gaps of 200 bps or more |",
        "| B-EDGE | Expects a gain from the size of the gap, fitted on past trades; trades if it exceeds the known cost |",
        "",
        f"## 2. Trades, held up to {HEADLINE_HOLD} days",
        "",
        "Basis points per trade, one trade at a time per fund, entry a day later, exit one close after half the gap has "
        "closed. `low` and `high` belong to `after costs`. US costs are the lowest plausible ones.",
        "",
        md(trade_table(t[t["family"].ne("buyer waits")], **head), ".1f"),
        "",
        "Read with care: the 200 bps limit and the 20 days were chosen on these same years (P12, P14), so B-BIG is not "
        "an independent test. B-EDGE and B-RULE are.",
        "",
        "### Indian funds against the future, by metal and side (Rs 1 lakh)",
        "",
        md(trade_table(t[t["part"].ne("all")], market="IN", family="ETF against future", size="small_1L",
                       hold_max=HEADLINE_HOLD, exit_exec_lag=HEADLINE_LAG), ".1f"),
        "",
        "### By longest holding time (Rs 1 lakh)",
        "",
        md(trade_table(t, market="IN", family="ETF against future", size="small_1L", part="all",
                       exit_exec_lag=HEADLINE_LAG), ".1f"),
        "",
        "### What the exit rule changes (D-040)",
        "",
        "Average after costs in bps. The planned rule sells at a close whose NAV is published only that night.",
        "",
        md(lag, ".1f"),
        "",
        "### A buyer who waits when the ETF is dear",
        "",
        "Premium avoided in bps, compared with buying at once; the metal's own move while waiting is not counted.",
        "",
        md(trade_table(wait), ".1f"),
        "",
        "## 3. Yes or no questions, 5 days ahead: how well are the days ranked?",
        "",
        "ROC-AUC: 0.50 is a coin toss, 1.00 is perfect. It does not depend on how common the event is. Below 0.50 means "
        "that the method ranks the wrong way round in new years.",
        "",
        md(classification_table(main)),
        "",
        "Where nearly every case has the same outcome (US funds, futures mispricing) there are only a few exceptions to "
        "rank, so these figures say little.",
        "",
        "## 4. By how much does an unusual gap change in 5 days?",
        "",
        "Skill is the share of the forecast error removed, compared with expecting no change. `coverage` should be 80%.",
        "",
        md(change_table(changes)),
        "",
        "## 5. Warnings of lasting breakdowns (5 days ahead) at the allowed number of alerts",
        "",
        md(al),
        "",
        "Per tier and per horizon: `alerts.csv` in the run folder.",
        "",
    ]  # fmt: skip
    full = [
        "# Baselines on the development years: every target, horizon and measure (P16)",
        "",
        f"*{DISCLAIMER}* Run `{run_dir.name}`. Explanations: `baselines_dev_v2.md`. NYMEX is marked not usable because its "
        "spot prices are published about ten days late: the forecast window is over before the forecast can be made.",
        "",
        "## 1. ROC-AUC (0.50 is a coin toss)",
        "",
        md(classification_table(binary)),
        "",
        "## 2. PR-AUC (compare with `rate`)",
        "",
        md(classification_table(binary, "pr_auc")),
        "",
        "## 3. Changes in bps",
        "",
        md(change_table(s)),
        "",
        "## 4. Best simple method per question",
        "",
        "Fixed in the pre-registration; not chosen again on held-out data.",
        "",
        md(piv),
        "",
    ]
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, x in (("baselines_dev_v2.md", lines), ("baselines_dev_v2_all.md", full)):
        text = "\n".join(x)
        assert_output_ok(text)
        (out_dir / name).write_text(text, encoding="utf-8", newline="\n")
    return out_dir / "baselines_dev_v2.md"
