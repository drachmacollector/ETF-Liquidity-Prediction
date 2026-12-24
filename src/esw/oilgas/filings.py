"""Annual reports of the five USCF funds and USO's notices of 2020 from SEC EDGAR: `python -m esw.oilgas.filings`.

Each annual report holds three years of fee ratios, so every third year is enough; the reports for 2020 to 2025 are taken
one by one for the texts on what the funds hold and how fast they change contracts."""

from __future__ import annotations

import json

from esw.config import get_settings
from esw.ingest.edgar import Edgar

CIK = {"USO": 1327068, "UNG": 1376227, "BNO": 1472494, "USL": 1405528, "UNL": 1405513}
YEARS = {2008, 2009, 2012, 2015, 2018, 2019, 2020, 2021, 2023, 2025}  # reporting years
FOLDER = "us_uscf_filings"


def wanted(settings) -> list[tuple[str, str, str, str]]:
    out = []
    for t, cik in CIK.items():
        f = json.loads((settings.path("raw") / "sec_edgar" / "submissions" / f"CIK{cik:010d}.json").read_text())["filings"]["recent"]  # fmt: skip
        for form, day, acc, doc, rep in zip(f["form"], f["filingDate"], f["accessionNumber"], f["primaryDocument"], f["reportDate"], strict=True):  # fmt: skip
            annual = form == "10-K" and int(rep[:4]) in YEARS
            notice = t == "USO" and form == "8-K" and "2020-04-15" <= day <= "2020-08-20"
            if annual or notice:
                out.append((t, form, day, acc, doc))
    return out


def main() -> None:
    s = get_settings()
    e = Edgar(s)
    for t, form, day, acc, doc in wanted(s):
        p = e.fetch_document(CIK[t], acc, doc, f"{FOLDER}/{t}", f"US:{t}")
        print(t, form, day, p.name, p.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
