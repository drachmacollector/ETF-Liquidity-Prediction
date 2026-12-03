"""F10 static context (family CTX)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.features.registry import feature

M = {"US", "IN"}
ASSET_CLASS = {
    "US_COMM_PHYS": "commodity_physical", "IN_GOLD": "commodity_physical", "IN_SILVER": "commodity_physical",
    "US_COMM_FUT": "commodity_futures", "US_BOND": "bond", "IN_DEBT": "bond", "US_INTL": "intl_equity",
    "IN_INTL": "intl_equity", "US_CTRL": "dom_equity", "IN_CTRL": "dom_equity",
}  # fmt: skip


@feature(
    "f10_asset_class",
    "CTX",
    M,
    True,
    0,
    "cat",
    ["instrument.group"],
    "transfer-safe asset class",
    categorical=True,
)
def f10_asset_class(ctx):
    return ctx.df["group"].map(ASSET_CLASS)


@feature("f10_physical", "CTX", M, True, 0, "flag", ["instrument.group"], "1 for physically backed funds")
def f10_physical(ctx):
    return ctx.df["group"].isin(["US_COMM_PHYS", "IN_GOLD", "IN_SILVER"]).astype(float)


@feature("f10_age_log", "CTX", M, True, 0, "log days", ["px_daily"], "log trading days since the first price")
def f10_age_log(ctx):
    return np.log1p(ctx.df.groupby("instrument_id", sort=False).cumcount().astype(float))


@feature(
    "f10_log_aum",
    "CTX",
    {"US"},
    False,
    45,
    "log USD",
    ["nav_daily"],
    "log AUM (NAV x shares) at the last published month end (10th of next month); India AUM unavailable (D-018)",
)
def f10_log_aum(ctx):
    d = ctx.df
    aum = (d["nav"] * d["shares_out"]).where(d["shares_out"] > 0)
    me = (
        pd.DataFrame({"id": d["instrument_id"], "m": d["date"].dt.to_period("M"), "a": aum})
        .dropna()
        .groupby(["id", "m"])["a"]
        .last()
    )
    last_pub = (d["date"] - pd.Timedelta(days=9)).dt.to_period("M") - 1
    key = pd.MultiIndex.from_arrays([d["instrument_id"], last_pub])
    return np.log(pd.Series(me.reindex(key).to_numpy(), index=d.index))


for _c in ("group", "subgroup", "legal_form", "nav_basis"):

    def _f(ctx, c=_c):
        return ctx.df[c].astype("string")

    feature(
        f"f10_{_c}",
        "CTX",
        M,
        False,
        0,
        "cat",
        ["instrument / nav_clock"],
        f"categorical {_c}",
        categorical=True,
    )(_f)


@feature(
    "f10_in_band_regime",
    "CTX",
    {"IN"},
    False,
    0,
    "cat",
    ["band_regime"],
    "India band regime (base rule and initial band)",
    categorical=True,
)
def f10_in_band_regime(ctx):
    return ctx.df["band_regime_code"].astype("string")
