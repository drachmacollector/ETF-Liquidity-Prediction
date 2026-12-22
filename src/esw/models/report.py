"""P17 T17.4: `reports/models/model_dev_report_v2.md` from the tables of a run of `esw models dev`."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import esw.features.build  # noqa: F401  (registers the signals)
from esw.config import Settings
from esw.evaluation.report_v2 import NAMES, POOLS
from esw.features.registry import REGISTRY
from esw.models.inputs import EXTRA, SIGNED
from esw.reporting.wording import DISCLAIMER, assert_output_ok

PERIOD = {"tuning": "tuning years", "confirmation": "confirmation years", "all": "all"}
BANDS = [0, 0.3, 0.5, 0.7, 1.0001]


FRIENDLY = {
    "s_lp_z": "Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing",
    "f4_edge_spread21_z": "trading cost of the fund against its own past",
    "f12_gvz_z": "expected swings of the gold price (option market) against the past",
    "f8_us_credit_chg20": "change of US credit stress over 20 days",
    "f8_global_vix_z": "expected swings of US shares (VIX) against the past",
    "s_ret_px5": "price move of the fund over 5 days, in the direction of the gap",
}


def meaning(signal: str) -> str:
    if signal in FRIENDLY:
        return FRIENDLY[signal]
    if signal in EXTRA:
        return EXTRA[signal]
    if signal.startswith("s_"):
        full = next((k for k in SIGNED if k.split("_", 1)[1] == signal[2:]), None)
        return f"{REGISTRY[full].description} (in the direction of the gap)" if full else signal
    return REGISTRY[signal].description if signal in REGISTRY else signal


def _who(x: pd.DataFrame) -> pd.Series:
    return x["market"].map({"IN": "India", "US": "US"}) + ", " + x["pool"].map(POOLS)


def _cell(r, digits: int = 3) -> str:
    if not np.isfinite(r["diff"]):
        return "-"
    return f"{r['diff']:+.{digits}f} ({r['low']:+.{digits}f} to {r['high']:+.{digits}f})"


def against_table(a: pd.DataFrame, metric: str) -> pd.DataFrame:
    x = a[a["metric"].eq(metric)].copy()
    x["cell"] = x.apply(_cell, axis=1)
    key = ["target", "market", "pool", "horizon", "simple"]
    w = x.pivot(index=key, columns="period", values="cell").reset_index()
    al = x[x["period"].eq("all")].set_index(key)
    w = w.join(al[["rows", "rate", "reference", "value"]], on=key)
    order = {k: i for i, k in enumerate(NAMES)}
    w = w.sort_values(
        ["target", "market", "pool", "horizon"], key=lambda c: c.map(order) if c.name == "target" else c
    )
    w["who"], w["target"] = _who(w), w["target"].map(NAMES)
    w["rate"] = w["rate"].map("{:.1%}".format)
    return w[["target", "who", "horizon", "rows", "rate", "simple", "reference", "value", "tuning", "confirmation", "all"]]  # fmt: skip


def band_table(o: pd.DataFrame) -> pd.DataFrame:
    o = o.assign(
        band=pd.cut(
            o["p_final"], BANDS, right=False, labels=["below 30%", "30 to 50%", "50 to 70%", "70% or more"]
        )
    )
    rows = []
    for b, x in o.groupby("band", observed=True):
        r = {
            "forecast": b,
            "cases": len(x),
            "average forecast": f"{x['p_final'].mean():.0%}",
            "closed": f"{x['y'].mean():.0%}",
        }
        for p in ("tuning", "confirmation"):
            y = x.loc[x["role"].eq(p), "y"]
            r[f"closed, {PERIOD[p]}"] = f"{y.mean():.0%} of {len(y)}" if len(y) else "-"
        rows.append(r)
    return pd.DataFrame(rows)


def _md(x: pd.DataFrame, digits: int = 3) -> str:
    return x.round(digits).to_markdown(index=False)


def trial_counts(path: Path) -> pd.DataFrame:
    t = pd.read_csv(path)
    t["family"] = t["target"].str.replace(r"_h\d$", "", regex=True)
    n = t.drop_duplicates(["trial", "what_changed", "family", "market", "pool"])
    return n.groupby(["family", "market", "pool"]).size().rename("configurations tried").reset_index()


def _pick(a: pd.DataFrame, **w) -> pd.Series:
    for k, v in w.items():
        a = a[a[k].eq(v)]
    return a.iloc[0]


def _example(e: pd.DataFrame) -> str:
    out = []
    for case, x in e.groupby("case", sort=False):
        r = x.iloc[0]
        side = "above" if r["gap_bps"] > 0 else "below"
        t = pd.DataFrame({"signal": x["signal"].map(meaning), "value": x["value"].map("{:.3g}".format), "group": x["bin"],
                          "points": x["points"].map("{:+.0f}".format)})  # fmt: skip
        out.append(
            f"**{r['fund']}, {pd.Timestamp(r['date']):%d %b %Y}, its {case} score in 2021 to 2023.** The price stood "
            f"{abs(r['gap_bps']):.0f} bps {side} its usual level (Rs {abs(r['gap_bps']) * 10:.0f} on Rs 1 lakh).\n\n"
            + t.to_markdown(index=False, disable_numparse=True)
            + f"\n\nTotal {r['total']:+.0f} points = {r['p_h1']:.0%} chance that half the gap closes in 1 day, {r['p_h3']:.0%} "
            f"in 3 days, {r['p_h5']:.0%} in 5 days. What happened: it {'closed' if r['closed_in_5_days'] else 'did not close'} "
            "within 5 days."
        )
    return "\n\n".join(out)


def write_report(settings: Settings, run_dir: Path, out_dir: Path, run_id: str) -> Path:
    T = {p.stem: pd.read_csv(p) for p in run_dir.glob("*.csv")}
    core = pd.read_parquet(run_dir / "oof" / "rev_h5_IN_core.parquet")
    a, ch, al = T["against"], T["change_against"], T["alerts"]
    main = {
        p: _pick(a, target="rev", market="IN", pool="core", horizon=5, metric="pr_auc", period=p)
        for p in PERIOD
    }
    sig = T["cards"][
        T["cards"]["target"].eq("rev") & T["cards"]["market"].eq("IN") & T["cards"]["pool"].eq("core")
    ]
    signals = sig[sig["signal"].ne("base level")]
    base = sig[sig["signal"].eq("base level")].set_index("bin")["yes_rate"]
    d5 = {p: _pick(ch, market="IN", pool="core", horizon=5, period=p) for p in PERIOD}
    y5 = {p: _pick(a, target="y", market="IN", horizon=5, metric="pr_auc", period=p) for p in PERIOD}
    lead = _pick(al, market="IN", horizon=5, model="final", level="HIGH", period="all")["median_lead"]
    gs = _pick(T["against_core"], market="IN", horizon=5, metric="pr_auc", period="confirmation")
    wa = T["warned_against"]
    wa = wa[wa["market"].eq("IN") & wa["horizon"].eq(5)]
    n = trial_counts(out_dir / "trials_forecasts.csv")
    band = band_table(core)
    top, low = band.iloc[-1], band.iloc[0]
    st = T["stability"]
    s5 = st[st["target"].eq("rev") & st["market"].eq("IN") & st["pool"].eq("core") & st["horizon"].eq(5)]
    ok = s5["roc_auc"].notna()
    lo_y, hi_y = s5.loc[s5["rows"].ge(30), "rate"].agg(["min", "max"])
    in_year = [np.average(s5.loc[ok, c], weights=s5.loc[ok, "rows"]) for c in ("roc_auc", "roc_auc_simple")]
    text = f"""# Forecast models on the development years (P17)

