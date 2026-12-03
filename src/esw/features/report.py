"""P10 reports (T10.4, T10.5 item 5, AC-10.4): feature dictionary, availability matrix, feature EDA with
the scale-free (transfer) check, and the core coverage check."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import OMITTED, REGISTRY

ASSET_CLASSES_BOTH = ["commodity_physical", "bond", "intl_equity", "dom_equity"]
SCALE_FLAG = 0.5  # flag when |median_US - median_IN| > 0.5 x the pooled IQR (documented amount, T10.5)
COVERAGE_MIN = 0.80


def _numeric_features(panels: dict[str, pd.DataFrame]) -> list[str]:
    return [f for f, s in REGISTRY.items() if not s.categorical and any(f in p for p in panels.values())]


def dictionary(panels: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for fid, s in REGISTRY.items():
        r = {
            "id": fid,
            "family": s.family,
            "family_no": s.family_no,
            "core": s.core,
            "markets": ",".join(sorted(s.markets)),
            "lookback": s.lookback,
            "unit": s.unit,
            "inputs": "; ".join(s.inputs),
            "description": s.description,
        }
        for m, p in panels.items():
            r[f"missing_share_{m}"] = float(p[fid].isna().mean()) if fid in p else np.nan
        rows.append(r)
    for fid, why in OMITTED.items():
        rows.append({"id": fid, "family": "", "core": False, "description": f"OMITTED: {why}"})
    return pd.DataFrame(rows).sort_values(["family_no", "id"], na_position="last").drop(columns="family_no")


def availability(panels: dict[str, pd.DataFrame]) -> pd.DataFrame:
    out = []
    for m, p in panels.items():
        cols = [f for f in REGISTRY if f in p]
        nn = p[cols].notna().groupby(p["date"].dt.year).mean().T
        nn.insert(0, "market", m)
        nn.index.name = "feature"
        out.append(nn.reset_index())
    return pd.concat(out, ignore_index=True)


def core_coverage(panels: dict[str, pd.DataFrame], windows: dict[str, tuple]) -> pd.DataFrame:
    """AC-10.4: non-null share of core features on scorable rows (Spec §4.12: rows without a defined gap
    and scale are INSUFFICIENT_DATA and never scored) inside each market's evaluation window; the share
    over all panel rows is reported beside it."""
    rows = []
    for fid, s in REGISTRY.items():
        if not s.core:
            continue
        r = {"feature": fid}
        for m, p in panels.items():
            lo, hi = windows[m]
            w = p[p["date"].between(lo, hi)]
            r[f"all_rows_{m}"] = float(w[fid].notna().mean()) if fid in w else np.nan
            ws = w[w["scorable"]] if "scorable" in w else w
            r[f"nonnull_{m}"] = float(ws[fid].notna().mean()) if fid in ws else np.nan
        r["meets_80pct"] = all((r.get(f"nonnull_{m}") or 0) >= COVERAGE_MIN for m in panels)
        rows.append(r)
    return pd.DataFrame(rows)


def scale_free(panels: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Median and IQR per asset class and market for core numeric features; flags large US/IN gaps."""
    rows = []
    for fid, s in REGISTRY.items():
        if not s.core or s.categorical or not all(fid in p for p in panels.values()):
            continue
        for ac in ASSET_CLASSES_BOTH:
            st = {}
            for m, p in panels.items():
                v = p.loc[p["asset_class"] == ac, fid].dropna()
                st[m] = (
                    (v.median(), v.quantile(0.75) - v.quantile(0.25), len(v))
                    if len(v)
                    else (np.nan, np.nan, 0)
                )
            iqrs = [st[m][1] for m in st if not np.isnan(st[m][1])]
            iqr = float(np.mean(iqrs)) if iqrs else np.nan
            gap = abs(st["US"][0] - st["IN"][0]) if "US" in st and "IN" in st else np.nan
            rows.append(
                {
                    "feature": fid,
                    "asset_class": ac,
                    "median_US": st.get("US", (np.nan,))[0],
                    "iqr_US": st.get("US", (np.nan, np.nan))[1],
                    "median_IN": st.get("IN", (np.nan,))[0],
                    "iqr_IN": st.get("IN", (np.nan, np.nan))[1],
                    "gap_over_iqr": gap / iqr if iqr and iqr > 0 else np.nan,
                }
            )
    df = pd.DataFrame(rows)
    df["transfer_risk"] = df["gap_over_iqr"] > SCALE_FLAG
    return df


