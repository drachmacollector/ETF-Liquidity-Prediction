"""Monitor rules. Pure functions of the pricing panel and the basis table; no file access, no fitted model.

| monitor | fires when | id |
|---|---|---|
| `basis_mispricing` | near future more than BASIS_Z scale units from fair value, same side, BASIS_RUN+ days | underlying |
| `backwardation` | a metal curve that is normally upward sloping has been inverted for BACKW_RUN+ days | underlying |
| `layer1_extreme` | Indian premium over import cost (5-day median) more than LAYER1_Z units from normal | metal |
| `etf_elevated` | ETF premium or discount in the elevated state of Spec §4.17.1 | fund |
| `peer_gap` | premium at least PEER_GAP_BPS above the cheapest liquid fund of the same metal (India) | fund |
| `cheapest_fund` | logged every day: the liquid fund with the lowest premium, i.e. the buyer's view | metal |

Every statistic looks back only, so a row for day t uses data through t. `triggers` returns every firing in the tables
it is given; the caller filters dates.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from esw.config import Settings
from esw.labels.reversion import elevated_state
from esw.pricing.band import baseline_scale

METAL_OF = {"IN_GOLD": "gold", "IN_SILVER": "silver"}
ELEVATED_GROUPS = ("US_COMM_PHYS", "US_COMM_FUT", "IN_GOLD", "IN_SILVER", "IN_INTL")
NAMES = {
    "mcx_gold": "MCX gold", "mcx_silver": "MCX silver", "comex_gold": "COMEX gold",
    "comex_silver": "COMEX silver", "nymex_wti": "WTI crude oil", "nymex_natgas": "US natural gas",
}  # fmt: skip
COLUMNS = ["asof_date", "market", "monitor", "id", "name", "direction", "value", "unit", "threshold", "text"]


@dataclass(frozen=True)
class MonitorParams:
    """Every threshold of the monitors. The first four are the P13 T13.7 values, the ELEV_* and PEER_GAP_BPS
    ones come from settings (§4.23), the rest are choices made here."""

    BASIS_Z: float = 3.0
    BASIS_RUN: int = 2
    BACKW_RUN: int = 3
    LAYER1_Z: float = 3.0
    ELEV_Z: float = 2.0
    ELEV_MIN_BPS: float = 30.0
    PEER_GAP_BPS: float = 50.0
    PEER_MIN_TRADED_VALUE: float = 1e6  # INR 10 lakh a day (20-day median) counts as liquid
    ADV_WIN: int = 20
    CONTANGO_WIN: int = 250  # "normally in contango": median term slope of the days before is positive
    CONTANGO_MIN: int = 60
    BASE_WIN: int = 60
    BASE_MIN: int = 40
    SCALE_WIN: int = 250
    SCALE_MIN: int = 120
    SCALE_FLOOR_BPS: float = 5.0

    @classmethod
    def from_settings(cls, s: Settings) -> MonitorParams:
        p, v = s.params, s.params_v2
        return cls(
            ELEV_Z=v.ELEV_Z, ELEV_MIN_BPS=v.ELEV_MIN_BPS, PEER_GAP_BPS=v.PEER_GAP_BPS, BASE_WIN=p.BASE_WIN,
            BASE_MIN=p.BASE_MIN, SCALE_WIN=p.SCALE_WIN, SCALE_MIN=p.SCALE_MIN, SCALE_FLOOR_BPS=p.SCALE_FLOOR_BPS,
        )  # fmt: skip


def run_length(flag: pd.Series, by: pd.Series) -> pd.Series:
    """Consecutive True rows up to and including each row, within `by`."""
    f = flag.fillna(False).astype(bool)
    block = (~f).groupby(by).cumsum()
    return f.astype(int).groupby([by, block]).cumsum()


def _market(underlying: pd.Series) -> np.ndarray:
    return np.where(underlying.str.startswith("mcx_"), "IN", "US")


def _frame(d: pd.DataFrame, **cols) -> pd.DataFrame:
    out = pd.DataFrame({"asof_date": d["date"]}).assign(**cols)
    return out.reindex(columns=COLUMNS).reset_index(drop=True)


def _texts(fmt: str, *cols) -> list[str]:
    return [fmt.format(*r) for r in zip(*cols, strict=True)]


def basis_mispricing(basis: pd.DataFrame, p: MonitorParams) -> pd.DataFrame:
    b = basis.sort_values(["underlying", "date"])
    z = b["mispr_z"].where(~b["expiry_excluded"].astype(bool))
    run = run_length(z > p.BASIS_Z, b["underlying"]) + run_length(z < -p.BASIS_Z, b["underlying"])
    d = b.assign(z=z, run=run)[run >= p.BASIS_RUN]
    side = np.where(d["z"] > 0, "dear", "cheap")
    name = d["underlying"].map(NAMES).fillna(d["underlying"])
    return _frame(
        d, market=_market(d["underlying"]), monitor="basis_mispricing", id=d["underlying"], name=name,
        direction=side, value=d["z"], unit="scale units", threshold=p.BASIS_Z,
        text=_texts(
            "{} futures are {} against fair value: {:+.0f} bps, usual level {:+.0f} bps, for {} days in a row.",
            name, side, d["mispr_bps"], d["mispr_b"], d["run"],
        ),
    )  # fmt: skip


def backwardation(basis: pd.DataFrame, p: MonitorParams) -> pd.DataFrame:
    """Inverted curve = next contract below the near one, both settled at the same moment. Only underlyings with a next
    contract qualify: the COMEX front month against the London price is a comparison across 3 to 7 hours, and on
    2005-2019 data that rule fired on a third of all days."""
    b = basis[basis["underlying"].str.contains("gold|silver") & basis["F2"].notna()]
    b = b.sort_values(["underlying", "date"])
    u = b["underlying"]
    usual = b.groupby("underlying")["slope"].transform(
        lambda s: s.rolling(p.CONTANGO_WIN, min_periods=p.CONTANGO_MIN).median().shift(1)
    )
    run = run_length(b["slope"] < 0, u)
    d = b.assign(run=run)[(run >= p.BACKW_RUN) & (usual > 0)]
    name = d["underlying"].map(NAMES).fillna(d["underlying"])
    return _frame(
        d, market=_market(d["underlying"]), monitor="backwardation", id=d["underlying"], name=name,
        direction="inverted", value=d["run"].astype(float), unit="days", threshold=float(p.BACKW_RUN),
        text=_texts(
            "{}: the later contract is cheaper than the near one for {} days in a row, unusual for this metal: "
            "a sign that metal is scarce now.",
            name, d["run"],
        ),
    )  # fmt: skip


def layer1_extreme(panel: pd.DataFrame, p: MonitorParams) -> pd.DataFrame:
    x = panel[panel["group"].isin(METAL_OF)]
    x = x.assign(metal=x["group"].map(METAL_OF)).groupby(["metal", "date"])["lp_bps_med5"].median()
    out = []
    for metal, g in x.reset_index().groupby("metal"):
        g = g.sort_values("date").reset_index(drop=True)
        v = g["lp_bps_med5"]
        s = baseline_scale(v, v.notna(), p.BASE_WIN, p.BASE_MIN, p.SCALE_WIN, p.SCALE_MIN, p.SCALE_FLOOR_BPS)
        d = g.join(s[["b_bps", "z"]])[s["z"].abs() > p.LAYER1_Z]
        side = np.where(d["z"] > 0, "above", "below")
        out.append(
            _frame(
                d, market="IN", monitor="layer1_extreme", id=metal, name=f"Indian {metal}", direction=side,
                value=d["z"], unit="scale units", threshold=p.LAYER1_Z,
                text=_texts(
                    "Local " + metal + " is {:+.0f} bps against import cost (5-day median), well {} its usual {:+.0f} bps.",
                    d["lp_bps_med5"], side, d["b_bps"],
                ),
            )
        )  # fmt: skip
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=COLUMNS)


def _tickers(ids: pd.Series, ticker: dict[str, str] | None) -> pd.Series:
    return ids.map(lambda i: (ticker or {}).get(i, i))


def etf_elevated(panel: pd.DataFrame, p: MonitorParams, ticker=None) -> pd.DataFrame:
    x = panel[panel["group"].isin(ELEVATED_GROUPS)].reset_index(drop=True)
    e = elevated_state(
        x["prem_bps"], x["b_bps"], x["s_bps"], x["band_lo_bps"], x["band_hi_bps"], p.ELEV_Z, p.ELEV_MIN_BPS, x["valid"]
    )  # fmt: skip
    d = x[["instrument_id", "date", "market", "prem_bps", "b_bps"]].join(e[["z", "direction"]])[e["E"]]
    name = _tickers(d["instrument_id"], ticker)
    side = np.where(d["direction"] > 0, "above", "below")
    return _frame(
        d, market=d["market"], monitor="etf_elevated", id=d["instrument_id"], name=name, direction=side,
        value=d["z"], unit="scale units", threshold=p.ELEV_Z,
        text=_texts(
            "{} closed {:+.0f} bps against its NAV, unusually far {} its normal {:+.0f} bps.",
            name, d["prem_bps"], side, d["b_bps"],
        ),
    )  # fmt: skip


def peer_view(panel: pd.DataFrame, p: MonitorParams, ticker=None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(`peer_gap` firings, `cheapest_fund` daily rows) for Indian gold and silver ETFs."""
    x = panel[panel["group"].isin(METAL_OF)].sort_values(["instrument_id", "date"])
    adv = x.groupby("instrument_id")["traded_value"].transform(
        lambda s: s.fillna(0).rolling(p.ADV_WIN, min_periods=p.ADV_WIN).median()
    )
    x = x[x["valid"].astype(bool) & x["prem_bps"].notna() & (adv >= p.PEER_MIN_TRADED_VALUE)]
    x = x.assign(metal=x["group"].map(METAL_OF), name=_tickers(x["instrument_id"], ticker))
    x = x.sort_values(["metal", "date", "prem_bps", "instrument_id"])
    g = x.groupby(["metal", "date"])
    x["low"], x["low_name"], x["n"] = (
        g["prem_bps"].transform("first"), g["name"].transform("first"), g["name"].transform("size"),
    )  # fmt: skip
    x["gap"] = x["prem_bps"] - x["low"]
    d = x[x["gap"] >= p.PEER_GAP_BPS]
    rich = _frame(
        d, market="IN", monitor="peer_gap", id=d["instrument_id"], name=d["name"], direction="dear",
        value=d["gap"], unit="bps", threshold=p.PEER_GAP_BPS,
        text=_texts(
            "{} costs {:.0f} bps more, against its NAV, than {}, the cheapest liquid {} ETF.",
            d["name"], d["gap"], d["low_name"], d["metal"],
        ),
    )  # fmt: skip
    c = x[(x["n"] >= 2) & ~x.duplicated(["metal", "date"])].copy()
    c["high"] = c.set_index(["metal", "date"]).index.map(g["prem_bps"].max())
    cheap = _frame(
        c, market="IN", monitor="cheapest_fund", id=c["metal"], name=c["name"], direction="cheapest",
        value=c["prem_bps"], unit="bps", threshold=np.nan,
        text=_texts(
            "Cheapest liquid {} ETF to buy: {} at {:+.0f} bps to NAV; the dearest of {} funds is at {:+.0f} bps.",
            c["metal"], c["name"], c["prem_bps"], c["n"], c["high"],
        ),
    )  # fmt: skip
    return rich, cheap


def triggers(
    panel: pd.DataFrame, basis: pd.DataFrame | None, p: MonitorParams, ticker: dict[str, str] | None = None
) -> pd.DataFrame:
    """All monitor rows of the given tables, sorted."""
    parts = [layer1_extreme(panel, p), etf_elevated(panel, p, ticker), *peer_view(panel, p, ticker)]
    if basis is not None and len(basis):
        parts += [basis_mispricing(basis, p), backwardation(basis, p)]
    parts = [x for x in parts if len(x)]
    if not parts:
        return pd.DataFrame(columns=COLUMNS)
    return pd.concat(parts, ignore_index=True).sort_values(
        ["asof_date", "market", "monitor", "id"], ignore_index=True
    )
