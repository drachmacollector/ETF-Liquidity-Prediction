"""All tables of P24 from the cases in `data/derived/contra/` (made by `esw.contra.run`). Rupees are on Rs 1 lakh, per episode."""

from __future__ import annotations

import numpy as np
import pandas as pd

from esw.config import get_settings
from esw.evaluation.bootstrap import mean_boot

STORMS = ("2025-10", "2026-01", "2026-02")
APRIL = pd.Timestamp("2026-04-01")
LEVEL = {"A": 95.0, "B": 98.3, "C": 98.3}
REPS = 10000


def summary(o: pd.DataFrame, col: str, seed: int, level: float = 95.0) -> dict:
    """Average per episode in rupees on Rs 1 lakh; range over the months in which episodes began."""
    y = o[pd.to_numeric(o[col], errors="coerce").notna()] if len(o) else o
    if y.empty:
        return {"cases": 0, "episodes": 0}
    e = y.assign(v=10 * y[col].astype(float)).groupby("event").agg(v=("v", "mean"), d=("date", "min"))
    out = {"cases": len(y), "episodes": len(e), "positive": int((e["v"] > 0).sum()), "rupees": e["v"].mean()}
    if len(e) > 2:
        b = mean_boot(e[["v"]].to_numpy(), e["d"].dt.to_period("M").astype(str), REPS, seed)[:, 0]
        out |= {"low": np.percentile(b, (100 - level) / 2), "high": np.percentile(b, 100 - (100 - level) / 2)}
    return out | {"middle": e["v"].median(), "worst episode": e["v"].min(), "worst case": 10 * y[col].min()}


def storm(o: pd.DataFrame) -> pd.Series:
    """Episodes that began in one of the three storm months."""
    return o.groupby("event")["date"].transform("min").dt.strftime("%Y-%m").isin(STORMS)


def groups(o: pd.DataFrame, period: str) -> dict:
    first = o.groupby("event")["date"].transform("min")
    g = {"all": first.notna(), "gold": o["metal"].eq("gold"), "silver": o["metal"].eq("silver")}
    if period == "choice":
        return g | {
            "without March to May 2020": ~first.between("2020-03-01", "2020-05-31"),
            "2015 to 2020": first.lt("2021"),
            "2021 to 2023": first.ge("2021"),
        }
    s = storm(o)
    return g | {"without the three storm months": ~s, "gold, without the storms": ~s & g["gold"], "silver, without the storms": ~s & g["silver"],
                "since 1 April 2026": o["date"].ge(APRIL)}  # fmt: skip


def trade_table(o: pd.DataFrame, seed: int) -> pd.DataFrame:
    rows = []
    for (period, size, rule), y in o.groupby(["period", "size", "rule"]):
        m, lv = y[y["kind"].eq("main")].copy(), LEVEL[rule]
        key = {"period": period, "size": size, "rule": rule}
        for name, on in groups(m, period).items():
            rows.append(key | {"what": name} | summary(m[on], "net", seed, lv))
        busy = m["trades_in"].ge(50) & m["trades_out"].ge(50)
        rows.append(
            key | {"what": "at least 50 trades in the ETF at both ends"} | summary(m[busy], "net", seed, lv)
        )
        m["double"], both = m["net"] - m["cost"], m[m["net_other"].notna()]
        rows.append(key | {"what": "costs doubled"} | summary(m, "double", seed, lv))
        rows.append(
            key | {"what": "same trades, night price of the future"} | summary(m, "net_night", seed, lv)
        )
        rows.append(key | {"what": "future, cases with another big ETF"} | summary(both, "net", seed, lv))
        rows.append(
            key | {"what": "another big ETF instead, same cases"} | summary(both, "net_other", seed, lv)
        )
        m["halved"] = m["net"] + m["cost"] / 2
        rows.append(key | {"what": "costs halved"} | summary(m, "halved", seed, lv))
        for where, z in (("", m), (", without the storms", m[~storm(m)])):
            best = z.groupby("event")["net"].mean().nlargest(3).index
            rows.append(
                key
                | {"what": f"without the three best episodes{where}"}
                | summary(z[~z["event"].isin(best)], "net", seed, lv)
            )
        calm = both[~storm(both)] if period == "second" else both.iloc[:0]
        if len(calm):
            rows.append(
                key | {"what": "future, same cases, without the storms"} | summary(calm, "net", seed, lv)
            )
            rows.append(
                key
                | {"what": "another big ETF, same cases, without the storms"}
                | summary(calm, "net_other", seed, lv)
            )
        for kind in y["kind"].unique():
            if kind != "main":
                rows.append(
                    key | {"what": f"check: {kind}"} | summary(y[y["kind"].eq(kind)], "net", seed, lv)
                )
    return pd.DataFrame(rows)


