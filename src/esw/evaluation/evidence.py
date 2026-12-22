"""P15 T15.6: how much does each feature say about the outcome? (Spec §8.4, requirement R13)

Development rows only, joined here and nowhere else. Two questions:

* `closes`: on days with an unusual premium, does at least half of it close within 5 days (`rev_h5`)?
  Measure: AUC, the chance that a random "closed" day scores higher than a random "stayed open" day; 0.5 = nothing.
* `earns`: what did the trade against the MCX future earn before costs (T-RICH, T-CHEAP, 20 days, D-040 exit)?
  Measure: rank correlation; 0 = nothing. Costs are known in advance, so the signal has to predict the gross result.

Intervals resample calendar months. `same_sign_years`: share of years (30+ rows) in which the effect points the same way.
With about 100 features, a few look good by chance: `survives` needs an interval clear of zero after dividing the
error rate by the number of features (Bonferroni), and at least 70% of years on the same side.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm, rankdata

import esw.features.build  # noqa: F401  (registers the features)
from esw.config import Settings, get_settings
from esw.evaluation.bootstrap import month_counts
from esw.evaluation.dataset import assert_no_lockbox, dev_end
from esw.features.registry import REGISTRY
from esw.reporting.wording import DISCLAIMER

SAMPLES = {
    "India gold and silver": ("IN", ["IN_GOLD", "IN_SILVER"]),
    "US commodity": ("US", ["US_COMM_PHYS", "US_COMM_FUT"]),
}
N_REP = 300
MIN_ROWS = 300


def _features(market: str, settings: Settings) -> pd.DataFrame:
    f = pd.read_parquet(settings.path("derived") / "features" / f"features_{market.lower()}.parquet")
    f = f[f["date"] <= dev_end(market, settings)]
    assert_no_lockbox(f, settings)
    return f


def _numeric(f: pd.DataFrame, market: str) -> list[str]:
    return [k for k, s in REGISTRY.items() if not s.categorical and market in s.markets and k in f]


def weighted_slope(x: np.ndarray, y: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Weighted correlation of x and y for every row of weights `w` (replicates x rows)."""
    sw = w.sum(1, keepdims=True)
    mx, my = w @ x / sw[:, 0], w @ y / sw[:, 0]
    xx, yy, xy = (
        w @ (x * x) / sw[:, 0] - mx**2,
        w @ (y * y) / sw[:, 0] - my**2,
        w @ (x * y) / sw[:, 0] - mx * my,
    )
    with np.errstate(divide="ignore", invalid="ignore"):
        return xy / np.sqrt(xx * yy)


