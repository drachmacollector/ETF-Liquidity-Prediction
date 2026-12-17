# P12: Pivot Data Probes and Acquisition (futures, street spot, rates, macro, positioning, cost and contract tables)

| Field | Value |
|---|---|
| Phase ID | P12 |
| Depends on | P11 (VERIFIED_WITH_PENDING) |
| Can run in parallel with | Nothing (P13 needs its data) |
| Unlocks | P13 |
| Estimated effort | 4–7 days (more if MCX history needs a manual export) |
| Manual interventions | **MI-13** (fallback: MCX futures / IBJA history by hand); MI-09 extended with cost-schedule rows (C-items) |
| Canonical references | System Specification v2.0 §4.15–§4.16, §4.19.2, §5.1, §6.3–§6.4, §7; Research Document §17–§22; OQ-27–OQ-31, OQ-35 |
| Requirements served | R04, R05, R06, R15, R16, P04 |

## 1. Purpose

Acquire, with the same discipline as P01–P07 (probe first, raw files immutable and logged, parsers with golden fixtures, point-in-time `known_at`), every dataset the revised direction needs that the repository does not have: futures contract prices for the basis module, Indian street spot, funding rates, macro series, positioning, and the reference tables for contracts, expiries, settlement methods and trading costs. Re-attempt the commodity ETFs excluded in P04.

## 2. Scope

**In scope:** probes and acquisition for the sources below; parsers and fixtures; new curated tables (`futures_daily`, `spot_street`, reference tables) and new `series_daily` series; coverage reports; extensions of `esw rebuild`.

**Out of scope:** basis or waterfall computations (P13); features (P15).

## 3. Prerequisites

- [ ] P11 VERIFIED (or VERIFIED_WITH_PENDING); this documentation set (v2.0) committed.

## 4. Implementation specification

### T12.1 Probe matrix (first, before bulk downloads)

Extend `esw.ingest.probe` with probes for every source in T12.2–T12.6. Each probe records: reachable, format, earliest date, latest date, contracts covered, automation route (plain / `PoliteSession(browser=True)` / page token / manual), rate limits, and terms notes. Output: `reports/data/source_probe_matrix_v2.csv` and a section in `reports/data/source_probe_report.md`.

### T12.2 MCX gold and silver futures (critical path; OQ-27)

- Targets: daily open, high, low, close, settlement, volume, open interest for every gold and silver contract (GOLD, GOLDM, GOLDGUINEA, GOLDPETAL, SILVER, SILVERM, SILVERMIC; any delisted sizes) from 2005 (or the earliest available) to `DATA_CUTOFF`.
- Routes in order: (1) MCX date-wise bhavcopy page and its data endpoint, automated per D-010; (2) MCX historical-data pages by commodity; (3) NSE/BSE bullion derivatives (secondary, shorter history); (4) MI-13 manual export or a vendor file supplied by the user. Record the achieved range per route.
- Raw files under `data/raw/in_mcx_fut/<yyyy>/`, staged `data/staged/in_fut/mcx.parquet`.
- If history before some year is unobtainable, record the gap (no back-filling from continuous third-party series without a logged decision).

### T12.3 Rates, macro and positioning (R15)

- FRED (CSV, no key): `DTB3`, `SOFR`, `DFF`, `DFII10`, `T10YIE` (and any others listed in the series catalogue v2.0).
- India: 91-day T-bill cut-off yields (RBI DBIE / auction results), overnight MIBOR (FBIL), RBI repo rate history (OQ-30). Store publication times for `known_at`.
- EIA daily spot: WTI Cushing (`RWTC`), Henry Hub (`RNGWHHD`).
- CFTC Commitments of Traders (disaggregated futures-only) for gold, silver, crude oil, natural gas: managed-money long/short, open interest; `known_at` = release time (normally Friday 15:30 ET).
- Optional (log if obtained): SLV ounces per share history (OQ-35); US gold/silver ETF aggregate flows from issuer files already held.

### T12.4 Contract and calendar reference tables

- `reference/contract_spec.csv`: per exchange and symbol: underlying, unit, lot size, quote unit, purity, expiry rule, delivery rule, effective dates, source URL, verified.
- `reference/expiry_calendar.csv`: every contract month's expiry date and delivery window for MCX gold/silver and COMEX gold/silver, NYMEX WTI/gas (CME calendars for history).
- `reference/settlement_method.csv`: dated settlement-method regimes where relevant (e.g. 2026 equity-derivative expiry changes; MCX delivery rules).
- Validated by pandera schemas in `esw.reference.schemas`; cross-checked against the futures data (last trading day = last date with prices).

