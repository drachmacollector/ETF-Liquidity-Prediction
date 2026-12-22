"""P13 exploration (development data only): grams of gold per unit implied by the ETF price and by the NAV.

A gold ETF starts at about 1 g (or 0.5 g) per unit and loses its running cost each year, so the implied grams
should fall smoothly by 0.5 to 1% a year. A bulge means the price or the NAV was off the local gold price.
Model estimate for internal research. Not investment advice.
"""

import pandas as pd

pd.set_option("display.width", 220)
w = pd.read_parquet("data/derived/waterfall/waterfall_daily.parquet")
w = w[(w["date"] <= "2023-12-31") & w["group"].eq("IN_GOLD") & w["valid"]].copy()
t = pd.read_parquet("data/curated/instrument.parquet").set_index("instrument_id")["ticker"]
w["fund"] = w["instrument_id"].map(t)
w["y"] = w["date"].dt.year
D = w["domestic_spot_inr"] / 10
F = w["F1"] / 10
w["px_g"], w["nav_g"], w["par_g"] = w["close"] / D, w["nav"] / D, w["nav"] / (w["parity_inr"] / 10)
big = [
    "GOLDBEES",
    "GOLD1",
    "HDFCGOLD",
    "SBIGOLD",
    "GOLDBETA",
    "AXISGOLD",
    "GOLDIETF",
    "GOLDAXIS",
    "RELGOLD",
    "QGOLDHALF",
    "LICMFGOLD",
    "BSLGOLDETF",
]
for c, name in (
    ("px_g", "ETF price / local gold (g per unit)"),
    ("nav_g", "NAV / local gold"),
    ("par_g", "NAV / import parity"),
):
    p = w.pivot_table(index="fund", columns="y", values=c, aggfunc="median").reindex(big).dropna(how="all")
    norm = p.div(p.apply(lambda r: r.dropna().iloc[0], axis=1), axis=0)
    print(name, "(relative to the fund's first year)")
    print((100 * norm).round(1).to_string())
print(
    w.pivot_table(index="fund", columns="y", values="px_g", aggfunc="median")
    .reindex(big)
    .round(4)
    .to_string()
)
