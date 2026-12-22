"""Median premium and traded value by gold ETF and year; which gold price the NAV follows (development data)."""

import numpy as np
import pandas as pd

pd.set_option("display.width", 200)
w = pd.read_parquet("data/derived/waterfall/waterfall_daily.parquet")
w = w[w["date"].le("2023-12-31") & w["group"].eq("IN_GOLD") & w["nav"].notna() & w["close"].gt(0)].copy()
ticker = pd.read_parquet("data/curated/instrument.parquet").set_index("instrument_id")["ticker"]
w["fund"], w["year"] = w["instrument_id"].map(ticker), w["date"].dt.year
w["prem"], w["lakh"] = 1e4 * (w["close"] / w["nav"] - 1), w["traded_value"] / 1e5
print("Median premium, bps")
print(w.pivot_table(index="fund", columns="year", values="prem", aggfunc="median").round(0).to_string())
print("Median traded value, INR lakh a day")
print(w.pivot_table(index="fund", columns="year", values="lakh", aggfunc="median").round(1).to_string())

s = pd.read_parquet("data/curated/series_daily.parquet")
comex = s[s["series_id"].eq("gold_usd_fut")].set_index("date")["value"]
lbma = s[s["series_id"].eq("gold_usd_navimpl")].set_index("date")["value"]
for fund in ("HDFCGOLD", "GOLD1", "GOLDBEES"):
    d = w[w["fund"].eq(fund)].set_index("date").sort_index()
    x = {"nav": d["nav"], "etf_price": d["close"], "local_spot": d["domestic_spot_inr"]}
    for name, g in (("comex", comex), ("lbma_pm", lbma)):
        x[f"{name}_same_day"] = g.reindex(d.index).ffill()
        x[f"{name}_day_before"] = x[f"{name}_same_day"].shift()
    r = np.log(pd.DataFrame(x)).diff().clip(-0.05, 0.05).dropna()
    print(fund, "correlation of the daily NAV move with:", r.corr()["nav"].drop("nav").round(2).to_dict())
