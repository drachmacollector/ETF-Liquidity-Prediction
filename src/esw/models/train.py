"""P17 T17.2-T17.5: `esw models dev`: all forecast models on the development years -> `runs/<id>_models_dev/`.

The settings are fixed in `config/model_configs/*.yaml` (found by the scripts in `notebooks/p17_exploration/forecasts_*`,
every trial is listed in `reports/models/trials_forecasts.csv`). This module only refits them year by year, exactly like
the simple methods of P16: same folds, same rows, same measures, and compares row by row with their stored forecasts.

A family is one question and one group of funds for all horizons, e.g. "does the unusual premium of an Indian gold or
silver ETF close by half". It has a scorecard (primary) and a LightGBM challenger. Spec §8.2: the challenger is used only
if it is clearly better (paired PR-AUC, 95% range above 0) on the tuning years, not worse on the confirmation years, and
well calibrated.
"""

from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from threadpoolctl import threadpool_limits

from esw.config import Settings, get_settings
from esw.evaluation import events, metrics, splits, tasks
from esw.evaluation.baselines_run_v2 import QCOLS, score_alerts, score_changes, score_classifiers
from esw.evaluation.bootstrap import ci, mean_boot, ranking_boot
from esw.evaluation.dataset import assert_no_lockbox
from esw.models import inputs
from esw.models.calibrate import alert_levels, expit, in_order
from esw.models.challenger import Trees
from esw.models.quantile import ShareTable
from esw.models.scorecard import Scorecard

WORKERS = 3  # the machine is shared
ID = ["instrument_id", "date"]
KEEP = [*ID, "pos", "month", "group", "tier", "asset_class"]
EVENT = ["onset_episode_id", "days_to_onset"]
SLOPE_OK = (0.7, 1.3)
ROLES = ("tuning", "confirmation")


# ---------------------------------------------------------------- settings
def read_configs(settings: Settings) -> dict[str, dict]:
    folder = settings.path("config") / "model_configs"
    out = {}
    for p in sorted(folder.glob("*.yaml")):
        c = yaml.safe_load(p.read_text(encoding="utf-8"))
        if "target" in c:
            out[p.stem] = c
    return out


def make_card(c: dict) -> Scorecard:
    return Scorecard(dict(c["card"]["signals"]), **{k: v for k, v in c["card"].items() if k != "signals"})


def make_trees(c: dict, settings: Settings) -> Trees:
    t = c["trees"]
    return Trees(
        dict(t["signals"]),
        dict(t.get("params", {})),
        t.get("seeds", 3),
        settings.params.SEED,
        t.get("day_weight", 0.0),
    )


# ---------------------------------------------------------------- forecasts
def family_folds(c: dict, settings: Settings) -> dict[int, dict[int, tuple]]:
    """year -> horizon -> (fold, training rows, test rows)."""
    out: dict[int, dict[int, tuple]] = {}
    days = splits.market_days(c["market"], settings)
    for h in settings.params_v2.HORIZONS:
        t = tasks.Task(c["target"], h, c["market"], c["pool"])
        d = inputs.load(t, settings).assign(horizon=h)
        assert_no_lockbox(d, settings)
        for f in splits.folds_for(c["market"], "dev", settings):
            tr, te = splits.split(d, f, settings, days, t.lookahead(settings))
            if len(tr) and len(te):
                out.setdefault(f.year, {})[h] = (f, tr, te)
    return dict(sorted(out.items()))


def _stack(parts: list[pd.DataFrame], signals) -> pd.DataFrame:
    need = [*dict.fromkeys([*signals, "y", "horizon", "date", "group", "asset_class"])]
    return pd.concat([p[need] for p in parts], ignore_index=True)


def family_oof(c: dict, settings: Settings, trees: bool = True) -> tuple[dict[int, pd.DataFrame], dict]:
    """Out-of-fold forecasts of scorecard and challenger per horizon, and the cards of all folds."""
    parts: dict[int, list] = {}
    cards, gain = {}, {}
    for year, hs in family_folds(c, settings).items():
        rows = [tr for _, tr, _ in hs.values()]
        card = make_card(c).fit(_stack(rows, c["card"]["signals"]))
        cards[year] = card
        models = {"card": card}
        if trees and "trees" in c:
            models["trees"] = make_trees(c, settings).fit(_stack(rows, c["trees"]["signals"]))
            gain[year] = models["trees"].importance()
        for h, (f, _, te) in hs.items():
            o = te[KEEP + ["y"] + [k for k in EVENT if k in te]].assign(fold=year, role=f.role)
            for n, m in models.items():
                o[f"p_{n}"] = m.predict(te)
            o["points"] = card.points(te).sum(axis=1)
            why = [[f"{s} {b}: {x:+.0f}" for s, b, x in r] + [""] * 3 for r in card.reasons(te, 3)]
            for j in range(3):
                o[f"reason_{j + 1}"] = [r[j] for r in why]
            parts.setdefault(h, []).append(o)
    oof = {h: pd.concat(v, ignore_index=True) for h, v in parts.items()}
    return oof, {"cards": cards, "gain": gain}


