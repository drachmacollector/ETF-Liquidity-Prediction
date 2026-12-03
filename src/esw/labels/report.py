"""P09 reports: label card, event counts, incident linking (with reasons for unmatched incidents),
episode figures, and the refinement of `analogue_anchor_date` in the incident catalogue (T09.5, T09.7).

Imports only esw.config and the label modules (isolation, T09.1).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.labels.episodes import LabelParams

GATE = {"US dev": (40, 3, 6), "US lockbox": (20, 0, 0)}


def gate_result(counts: pd.DataFrame) -> dict[str, bool]:
    c = counts.set_index("period")
    out = {}
    for per, (n, g, y) in GATE.items():
        r = c.loc[per] if per in c.index else None
        out[per] = r is not None and r["onsets"] >= n and r["groups"] >= g and r["years"] >= y
    return out


def _cal(settings: Settings) -> dict[str, pd.DatetimeIndex]:
    cal = pd.read_parquet(settings.path("curated") / "calendar.parquet")
    return {
        m: pd.DatetimeIndex(sorted(g.loc[g["is_trading"], "date"]))
        for m, g in cal.groupby("market")
        if m in ("XNYS", "XNSE")
    }


def explain_unmatched(
    inc_rep: pd.DataFrame, daily: pd.DataFrame, settings: Settings, cal: dict[str, pd.DatetimeIndex]
) -> pd.DataFrame:
    """For incidents without a linked episode: why (no data in the panel, or how close it came)."""
    inc = pd.read_parquet(settings.path("curated") / "incident.parquet").set_index("incident_id")
    ids_in_panel = set(daily["instrument_id"].unique())
    rows = []
    for r in inc_rep.itertuples(index=False):
        if r.matched_episodes > 0:
            rows.append("")
            continue
        x = inc.loc[r.incident_id]
        ids = [i for i in x["instrument_ids"].split(";") if i]
        have = [i for i in ids if i in ids_in_panel]
        if not have:
            rows.append(f"no instrument in the pricing panel ({', '.join(ids)}: excluded or no NAV history)")
            continue
        days = cal["XNYS" if x["market"] == "US" else "XNSE"]
        on = pd.Timestamp(x["approx_onset"])
        end = pd.Timestamp(x["approx_end"]) if x["approx_end"] else on
        i0 = max(days.searchsorted(on) - 10, 0)
        i1 = min(days.searchsorted(end) + 10, len(days) - 1)
        lo, hi = days[i0], days[i1]
        w = daily[daily["instrument_id"].isin(have) & daily["date"].between(lo, hi)]
        wv = w[w["valid"] & w["thr_bps"].notna()]
        if wv.empty:
            if w["valid"].any():
                first = daily.loc[daily["instrument_id"].isin(have) & daily["valid"], "date"].min()
                rows.append(
                    f"scale undefined: valid premiums exist but fewer than SCALE_MIN prior valid days "
                    f"(NAV history of {', '.join(have)} starts {first.date()})"
                )
            else:
                rows.append(f"no valid premium rows in the window for {', '.join(have)}")
            continue
        ratio = (wv["dev_lab_bps"].abs() / wv["thr_bps"]).max()
        k = (wv["dev_lab_bps"].abs() / wv["thr_bps"]).idxmax()
        nd = int(wv["DD"].sum())
        rows.append(
            f"near miss: max |dev| {abs(wv.loc[k, 'dev_lab_bps']):.0f} bps vs threshold {wv.loc[k, 'thr_bps']:.0f} "
            f"({ratio:.2f}x) on {wv.loc[k, 'date'].date()} ({wv.loc[k, 'instrument_id']}); {nd} DD day(s) in the "
            f"window, fewer than PERSIST_MIN in one run"
        )
    out = inc_rep.copy()
    out["reason_if_unmatched"] = rows
    return out


def refine_anchors(eps: pd.DataFrame, settings: Settings, cal: dict[str, pd.DatetimeIndex]) -> pd.DataFrame:
    """Set `analogue_anchor_date` = onset - 1 trading day of the earliest linked episode (T09.5).

    Rewrites only that column of reference/incidents.csv and the curated copy (idempotent). Returns one
    row per linked incident: the anchor before this run, the anchor now, and how far the data-detected
    onset lies from the catalogue's approximate onset (flagged for MI-08 when > 20 trading days). The
    pre-P09 anchors are recorded in D-024."""
    ref = settings.path("reference") / "incidents.csv"
    inc = pd.read_csv(ref, dtype=str, keep_default_na=False)
    rows, changed = [], False
    for i, r in inc.iterrows():
        m = eps[eps["incident_id"].fillna("").str.split(";").apply(lambda v, x=r["incident_id"]: x in v)]
        if m.empty:
            continue
        days = cal["XNYS" if r["market"] == "US" else "XNSE"]
        on = m["onset"].min()
        new = days[max(days.searchsorted(on) - 1, 0)].strftime("%Y-%m-%d")
        shift = int(days.searchsorted(on) - days.searchsorted(pd.Timestamp(r["approx_onset"])))
        rows.append(
            {
                "incident_id": r["incident_id"],
                "anchor_before_run": r["analogue_anchor_date"],
                "anchor": new,
                "episode_onset": on.date(),
                "onset_minus_approx_onset_tdays": shift,
                "review_in_MI08": abs(shift) > 20,
            }
        )
        if new != r["analogue_anchor_date"]:
            inc.at[i, "analogue_anchor_date"] = new
            changed = True
    if changed:
        raw = ref.read_bytes()
        eol = "\r\n" if b"\r\n" in raw else "\n"
        inc.to_csv(ref, index=False, lineterminator=eol)
        cur = (
            inc.assign(source="reference").sort_values("incident_id", kind="mergesort").reset_index(drop=True)
        )
        cur.to_parquet(settings.path("curated") / "incident.parquet", index=False)
    return pd.DataFrame(rows)


def plot_episodes(
    eps: pd.DataFrame, daily: pd.DataFrame, panel: pd.DataFrame, out_dir, seed: int
) -> list[str]:
    """Premium, label baseline and threshold around three random episodes from different groups."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rng = np.random.default_rng(seed)
    groups = sorted(eps["group"].unique())
    pick = rng.choice(groups, size=min(3, len(groups)), replace=False)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = []
    for g in pick:
        cand = eps[(eps["group"] == g) & ~eps["structural"]]
        cand = cand if len(cand) else eps[eps["group"] == g]
        e = cand.iloc[int(rng.integers(len(cand)))]
        d = daily[daily["instrument_id"] == e["instrument_id"]].merge(
            panel[["instrument_id", "date", "prem_bps"]], on=["instrument_id", "date"]
        )
        d = d.set_index("date").sort_index()
        i = d.index.searchsorted(e["onset"])
        j = d.index.searchsorted(e["end"])
        d = d.iloc[max(i - 60, 0) : j + 30]
        fig, ax = plt.subplots(figsize=(9, 3.6))
        ax.plot(d.index, d["prem_bps"], lw=1, color="#1f3b73", label="premium (bps)")
        ax.plot(d.index, d["b_lab_bps"], lw=1, color="#888888", label="label baseline b")
        ax.plot(
            d.index, d["b_lab_bps"] + d["thr_bps"], lw=0.8, ls="--", color="#b04a3a", label="b ± threshold"
        )
        ax.plot(d.index, d["b_lab_bps"] - d["thr_bps"], lw=0.8, ls="--", color="#b04a3a")
        ddx = d[d["DD"]]
        ax.scatter(ddx.index, ddx["prem_bps"], s=10, color="#b04a3a", zorder=3, label="DD day")
        ax.axvspan(e["onset"], e["end"], color="#f2c14e", alpha=0.25, label="episode")
        ax.set_title(
            f"{e['episode_id']} ({g}) onset {e['onset'].date()}, {e['direction'].lower()}", fontsize=10
        )
        ax.legend(fontsize=7, loc="best")
        fig.tight_layout()
        name = f"episode_{e['episode_id'].replace(':', '_').replace('#', '_')}.png"
        fig.savefig(out_dir / name, dpi=110)
        plt.close(fig)
        files.append(name)
    return files