*{DISCLAIMER}* Development years only: US to 2019, India to 2023. Nothing here has been checked on the held-out years.
Run `{run_id}`, made by `esw models dev`; forecasts for every day in `runs/{run_id}/oof/`.

## 1. In plain words

**How a forecast is made.** For every year the model learned from earlier years only, then forecast that year. The settings
were chosen on the *tuning years* (India 2014 to 2020, US 2010 to 2016). The *confirmation years* (India 2021 to 2023, US
2017 to 2019) did not decide any choice, though their results were
visible while we worked. They are the more honest figure, but they hold few cases.

**Will the gap close? Indian gold and silver ETFs.** On an unusual day, the model says how likely it is that half of the gap
is gone within 1, 3 or 5 days. When it said {top["forecast"]}, the gap closed in {top["closed"]} of {top["cases"]} cases; when
it said {low["forecast"]}, in {low["closed"]} of {low["cases"]}.

{_md(band)}

**Is that better than the simple method?** Score used: PR-AUC, where 1.0 is perfect and {main["all"]["rate"]:.2f} is guessing.
Simple method {main["all"]["reference"]:.3f}, model {main["all"]["value"]:.3f}. The gain is {_cell(main["tuning"])} in the
tuning years and {_cell(main["confirmation"])} in the confirmation years; the brackets hold the 95% range. {_verdict(main)}