def order_horizons(oof: dict[int, pd.DataFrame], col: str) -> tuple[dict[int, pd.DataFrame], int]:
    """Running maximum over the horizons, fund by fund and day by day."""
    w = pd.concat({h: o.set_index(ID)[col] for h, o in oof.items()}, axis=1).sort_index(axis=1)
    m, changed = in_order(w)
    return {
        h: o.assign(**{col: m[h].reindex(pd.MultiIndex.from_frame(o[ID])).to_numpy()}) for h, o in oof.items()
    }, changed


def add_simple(o: pd.DataFrame, key: str, baseline_dir: Path) -> pd.DataFrame:
    """Adds the stored forecasts of the simple methods; the rows must be the same."""
    b = pd.read_parquet(baseline_dir / "oof" / (key.replace("|", "_") + ".parquet"))
    cols = [k for k in b if k.startswith(("p_", "q10_", "q50_", "q90_"))]
    out = o.merge(b[ID + cols], on=ID, how="left", validate="1:1")
    if len(b) != len(o) or out[cols].isna().any().any():
        raise ValueError(f"{key}: rows differ from the baseline run ({len(o)} against {len(b)})")
    return out


# ---------------------------------------------------------------- comparisons
def paired(o: pd.DataFrame, a: str, b: str, metric: str, settings: Settings) -> dict:
    """`a` minus `b` (columns of forecasts), 95% range from the same draws of calendar months."""
    s, y = settings.params, o["y"].to_numpy(float)
    f = metrics.pr_auc if metric == "pr_auc" else metrics.roc_auc
    out = {"value": f(y, o[a]) if y.sum() else np.nan, "reference": f(y, o[b]) if y.sum() else np.nan}
    i = 0 if metric == "pr_auc" else 1
    diff = (
        ranking_boot(y, o[a], o["month"], s.BOOT_N, s.SEED)[i]
        - ranking_boot(y, o[b], o["month"], s.BOOT_N, s.SEED)[i]
    )
    lo, hi = ci(diff)
    return out | {"diff": out["value"] - out["reference"], "low": lo, "high": hi}


def paired_loss(o: pd.DataFrame, a: str, b: str, settings: Settings) -> dict:
    """Skill in the size of the error (pinball loss) of `a` against `b`: 0.1 = 10% smaller."""
    s, y = settings.params, o["d"].to_numpy(float)
    loss = np.column_stack(
        [metrics.pinball_rows(y, o[[f"{q}_{n}" for q in QCOLS]].to_numpy(float)) for n in (a, b)]
    )
    r = mean_boot(loss, o["month"], s.BOOT_N, s.SEED)
    lo, hi = ci(1 - r[:, 0] / r[:, 1])
    m = loss.mean(0)
    return {"value": m[0], "reference": m[1], "diff": 1 - m[0] / m[1], "low": lo, "high": hi}


def warned_against(o: pd.DataFrame, simple: str, settings: Settings) -> list[dict]:
    """Share of breakdowns warned, model minus simple method, both at the same alert limits; paired by breakdown."""
    s, out = settings.params, []
    a, b = (alert_levels(o, o[f"p_{n}"], settings) for n in ("final", simple))
    for level in ("HIGH", "WATCH"):
        x = events.onset_table(o, o["p_final"], a[level])
        z = events.onset_table(o, o[f"p_{simple}"], b[level])
        if not len(x):
            continue
        d = x["warned"].astype(float) - z.set_index("episode_id")["warned"].reindex(x["episode_id"]).to_numpy(
            float
        )
        lo, hi = ci(mean_boot(d.to_numpy(), x["month"], s.BOOT_N, s.SEED)[:, 0])
        out.append(
            {"level": level, "onsets": len(x), "warned": int(x["warned"].sum()),
             "warned_simple": int(z["warned"].sum()), "diff": d.mean(), "low": lo, "high": hi}
        )  # fmt: skip
    return out


