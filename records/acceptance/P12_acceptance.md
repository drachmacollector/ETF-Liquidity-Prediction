# P12 Acceptance Report — Pivot Data Probes and Acquisition

| Field | Value |
|---|---|
| Phase | P12 |
| Prepared / verified | Claude Code, 2026-12-22 (same session) |
| Overall result | **PASS** |

## 1. Tests

| Command | Result |
|---|---|
| `pytest tests/unit` | 340 passed |
| `pytest tests/acceptance` (P00 to P12) | 78 passed |
| `pytest tests/integration` (feature rebuild, future injection US and IN, double curated rebuild) | 5 passed, 23 minutes |
| `ruff check .`, `ruff format --check .` | Clean |
| `esw reference validate`, `esw catalogue validate` | 0 errors |

The integration run came just before the last change to `esw.trading.hedged` (silver roll handling), which it does not touch.

## 2. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-12.1 | Probe matrix for every source | PASS | `reports/data/source_probe_matrix_v2.csv`: 15 sources with route, range and limits |
| AC-12.2 | MCX gold and silver futures for the achievable history | PASS | Every contract from 2015-05-01; near contract from 2013-07 (gold) and 2014-01 (silver). 2005 to 2013 not found in public sources (D-042, D-046) |
| AC-12.3 | Rates, macro, EIA spot, COT with `known_at` | PASS | 9 rate, macro and spot series and 12 positioning series, each with its release clock |
| AC-12.4 | Contract, expiry, settlement and cost tables | PASS | Schemas pass; unverified rows listed as C-items under MI-09 |
| AC-12.5 | IBJA history | PASS | 12,430 prices from 2014; gaps stated (D-045) |
| AC-12.6 | Six excluded funds re-attempted | PASS | CORN, WEAT, SOYB in; SIVR, PPLT, PALL out with reasons (D-041) |
| AC-12.7 | Curated tables, PIT tests, rebuild determinism, tests clean | PASS | Section 1 |

## 3. Checklist

| Check | Result |
|---|---|
| Earliest date per contract size and metal | `reports/data/coverage_futures.md` |
| MCX prices against an independent source | Stronger than three spot checks: volumes equal the user's official 2023 export on 254 of 254 shared days for four gold contracts; 3,407 gold rows equal a second public copy (volume and open interest 100%, close 99.0%) |
| No raw vendor data committed | Confirmed with `git ls-files` |

## 4. Definition of Done

All seven items met. MI-13 closed. MI-14 deferred by the user (D-043) and not required for P12.

## 5. Known limits

Costs above Rs 1 lakh and on stressed days are extrapolated (I-011). Closes on days without trades can be stale (D-046). Data stop at DATA_CUTOFF 2026-11-16 for evaluation.