**What drives it.** How stubborn the gap is. A gap that appeared today in a fund whose premium usually swings back and forth
closes quickly. A gap that has been there for days, while most other gold funds show the same gap, stays.

**By how much will the premium move?** The model gives a middle value and a range. Its error is {d5["all"]["diff"]:.0%} smaller
than that of the best simple method (tuning {d5["tuning"]["diff"]:.0%}, confirmation {d5["confirmation"]["diff"]:.0%},
range {d5["confirmation"]["low"]:.0%} to {d5["confirmation"]["high"]:.0%}).

**Is a lasting breakdown coming? India.** Two alert levels: HIGH may fire on at most one day per fund and quarter, WATCH on
one day a month. Breakdowns warned within the 5 days before they started, model against the simple method B3:

{_md(_warned(wa))}

At HIGH the typical warning came {lead:.0f} days ahead. PR-AUC gain: tuning {_cell(y5["tuning"])}, confirmation
{_cell(y5["confirmation"])}. {_verdict(y5)}
For gold and silver funds alone the confirmation years went {"against" if gs["diff"] < 0 else "for"} the model: PR-AUC
{_cell(gs)} on {gs["events"]:.0f} warning days of a few breakdowns. (The table applies the alert limits within each period.)

**What it cannot tell**
- Whether a trade earns money. A gap can close because the NAV moves, and that pays nobody. Closing is not earning (F16).
- Anything useful for US commodity funds over 3 to 5 days: nearly every gap closes, so there is nothing to tell apart.
- Which of two gaps in the same calm or the same stressed market will close first, at least not well. Most of the gain comes
  from telling calm times from stressed ones: from year to year the share of gaps that close swings from {lo_y:.0%} to
  {hi_y:.0%}. Inside a single year the ranking score (ROC-AUC, 0.5 = guessing) averages only {in_year[0]:.2f}, against
  {in_year[1]:.2f} for the simple method.

**Many attempts.** We tried {int(n["configurations tried"].sum())} configurations (list: `trials_forecasts.csv`), so the
tuning-year figures are flattering. Read the confirmation years first.

## 2. A scorecard you can fill in by hand

Add the points of the signals. 0 points mean a {base["1 days"]:.0%} / {base["3 days"]:.0%} / {base["5 days"]:.0%} chance (1 / 3 / 5
days); every 20 points double the odds. One card serves all three horizons, so a longer horizon never gets a lower chance.
The two days below are picked by a fixed rule (highest and lowest score of the largest fund), not by how they ended.

{_example(T["examples"])}

**The whole card** (all development years):

{_md(_card_table(signals), 0)}

## 3. Every question against the best simple method

Gain in PR-AUC, 95% range in brackets. `simple`: the method fixed in Part A, section A5. A range above 0 is a clear gain.