def by_role(o: pd.DataFrame) -> dict[str, pd.DataFrame]:
    return {r: o[o["role"].eq(r)] for r in ROLES} | {"all": o}


def adopt_trees(o: pd.DataFrame, settings: Settings) -> dict:
    """The rule of Spec §8.2, one horizon."""
    r = by_role(o)
    t = paired(r["tuning"], "p_trees", "p_card", "pr_auc", settings)
    c = paired(r["confirmation"], "p_trees", "p_card", "pr_auc", settings)
    slope = metrics.calibration_slope_intercept(r["all"]["y"], r["all"]["p_trees"])[0]
    ok = bool(t["low"] > 0 and c["diff"] >= 0 and SLOPE_OK[0] <= slope <= SLOPE_OK[1])
    return {"tuning_gain": t["diff"], "low": t["low"], "high": t["high"], "confirmation_gain": c["diff"], "slope": slope,
            "adopt": ok}  # fmt: skip


def run_family(
    name: str, c: dict, settings: Settings, run_dir: Path, baseline_dir: Path
) -> dict[str, pd.DataFrame]:
    """Everything for one family; writes its forecasts and cards, returns its tables."""
    oof, info = family_oof(c, settings)
    head = {"target": c["target"], "market": c["market"], "pool": c["pool"]}
    main = max(oof)
    tab: dict[str, list] = {
        k: []
        for k in (
            "scores",
            "against",
            "adoption",
            "alerts",
            "reliability",
            "stability",
            "warned_against",
            "against_core",
        )  # fmt: skip
    }
    adopt = {h: adopt_trees(o, settings) for h, o in oof.items()} if "p_trees" in oof[main] else {}
    # one model per family, so that the horizons stay consistent: the rule must hold at the longest horizon
    use = "trees" if adopt and adopt[main]["adopt"] else "card"
    tab["adoption"] += [head | {"horizon": h, "used": use} | a for h, a in adopt.items()]
    oof = {h: o.assign(p_final=o[f"p_{use}"]) for h, o in oof.items()}
    oof, changed = order_horizons(oof, "p_final")
    best = pd.read_csv(baseline_dir / "best.csv")
    best = best[best["target"].eq(c["target"]) & best["market"].eq(c["market"]) & best["pool"].eq(c["pool"])]
    ref = best.set_index(["horizon", "metric"])["best"].to_dict()
    for h, o in oof.items():
        t = tasks.Task(c["target"], h, c["market"], c["pool"])
        o = add_simple(o, t.key, baseline_dir)
        o.to_parquet(run_dir / "oof" / (t.key.replace("|", "_") + ".parquet"), index=False)
        k = head | {"horizon": h}
        models = [n for n in ("final", "card", "trees", "B0", "B1", "B2", "B3", "B-RULE") if f"p_{n}" in o]
        for role, x in by_role(o).items():
            n = {"period": role, "rows": len(x), "events": int(x["y"].sum()), "rate": x["y"].mean()}
            tab["scores"].append(score_classifiers(x, settings, models).assign(**k, **n))
            for m in ("pr_auc", "roc_auc"):
                simple = ref.get((h, m), "B0")  # no best where every gap closed
                tab["against"].append(
                    k | n | {"metric": m, "simple": simple} | paired(x, "p_final", f"p_{simple}", m, settings)
                )
            if c["target"] == "y":
                tab["alerts"].append(
                    score_alerts(x, settings, ["final", "B1", "B2", "B3"]).assign(**k, period=role)
                )
                tab["warned_against"] += [k | {"period": role} | w for w in warned_against(x, "B3", settings)]
                g = x[x["tier"].eq("core")]
                if g["y"].sum():
                    n = {"period": role, "rows": len(g), "events": int(g["y"].sum()), "rate": g["y"].mean()}
                    for m in ("pr_auc", "roc_auc"):
                        diff = paired(g, "p_final", "p_B3", m, settings)
                        tab["against_core"].append(k | n | {"metric": m, "simple": "B3"} | diff)
        rel = pd.DataFrame(
            metrics.reliability(o["y"], o["p_final"]), columns=["forecast", "happened", "rows"]
        )
        tab["reliability"].append(rel.assign(**k))
        for y, x in o.groupby("fold"):
            s = ref.get((h, "roc_auc"), "B0")
            tab["stability"].append(
                k | {"year": y, "rows": len(x), "rate": x["y"].mean(), "forecast": x["p_final"].mean(),
                     "roc_auc": metrics.roc_auc(x["y"], x["p_final"]), "roc_auc_simple": metrics.roc_auc(x["y"], x[f"p_{s}"])}
            )  # fmt: skip
    out = {
        k: pd.concat(v) if v and isinstance(v[0], pd.DataFrame) else pd.DataFrame(v) for k, v in tab.items()
    }
    if c["target"] == "y":
        out["levels"] = pd.DataFrame(
            [head | {"horizon": h} | alert_levels(o, o["p_final"], settings) for h, o in oof.items()]
        )
    # points of every signal per fold: do the cards agree from year to year?
    pts = pd.concat(
        {y: m.table().groupby("signal")["points"].agg(np.ptp) for y, m in info["cards"].items()}, axis=1
    )
    out["spread"] = pts.reset_index().melt("signal", var_name="year", value_name="points").assign(**head)
    if info["gain"]:
        g = pd.concat(info["gain"], axis=1).reset_index(names="signal")
        out["gain"] = g.melt("signal", var_name="year", value_name="share").assign(**head)
    out["ablation"] = ablation(c, settings, {h: o["p_card"] for h, o in oof.items()}).assign(**head)
    final = final_card(c, settings)
    base = pd.DataFrame({"signal": "base level", "bin": [f"{h} days" for h in final.horizons],
                         "points": final.base, "share_of_days": 1.0, "yes_rate": expit(final.base)})  # fmt: skip
    out["cards"] = pd.concat([final.table(), base]).assign(**head)
    if name == "rev_IN_core":
        out["examples"] = examples(c, settings, info["cards"])
    if c.get("change"):
        for k, v in run_changes(c, settings, run_dir, baseline_dir).items():
            out[k] = v
    out["info"] = pd.DataFrame([head | {"family": name, "used": use, "horizon_order_fixed": changed,
                                        "last_date": str(max(o["date"].max() for o in oof.values()).date())}])  # fmt: skip
    return out


