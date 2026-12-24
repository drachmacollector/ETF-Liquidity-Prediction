"""Reads the yearly fee ratios out of the annual reports: `python -m esw.oilgas.fees` writes `reference/uscf_fees.csv`.

Fee = total income ratio less net income ratio of the table "Ratios to average net assets" = everything the fund paid, after waivers."""

from __future__ import annotations

import re

import pandas as pd

from esw.config import get_settings
from esw.ingest.edgar import html_text
from esw.oilgas.filings import CIK, FOLDER, wanted

NUM = r"\(?\s*[\d.,]+\s*\)?\s*%|-\s*%"


def numbers(text: str) -> list[float]:
    out = []
    for m in re.findall(NUM, text):
        d = re.sub(r"[^\d.]", "", m)
        out.append(float("nan") if not d else (-1 if "(" in m else 1) * float(d))
    return out


def rows(text: str, year: int) -> list[dict]:
    k = [m.start() for m in re.finditer(r"Ratios? to [Aa]verage [Nn]et [Aa]ssets", text)][-1]
    t = text[k : k + 900]
    gross = re.search(r"Total (?:income \(loss\)|income|loss)(.*?)(?:Management|Expenses)", t).group(1)
    net = re.search(r"Net (?:income \(loss\)|income|loss)(.{0,80})", t).group(1)
    out = []
    for i, (g, n) in enumerate(zip(numbers(gross), numbers(net), strict=False)):
        out.append({"year": year - i, "net_fee_pct": round(g - n, 2)})
    return out


def main() -> None:
    s = get_settings()
    out = []
    for t, form, day, acc, doc in wanted(s):
        if form != "10-K":
            continue
        p = s.path("raw") / FOLDER / t / f"{acc}_{doc}"
        for r in rows(html_text(p.read_bytes()), int(day[:4]) - 1):
            if r["net_fee_pct"] == r["net_fee_pct"]:
                out.append({"fund": t, **r, "report": f"10-K filed {day}", "source_url": f"https://www.sec.gov/Archives/edgar/data/{CIK[t]}/{acc.replace('-', '')}/{doc}"})  # fmt: skip
    d = pd.DataFrame(out)
    # first years shorter than a year: the difference is not annualised, the fee lines of the same table are
    for f, y, v in (("BNO", 2010, 0.99), ("UNL", 2009, 1.12)):
        d.loc[d["fund"].eq(f) & d["year"].eq(y), "net_fee_pct"] = v
    spread = d.groupby(["fund", "year"])["net_fee_pct"].agg(lambda x: x.max() - x.min())
    print("largest difference between two reports of the same year:", spread.max(), spread.idxmax())
    d = d.sort_values(["fund", "year", "report"]).drop_duplicates(["fund", "year"], keep="last")
    d.to_csv(s.path("reference") / "uscf_fees.csv", index=False, lineterminator="\n")
    print(d.pivot(index="year", columns="fund", values="net_fee_pct").to_string())


if __name__ == "__main__":
    main()