def parts_table(o: pd.DataFrame) -> pd.DataFrame:
    """Where the result comes from, average per episode, rupees on Rs 1 lakh. `rest` = future against the metal in the fund: cost of the next
    contracts, change of the Indian premium, estimate error."""
    m = o[o["kind"].eq("main")].copy()
    m["rest"] = m["price_gain"] - m["gap_closed"]
    cols = ["gap", "gap_closed", "rest", "interest", "cost", "net"]
    rows = []
    for k, y in m.groupby(["period", "size", "rule"]):
        for name, z in (("all", y), ("without the storms", y[~storm(y)])):
            for metal in ("both", "gold", "silver"):
                q = z if metal == "both" else z[z["metal"].eq(metal)]
                if len(q):
                    rows.append(dict(zip(("period", "size", "rule"), k, strict=True)) | {"cases": name, "metal": metal, "episodes": q["event"].nunique()}
                                | (10 * q.groupby("event")[cols].mean().mean()).to_dict())  # fmt: skip
    return pd.DataFrame(rows)


def verdict(t: pd.DataFrame) -> dict:
    """Pass marks of config/contra_rule.md, part A."""
    t, out = t[t["size"].eq("Rs 1 lakh")].set_index(["period", "rule", "what"]), {}
    for r in LEVEL:
        c = t.loc[("choice", r, "all")]
        ok = bool(c["rupees"] > 0 and c["low"] > 0)
        key = ("second", r, "without the three storm months")
        later = bool(t.loc[key]["rupees"] > 0) if key in t.index else None
        out[r] = {"choice": ok, "second": later, "holds": None if later is None else ok and later}
    return out


def unit_table(p: pd.DataFrame, seed: int) -> pd.DataFrame:
    """Part B: signal days by years and metal; days without proof are never in the other rows."""
    from esw.contra import units as U

    rows = []
    kinds = {
        "rule": (U.signal_days(p), {"before costs": "edge_gross", "after costs": "edge_10_high", "after costs, metal at 0.10%": "edge_10_low",
                                    "5% of the trading": "edge_5_high", "metal a day later, hedged": "edge_next_10_high"}),
        "rule, limit 0.5%": (U.signal_days(p, 50.0), {"after costs": "edge_10_high"}),
        "rule, limit 2%": (U.signal_days(p, 200.0), {"after costs": "edge_10_high"}),
        "dearer of NAV and metal": (U.dearer_days(p), {"before costs": "top_gross", "after costs": "top_rule", "after costs, sold in small orders": "top_small"}),
    }  # fmt: skip
    for kind, (x, cols) in kinds.items():
        x = x.assign(storm=storm(x))
        ok = ~x["no_proof"]
        old = x["date"].dt.year.le(2023)
        groups = {"2015 to 2023": ok & old, "2024 to 2026": ok & ~old, "2024 to 2026 without the three storm months": ok & ~old & ~x["storm"],
                  "three storm months, days with units": ok & x["storm"], "since 1 April 2026": ok & x["date"].ge(APRIL), "silver, 9 to 27 October 2025, no proof": ~ok}  # fmt: skip
        for g, on in groups.items():
            for metal in ("both", "gold", "silver"):
                y = x[on] if metal == "both" else x[on & x["metal"].eq(metal)]
                for name, c in cols.items():
                    if len(y):
                        share = "rupees_5" if "_5_" in c else "rupees_10"
                        crore = None if "gross" in c else (y[share] * y[c] / 1e4).sum() / 1e7
                        rows.append({"kind": kind, "years": g, "metal": metal, "result": name} | summary(y, c, seed) | {"Rs crore": crore})  # fmt: skip
    return pd.DataFrame(rows)


def load_cases() -> pd.DataFrame:
    d = get_settings().path("derived") / "contra"
    return pd.concat([pd.read_parquet(p) for p in sorted(d.glob("cases_*.parquet"))], ignore_index=True)


def main() -> None:
    s, o = get_settings(), load_cases()
    d, t, p = s.path("derived") / "contra", trade_table(o, s.params.SEED), parts_table(o)
    t.to_csv(d / "trade_table.csv", index=False)
    p.to_csv(d / "parts_table.csv", index=False)
    pd.set_option(
        "display.width", 230, "display.max_rows", 400, "display.max_columns", 30, "display.max_colwidth", 60
    )
    print(t.round(0).to_string())
    print(p.round(0).to_string())
    print(verdict(t))
    u = unit_table(pd.read_parquet(d / "units_days.parquet"), s.params.SEED)
    u.to_csv(d / "unit_table.csv", index=False)
    print(u.round(1).to_string())


if __name__ == "__main__":
    main()