### T12.5 Street spot and Indian price fragmentation (R05)

- IBJA daily rates (AM/PM; gold 999/995, silver 999) for the longest available history (OQ-29); MI-13 fallback.
- `spot_street` curated table; cross-check with MCX polled spot (`in_spot_polls`) on overlapping dates.

### T12.6 Re-attempt excluded commodity ETFs (pitch P04)

abrdn SIVR, PPLT, PALL and Teucrium CORN, WEAT, SOYB: issuer NAV history via automated routes (D-010; page tokens, JSON endpoints, curl client as for Invesco); if unobtainable, a one-row MI-04 extension. Include in `reference/instruments_us.csv` when ≥ 500 days of NAV and price reconcile (System Specification §5.2).

### T12.7 Cost schedule (OQ-31)

`reference/cost_schedule.csv`: dated Indian and US trading costs per §4.19.2 (exchange transaction charges, SEBI fees, stamp duty, GST, STT on ETF units where applicable, CTT on commodity futures, typical brokerage assumption, margin rates; US borrow and futures fees), with `verified` and `source_url`. Rows backed only by secondary sources go to MI-09 (C-items).

### T12.8 Curation, PIT and rebuild

Extend `esw.curate.build` (reuse `esw.curate.pit` helpers) to produce `futures_daily`, `spot_street` and the new series with `known_at` per System Specification §7 (v2.0 rows). Extend `esw rebuild` and the rebuild-determinism test. Coverage reports `reports/data/coverage_futures.md`, updated `coverage_series.md`.

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/ingest/{mcx,ibja,rates_in,cftc}.py`, extensions to `market.py`, `us_issuers.py` | Adapters (reuse `esw.ingest.base.Fetcher`, `esw.ingest.http.PoliteSession`) |
| `reference/{contract_spec,expiry_calendar,settlement_method,cost_schedule}.csv` | Reference tables |
| `data/curated/{futures_daily,spot_street}.parquet`, new `series_daily` rows | Curated data (gitignored) |
| `reports/data/{source_probe_matrix_v2.csv, coverage_futures.md}` | Reports |
| Tests: parser fixtures for each new format; `tests/acceptance/test_p12_acceptance.py` | Passing |

## 6. Tests and validation

Golden-file parser tests per source; schema tests for the reference tables; PIT rule tests for the new `known_at` rules; futures sanity checks (settle within high–low; no negative prices except WTI April 2020; expiry-day convergence of futures to spot within a tolerance); rebuild determinism.

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-12.1 | Probe matrix v2 written for every source; each with an achieved route and date range |
| AC-12.2 | MCX gold and silver futures acquired for the achievable history (stated), or MI-13 requested with a recorded decision on the gap |
| AC-12.3 | Rates (US and India), FRED macro, EIA spot and CFTC COT acquired with `known_at` |
| AC-12.4 | Contract-spec, expiry-calendar, settlement-method and cost-schedule tables validated; unverified rows listed in MI-09 |
| AC-12.5 | IBJA history acquired or its absence recorded (OQ-29) |
| AC-12.6 | SIVR, PPLT, PALL, CORN, WEAT, SOYB re-attempted; each included or excluded with a reason |
| AC-12.7 | Curated tables built; PIT tests and rebuild determinism pass; `pytest -q` and `ruff check` clean |

## 8. Verification checklist (orchestrator)

- [ ] Open the futures coverage report: earliest date per contract size and per metal.
- [ ] Spot-check three MCX settlements against an independent source (exchange page or press).
- [ ] Confirm no raw vendor data are committed.

## 9. Risks and decision points

| Item | Handling |
|---|---|
| MCX archive limited to ~1 year by automation | MI-13 manual export; vendor file; the India basis module starts where data start (stated) |
| COMEX contract-level history not free | Front continuous + expiry calendar (OQ-28); missing-aware curve features |
| Indian rate series only weekly/monthly | Forward-fill by `known_at`; flag |
| Cost rows unverifiable | Conservative values + 2× cost stress in every P&L result |

## 10. Walkthrough requirements

Record: achieved ranges per source and route; manual files received; gaps and their consequences for P13–P20; **better alternatives considered** (D-034).

## 11. Handoff

P13 builds the waterfall and basis from `futures_daily`, `in_spot_polls`, `spot_street`, `series_daily` and the reference tables.
