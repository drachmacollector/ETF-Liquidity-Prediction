# AMFI daily NAV history report: trimmed real files

Excerpts (header plus a few rows, bytes otherwise unchanged) of AMFI's `DownloadNAVHistoryReport_Po.aspx?frmdt=<date>` output, taken on 2026-12-18 from the unmodified public mirror `github.com/captn3m0/historical-mf-data` (`data/YYYY/MM/DD.csv`). Used by `tests/unit/test_amfi_report.py`.

| File | Layout | What it covers |
|---|---|---|
| `amfi_report_20070320_trimmed.txt` | old (to 22 Aug 2025) | Gold BeES under its Benchmark code 105085 (no ISIN yet); an invalid value in the Sale Price column |
| `amfi_report_20080107_trimmed.txt` | old | `N.A.` in the NAV column |
| `amfi_report_20110822_trimmed.txt` | old | First day of the Goldman Sachs code 115744 (ISIN INF732E01102) and Kotak Gold ETF |
| `amfi_report_20250825_trimmed.txt` | new (from 25 Aug 2025: Plan and Option columns) | Gold BeES under its current code 140088; Mirae Asset Gold ETF |
