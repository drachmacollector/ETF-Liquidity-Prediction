"""P12 reports: probe matrix v2 (T12.1) and coverage of the new tables (T12.8)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from esw.config import Settings, get_settings
from esw.ingest.coverage import in_coverage, us_coverage
from esw.ingest.market import series_coverage

# source, purpose, route, status, first, last, terms or limits, note. Dates of loaded data are filled from the data.
PROBES = [
    ("in_mcx_site", "MCX futures bhavcopy", "script", "BLOCKED", "HTTP 403 to scripts, also with browser headers", "Not worked around (D-038); browser export used as a check (MI-13)"),
    ("in_mcx_fut_samco", "MCX futures, all metals and expiries", "open download form", "OK", "One request per month, 5 s apart", "Main source; equals MCX's official 2023 volumes on all shared days (D-046)"),
    ("in_mcx_fut_mirror", "MCX GOLD 1 kg contracts", "GitHub raw files", "OK", "No licence stated; internal research; origin recorded", "Fills 2013-07 to 2015-04 (D-042)"),
    ("in_mcx_fut_near", "MCX silver near contract", "Kaggle file", "OK", "Copy of Investing.com; no expiry or open interest", "Fills 2014-01 to 2015-04 and missing days"),
    ("in_nse_com_bhav", "NSE bullion futures bhavcopy", "script", "NOT_FOUND", "HTTP 404 at five address patterns", "Secondary source; not pursued"),
    ("in_ibja_archive", "IBJA AM/PM street rates", "Internet Archive", "OK", "Archive asks for slow access (503); 3 s between requests", "ibjarates.com itself shows only the last 30 days"),
    ("in_tbill_moi", "91-day T-bill auction yields", "CSV", "OK", "Site is open to machine readers", "Republication of RBI DBIE report 307"),
    ("in_fbil", "MIBOR / FBIL benchmarks", "script", "NOT_USED", "JavaScript application with reCAPTCHA", "T-bill yield is the funding rate; MIBOR not needed"),
    ("in_nse_impact_cost", "ETF impact cost for Rs 1 lakh orders", "NSE archive and Internet Archive", "OK", "Monthly files; 41 months 2010-2023", "Months missing: Jun 2016 to Feb 2019, Jul 2021 to Apr 2023"),
    ("mkt_fred", "T-bill, SOFR, fed funds, TIPS, breakeven", "CSV", "OK", "No key needed", "5 new series"),
    ("mkt_eia", "WTI Cushing and Henry Hub spot", "XLS", "OK", "Weekly release: 7 business-day lag used", "Henry Hub is thin before 2007"),
    ("mkt_cftc", "Commitments of Traders, disaggregated", "ZIP", "OK", "Public domain", "Released Friday 15:30 ET; shutdown delays handled"),
    ("mkt_lbma", "LBMA gold and silver benchmark", "script", "BLOCKED", "HTTP 403 to scripts", "Replaced by GLD and SLV NAV / ounces per share"),
    ("us_iss_teucrium", "CORN, WEAT, SOYB daily NAV", "CSV", "OK", "File used by the issuer's own site", "Included (D-041)"),
    ("us_iss_abrdn", "SIVR, PPLT, PALL daily NAV", "page JSON", "PARTIAL", "Index only; no daily NAV file", "Excluded: SIVR is a rebuilt model, PPLT/PALL too short (D-041)"),
]  # fmt: skip


def _span(df: pd.DataFrame, col: str = "date") -> tuple[str, str, int]:
    return str(df[col].min().date()), str(df[col].max().date()), len(df)


def spans(settings: Settings) -> dict[str, tuple[str, str, int]]:
    st = settings.path("staged")
    rd = lambda *p: pd.read_parquet(st.joinpath(*p))  # noqa: E731
    out = {}
    fut = st / "in_fut" / "mcx.parquet"
    if fut.exists():
        for sid, g in pd.read_parquet(fut).groupby("source_id"):
            out[sid] = _span(g)
    if (st / "in_spot_street" / "ibja.parquet").exists():
        out["in_ibja_archive"] = _span(rd("in_spot_street", "ibja.parquet"))
    e = pd.read_csv(settings.path("reference") / "spread_evidence.csv")
    e = e[e["measure"].eq("nse_impact_cost")].assign(date=lambda d: pd.to_datetime(d["date"]))
    out["in_nse_impact_cost"] = _span(e)
    out["in_tbill_moi"] = _span(rd("in_rates", "in_tbill91.parquet"))
    out["mkt_cftc"] = _span(rd("cot", "cot.parquet"))
    out["us_iss_teucrium"] = _span(rd("us_nav", "us_iss_teucrium.parquet"))
    out["us_iss_abrdn"] = _span(rd("us_nav", "us_iss_abrdn.parquet"))
    out["mkt_fred"] = _span(rd("series", "tips10y.parquet"))
    out["mkt_eia"] = _span(rd("series", "wti_spot.parquet"))
    return out


def futures_coverage(settings: Settings) -> tuple[pd.DataFrame, pd.DataFrame]:
    f = pd.read_parquet(settings.path("curated") / "futures_daily.parquet")
    c = f.groupby(["symbol", "contract_id"]).agg(
        first=("date", "min"), last=("date", "max"), expiry=("expiry", "max"), days=("date", "size")
    )
    c["days_from_last_price_to_expiry"] = (c["expiry"] - c["last"]).dt.days
    traded = f[f["volume"].gt(0)].groupby(["symbol", f["date"].dt.year])
    by_year = traded.agg(contracts=("contract_id", "nunique"), days=("date", "nunique")).reset_index()
    return c.reset_index(), by_year.rename(columns={"date": "year"})


def write_reports(settings: Settings | None = None) -> None:
    settings = settings or get_settings()
    rep = settings.path("reports") / "data"
    sp = spans(settings)
    cols = ["source_id", "purpose", "route", "status", "limits", "notes"]
    m = pd.DataFrame(PROBES, columns=cols)
    m["history_start"] = m["source_id"].map(lambda s: sp.get(s, ("", "", 0))[0])
    m["history_end"] = m["source_id"].map(lambda s: sp.get(s, ("", "", 0))[1])
    m["rows"] = m["source_id"].map(lambda s: sp.get(s, ("", "", 0))[2])
    m.to_csv(rep / "source_probe_matrix_v2.csv", index=False, lineterminator="\n")

    c, y = futures_coverage(settings)
    late = c[(c["days_from_last_price_to_expiry"] > 5) & (c["expiry"] <= c["last"].max())]
    lines = [
        "# Futures and street-price coverage (P12)",
        "",
        f"MCX contracts: {len(c)}, {c['first'].min():%Y-%m-%d} to {c['last'].max():%Y-%m-%d}. "
        "Sources and checks: D-042, D-046.",
        "",
        "## Contracts and trading days per year (days with volume)",
        "",
        y.to_markdown(index=False),
        "",
        "From May 2015 every listed contract is present. Before that only the near contract (gold from Jul 2013, "
        "silver from Jan 2014) and part of the next gold contract, so the term slope is often missing.",
        "",
        f"Expired contracts whose last price is more than 5 days before expiry: {len(late)}.",
        "",
    ]
    street = settings.path("curated") / "spot_street.parquet"
    if street.exists():
        s = pd.read_parquet(street)
        s = s.groupby(["metal", "purity", "session", s["date"].dt.year]).size().unstack(-1).fillna(0)
        lines += [
            "## IBJA street rates: days per year",
            "",
            s.astype(int).reset_index().to_markdown(index=False),
            "",
        ]
    (rep / "coverage_futures.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")

    cov = series_coverage(settings)
    cov.to_csv(settings.path("manifests") / "coverage_series.csv", index=False)
    cat = pd.read_csv(settings.path("reference") / "series_catalogue.csv")
    t = cov.merge(cat[["series_id", "publication_lag_days", "tz"]], on="series_id", how="left")
    t = t.rename(columns={"publication_lag_days": "lag"})
    _replace_table(rep / "coverage_series.md", "| series_id", t)

    us, ind = us_coverage(settings), in_coverage(settings)
    us.to_csv(settings.path("manifests") / "coverage_us.csv", index=False)
    ind.to_csv(settings.path("manifests") / "coverage_in.csv", index=False)
    _replace_table(rep / "coverage_us.md", "| ticker", us)
    _replace_table(rep / "coverage_in.md", "| instrument_id   | isin", ind)


def _replace_table(path: Path, header: str, df: pd.DataFrame) -> None:
    """Refresh one generated table of a report (same columns as before) and keep the text around it."""
    old = path.read_text(encoding="utf-8").split("\n")
    squeeze = lambda x: " ".join(x.split())  # noqa: E731  (column padding changes with the data)
    start = next(i for i, x in enumerate(old) if squeeze(x).startswith(squeeze(header)))
    end = next((i for i in range(start, len(old)) if not old[i].startswith("|")), len(old))
    cols = [c.strip() for c in old[start].strip("|").split("|")]
    table = df[[c for c in cols if c in df]].to_markdown(index=False)
    path.write_text("\n".join(old[:start] + [table] + old[end:]), encoding="utf-8", newline="\n")
