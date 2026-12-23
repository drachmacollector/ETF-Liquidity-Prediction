"""All tables of P23 from `data/derived/afternoon/cases.parquet` (made by `esw.afternoon.run`)."""

from __future__ import annotations

import pandas as pd

from esw.afternoon import study as S
from esw.config import get_settings

APRIL = pd.Timestamp("2026-04-01")


def load() -> pd.DataFrame:
    return pd.read_parquet(get_settings().path("derived") / "afternoon" / "cases.parquet")


def table(o: pd.DataFrame, seed: int) -> pd.DataFrame:
    """One row per test, metal, group of cases and kind of result."""
    first = o.groupby(["test", "event"])["date"].transform("min")
    rows = []
    for test, y in o.groupby("test", sort=False):
        f = first[y.index]
        old = test.startswith("E1")
        groups = {"all": y["date"].notna()}
        if old:
            groups |= {
                "clean": ~y["special"] & ~y["split"],
                "without price limits": ~y["at_limit"],
                "without March to May 2020": ~f.between("2020-03-01", "2020-05-31"),
                "at least 50 trades": y["trades"].ge(50),
                "2010 to 2016": f.lt("2017"),
                "2017 to 2023": f.ge("2017"),
            }
        else:
            groups |= {
                "without the three storm months": ~S.is_storm(f),
                "since April 2026": y["date"].ge(APRIL),
            }
        for metal, k in (("both", y["metal"].notna()), ("gold", y["metal"].eq("gold")), ("silver", y["metal"].eq("silver"))):  # fmt: skip
            for g, i in groups.items():
                z = y[k & i].copy()
                z["faster_20"] = z["now_20"] - z["next_20"]
                z["now_same_20"] = z["now_20"].where(z["next_20"].notna())
                z["holder_double_20"] = 2 * z["holder_20"] - z["gross_20"]  # trading costs twice as high
                for col in (
                    "now_20",
                    "now_same_20",
                    "next_20",
                    "faster_20",
                    "holder_20",
                    "holder_double_20",
                    "open_20",
                    "avg_20",
                    "now_1",
                    "now_5",
                    "big_20",
                ):
                    if col in z and z[col].notna().any():
                        rows.append({"test": test, "metal": metal, "cases": g, "result": col} | S.summary(z, col, seed))  # fmt: skip
    return pd.DataFrame(rows)


def verdict(t: pd.DataFrame) -> dict:
    """Pass marks of config/afternoon_rule.md section 3."""
    a = t[t["metal"].eq("both") & t["cases"].eq("all") & t["test"].eq("E1")].set_index("result")
    e1, e2 = a.loc["now_20"], a.loc["faster_20"]
    return {"E1": bool(e1["rupees"] > 0 and e1["low"] > 0 and e1["better"] >= 0.6 * e1["episodes"]), "E2": bool(e2["rupees"] > 0 and e2["low"] > 0)}  # fmt: skip


def main() -> None:
    s, o = get_settings(), load()
    t = table(o, s.params.SEED)
    t.to_csv(s.path("derived") / "afternoon" / "table.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_columns", 30)
    print(t.round(0).to_string())
    print(verdict(t))


if __name__ == "__main__":
    main()
