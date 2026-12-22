"""F11 basis and carry (family BAS, P15 T15.2): spot against futures of the fund's underlying.

`ctx.basis` holds, per row, the latest basis row of the mapped underlying known by the decision time. One day's
mispricing mixes prices taken hours apart, so levels use 5-day medians; `f11_curve_carry` compares two futures of the
same evening and has no such noise.
"""

from __future__ import annotations

import pandas as pd

from esw.features.registry import feature
from esw.features.util import roll, shift

M = {"US", "IN"}
SRC = ["basis_daily"]
BY_GROUP = {"IN_GOLD": "mcx_gold", "IN_SILVER": "mcx_silver"}
BY_FUND = {
    "US:GLD": "comex_gold", "US:IAU": "comex_gold", "US:GLDM": "comex_gold", "US:SLV": "comex_silver",
    "US:USO": "nymex_wti", "US:USL": "nymex_wti", "US:DBO": "nymex_wti", "US:BNO": "nymex_wti",
    "US:UGA": "nymex_wti", "US:UNG": "nymex_natgas", "US:UNL": "nymex_natgas",
}  # fmt: skip


def underlying_of(df: pd.DataFrame) -> pd.Series:
    """Basis underlying of each row; null for baskets, grains, copper and everything that is not a commodity."""
    return df["instrument_id"].map(BY_FUND).fillna(df["group"].map(BY_GROUP))


def _med5(ctx, col: str) -> pd.Series:
    return roll(ctx.df, ctx.basis[col].astype(float), 5, "median", 3)


@feature(
    "f11_mispr_z",
    "BAS",
    M,
    True,
    250,
    "z",
    SRC,
    "future against fair value (spot + interest), in units of its own noise",
)
def f11_mispr_z(ctx):
    return ctx.basis["mispr_z"]


@feature("f11_mispr_med5", "BAS", M, False, 5, "bps", SRC, "future against fair value, 5-day median")
def f11_mispr_med5(ctx):
    return ctx.basis["mispr_med5"]


@feature(
    "f11_carry_spr",
    "BAS",
    M,
    True,
    5,
    "% a year",
    SRC,
    "yield implied by future and spot minus the T-bill yield, 5-day median",
)
def f11_carry_spr(ctx):
    return _med5(ctx, "carry_spr")


@feature("f11_carry_spr_z", "BAS", M, True, 250, "z", SRC, "carry spread against its own history")
def f11_carry_spr_z(ctx):
    return ctx.basis["carry_z"]


@feature(
    "f11_slope",
    "BAS",
    M,
    True,
    1,
    "% a year",
    SRC,
    "next contract against near contract; no COMEX (front month only)",
)
def f11_slope(ctx):
    return ctx.basis["slope"]


@feature(
    "f11_curve_carry",
    "BAS",
    M,
    False,
    1,
    "% a year",
    SRC,
    "term slope minus the T-bill yield: below 0 = futures cheap to hold",
)
def f11_curve_carry(ctx):
    return ctx.basis["slope"] - ctx.basis["r"]


@feature(
    "f11_backw_run",
    "BAS",
    M,
    True,
    20,
    "days",
    SRC,
    "days in a row with the future below spot or the next contract below the near one",
)
def f11_backw_run(ctx):
    return ctx.basis["backw_run"].clip(upper=20)


@feature(
    "f11_days_to_expiry", "BAS", M, False, 1, "days", SRC, "calendar days to the expiry of the near contract"
)
def f11_days_to_expiry(ctx):
    return ctx.basis["d1"]


@feature(
    "f11_gap_in_us",
    "BAS",
    {"IN"},
    False,
    5,
    "bps",
    SRC,
    "MCX mispricing minus COMEX mispricing: the Indian part",
)
def f11_gap_in_us(ctx):
    return ctx.basis["gap_in_us_bps"]


@feature(
    "f11_basis_vol20",
    "BAS",
    M,
    False,
    21,
    "bps",
    SRC,
    "standard deviation of daily changes of the mispricing over 20 days",
)
def f11_basis_vol20(ctx):
    v = ctx.basis["mispr_bps"]
    return roll(ctx.df, v - shift(ctx.df, v, 1), 20, "std", 10)