def final_card(c: dict, settings: Settings) -> Scorecard:
    """The card on all development rows (for display; the held-out years are refitted year by year in P19)."""
    rows = [
        inputs.load(tasks.Task(c["target"], h, c["market"], c["pool"]), settings).assign(horizon=h)
        for h in settings.params_v2.HORIZONS
    ]
    return make_card(c).fit(_stack(rows, c["card"]["signals"]))


def ablation(c: dict, settings: Settings, full: dict[int, pd.Series]) -> pd.DataFrame:
    """Card without one family of signals; loss in PR-AUC and ROC-AUC on tuning and confirmation years."""
    rows, folds = [], family_folds(c, settings)
    for fam, gone in c.get("families", {}).items():
        sig = {k: v for k, v in c["card"]["signals"].items() if k not in gone}
        if not sig or len(sig) == len(c["card"]["signals"]):
            continue
        parts: dict[int, list] = {}
        for hs in folds.values():
            m = make_card(c | {"card": c["card"] | {"signals": sig}})
            m.fit(_stack([tr for _, tr, _ in hs.values()], sig))
            for h, (f, _, te) in hs.items():
                parts.setdefault(h, []).append(te[["y"]].assign(role=f.role, p=m.predict(te)))
        for h, v in parts.items():
            o = pd.concat(v, ignore_index=True).assign(full=full[h].to_numpy())
            for role, x in by_role(o).items():
                if 0 < x["y"].sum() < len(x):
                    rows.append({"without": fam, "horizon": h, "period": role,
                                 "pr_auc_lost": metrics.pr_auc(x["y"], x["full"]) - metrics.pr_auc(x["y"], x["p"]),
                                 "roc_auc_lost": metrics.roc_auc(x["y"], x["full"]) - metrics.roc_auc(x["y"], x["p"])})  # fmt: skip
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- changes in bps
class CardShares:
    """10/50/90% points of the change: funds and days in groups by the closing chance of the scorecard (fitted on the
    same training rows), per group the shares of the gap that closed."""

    def __init__(self, c: dict, h: int):
        self.card, self.h, self.k = make_card(c), h, dict(c["change"])

    def _score(self, d: pd.DataFrame) -> pd.DataFrame:
        return d.assign(score=self.card.predict(d.drop(columns="horizon", errors="ignore")))

    def fit(self, d: pd.DataFrame) -> CardShares:
        y = d[f"rev_h{self.h}"]
        self.card.fit(
            d[y.notna()].drop(columns="horizon", errors="ignore").assign(y=y[y.notna()].astype(float))
        )
        self.table = ShareTable("score", **self.k).fit(self._score(d))
        return self

    def predict(self, d: pd.DataFrame) -> np.ndarray:
        return self.table.predict(self._score(d))


