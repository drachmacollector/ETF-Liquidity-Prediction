# P13 Acceptance Report — Price Chain, Basis, Fair NAV, Monitors

| Field | Value |
|---|---|
| Phase | P13 |
| Prepared / verified | Claude Code, 2026-12-22 (same session) |
| Overall result | **PASS** |

## 1. Tests

| Command | Result |
|---|---|
| `pytest tests/unit` | 393 passed |
| `pytest tests/acceptance` (P00 to P15) | 109 passed |
| `pytest tests/integration` | 15 passed (leak tests on 9 dates, price-chain leak tests, both rebuild tests) |
| `ruff check .`, `ruff format --check .` | Clean |
| `esw reference validate`, `esw catalogue validate` | 0 errors |

## 2. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-13.1 | Waterfall table, residual under 1 bp, coverage | PASS | Residual below 0.000001 bps on 45,004 complete development fund-days, 95% of all |
| AC-13.2 | Basis for every underlying | PASS | Six underlyings. COMEX has no term slope: only the front month is free (D-047) |
| AC-13.3 | Fair NAV and adjusted premium for every fund with a proxy | PASS | `reports/pricing/fairnav_report.md`: 3 of 4 suspected clock episodes in US gold and silver disappear, 0 of 37 in India |
| AC-13.4 | Street, MCX spot and futures compared | PASS | `waterfall_report.md` §4 |
| AC-13.5 | Known facts checked | PASS | 7 of 8 inside ranges fixed in code; the miss (gold futures curve 3 points a year below T-bills) is explained and used |
| AC-13.6 | At least four worked examples a non-specialist can read | PASS | Eight examples and a yearly table, `waterfall_report.md` §1 and §2 |
| AC-13.7 | Monitors run daily, forward log started and committed | PASS | `outputs/forward_log/monitors.csv`, 24 trading days per market. All are marked as written after the fact; real evidence starts with the next run |

The ranges of the known-fact checks were set before the checks ran, but the yearly medians of the basis had been seen in P12.

## 3. Checklist

| Check | Result |
|---|---|
| One waterfall row and one basis row by hand | Done as tests (`test_ac_13_1_one_row_by_hand`, `test_ac_13_2_one_row_by_hand`) |
| Report readable for a distributor | Read through; terms explained at first use |
| No report beyond the development periods | Automatic scan of all three reports |
| Rows known at the decision time do not change when later data change | `tests/integration/test_chain_injection.py` |
| Frozen data untouched by the live store | Hashes of 27 files equal before and after |