def _md(df: pd.DataFrame, floatfmt: str = ".1f") -> str:
    return df.to_markdown(index=False, floatfmt=floatfmt)


def label_card(
    settings: Settings,
    p: LabelParams,
    eps: pd.DataFrame,
    daily: pd.DataFrame,
    trig: pd.DataFrame,
    counts: pd.DataFrame,
    variant_counts: pd.DataFrame | None,
    inc_rep: pd.DataFrame,
    anchors: pd.DataFrame,
    figures: list[str],
    run_id: str,
) -> str:
    s = settings.params
    gate = gate_result(counts)
    e = eps.copy()
    e["abs_peak_dev"] = e["peak_dev_bps"].abs()
    by_group = (
        e.groupby(["market", "group"])
        .agg(
            episodes=("episode_id", "size"),
            premium=("direction", lambda x: int((x == "PREMIUM").sum())),
            discount=("direction", lambda x: int((x == "DISCOUNT").sum())),
            len_median=("n_days", "median"),
            len_p90=("n_days", lambda x: float(np.percentile(x, 90))),
            peak_median_bps=("abs_peak_dev", "median"),
            peak_max_bps=("abs_peak_dev", "max"),
            structural=("structural", "sum"),
            timing_suspect=("timing_suspect", "sum"),
        )
        .reset_index()
    )
    by_group["timing_suspect_share"] = by_group["timing_suspect"] / by_group["episodes"]
    top = (
        e.sort_values("abs_peak_dev", ascending=False)
        .head(20)[
            [
                "episode_id",
                "group",
                "onset",
                "end",
                "n_dd_days",
                "direction",
                "peak_dev_bps",
                "peak_prem_bps",
                "structural",
                "timing_suspect",
                "incident_id",
            ]
        ]
        .assign(onset=lambda x: x["onset"].dt.date, end=lambda x: x["end"].dt.date)
    )
    struct = e[e["structural"]][
        ["episode_id", "group", "onset", "end", "n_days", "direction", "peak_dev_bps"]
    ].assign(onset=lambda x: x["onset"].dt.date, end=lambda x: x["end"].dt.date)
    linked = e["incident_id"].notna()
    unl = (
        e[~linked & (e["market"] == "US")]
        .sort_values("abs_peak_dev", ascending=False)
        .head(10)[["episode_id", "group", "onset", "n_dd_days", "direction", "peak_dev_bps"]]
        .assign(onset=lambda x: x["onset"].dt.date)
    )
    unl_in = (
        e[~linked & (e["market"] == "IN")]
        .sort_values("abs_peak_dev", ascending=False)
        .head(10)[["episode_id", "group", "onset", "n_dd_days", "direction", "peak_dev_bps"]]
        .assign(onset=lambda x: x["onset"].dt.date)
    )
    trig_counts = (
        trig.groupby("trigger_type").size().rename("count").reset_index() if len(trig) else pd.DataFrame()
    )
    lines = [
        "# Label card (P09)",
        "",
        f"Run `{run_id}`. Built by `esw build labels`. Data to DATA_CUTOFF {s.DATA_CUTOFF}. "
        "Labels use future data by construction and are read only by the evaluation harness (P11).",
        "",
        "## 1. Definitions (System Specification §4.5–4.8, §4.10)",
        "",
        "- Premium `prem = 10,000 × (close / NAV − 1)`; rows that are not `valid` (missing price or NAV, NAV spike, "
        "confirmed band lock) neither start nor extend a run, and count against the gap bridge.",
        f"- Baseline `b` = median of the last {p.BASE_WIN} eligible premiums before t (≥ {p.BASE_MIN}); scale "
        f"`s` = max({p.SCALE_FLOOR_BPS:g}, 1.4826 × MAD of the last {p.SCALE_WIN}) (≥ {p.SCALE_MIN}). Eligible = "
        "valid and not inside an episode; the label module recomputes these itself (not shared with the pricing panel).",
        f"- Dislocation day: `|prem − b| ≥ max({p.ABS_FLOOR_BPS:g}, {p.K_MULT:g} × s)`.",
        f"- Episode: ≥ {p.PERSIST_MIN} DD days of one sign, gaps of at most {p.GAP_BRIDGE} non-DD day bridged; "
        f"baseline frozen at onset for up to {p.FREEZE_MAX} trading days, then `structural` (absorbed; the baseline "
        "rolls again and the episode ends when DD stops).",
        f"- Target `y` (H = {p.HORIZON}): 1 if eligible and an onset falls in [t+1, t+{p.HORIZON}]; 0 if eligible, no "
        f"onset and the window [t+1, t+{p.HORIZON + p.PERSIST_MIN + p.GAP_BRIDGE}] is fully observed (all rows valid); "
        f"null otherwise. Ineligible: inside an episode, within {p.COOLDOWN} days after its end, or `s` undefined. "
        "`y_h1`, `y_h3` for sensitivity.",
        f"- Secondary triggers: SEC-style (|prem| > {s.SEC_ABS_BPS} bps on the {s.SEC_RUN}th consecutive day), "
        f"SEBI-style (prem < −{s.SEBI_ABS_BPS} bps for {s.SEBI_RUN} days), no-quote (India: 3rd day with zero "
        "volume), operational events (effective date).",
        "- Timing-suspect: ≥ 50% of DD days have `|P(t)/NAV(t+1) − 1 − b| < thr` (§4.10). Kept in the primary label.",
        "",
        "## 2. Event-count gate (T09.6)",
        "",
        _md(counts, ".4f"),
        "",
        f"Gate: US development ≥ 40 onsets from ≥ 3 groups and ≥ 6 years — **{'PASS' if gate['US dev'] else 'FAIL'}**; "
        f"US lockbox ≥ 20 onsets — **{'PASS' if gate['US lockbox'] else 'FAIL'}**. India: reported. "
        "`clusters` = distinct calendar months with an onset. Positive rate of `y` on rows where it is defined.",
        "",
        "## 3. Episodes by group",
        "",
        _md(by_group, ".2f"),
        "",
        "Timing-suspect shares are high where the NAV strike precedes the ETF close (gold/silver at the LBMA fix, "
        "international equity), as expected; they stay in the primary label and are removed in the P14 robustness run.",
        "",
        "## 4. Structural episodes",
        "",
        _md(struct) if len(struct) else "None.",
        "",
        "## 5. Top 20 episodes by |peak deviation|",
        "",
        _md(top),
        "",
        "## 6. Linking to the incident catalogue (T09.5)",
        "",
        "An episode links to an incident when its instrument is listed and the onset lies within "
        "[approx_onset − 10, approx_end + 10] trading days; to operational events with `effective_at` within "
        "[onset − 20, end + 5].",
        "",
        _md(
            inc_rep[
                [
                    "incident_id",
                    "near_miss",
                    "include_in_validation",
                    "matched_episodes",
                    "first_onset",
                    "reason_if_unmatched",
                ]
            ].assign(first_onset=lambda x: pd.to_datetime(x["first_onset"]).dt.date)
        ),
        "",
        "### Analogue anchors refined (onset − 1 trading day of the earliest linked episode)",
        "",
        _md(anchors) if len(anchors) else "No linked incident.",
        "",
        "Anchors before P09 are recorded in D-024. Rows with `review_in_MI08 = True` have a data-detected onset "
        "more than 20 trading days from the catalogue's approximate onset (open-ended incidents link to any "
        "later episode); they are listed for the user's catalogue review (MI-08).",
        "",
        "### Largest US episodes not linked to an incident (candidates for the catalogue; adding needs the P03 protocol)",
        "",
        _md(unl),
        "",
        "### Largest Indian episodes not linked to an incident",
        "",
        _md(unl_in),
        "",
        "## 7. Secondary triggers",
        "",
        _md(trig_counts) if len(trig_counts) else "None.",
        "",
        "## 8. Sensitivity variants (System Specification §4.13 grid; HORIZON variants are `y_h1`, `y_h3`)",
        "",
    ]
    if variant_counts is not None and len(variant_counts):
        v = variant_counts.pivot_table(index="variant", columns="period", values="onsets").reset_index()
        lines += [
            _md(v, ".0f"),
            "",
            "Counts only; the variants are not used for any modelling choice before P14.",
            "",
        ]
    lines += ["## 9. Figures (three random episodes from different groups; verification checklist)", ""]
    lines += [f"![{f}](figures/{f})" for f in figures]
    lines += [
        "",
        "## 10. Known limitations",
        "",
        "- `y = 0` needs every row of the look-ahead window to be valid: funds with NAV gaps lose some negative rows.",
        "- NAV spikes are flagged with the next day's NAV (P07); this is legitimate here (labels may use future data).",
        "- Indian rows in unverified band regimes are not `confirmed_locked` by rule (lock_class `unknown`), so a "
        "price held at the band limit can still form an episode; `lock_class_inferred` (D-019) is reported in P08.",
        "- The UNG 2009 episode starts on 7 Aug 2009, 22 trading days after the documented start (D-021).",
        "- Incident mechanism labels are pending the user's review (MI-08); linking uses only instruments and dates.",
        "",
    ]
    return "\n".join(lines)
