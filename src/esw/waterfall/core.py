"""Pure waterfall maths (System Specification §4.15). No file access.

Links, India gold/silver:  G (USD/oz) -> x FX -> x (1 + duty) = parity -> domestic spot D -> NAV -> ETF price P.
The futures link (D -> F1) hangs off the spot and does not sit between G and P, so it is shown beside the chain.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def metal_per_unit(nav: pd.Series, ref: pd.Series, basis: pd.Series, win: int = 20) -> pd.Series:
    """k(t): metal per ETF unit, in the quote unit of `ref`: median of NAV/ref over the `win` valid days before t.

    `ref` is the price the fund's NAV was built on: domestic spot from 2026-04-01, import parity before.
    The window restarts when the NAV basis changes, so the two regimes never mix. Under import parity, k also
    absorbs the slow notional premium inside the official NAV, so `wf_spot_to_nav` then shows changes, not levels.
    """
    ratio = (nav / ref).where(ref > 0)
    out = pd.Series(np.nan, index=nav.index)
    for _, ix in basis.groupby(basis, sort=False).groups.items():
        v = ratio.loc[ix]
        med = v.dropna().rolling(win, min_periods=win // 2).median()
        out.loc[ix] = med.reindex(v.index).ffill().shift(1).values
    return out


def levels(df: pd.DataFrame, win: int = 20) -> pd.DataFrame:
    """Add `k`, the `wf_*` terms (bps) and the reconciliation residual.

    Needs: nav, close, parity_inr, domestic_spot_inr, nav_basis; optional F1 (near future) and street_inr.
    """
    d = df.copy()
    post = d["nav_basis"].eq("in_domestic_spot")
    ref = d["domestic_spot_inr"].where(post, d["parity_inr"])
    d["k"] = metal_per_unit(d["nav"], ref, d["nav_basis"].fillna("unknown"), win)
    D, par = d["domestic_spot_inr"], d["parity_inr"]

    def rel(a, b):
        return 1e4 * (a / b.where(b > 0) - 1)

    d["wf_parity_to_spot"] = rel(D, par)
    d["wf_spot_to_nav"] = rel(d["nav"], d["k"] * D)
    d["wf_nav_to_price"] = rel(d["close"], d["nav"])
    d["wf_total"] = rel(d["close"], d["k"] * par)
    d["wf_spot_to_future"] = rel(d["F1"], D) if "F1" in d else np.nan
    d["wf_street_vs_mcx"] = rel(d["street_inr"], D) if "street_inr" in d else np.nan
    chain = 1.0
    for c in ("wf_parity_to_spot", "wf_spot_to_nav", "wf_nav_to_price"):
        chain = chain * (1 + d[c] / 1e4)
    d["wf_residual_bps"] = d["wf_total"] - 1e4 * (chain - 1)
    d["wf_null_reason"] = np.select(
        [par.isna(), D.isna(), d["nav"].isna(), d["close"].isna(), d["k"].isna()],
        ["parity_missing", "no_domestic_spot", "no_nav", "no_price", "k_unknown"],
        default="",
    )
    return d


LINKS = {
    "global_price": "Global metal price (USD)",
    "rupee": "Rupee against the dollar",
    "duty": "Import duty",
    "domestic_premium": "Indian premium over import cost",
    "nav_vs_spot": "Fund NAV against Indian spot (incl. fund costs)",
    "etf_premium": "ETF price against its NAV",
}


def attribute(df: pd.DataFrame, t0, t1) -> dict:
    """Split the ETF's log price change between two dates into the six links. The sum is exact by construction.

    `df` (one instrument): date, close, nav, g_usd, fx, duty_total_pct, parity_inr, domestic_spot_inr.
    """
    x = df.set_index("date").sort_index()
    need = ["close", "nav", "g_usd", "fx", "duty_total_pct", "parity_inr", "domestic_spot_inr"]
    a, b = (x.loc[pd.Timestamp(t), need].astype(float) for t in (t0, t1))
    if a.isna().any() or b.isna().any():
        raise ValueError(f"missing inputs on {t0} or {t1}")
    ln = lambda f: float(np.log(f(b) / f(a)))  # noqa: E731
    parts = {
        "global_price": ln(lambda r: r["g_usd"]),
        "rupee": ln(lambda r: r["fx"]),
        "duty": ln(lambda r: 1 + r["duty_total_pct"] / 100),
        "domestic_premium": ln(lambda r: r["domestic_spot_inr"] / r["parity_inr"]),
        "nav_vs_spot": ln(lambda r: r["nav"] / r["domestic_spot_inr"]),
        "etf_premium": ln(lambda r: r["close"] / r["nav"]),
    }
    total = ln(lambda r: r["close"])
    return {
        "from": pd.Timestamp(t0),
        "to": pd.Timestamp(t1),
        "global_change_pct": 100 * (np.exp(parts["global_price"]) - 1),
        "etf_change_pct": 100 * (np.exp(total) - 1),
        "disconnect_pct_points": 100 * (np.exp(total) - np.exp(parts["global_price"])),
        "parts_log_pct": {k: 100 * v for k, v in parts.items()},
        "residual_log_pct": 100 * (total - sum(parts.values())),
    }