{_md(against_table(a, "pr_auc"))}

Gain in ROC-AUC (does not depend on how often gaps close):

{_md(against_table(a, "roc_auc"))}

### Change of the premium in bps, unusual days

`gain`: how much smaller the error (pinball loss) is than that of B-AR.

{_md(_change_table(ch, T["change_scores"]))}

## 4. Warnings of lasting breakdowns

Levels are set on all development forecasts so that the alert limits hold (HIGH one alert day per fund and quarter, WATCH one a
month):

{_md(T["levels"].assign(who=lambda t: _who(t))[["who", "horizon", "WATCH", "HIGH"]], 4)}

{_md(_alert_table(al))}

Indian gold and silver funds alone, gain over B3:

{_md(_core(T["against_core"]))}

## 5. Scorecard or gradient-boosted trees?

The trees replace the scorecard only if they are clearly better on the tuning years, not worse on the confirmation years and
well calibrated. Gain of the trees over the scorecard in PR-AUC:

{_md(_adoption(T["adoption"]))}

## 6. Can the percentages be taken at face value?

`ece`: average distance between forecast and outcome. `slope`: 1 is ideal; below 1 the forecasts are too extreme.

{_md(_calibration(T["scores"]))}

## 7. What each group of signals adds

Loss in ROC-AUC when a group is left out (above 0 = the group helps; signals overlap, so losses are small).

{_md(_ablation(T["ablation"]))}

## 8. Year by year: Indian gold and silver, 5 days

{_md(s5[["year", "rows", "rate", "forecast", "roc_auc", "roc_auc_simple"]], 2)}

Points between the best and the worst group of each signal, by the year the card was made for (a steady card has similar rows):

{_md(_spread(T["spread"]), 0)}

## 9. Attempts per question

{_md(n)}