EXAMPLE_FUND = "GOLDBEES"  # the largest Indian gold fund


def examples(c: dict, settings: Settings, cards: dict[int, Scorecard]) -> pd.DataFrame:
    """The card filled in for two days of one fund: its highest and its lowest score in the confirmation years. The days
    are picked by the forecast, not by what happened next."""
    ref = pd.read_csv(settings.path("reference") / "instruments_in.csv")
    fund = ref.loc[ref["nse_symbol_current"].eq(EXAMPLE_FUND), "instrument_id"].iloc[0]
    h, rows = max(settings.params_v2.HORIZONS), []
    for year, hs in family_folds(c, settings).items():
        f, _, te = hs[h]
        if f.role == "confirmation":
            x = te[te["instrument_id"].eq(fund)]
            rows += [(cards[year].points(x).loc[i].sum(), year, x.loc[[i]]) for i in x.index]
    out = []
    for name, (total, year, x) in (
        ("highest", max(rows, key=lambda r: r[0])),
        ("lowest", min(rows, key=lambda r: r[0])),
    ):
        card, pts = cards[year], cards[year].points(x).iloc[0]
        chance = {f"p_h{k}": float(card.probability(total, k)) for k in card.horizons}
        for b in card.bins:
            v = x[b.feature].to_numpy(float)
            out.append(
                {"case": name, "fund": EXAMPLE_FUND, "date": x["date"].iloc[0], "gap_bps": x["dev_bps"].iloc[0],
                 "signal": b.feature, "value": v[0], "bin": b.label(int(b.index(v)[0])), "points": pts[b.feature],
                 "total": total, **chance, "closed_in_5_days": int(x["y"].iloc[0])}
            )  # fmt: skip
    return pd.DataFrame(out)


def run_changes(c: dict, settings: Settings, run_dir: Path, baseline_dir: Path) -> dict[str, pd.DataFrame]:
    scores, against = [], []
    days = splits.market_days(c["market"], settings)
    for h in settings.params_v2.HORIZONS:
        t = tasks.Task("dprem_e", h, c["market"], c["pool"])
        d = inputs.load(t, settings)
        assert_no_lockbox(d, settings)
        parts = []
        for f in splits.folds_for(c["market"], "dev", settings):
            tr, te = splits.split(d, f, settings, days, t.lookahead(settings))
            if len(tr) and len(te):
                q = CardShares(c, h).fit(tr).predict(te)
                o = te[[*KEEP, "d"]].assign(fold=f.year, role=f.role)
                parts.append(o.assign(**{f"{k}_final": q[:, j] for j, k in enumerate(QCOLS)}))
        o = add_simple(pd.concat(parts, ignore_index=True), t.key, baseline_dir)
        o.to_parquet(run_dir / "oof" / (t.key.replace("|", "_") + ".parquet"), index=False)
        k = {"target": "dprem_e", "market": c["market"], "pool": c["pool"], "horizon": h}
        for role, x in by_role(o).items():
            n = {"period": role, "rows": len(x)}
            scores.append(score_changes(x, settings, ["B-PERS", "B-AR", "final"]).assign(**k, **n))
            against.append(
                k | n | {"metric": "pinball", "simple": "B-AR"} | paired_loss(x, "final", "B-AR", settings)
            )
    return {"change_scores": pd.concat(scores), "change_against": pd.DataFrame(against)}


# ---------------------------------------------------------------- run
def _two_threads() -> None:
    global _LIMIT
    _LIMIT = threadpool_limits(2)


def run(settings: Settings | None, run_dir: Path, baseline_dir: Path) -> dict[str, pd.DataFrame]:
    settings = settings or get_settings()
    (run_dir / "oof").mkdir(parents=True, exist_ok=True)
    configs = read_configs(settings)
    order = sorted(configs, key=lambda n: configs[n]["pool"] != "all")  # the big tables first
    with ProcessPoolExecutor(WORKERS, initializer=_two_threads) as pool:
        jobs = [pool.submit(run_family, n, configs[n], settings, run_dir, baseline_dir) for n in order]
        res = [j.result() for j in jobs]
    tab = {k: pd.concat([r[k] for r in res if k in r and len(r[k])], ignore_index=True)
           for k in dict.fromkeys(k for r in res for k in r)}  # fmt: skip
    for k, x in tab.items():
        x.round(5).to_csv(run_dir / f"{k}.csv", index=False)
    (run_dir / "configs.json").write_text(json.dumps(configs, indent=1), encoding="utf-8")
    return tab
