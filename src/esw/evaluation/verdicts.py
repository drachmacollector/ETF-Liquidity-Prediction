"""P19 T19.2, T19.4: verdicts for every pre-registered test, and the robustness tables of A7, from the stored forecasts and
tables of a lockbox run. Nothing is fitted here except in `variants` (the 27 versions of the breakdown label, refitted with the
frozen settings, as A7 lists them).

Ranges: 95%, 2000 draws of whole calendar months, the same draws for methods that are compared; 98.3% beside it (three main
tests). `holds` says whether the pass mark of A6 is met on these months. For India it is an interim reading: the verdict uses
all held-out months (A3, D-061).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.evaluation import events, metrics, splits, tasks
from esw.evaluation.baselines_run_v2 import QCOLS, score_classifiers
from esw.evaluation.bootstrap import ci, mean_boot, month_counts, ranking_boot
from esw.explain import validate
from esw.models.calibrate import alert_levels
from esw.models.train import ID

WIDE = 1 - 0.05 / 3
KEYS = ["test", "market", "what", "compared_with", "rows", "events", "value", "reference", "diff", "lo", "hi", "lo_983", "hi_983", "pass_mark", "holds"]  # fmt: skip
SIMPLE_BRK = {"IN": "B3", "US": "B2"}  # A6, H-BRK
MIN_TRADES = 20
VARIANT_WORKERS = 5


def oof(run_dir: Path, target: str, h: int, market: str, pool: str) -> pd.DataFrame:
    return pd.read_parquet(run_dir / "oof" / f"{target}_h{h}_{market}_{pool}.parquet")


# ---------------------------------------------------------------- comparisons
def _score(metric: str):
    return metrics.pr_auc if metric == "pr_auc" else metrics.roc_auc


def boot(o: pd.DataFrame, col: str, metric: str, settings: Settings) -> np.ndarray:
    s = settings.params
    return ranking_boot(o["y"], o[col], o["month"], s.BOOT_N, s.SEED)[0 if metric == "pr_auc" else 1]


def against(o: pd.DataFrame, a: str, b: str, metric: str, settings: Settings) -> dict:
    """Forecast `a` minus forecast `b` on the same rows and the same draws."""
    y, f = o["y"].to_numpy(float), _score(metric)
    if not 0 < y.sum() < len(y):
        return {"rows": len(o), "events": int(y.sum()), "value": np.nan, "reference": np.nan, "diff": np.nan}
    v, r = f(y, o[a]), f(y, o[b])
    d = boot(o, a, metric, settings) - boot(o, b, metric, settings)
    return {"rows": len(o), "events": int(y.sum()), "value": v, "reference": r, "diff": v - r} | _ranges(d)


def _ranges(d: np.ndarray) -> dict:
    (lo, hi), (lo3, hi3) = ci(d), ci(d, WIDE)
    return {"lo": lo, "hi": hi, "lo_983": lo3, "hi_983": hi3}


def auc_draws(y: np.ndarray, p: np.ndarray, codes: np.ndarray, counts: np.ndarray) -> np.ndarray:
    """ROC-AUC under given draws of months; months without rows of this group simply add nothing."""
    levels, at = np.unique(p, return_inverse=True)
    k, m = len(levels), counts.shape[1]
    pos = np.bincount(at * m + codes, y, k * m).reshape(k, m)
    neg = np.bincount(at * m + codes, 1 - y, k * m).reshape(k, m)
    tp, fp = counts @ pos.T, counts @ neg.T
    below = np.cumsum(fp, 1) - fp / 2
    with np.errstate(divide="ignore", invalid="ignore"):
        return (tp * below).sum(1) / (tp.sum(1) * fp.sum(1))


def where(core: pd.DataFrame, other: pd.DataFrame, col: str, settings: Settings) -> dict:
    """H-WHERE: ROC-AUC in gold and silver funds minus that in all other Indian funds, same draws of months for both."""
    s = settings.params
    both = pd.concat([core.assign(g=0), other.assign(g=1)], ignore_index=True)
    counts, codes = month_counts(both["month"], s.BOOT_N, s.SEED)
    val, draws = [], []
    for g in (0, 1):
        on = both["g"].eq(g).to_numpy()
        y, p = both["y"].to_numpy(float)[on], both[col].to_numpy(float)[on]
        val.append(metrics.roc_auc(y, p))
        draws.append(auc_draws(y, p, codes[on], counts))
    return {"rows": len(both), "events": int(both["y"].sum()), "value": val[0], "reference": val[1], "diff": val[0] - val[1]} | _ranges(draws[0] - draws[1])  # fmt: skip


def pinball(o: pd.DataFrame, a: str, b: str, settings: Settings) -> dict:
    s, y = settings.params, o["d"].to_numpy(float)
    loss = np.column_stack(
        [metrics.pinball_rows(y, o[[f"{q}_{n}" for q in QCOLS]].to_numpy(float)) for n in (a, b)]
    )
    r = mean_boot(loss, o["month"], s.BOOT_N, s.SEED)
    m = loss.mean(0)
    return {"rows": len(o), "events": len(o), "value": m[0], "reference": m[1], "diff": 1 - m[0] / m[1]} | _ranges(1 - r[:, 0] / r[:, 1])  # fmt: skip


# ---------------------------------------------------------------- warnings
def simple_levels(market: str, settings: Settings) -> dict:
    """Alert levels of the simple method, set on its development forecasts by the same alert limits as those of the card."""
    from esw.evaluation.lockbox import MODELS_RUN

    o = pd.read_parquet(settings.path("runs") / MODELS_RUN / "oof" / f"y_h5_{market}_all.parquet")
    return alert_levels(o, o[f"p_{SIMPLE_BRK[market]}"], settings)


def warnings(o: pd.DataFrame, market: str, h: int, settings: Settings) -> pd.DataFrame:
    """At the frozen levels: breakdowns warned, how early, alert days, how often one followed."""
    v2, rows, simple = settings.params_v2, [], SIMPLE_BRK[market]
    levels = {"final": {"HIGH": v2.THR_HIGH[market][h], "WATCH": v2.THR_WATCH[market][h]}}
    if h == 5:
        levels[simple] = simple_levels(market, settings)
    for name, thr in levels.items():
        p = o[f"p_{name}"].to_numpy(float)
        for level, per in (("HIGH", "quarter"), ("WATCH", "month")):
            t = events.onset_table(o, p, thr[level])
            on = p >= thr[level]
            lo = hi = np.nan
            if len(t):
                lo, hi = ci(
                    mean_boot(
                        t["warned"].to_numpy(float), t["month"], settings.params.BOOT_N, settings.params.SEED
                    )[:, 0]
                )
            rows.append(
                {"market": market, "horizon": h, "method": name, "level": level, "threshold": thr[level], "breakdowns": len(t),
                 "warned": int(t["warned"].sum()), "share_warned": t["warned"].mean() if len(t) else np.nan, "lo": lo, "hi": hi,
                 "days_ahead": t.loc[t["warned"], "lead"].median() if len(t) else np.nan, "alert_days": int(on.sum()),
                 f"alert_days_per_{per}": events.alert_days_per_unit(o, p, thr[level], per), "false_alert_chains_per_period": events.false_alert_rate(o, p, thr[level], per), "followed": o["y"][on].mean() if on.any() else np.nan,
                 "all_days": o["y"].mean()}
            )  # fmt: skip
    return pd.DataFrame(rows)


def budget_curve(o: pd.DataFrame, market: str, h: int = 5) -> pd.DataFrame:
    """Share of breakdowns warned for several alert limits, set on these very months: description only."""
    rows = []
    for n in ("final", "B2", "B3"):
        p = o[f"p_{n}"].to_numpy(float)
        for days in (0.25, 0.5, 1, 2, 3, 6):
            thr = events.threshold_for_budget(o, p, days, "quarter")
            t = events.onset_table(o, p, thr)
            if len(t):
                rows.append({"market": market, "method": n, "alert_days_per_quarter": days, "breakdowns": len(t), "share_warned": t["warned"].mean()})  # fmt: skip
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- verdicts
def _row(test, market, what, ref, r, mark, holds) -> dict:
    return {
        "test": test,
        "market": market,
        "what": what,
        "compared_with": ref,
        **r,
        "pass_mark": mark,
        "holds": bool(holds),
    }


def forecast_verdicts(market: str, settings: Settings, run_dir: Path) -> list[dict]:
    out, above = [], "lower end above 0"
    if market == "IN":
        core, other = (oof(run_dir, "rev", 5, "IN", p) for p in ("core", "other"))
        r = against(core, "p_final", "p_B2", "pr_auc", settings)
        out.append(
            _row(
                "H-REV",
                "IN",
                "PR-AUC, gap closes in 5 days, gold and silver",
                "B2",
                r,
                above,
                r.get("lo", -1) > 0,
            )
        )
        r = pinball(oof(run_dir, "dprem_e", 5, "IN", "core"), "final", "B-AR", settings)
        out.append(
            _row("H-DPREM", "IN", "size of the error of the forecast change", "B-AR", r, above, r["lo"] > 0)
        )
        r = where(core, other, "p_final", settings)
        out.append(
            _row(
                "H-WHERE", "IN", "ROC-AUC, gap closes in 5 days", "other Indian funds", r, above, r["lo"] > 0
            )
        )
        lp = oof(run_dir, "lp_rev", 5, "IN", "metals")
        v = metrics.roc_auc(lp["y"], lp["p_final"])
        b = _ranges(boot(lp, "p_final", "roc_auc", settings) - 0.5)
        r = {"rows": len(lp), "events": int(lp["y"].sum()), "value": v, "reference": 0.5, "diff": v - 0.5} | b
        out.append(
            _row(
                "H-L1",
                "IN",
                "ROC-AUC, Indian premium over import cost closes in 5 days",
                "guessing (0.5)",
                r,
                above,
                r["lo"] > 0,
            )
        )
    simple = SIMPLE_BRK[market]
    r = against(oof(run_dir, "y", 5, market, "all"), "p_final", f"p_{simple}", "pr_auc", settings)
    out.append(
        _row(
            "H-BRK",
            market,
            "PR-AUC, lasting breakdown starts in 5 days",
            simple,
            r,
            above,
            r.get("lo", -1) > 0,
        )
    )
    pool = {"IN": "mcx", "US": "comex"}[market]
    r = against(oof(run_dir, "bas_rev", 1, market, pool), "p_final", "p_B0", "roc_auc", settings)
    ok = r.get("lo", -1) > 0 and r["value"] > 0.5
    out.append(_row("H-BASIS", market, f"ROC-AUC, futures mispricing closes in 1 day, {pool}", "B0", r, "lower end above 0, and above 0.50", ok))  # fmt: skip
    return out


def money_verdicts(run_dir: Path) -> list[dict]:
    m, t = pd.read_csv(run_dir / "money.csv"), pd.read_csv(run_dir / "trades.csv")
    out = []

    def line(x, value, n):
        return {
            "rows": n,
            "value": x[value],
            "diff": x[value],
            **{k: x[k] for k in ("lo", "hi", "lo_983", "hi_983")},
        }

    x = m[m["test"].eq("H-CARRY") & m["case"].eq("main measure")].iloc[0]
    price = m[m["case"].eq("GOLDBEES price")].iloc[0]["pct_a_year"]
    r = line(x, "pct_a_year", x["n"]) | {"reference": price}
    out.append(_row("H-CARRY", "IN", "future with T-bills against a gold ETF, % a year", "reference: gain against GOLDBEES in prices",
                    r, "lower end above 0 and gain in prices above 0", x["lo"] > 0 and price > 0))  # fmt: skip
    x = m[m["test"].eq("H-FUND") & m["case"].eq("main case")].iloc[0]
    out.append(_row("H-FUND", "IN", "metal-or-future rule, % a year", "holding metal", line(x, "pct_a_year", x["n"]), "lower end above 0", x["lo"] > 0))  # fmt: skip
    t = t[t["order"].eq("Rs 1 lakh")]
    for test, case, mark in (
        ("H-TRADE", "main rule", "lower end above 0, at least 20 trades"),
        ("H-SIMPLE", "every gap of 2%, both sides", "lower end above 0"),
        ("H-SELECT", "main rule minus every gap", "lower end above 0"),
    ):
        x = t[t["test"].eq(test) & t["case"].eq(case)]
        if x.empty or pd.isna(x.iloc[0].get("net")):
            out.append(_row(test, "IN", "bps a trade after costs, Rs 1 lakh", "", {"rows": 0}, mark, False))
            continue
        x = x.iloc[0]
        ok = x["lo"] > 0 and (test != "H-TRADE" or x["trades"] >= MIN_TRADES)
        out.append(
            _row(
                test,
                "IN",
                "bps a trade after costs, Rs 1 lakh",
                "",
                line(x, "net", int(x["trades"])),
                mark,
                ok,
            )
        )
    return out


def tag_verdict(tags: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """H-EXPL, on the first five trading days of each incident; the other rules and windows beside it."""
    rows = []
    x = tags[tags["window"].isin(["start", "before"])]
    for window, g in x.groupby("window", sort=False):
        for rule in ("tag", "points_rule", "largest_swing_rule"):
            rows.append({"window": window, "rule": rule} | validate.agreement(g["cause"], g[rule]))
        two = (g["cause"].eq(g["tag"]) | g["cause"].eq(g["second"])).sum()
        rows.append(
            {
                "window": window,
                "rule": "tag or second cause",
                "incidents": len(g),
                "agree": int(two),
                "share": two / len(g),
            }
        )
    t = pd.DataFrame(rows)
    if t.empty:
        return {}, t
    a = t.iloc[0]
    r = {"rows": a["incidents"], "events": a["agree"], "value": a["share"], "reference": a["always the most common"], "diff": a["share"] - a["always the most common"]}  # fmt: skip
    p = a["chance of this by luck"]
    return _row("H-EXPL", "both", f"cause tag equals the listed cause (chance by luck {p:.2f})", "always the most common cause", r, "chance by luck below 0.05", p < 0.05), t  # fmt: skip


# ---------------------------------------------------------------- slices (A7)
def _fund_size(settings: Settings, market: str) -> pd.DataFrame:
    """Middle traded value of 20 days, in rupees or dollars, known on the day."""
    p = pd.read_parquet(
        settings.path("derived") / "pricing" / "pricing_panel.parquet",
        columns=["instrument_id", "date", "close", "volume", "traded_value"], filters=[("market", "==", market)],
    ).sort_values(ID)  # fmt: skip
    v = p["traded_value"] if market == "IN" else p["close"] * p["volume"]
    p["adv"] = (
        v.fillna(0).groupby(p["instrument_id"]).transform(lambda x: x.rolling(20, min_periods=20).median())
    )
    return p[[*ID, "adv"]]


def cuts(o: pd.DataFrame, market: str) -> dict[str, pd.Series]:
    """Name -> rows. `o` with `adv` and `dev_bps`."""
    d = o["date"]
    unit, lims = ("Rs", (1e6, 1e7)) if market == "IN" else ("$", (1e7, 1e8))
    text = ("10 lakh", "1 crore") if market == "IN" else ("10 million", "100 million")
    out = {"all": pd.Series(True, index=o.index)}
    out |= {f"fund group {g}": o["group"].eq(g) for g in sorted(o["group"].unique())}
    out |= {"ETF dear": o["dev_bps"].gt(0), "ETF cheap": o["dev_bps"].lt(0)}
    out |= {f"year {y}": d.dt.year.eq(y) for y in sorted(d.dt.year.unique())}
    out |= {
        f"trades below {unit} {text[0]} a day": o["adv"].lt(lims[0]),
        f"trades {unit} {text[0]} to {text[1]} a day": o["adv"].between(*lims, inclusive="left"),
        f"trades {unit} {text[1]} or more a day": o["adv"].ge(lims[1]),
    }
    if market == "US":
        out["without March 2020"] = ~d.dt.strftime("%Y-%m").eq("2020-03")
    else:
        for name, m in (("October 2025", "2025-10"), ("February 2026", "2026-02")):
            if d.max() >= pd.Timestamp(f"{m}-01"):
                out[f"without {name}"] = ~d.dt.strftime("%Y-%m").eq(m)
    return out


def slices(market: str, settings: Settings, run_dir: Path) -> pd.DataFrame:
    """Card against the simple methods in every slice, for closing gaps and breakdowns, all horizons."""
    adv, rows = _fund_size(settings, market), []
    ep = pd.read_parquet(settings.path("derived") / "labels" / "episodes.parquet").set_index("episode_id")[
        "timing_suspect"
    ]
    items = [("rev", "core"), ("rev", "other"), ("y", "all"), ("rev_adj", "core")]
    items += [("lp_rev", "metals"), ("bas_rev", "mcx")] if market == "IN" else [("bas_rev", "comex")]
    for target, pool in items:
        for h in settings.params_v2.HORIZONS:
            o = oof(run_dir, target, h, market, pool)
            etf = target in ("rev", "y")
            groups = {"all": pd.Series(True, index=o.index)}
            if etf:
                o = o.merge(adv, on=ID, how="left", validate="1:1")
                groups = cuts(o, market)
            if target == "y":
                suspect = o["onset_episode_id"].map(ep).eq(True)
                groups["without incidents with suspect timing"] = ~suspect
            for name, on in groups.items():
                x = o[on]
                if not len(x):
                    continue
                r = {"target": target, "market": market, "pool": pool, "horizon": h, "slice": name, "rows": len(x),
                     "months": x["month"].nunique(), "events": int(x["y"].sum()), "rate": x["y"].mean(),
                     "average_forecast": x["p_final"].mean(), "brier": metrics.brier(x["y"], x["p_final"])}  # fmt: skip
                if 0 < r["events"] < len(x):
                    for n in ("final", "B1", "B2", "B3"):
                        r[f"pr_auc_{n}"] = metrics.pr_auc(x["y"], x[f"p_{n}"])
                        r[f"roc_auc_{n}"] = metrics.roc_auc(x["y"], x[f"p_{n}"])
                    if name in ("all", "without March 2020") or name.startswith("without"):
                        b = SIMPLE_BRK[market] if target == "y" else "B2"
                        for m in ("pr_auc", "roc_auc"):
                            a = against(x, "p_final", f"p_{b}", m, settings)
                            r |= {f"{m}_gain": a["diff"], f"{m}_lo": a["lo"], f"{m}_hi": a["hi"]}
                rows.append(r)
    return pd.DataFrame(rows)


def calibration(market: str, settings: Settings, run_dir: Path) -> pd.DataFrame:
    """Forecast against what happened, in ten equal parts, and in the four bands of the texts for closing gaps."""
    rows = []
    for target, pool in (("rev", "core"), ("rev", "other"), ("y", "all")):
        for h in settings.params_v2.HORIZONS:
            o = oof(run_dir, target, h, market, pool)
            for i, (p, y, n) in enumerate(metrics.reliability(o["y"], o["p_final"])):
                rows.append({"target": target, "pool": pool, "horizon": h, "kind": "tenth", "part": str(i + 1), "forecast": p, "happened": y, "rows": n})  # fmt: skip
            if target == "rev":
                b = pd.cut(
                    o["p_final"],
                    [0, 0.3, 0.5, 0.7, 1.01],
                    right=False,
                    labels=["below 30%", "30 to 50%", "50 to 70%", "70% or more"],
                )
                for k, x in o.groupby(b, observed=True):
                    rows.append({"target": target, "pool": pool, "horizon": h, "kind": "band", "part": k, "forecast": x["p_final"].mean(), "happened": x["y"].mean(), "rows": len(x)})  # fmt: skip
    return pd.DataFrame(rows).assign(market=market)


def with_stops(market: str, settings: Settings, run_dir: Path) -> pd.DataFrame:
    """The breakdown forecast judged on "breakdown, or creation or subscription stopped" (`y_comp`)."""
    rows = []
    for h in settings.params_v2.HORIZONS:
        o = oof(run_dir, "y", h, market, "all")
        c = pd.read_parquet(
            run_dir / "baselines" / "oof" / f"y_comp_h{h}_{market}_all.parquet", columns=[*ID, "y"]
        )
        x = o.drop(columns="y").merge(c, on=ID, how="inner", validate="1:1")
        rows.append(
            {"market": market, "horizon": h}
            | against(x, "p_final", f"p_{SIMPLE_BRK[market]}", "pr_auc", settings)
        )
    return pd.DataFrame(rows)


def quality(market: str, settings: Settings, run_dir: Path) -> pd.DataFrame:
    """The other measures of A4 for the card and the simple methods: Brier skill, log loss, calibration."""
    best = pd.read_csv(settings.path("runs") / _baselines() / "best.csv")
    best = best[best["market"].eq(market) & best["metric"].eq("brier")].set_index(
        ["target", "horizon", "pool"]
    )["best"]
    items = [("rev", "core"), ("rev", "other"), ("y", "all")]
    items += [("lp_rev", "metals"), ("bas_rev", "mcx")] if market == "IN" else [("bas_rev", "comex")]
    rows = []
    for target, pool in items:
        for h in settings.params_v2.HORIZONS:
            o, ref = oof(run_dir, target, h, market, pool), best.get((target, h, pool), "B0")
            t = score_classifiers(o, settings, list(dict.fromkeys(["final", "B1", ref]))).set_index(
                ["model", "metric"]
            )["value"]
            skill = 1 - t["final", "brier"] / t[ref, "brier"] if t[ref, "brier"] > 0 else np.nan
            rows.append({"market": market, "target": target, "pool": pool, "horizon": h, "rows": len(o), "simple": ref, "brier_skill": skill,
                         **{k: t["final", k] for k in ("brier", "log_loss", "ece", "cal_slope")}, "log_loss_simple": t[ref, "log_loss"]})  # fmt: skip
    return pd.DataFrame(rows)


def _baselines() -> str:
    from esw.evaluation.lockbox import BASELINE_RUN

    return BASELINE_RUN


def changes(market: str, settings: Settings, run_dir: Path) -> pd.DataFrame:
    """H-DPREM for every horizon, group of funds and year; also the share of outcomes inside the 10 to 90% range."""
    rows = []
    for pool in ("core", "other"):
        for h in settings.params_v2.HORIZONS:
            o = oof(run_dir, "dprem_e", h, market, pool)
            cut = (
                {"all": o}
                | {f"fund group {g}": x for g, x in o.groupby("group")}
                | {f"year {y}": x for y, x in o.groupby("fold")}
            )
            for name, x in cut.items():
                inside = x["d"].between(x["q10_final"], x["q90_final"]).mean()
                rows.append({"market": market, "pool": pool, "horizon": h, "slice": name} | pinball(x, "final", "B-AR", settings) | {"inside_range": inside})  # fmt: skip
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- 27 versions of the breakdown label
def variant_rows(market: str, name: str, settings: Settings) -> dict[int, pd.DataFrame]:
    """Rows and outcomes of one label version, with the signals of the frozen card (signals do not depend on the label)."""
    from esw.evaluation.dataset import _onset_links, select_period
    from esw.models.inputs import signal_table

    lab = pd.read_parquet(settings.path("derived") / "labels" / "variants" / name / "daily_labels.parquet")
    lab = lab[lab["instrument_id"].str.startswith(f"{market}:")]
    lab = _onset_links(lab, settings.params.HORIZON)
    base = tasks._etf_frame(market, settings)
    drop = ["pos", "eligible", "y_h1", "y_h3", "y_h5", "onset_episode_id", "days_to_onset"]
    x = base.drop(columns=drop).merge(
        lab[[*ID, "pos", "eligible", "y", "y_h1", "y_h3", "onset_episode_id", "days_to_onset"]].rename(columns={"y": "y_h5"}),
        on=ID, how="inner", validate="1:1",
    )  # fmt: skip
    sig, out = signal_table(market, settings), {}
    pm, gb = int(name.rsplit("_pm", 1)[1]), settings.params.GAP_BRIDGE
    for h in settings.params_v2.HORIZONS:
        k = x[f"y_h{h}"].notna() & x["eligible"].eq(True) & x["lock_class"].ne("confirmed_locked")
        d = select_period(x[k], x[[*ID, "pos"]], "dev", h + pm + gb, settings).copy()
        d["y"] = d[f"y_h{h}"].astype(int)
        d["month"] = d["date"].dt.to_period("M").astype(str)
        d["s_bps"] = d["s_bps"].fillna((d["dev_bps"] / d["z"]).where(d["z"].ne(0)))
        new = [c for c in sig if c not in d or c in ID]
        out[h] = d.merge(sig[new], on=ID, how="left", validate="1:1").sort_values(["date", "instrument_id"], ignore_index=True).assign(horizon=h)  # fmt: skip
    return out


def variant(market: str, name: str, settings: Settings) -> dict:
    """Card and simple method refitted on one label version with their frozen settings; 5 days."""
    from esw.evaluation.baselines import B3_FEATURES
    from esw.evaluation.baselines_v2 import make_classifier
    from esw.evaluation.lockbox import frozen_penalties
    from esw.models.train import _stack, make_card, read_configs

    c = read_configs(settings)[f"y_{market}_all"]
    d, days, parts = variant_rows(market, name, settings), splits.market_days(market, settings), []
    look = int(name.rsplit("_pm", 1)[1]) + settings.params.GAP_BRIDGE
    pen, simple = frozen_penalties(settings)[f"y_h5|{market}|all"], SIMPLE_BRK[market]
    for f in splits.folds_for(market, "dev", settings):
        cut = {h: splits.split(x, f, settings, days, h + look) for h, x in d.items()}
        tr, te = cut[5]
        if not len(te) or tr["y"].nunique() < 2:
            continue
        card = make_card(c).fit(_stack([a for a, _ in cut.values()], c["card"]["signals"]))
        b = make_classifier(simple, B3_FEATURES, pen, False).fit(tr)
        parts.append(te[["y", "month"]].assign(p_final=card.predict(te), p_simple=b.predict(te)))
    o = pd.concat(parts, ignore_index=True)
    r = {"market": market, "version": name, "breakdown_days": int(o["y"].sum())} | against(
        o, "p_final", "p_simple", "pr_auc", settings
    )
    if 0 < o["y"].sum() < len(o):
        r |= {
            "roc_auc": metrics.roc_auc(o["y"], o["p_final"]),
            "roc_auc_simple": metrics.roc_auc(o["y"], o["p_simple"]),
        }
    return r


def variants(market: str, settings: Settings) -> pd.DataFrame:
    from esw.evaluation.lockbox import start_worker

    names = sorted(p.name for p in (settings.path("derived") / "labels" / "variants").iterdir())
    with ProcessPoolExecutor(VARIANT_WORKERS, initializer=start_worker, initargs=(settings,)) as pool:
        jobs = [pool.submit(variant, market, n, settings) for n in names]
        return pd.DataFrame([j.result() for j in jobs])


# ---------------------------------------------------------------- run
def run(market: str, settings: Settings, run_dir: Path, name: str, with_variants: bool = True) -> dict:
    rows = forecast_verdicts(market, settings, run_dir)
    if market == "IN":
        rows = money_verdicts(run_dir) + rows
    tag, agreement = tag_verdict(pd.read_csv(run_dir / "incident_tags.csv"))
    if tag:
        rows.append(tag | {"test": "H-EXPL, one market", "market": market, "pass_mark": "none: judged on both markets together (E4)", "holds": False})  # fmt: skip
    v = pd.DataFrame(rows).reindex(columns=KEYS)
    brk = {h: oof(run_dir, "y", h, market, "all") for h in settings.params_v2.HORIZONS}
    out = {
        "verdicts": v.assign(opening=name),
        "tag_agreement": agreement,
        "warnings": pd.concat([warnings(o, market, h, settings) for h, o in brk.items()], ignore_index=True),
        "budget_curve": budget_curve(brk[5], market),
        "slices": slices(market, settings, run_dir),
        "calibration": calibration(market, settings, run_dir),
        "with_stops": with_stops(market, settings, run_dir),
        "quality": quality(market, settings, run_dir),
        "changes": changes(market, settings, run_dir),
    }
    if with_variants and (settings.path("derived") / "labels" / "variants").exists():
        out["label_versions"] = variants(market, settings)
    for k, x in out.items():
        x.to_csv(run_dir / f"{k}.csv", index=False, float_format="%.6g")
    return out
