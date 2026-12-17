# P13: Commodity Pricing Layer v2 — Gap Waterfall, Spot–Futures Basis, Fair NAV, Monitors

| Field | Value |
|---|---|
| Phase ID | P13 |
| Depends on | P12 |
| Can run in parallel with | — (P14 and P15 both need it) |
| Unlocks | P14, P15 |
| Estimated effort | 4–6 days |
| Manual interventions | None new (MI-09 duty rows still limit Layer 1 to verified periods) |
| Canonical references | System Specification v2.0 §4.4, §4.15, §4.16, §10.5; Research Document §17–§18 |
| Requirements served | R04, R05, P03, B01 |

## 1. Purpose

Build the deterministic, explainable core that the Mirae panel asked for first: (a) the **gap waterfall** that reconciles every link from the London/New York price to the Indian ETF screen price, with period attribution ("why did India fall less than the world?"); (b) the **spot–futures basis** with fair value, mispricing and implied financing rate for MCX, COMEX and NYMEX; (c) a **fair-NAV roll-forward** so timing gaps are not mistaken for dislocations; (d) **rule-based monitors** for the basis and premium, logged daily from this phase onwards.

## 2. Scope

**In scope:** `esw.waterfall`, `esw.basis`; extension of the pricing panel (`prem_adj_bps`, `fnav`); derived tables; dev-period known-fact checks; reports; monitor forward log.

**Out of scope:** targets and models. **Lockbox rule:** reports and known-fact checks in this phase use US dates ≤ 2019-12-31 and Indian dates ≤ 2023-12-31 only. Tables are computed for all dates (they are inputs, not results) but are not inspected beyond the development periods, except for the forward log (dates after `DATA_CUTOFF`).

## 3. Prerequisites

- [ ] P12 VERIFIED.

## 4. Implementation specification

### T13.1 Gap waterfall (§4.15.1–§4.15.2)

- Reuse `esw.pricing.layer1.layer1` and `daily_spot` for parity and domestic spot. Duty rows from 2012 onwards are verified (D-036, education cess included to Feb 2018); optionally add per-unit (specific) duty support so Layer 1 extends before 17 Jan 2012 once those rows are confirmed (MI-09 D1).
- Estimate metal per unit `k(i,t)` per §4.15.1; report schemes where it is unknown.
- Daily levels table `data/derived/waterfall/waterfall_daily.parquet` (one row per Indian gold/silver ETF-day): `G, FX, duty, parity, D, D_s, F1, NAV, P, k` and the `wf_*` terms; reconciliation residual.
- `esw.waterfall.attribute(instrument, t0, t1)` → contribution of each link to the log price change, plus the global and Indian price changes and the "disconnect".

### T13.2 Spot–futures basis (§4.16)

- Near/next contract selection with `ROLL_DAYS`; expiry exclusions; continuous near-contract series with roll flags (reuse `esw.ingest.market.flag_rolls` logic for checks).
- `data/derived/basis/basis_daily.parquet` per underlying: `S, F1, F2, d1, d2, r, basis_pct, F*, mispr_bps, impl_rate, carry_spr, slope, backw, backw_run, clock_gap_h`, and z-scores via `esw.pricing.band.baseline_scale` on `mispr_bps` and `carry_spr`.
- `gap_IN_US` (MCX vs COMEX gold and silver).

### T13.3 Fair-NAV roll-forward (§4.15.3; pitch P03)

- Extend `esw.pricing.panel.build_panel` (or a new `esw.waterfall.fairnav`) to compute `fnav` and `prem_adj_bps` for every fund with a same-day proxy; `null` + reason otherwise.
- Report: share of timing-suspect episodes (P09) whose dislocation disappears under `prem_adj` (development periods only).

### T13.4 Street vs MCX spot vs MCX futures (R05)

Daily IBJA–MCX spot gap and MCX spot–near-future gap where data exist; summary statistics by year (development period) and a figure.

### T13.5 Known-fact checks (development periods only)

Reproduce, with tolerance bands set before running: India 2013 domestic gold premium (Layer 1 large and positive in Q3–Q4 2013 [K]); WTI extreme contango in early 2016 (dev period) and 2008–09; US gold basis behaviour 2008; Indian gold basis ≈ Indian funding rate in calm years. Failures are investigated, not tuned (as P08).

### T13.6 Global-vs-India disconnect report (R05)

`reports/pricing/waterfall_report.md`: worked attributions for development-period windows (e.g. 2013 duty rises; Aug 2013 rupee fall; 2019 duty rise; 2021 duty cut; one silver window 2022–2023), each answering "global moved X%, Indian ETF moved Y%, because …". Written in plain language for a distributor audience (seed of the P21 explainer).

### T13.7 Rule-based monitors and forward log (B01)

- Monitors (no ML): basis mispricing `|z| > 3` for 2+ days; backwardation ≥ 3 days in a metal normally in contango; Layer-1 `|z| > 3`; ETF elevated state (§4.17.1); peer-premium gap ≥ `PEER_GAP_BPS`.
- `esw monitors --asof <date>` writes `outputs/forward_log/monitors.csv` for dates after `DATA_CUTOFF` and the row is committed (D-003), giving dated evidence from now on.

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/waterfall/`, `src/esw/basis/`, extensions in `src/esw/pricing/` | Code |
| `data/derived/{waterfall,basis}/*.parquet` | Derived tables (gitignored) |
| `reports/pricing/{waterfall_report.md, basis_report.md, fairnav_report.md}` + figures | Reports (development periods only) |
| `outputs/forward_log/monitors.csv` | Forward log (tracked) |
| Tests: `tests/unit/test_waterfall.py`, `test_basis.py`, `test_fairnav.py`, `tests/acceptance/test_p13_acceptance.py` | Passing |

## 6. Tests and validation

Hand-computed fair value, mispricing and implied rate; waterfall reconciliation on synthetic chains (residual < 1 bp); attribution sums to the total log change; roll logic on a synthetic expiry calendar; PIT test (no input with `known_at > τ(t)`); reports contain no dates beyond the development cut-offs (scan).

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-13.1 | Waterfall daily table built; reconciliation residual < 1 bp where all links exist; coverage reported |
| AC-13.2 | Basis table built for every underlying with fair value, mispricing, implied rate, slope, backwardation |
| AC-13.3 | Fair NAV and adjusted premium for every fund with a proxy; timing-suspect reduction reported |
| AC-13.4 | Street vs MCX spot vs futures comparison produced (or absence explained) |
| AC-13.5 | Known-fact checks run and recorded |
| AC-13.6 | Disconnect report with at least four worked attributions, readable by a non-specialist |
| AC-13.7 | Monitors run daily; forward log started and committed |

## 8. Verification checklist (orchestrator)

- [ ] Re-derive one waterfall row and one basis row by hand.
- [ ] Read the disconnect report as a distributor would: is each step understandable?
- [ ] Confirm no report table extends past the development cut-offs.

## 9. Risks and decision points

| Item | Handling |
|---|---|
| `k(i,t)` unknown before April 2026 for some schemes | Null with reason; waterfall still shows parity → spot → futures |
| MCX and NSE clocks differ | Settlement-based basis; clock gap recorded |
| Short MCX history | Basis monitor limited to available years; stated |

## 10. Walkthrough requirements

Record: coverage per module; known-fact results; how many timing artefacts the fair NAV removes; monitor counts in development; **better alternatives considered**.

## 11. Handoff

P14 builds targets on `prem`, `lp_bps_med5`, `mispr_bps`; P15 builds features from the waterfall and basis tables.
