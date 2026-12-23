"""P20 G1: how much of an unusual premium goes in 1, 3 and 5 days? The frozen forecast learns from all years since 2010, but gaps
close faster now. Repairs that look only at outcomes already known that evening; chosen on 2014 to 2023, then shown on 2024 to 2026."""

import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
RUN, DEV = "runs/20261223-092953_lockbox_in_all/", "runs/20261222-193050_models_dev/"
K = ["instrument_id", "date"]
dev = pd.concat([pd.read_parquet("data/derived/pricing/pricing_panel.parquet", columns=[*K, "dev_bps", "z"]).query("date < '2024'"),
                 pd.read_parquet("data/held_out/in_all/derived/pricing/pricing_panel.parquet", columns=[*K, "dev_bps", "z"]).query("date >= '2024'")])  # fmt: skip
days = np.sort(dev["date"].unique())


def wmedian(v, w):
    o = np.argsort(v)
    c = np.cumsum(w[o])
    return v[o][np.searchsorted(c, 0.5 * c[-1])]


def table(h):
    d = pd.concat(
        [pd.read_parquet(r + f"oof/dprem_e_h{h}_IN_core.parquet") for r in (DEV, RUN)], ignore_index=True
    )
    d = d.merge(dev, on=K, how="left").sort_values("date", ignore_index=True)
    size = d["dev_bps"].abs()
    d["real"] = -d["d"] * np.sign(d["dev_bps"]) / size
    d["card"] = -d["q50_final"] * np.sign(d["dev_bps"]) / size
    d["simple"] = -d["q50_B-AR"] * np.sign(d["dev_bps"]) / size
    d["size"] = size
    t = np.searchsorted(days, d["date"].to_numpy())
    known = t + h  # the outcome is seen on that evening
    for n in (100, 200, 400):
        k = np.full(len(d), np.nan)
        f = np.full(len(d), np.nan)
        for e in np.unique(t):
            j = np.nonzero((known <= e) & (t < e))[0][-n:]
            if len(j) < 50:
                continue
            r, c, w = d["real"].to_numpy()[j].clip(-3, 3), d["card"].to_numpy()[j], d["size"].to_numpy()[j]
            i = t == e
            k[i] = wmedian(r - c, w)
            f[i] = wmedian(r, w)
        d[f"recent{n}"] = f
        d[f"card+{n}"] = np.clip(d["card"] + k, 0, 1.1)
        d[f"card+half{n}"] = np.clip(d["card"] + 0.5 * k, 0, 1.1)
    d["all"], d["none"] = 1.0, 0.0
    return d


if __name__ == "__main__":
    for h in (1, 3, 5):
        d = table(h)
        cand = ["none", "all", "simple", "card", *[c for c in d if c.startswith(("recent", "card+"))]]
        for name, x in (
            ("2014-19", d[d["date"].between("2014", "2019-12-31")]),
            ("2020-23", d[d["date"].between("2020", "2023-12-31")]),
            ("2024-26", d[d["date"].ge("2024")]),
        ):
            x = x[x["dev_bps"].ge(100) & x[cand].notna().all(axis=1)]
            e = pd.Series({c: ((x[c] - x["real"]).abs() * x["size"]).mean() for c in cand})
            b = pd.Series({c: (x[c] * x["size"]).mean() for c in cand})
            print(
                h,
                name,
                len(x),
                "fell",
                round((x["real"] * x["size"]).mean()),
                "| error:",
                e.round(0).astype(int).to_dict(),
            )
            print("      said:", b.round(0).astype(int).to_dict())