def auc(x: np.ndarray, y: np.ndarray) -> float:
    n1, n0 = int(y.sum()), int((1 - y).sum())
    if not n1 or not n0:
        return float("nan")
    return float((rankdata(x)[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def information_value(x: np.ndarray, y: np.ndarray, bins: int = 5) -> float:
    q = np.unique(np.quantile(x, np.linspace(0, 1, bins + 1)[1:-1]))
    b = np.searchsorted(q, x, side="right")
    good = np.bincount(b, y, bins) + 0.5
    bad = np.bincount(b, 1 - y, bins) + 0.5
    g, h = good / good.sum(), bad / bad.sum()
    return float(((g - h) * np.log(g / h)).sum())


def evidence(d: pd.DataFrame, feats: list[str], target: str, seed: int) -> pd.DataFrame:
    """One row per feature: strength, interval, stability. `d`: date, target and features."""
    d = d[d[target].notna()]
    y_all = d[target].to_numpy(float)
    binary = set(np.unique(y_all)) <= {0.0, 1.0}
    month, year = d["date"].dt.to_period("M").astype(str), d["date"].dt.year.to_numpy()
    rows, k = [], len(feats)
    for f in feats:
        x = d[f].to_numpy(float)
        ok = np.isfinite(x)
        if ok.sum() < MIN_ROWS or np.unique(x[ok]).size < 2:
            continue
        rx, y = rankdata(x[ok]), y_all[ok]
        ry = y if binary else rankdata(y)
        rho = float(np.corrcoef(rx, ry)[0, 1])
        counts, codes = month_counts(month[ok], N_REP, seed)
        reps = weighted_slope(rx - rx.mean(), ry - ry.mean(), counts[:, codes])
        se = float(np.std(reps[np.isfinite(reps)])) if np.isfinite(reps).sum() > N_REP / 2 else np.nan
        strict = norm.ppf(1 - 0.025 / k)
        yr = year[ok]
        by = [np.corrcoef(rx[yr == v], ry[yr == v])[0, 1] for v in np.unique(yr) if (yr == v).sum() >= 30]
        by = [v for v in by if np.isfinite(v)]
        same = float(np.mean(np.sign(by) == np.sign(rho))) if by else np.nan
        row = {"feature": f, "family": REGISTRY[f].family, "rows": int(ok.sum()), "corr": rho,
               "low": rho - 1.96 * se, "high": rho + 1.96 * se, "same_sign_years": same, "years": len(by),
               "survives": bool(abs(rho) > strict * se and same >= 0.7 and len(by) >= 4)}  # fmt: skip
        if binary:
            row["auc"], row["iv"] = auc(x[ok], y), information_value(x[ok], y)
        rows.append(row)
    out = pd.DataFrame(rows)
    return out.reindex(out["corr"].abs().sort_values(ascending=False).index).reset_index(drop=True)


def closes_sample(name: str, settings: Settings) -> tuple[pd.DataFrame, list[str]]:
    market, groups = SAMPLES[name]
    t = pd.read_parquet(settings.path("derived") / "labels" / "targets_v2.parquet")
    t = t[t["group"].isin(groups) & t["E"].eq(True) & t["date"].le(dev_end(market, settings))]
    assert_no_lockbox(t, settings)
    f = _features(market, settings)
    d = t[["instrument_id", "date", "group", "direction", "dev_bps", "rev_h5"]].merge(
        f, on=["instrument_id", "date"]
    )
    return d, _numeric(f, market)


def earns_sample(settings: Settings, size: str = "small_1L") -> tuple[pd.DataFrame, list[str]]:
    """Trades of Indian gold and silver funds against the future; signed features are turned to the trade's side."""
    o = pd.read_parquet(settings.path("derived") / "labels" / "trade_outcomes.parquet")
    o = o[
        o["trade"].isin(["T-RICH", "T-CHEAP"])
        & o["market"].eq("IN")
        & o["size"].eq(size)
        & o["status"].eq("ok")
    ]
    o = o[o["hold_max"].eq(20) & o["exit_exec_lag"].eq(1) & o["liquid"].eq(True) & o["sign_agrees"].eq(True)]
    f = _features("IN", settings)
    keep = [
        "instrument_id",
        "date",
        "trade",
        "direction",
        "gross_bps",
        "cost_bps",
        "net_bps",
        "signal_pos",
        "exit_pos",
    ]
    d = o[keep].merge(f, on=["instrument_id", "date"])
    assert_no_lockbox(d, settings)
    return d, _numeric(f, "IN")


# gaps whose sign says which side is dear: multiplied by the trade direction, so that "+" always means "in favour"
SIGNED = [
    "f1_z", "f1_excess_bps_rel", "f1_z_mean5", "f1_z_mean20", "f1_z_slope5", "f1_prem_adj_z", "f1_local_gap_bps",
    "f5_div_bps", "f6_lp_med5", "f6_lp_chg20", "f6_lp_z", "f6_wf_spot_to_future", "f6_street_gap", "f7_peer_gap_bps",
    "f7_prem_peer_bps", "f7_own_minus_peer_z", "f7_peer_z_median", "f7_ret_px5", "f7_ret_px20", "f11_mispr_z",
    "f11_mispr_med5", "f11_carry_spr", "f11_carry_spr_z", "f11_gap_in_us", "f11_slope", "f11_curve_carry",
]  # fmt: skip


def signed(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    cols = [c for c in SIGNED if c in d]
    d[cols] = d[cols].mul(d["direction"], axis=0)
    return d


def evidence_report(settings: Settings | None = None) -> dict[str, pd.DataFrame]:
    settings = settings or get_settings()
    seed, res, info = settings.params.SEED, {}, {}
    for name in SAMPLES:
        d, feats = closes_sample(name, settings)
        res[f"closes: {name}"] = evidence(signed(d), feats, "rev_h5", seed)
        info[f"closes: {name}"] = (
            f"{len(d.dropna(subset=['rev_h5'])):,} days, {d['rev_h5'].mean():.0%} closed"
        )
    d, feats = earns_sample(settings)
    res["earns: Indian gold and silver against the MCX future"] = evidence(
        signed(d), feats, "gross_bps", seed
    )
    info["earns: Indian gold and silver against the MCX future"] = (
        f"{len(d):,} signal days (overlapping trades)"
    )
    out = settings.path("reports") / "features"
    all_ = pd.concat([x.assign(question=k) for k, x in res.items()], ignore_index=True)
    all_.round(4).to_csv(out / "feature_evidence.csv", index=False)
    desc = {k: s.description for k, s in REGISTRY.items()}
    lines = [
        "# Which signals matter? First evidence (P15)",
        "",
        f"*{DISCLAIMER}* Development data only (US to 2019, India to 2023). One feature at a time; the models of P17 "
        "combine them. Built by `esw report evidence`; all features: `feature_evidence.csv`.",
        "",
        "**How to read it.** `auc`: 0.50 = no information, 0.60 = useful, 0.70 = strong. `corr`: rank correlation with "
        "the outcome, with a 95% range. `same_sign_years`: share of years in which the effect points the same way. "
        "`survives`: still clear after allowing for the number of signals tried, and stable over the years. Signals "
        'with a side (dear or cheap) are turned so that + means "in favour of the trade".',
        "",
    ]
    for k, x in res.items():
        top = x.head(12).assign(meaning=lambda t: t["feature"].map(desc).str.replace("|", "\\|", regex=False))
        cols = [
            "feature",
            "meaning",
            *(["auc"] if "auc" in x else []),
            "corr",
            "low",
            "high",
            "same_sign_years",
            "survives",
        ]
        n = int(x["survives"].sum())
        lines += [
            f"## {k[0].upper() + k[1:]}",
            "",
            f"{info[k]}. {len(x)} signals tried, **{n} survive**.",
            "",
        ]
        lines += [top[cols].round(2).to_markdown(index=False), ""]
    lines += [
        "## In plain words",
        "",
        "- **India, does the gap close?** A new gap usually closes, an old one usually stays. The days the gap has "
        "already lasted say more than its size. A gap that comes from Indian gold itself being dear or cheap against "
        "import cost also tends to stay.",
        "- **India, does the trade earn?** Closing and earning are different things. Two signals hold up for earnings: "
        "the size of the premium, and how far the ETF is from Indian metal (not from its NAV). Few signals, small "
        "sample: a lead for P17, not a result.",
        "- **US:** almost every unusual gap closes within 5 days, so there is nothing left to predict, and nothing to "
        "earn a day later.",
        "- Trades overlap and features overlap, so the counts overstate how much separate evidence there is.",
        "",
    ]
    (out / "feature_evidence.md").write_text("\n".join(lines), encoding="utf-8")
    return res