def corr_clusters(panels: dict[str, pd.DataFrame], seed: int, thr: float = 0.9) -> pd.DataFrame:
    rows = []
    for m, p in panels.items():
        cols = [
            f
            for f in _numeric_features({m: p})
            if f in p and p[f].notna().mean() > 0.2 and p[f].nunique() > 2
        ]
        smp = p.sample(min(len(p), 40000), random_state=seed)[cols]
        c = smp.rank().corr()
        for i, a in enumerate(cols):
            for b in cols[i + 1 :]:
                if abs(c.loc[a, b]) >= thr:
                    rows.append({"market": m, "a": a, "b": b, "spearman": c.loc[a, b]})
    return pd.DataFrame(rows, columns=["market", "a", "b", "spearman"])


def _md(df: pd.DataFrame, fmt: str = ".2f") -> str:
    return df.to_markdown(index=False, floatfmt=fmt) if len(df) else "None."


def write_reports(
    panels: dict[str, pd.DataFrame], out_dir, windows: dict[str, tuple], seed: int, run_id: str
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    d = dictionary(panels)
    d.to_csv(out_dir / "feature_dictionary.csv", index=False)
    fam = (
        d[d["family"] != ""]
        .groupby(["family", "core"])
        .size()
        .rename("features")
        .reset_index()
        .pivot_table(index="family", columns="core", values="features", fill_value=0)
        .rename(columns={True: "core", False: "non_core"})
        .reset_index()
    )
    (out_dir / "feature_dictionary.md").write_text(
        "\n".join(
            [
                "# Feature dictionary (P10)",
                "",
                f"Generated from the registry by `esw build features` (run `{run_id}`). Features are point-in-time "
                "at τ(t) = 08:00 local on the next trading day. Missing values stay null with a family-level "
                "`<FAMILY>_missing` flag; no imputation.",
                "",
                "## Counts by family",
                "",
                _md(fam, ".0f"),
                "",
                "## Features",
                "",
                _md(d.drop(columns=["inputs"]), ".3f"),
                "",
            ]
        ),
        encoding="utf-8",
    )
    av = availability(panels)
    yrs = [c for c in av.columns if isinstance(c, int | np.integer)]
    av_fmt = av.copy()
    for y in yrs:
        av_fmt[y] = (av_fmt[y] * 100).round(0)
    cov = core_coverage(panels, windows)
    (out_dir / "availability_matrix.md").write_text(
        "\n".join(
            [
                "# Availability matrix (P10)",
                "",
                "Share of rows with a non-null value (%), by feature, market and year: the empirical version of "
                "Research Document §9.6.",
                "",
                _md(av_fmt, ".0f"),
                "",
                "## Core features: non-null share over each market's evaluation window (AC-10.4, threshold 80%)",
                "",
                "Windows: " + "; ".join(f"{m} {lo.date()} to {hi.date()}" for m, (lo, hi) in windows.items()),
                "",
                _md(cov, ".3f"),
                "",
            ]
        ),
        encoding="utf-8",
    )
    sf = scale_free(panels)
    cl = corr_clusters(panels, seed)
    desc = []
    for m, p in panels.items():
        num = [f for f in _numeric_features({m: p}) if f in p]
        q = p.groupby("asset_class")[num].median().T
        q.insert(0, "market", m)
        q.index.name = "feature"
        desc.append(q.reset_index())
    (out_dir / "feature_eda.md").write_text(
        "\n".join(
            [
                "# Feature EDA (P10)",
                "",
                "For interpretation in P12, not for selection. No label is used here.",
                "",
                "## Medians by market and asset class",
                "",
                _md(pd.concat(desc, ignore_index=True), ".3g"),
                "",
                f"## Scale-free check for core features (T10.5 item 5; flag when |median US − median IN| > "
                f"{SCALE_FLAG} × mean IQR)",
                "",
                _md(sf, ".3g"),
                "",
                f"Flagged (transfer risks): {int(sf['transfer_risk'].sum())} of {len(sf)} feature × asset-class cells.",
                "",
                "## Highly correlated pairs (|Spearman| ≥ 0.9, sample of 40,000 rows per market)",
                "",
                _md(cl, ".3f"),
                "",
            ]
        ),
        encoding="utf-8",
    )
    sf.to_csv(out_dir / "scale_free_check.csv", index=False)
    cov.to_csv(out_dir / "core_coverage.csv", index=False)
    return {"dictionary": d, "coverage": cov, "scale_free": sf, "corr": cl}
