"""P14: targets v2 -> `data/derived/labels/{targets_v2,targets_layer1,targets_basis,episodes_v2}.parquet`.

| table | one row per | targets |
|---|---|---|
| `targets_v2` | fund and day | `rev_h*`, `rev_full_h*`, `dprem_h*` on the premium; the same on the adjusted premium (`_adj`); `y_h*`, `y_comp_h*` |
| `targets_layer1` | metal and Indian trading day | `lp_rev_h*`, `lp_rev_full_h*`, `dlp_h*` on the 5-day median Indian premium |
| `targets_basis` | underlying and day | `bas_rev_h*`, `bas_rev_full_h*`, `dmispr_h*` on the near contract's mispricing |
| `episodes_v2` | Layer-1 and basis episode | same rules as the ETF episodes (§4.6) |

Usual level, spread and band come with the input tables (backward-looking). Targets look ahead at most 5 trading days.
Basis targets are never measured across a contract roll. All dates are built; reports show results for development
periods and counts only for the held-out ones.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from esw.config import Settings, get_settings
from esw.labels.build import op_event_triggers
from esw.labels.composite import composite_targets
from esw.labels.episodes import LabelParams, label_instrument
from esw.labels.reversion import panel_targets

KEY = ["instrument_id", "date"]
STATE = ["scorable", "dev_bps", "z", "excess_bps", "E", "direction", "dir_conflict"]


def _read(settings: Settings, name: str, columns=None) -> pd.DataFrame:
    return pd.read_parquet(settings.path("derived") / f"{name}.parquet", columns=columns)


def etf_targets(settings: Settings) -> pd.DataFrame:
    v2 = settings.params_v2
    cols = [*KEY, "market", "group", "valid", "prem_bps", "b_bps", "s_bps", "band_lo_bps", "band_hi_bps"]
    p = _read(settings, "pricing/pricing_panel", cols).sort_values(KEY, ignore_index=True)
    cal = pd.read_parquet(settings.path("curated") / "calendar.parquet")
    cal = cal[cal["is_trading"]]
    parts = []
    for m, mic in (("US", "XNYS"), ("IN", "XNSE")):
        days = pd.DatetimeIndex(sorted(cal[cal["market"].eq(mic)]["date"]))
        parts.append(panel_targets(p[p["market"].eq(m)], v2, calendar=days))
    out = p[[*KEY, "market", "group", "prem_bps"]].join(pd.concat(parts))

    a = _read(
        settings,
        "waterfall/fairnav_daily",
        [*KEY, "prem_adj_bps", *(f"adj_{c}" for c in "bs"), "adj_lo", "adj_hi"],
    )
    a = a[a["instrument_id"].isin(a.loc[a["prem_adj_bps"].notna(), "instrument_id"].unique())]
    a = a.sort_values(KEY, ignore_index=True)
    t = panel_targets(
        a, v2, "prem_adj_bps", "adj_b", "adj_s", "adj_lo", "adj_hi", valid_col=None,
        names=("rev_adj", "rev_full_adj", "dprem_adj"),
    )  # fmt: skip
    t = t.rename(columns={c: f"{c}_adj" for c in STATE})
    out = out.merge(a[KEY].join(t), on=KEY, how="left")

    lab = _read(settings, "labels/daily_labels", [*KEY, "eligible", "y_h1", "y_h3", "y_h5"])
    ev = op_event_triggers(settings, p)
    lab = lab.join(composite_targets(lab, ev, v2.HORIZONS))
    return out.merge(lab, on=KEY, how="left", validate="1:1")


def layer1_targets(settings: Settings) -> pd.DataFrame:
    x = _read(settings, "waterfall/layer1_daily").sort_values(["metal", "date"], ignore_index=True)
    x["instrument_id"] = "L1:" + x["metal"]
    t = panel_targets(
        x, settings.params_v2, "lp_bps_med5", "lp_b", "lp_s", "lp_lo", "lp_hi", valid_col=None,
        names=("lp_rev", "lp_rev_full", "dlp"),
    )  # fmt: skip
    return x[["instrument_id", "metal", "date", "lp_bps", "lp_bps_med5", "lp_null_reason"]].join(t)


def basis_targets(settings: Settings) -> pd.DataFrame:
    b = _read(settings, "basis/basis_daily").sort_values(["underlying", "date"], ignore_index=True)
    b["instrument_id"] = "BAS:" + b["underlying"]
    t = panel_targets(
        b, settings.params_v2, "mispr_bps", "mispr_b", "mispr_s", "mispr_lo", "mispr_hi", valid_col=None,
        exclude_col="expiry_excluded", segment_col="contract_id_1", names=("bas_rev", "bas_rev_full", "dmispr"),
    )  # fmt: skip
    keep = ["instrument_id", "underlying", "date", "contract_id_1", "mispr_bps", "expiry_excluded"]
    return b[keep].join(t)


def _episodes(x: pd.DataFrame, value: str, layer: str, p: LabelParams) -> pd.DataFrame:
    rows = []
    for iid, g in x.groupby("instrument_id"):
        g = g.sort_values("date").reset_index(drop=True)
        v = g[value].to_numpy(float)
        daily, eps = label_instrument(v, np.isfinite(v), p)
        dev = daily["dev_lab_bps"].to_numpy()
        for k, e in enumerate(eps):
            i, j = e["onset"], e["end"]
            top = i + int(np.nanargmax(np.abs(dev[i : j + 1])))
            rows.append(
                {
                    "episode_id": f"{iid}#{k}", "instrument_id": iid, "layer": layer, "onset": g["date"][i],
                    "end": g["date"][j], "n_days": j - i + 1, "direction": "PREMIUM" if e["sign"] > 0 else "DISCOUNT",
                    "peak_date": g["date"][top], "peak_dev_bps": dev[top], "peak_value_bps": v[top],
                    "structural": e["structural"],
                }
            )  # fmt: skip
    return pd.DataFrame(rows)


def build_targets_v2(settings: Settings | None = None) -> dict[str, pd.DataFrame]:
    settings = settings or get_settings()
    out = settings.path("derived") / "labels"
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=3) as pool:  # independent tables
        jobs = {
            "targets_v2": pool.submit(etf_targets, settings),
            "targets_layer1": pool.submit(layer1_targets, settings),
            "targets_basis": pool.submit(basis_targets, settings),
        }
        res = {k: j.result() for k, j in jobs.items()}
    p = LabelParams.from_settings(settings.params)
    bas = res["targets_basis"]
    res["episodes_v2"] = pd.concat(
        [
            _episodes(res["targets_layer1"], "lp_bps_med5", "LAYER1", p),
            _episodes(bas.assign(v=bas["mispr_bps"].mask(bas["expiry_excluded"])), "v", "BASIS", p),
        ],
        ignore_index=True,
    )
    for k, x in res.items():
        x.to_parquet(out / f"{k}.parquet", index=False)
    return res