*{DISCLAIMER}*
"""
    assert_output_ok(text)
    out = out_dir / "model_dev_report_v2.md"
    out.write_text(text, encoding="utf-8", newline="\n")
    return out


def _verdict(r: dict) -> str:
    t, c = r["tuning"], r["confirmation"]
    if t["low"] > 0 and c["low"] > 0:
        return "Clear in both periods."
    if t["low"] > 0 and c["diff"] > 0:
        return "Clear in the tuning years; same direction in the confirmation years, but too few cases there to be sure."
    if c["diff"] <= 0:
        return "The confirmation years do not support a gain."
    return "Not clear in either period: the range includes 0."


def _card_table(c: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({"signal": c["signal"].map(meaning), "group": c["bin"], "points": c["points"].round().astype(int),
                         "share of days": c["share_of_days"].map("{:.0%}".format),
                         "closed (average of 1, 3, 5 days)": c["yes_rate"].map("{:.0%}".format)})  # fmt: skip


def _change_table(ch: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    x = ch.copy()
    x["cell"] = x.apply(lambda r: f"{r['diff']:+.0%} ({r['low']:+.0%} to {r['high']:+.0%})", axis=1)
    key = ["market", "pool", "horizon"]
    w = x.pivot(index=key, columns="period", values="cell").reset_index()
    w = w.join(x[x["period"].eq("all")].set_index(key)[["rows", "reference", "value"]], on=key)
    cov = s[s["model"].eq("final") & s["metric"].eq("coverage") & s["period"].eq("all")].set_index(key)[
        "value"
    ]
    w["inside the range (80% wanted)"] = w.set_index(key).index.map(cov.map("{:.0%}".format))
    w["who"] = _who(w)
    cols = [
        "who",
        "horizon",
        "rows",
        "reference",
        "value",
        "tuning",
        "confirmation",
        "all",
        "inside the range (80% wanted)",
    ]
    return w[cols].rename(columns={"reference": "error B-AR", "value": "error model", "all": "gain, all"})


def _alert_table(al: pd.DataFrame) -> pd.DataFrame:
    x = al[
        al["period"].isin(["tuning", "confirmation", "all"]) & al["model"].isin(["final", "B3", "B2"])
    ].copy()
    x["cell"] = x.apply(
        lambda r: (
            f"{r['warned']:.0f} of {r['onsets']:.0f}" + (f", {r['median_lead']:.0f} d" if r["warned"] else "")
        ),
        axis=1,
    )
    x = x[x["period"].eq("all")]
    x["who"] = _who(x)
    w = x.pivot_table(
        index=["who", "horizon", "level"], columns="model", values="cell", aggfunc="first"
    ).reset_index()
    f = x[x["model"].eq("final")].set_index(["who", "horizon", "level"])
    w["model, share (95% range)"] = [
        f"{f.loc[k, 'recall']:.0%} ({f.loc[k, 'low']:.0%} to {f.loc[k, 'high']:.0%})"
        for k in zip(w["who"], w["horizon"], w["level"], strict=True)
    ]
    return w.rename(columns={"final": "model: warned, days ahead"})


def _core(x: pd.DataFrame) -> pd.DataFrame:
    x = x[x["market"].eq("IN")].copy()
    x["cell"] = x.apply(_cell, axis=1)
    x["measure"] = x["metric"].map({"pr_auc": "PR-AUC", "roc_auc": "ROC-AUC"})
    w = x.pivot(index=["measure", "horizon"], columns="period", values="cell").reset_index()
    al = x[x["period"].eq("all")].set_index(["measure", "horizon"])[["reference", "value"]]
    return w.join(al, on=["measure", "horizon"])[["measure", "horizon", "reference", "value", *PERIOD]]


def _warned(x: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {"level": x["level"], "period": x["period"].map(PERIOD), "breakdowns": x["onsets"], "warned by the model": x["warned"],
         "warned by B3": x["warned_simple"],
         "difference (95% range)": x.apply(lambda r: f"{r['diff']:+.0%} ({r['low']:+.0%} to {r['high']:+.0%})", axis=1)}
    ).sort_values(["level", "period"])  # fmt: skip


def _adoption(x: pd.DataFrame) -> pd.DataFrame:
    x = x.copy()
    x["tuning years"] = x.apply(
        lambda r: f"{r['tuning_gain']:+.3f} ({r['low']:+.3f} to {r['high']:+.3f})", axis=1
    )
    x["who"], x["target"] = _who(x), x["target"].map(NAMES)
    x = x.rename(columns={"confirmation_gain": "confirmation years"})
    return x[["target", "who", "horizon", "tuning years", "confirmation years", "slope", "used"]]


def _calibration(s: pd.DataFrame) -> pd.DataFrame:
    x = s[s["model"].eq("final") & s["metric"].isin(["ece", "cal_slope", "brier"])]
    w = x.pivot_table(
        index=["target", "market", "pool", "horizon"], columns=["period", "metric"], values="value"
    )
    out = pd.DataFrame(
        {
            f"{m.removeprefix('cal_')}, {PERIOD[p]}": w[(p, m)]
            for p in PERIOD
            for m in ("ece", "cal_slope")
            if (p, m) in w
        }
    )
    out = out.reset_index()
    out["who"], out["target"] = _who(out), out["target"].map(NAMES)
    return out[["target", "who", "horizon", *[c for c in out if c.startswith(("ece", "slope"))]]]


def _ablation(x: pd.DataFrame) -> pd.DataFrame:
    x = x[x["horizon"].eq(5)]
    w = x.pivot_table(
        index=["target", "market", "pool", "without"], columns="period", values="roc_auc_lost"
    ).reset_index()
    w["who"], w["target"] = _who(w), w["target"].map(NAMES)
    return w[["target", "who", "without", "tuning", "confirmation", "all"]].round(3)


def _spread(x: pd.DataFrame) -> pd.DataFrame:
    x = x[x["target"].eq("rev") & x["market"].eq("IN") & x["pool"].eq("core")]
    w = x.pivot(index="signal", columns="year", values="points").reset_index()
    return w.assign(signal=w["signal"].map(meaning))
