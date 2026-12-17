# P15: Features v2 — Basis, Macro, Positioning, Layer-1 Drivers, and the Feature-Evidence Report

| Field | Value |
|---|---|
| Phase ID | P15 |
| Depends on | P13 (**not** P14: features are built without targets; the evidence report in T15.6 runs inside the evaluation harness after P14) |
| Can run in parallel with | P14 |
| Unlocks | P16 |
| Estimated effort | 4–6 days |
| Manual interventions | None |
| Canonical references | System Specification v2.0 §4.14, §7, §8.4; Research Document §22; P10 conventions |
| Requirements served | R06, R13, R15, P07 |

## 1. Purpose

Extend the point-in-time feature panel with the signals the Mirae panel asked for: supply and demand (basis, backwardation, positioning, flows, Indian physical demand), macro drivers of gold, silver and energy, and the gap-waterfall components; verify the festival calendar promised in the pitch; and produce the **feature-evidence report** the quant analyst asked for (how good each feature is, with uncertainty).

## 2. Scope

**In scope:** new families F11 `BAS`, F12 `MAC`, F13 `POS`; additions to F1 (adjusted premium, peer-gap), F6 (waterfall terms), F9 (verified festival and wedding dates); registry metadata; leakage tests; evidence report (T15.6, run after P14 through the harness).

**Out of scope:** feature selection by lockbox data; models.

## 3. Prerequisites

- [ ] P13 VERIFIED.

## 4. Implementation specification

All features use `esw.features.registry.feature` and `esw.features.pit.as_of` / `asof_series` (P10). Windows in trading days; own-history standardisation trailing only.

### T15.1 F12 Macro (`MAC`; R15)

| ID | Definition | Markets |
|---|---|---|
| `f12_real_yield_chg20` | 20-day change in US 10y TIPS yield | both |
| `f12_breakeven_chg20` | 20-day change in 10y breakeven | both |
| `f12_usd_ret20` | 20-day change in broad dollar | both |
| `f12_policy_spread` | US 3m T-bill − India 91-day T-bill (and level of each) | both |
| `f12_gvz_z`, `f12_ovx_z` | Gold / oil implied vol vs own 250 days | both |
| `f12_gold_silver_ratio_z`, `f12_copper_gold_ratio_z` | Ratios vs own 250 days | both |
| `f12_inr_ret20` | 20-day USD/INR change | IN (and US for India-linked funds) |

### T15.2 F11 Basis and carry (`BAS`; R04, R06)

`f11_mispr_z`, `f11_carry_spr`, `f11_carry_spr_z`, `f11_slope`, `f11_backw_run`, `f11_days_to_expiry`, `f11_gap_in_us`, `f11_basis_vol20` — mapped from each ETF to its underlying (gold/silver ETFs → MCX and COMEX metal; US futures funds → NYMEX). Missing-aware where curves are unavailable.

### T15.3 F13 Positioning and Layer-1 drivers (`POS`, `UND`; R06)

- `f13_cot_mm_net_z`, `f13_cot_mm_net_chg` (as of release time), `f13_etf_flow_agg20` (US metal ETF shares outstanding aggregate).
- Layer-1 drivers: `f6_wf_parity_to_spot` (= Layer 1), `f6_wf_spot_to_future`, `f6_street_gap`, `f6_duty_change_recent` (verified duty change in the last 20 days, by announcement date).
- `f1_prem_adj_z` (adjusted premium), `f7_peer_gap_bps` (premium minus the lowest liquid same-metal peer, India).

### T15.4 Calendar (pitch P07)

Verified tables for Dhanteras/Diwali (exists), Akshaya Tritiya and the wedding season (OQ-38), Union Budget dates (exists), US index rebalancing (exists); MCX expiry proximity. Sources recorded in `reference/` with `known_at` = publication of the calendar.

### T15.5 Tests

Future-injection test extended to the new inputs (futures, rates, COT, IBJA); import guard; rebuild equality; unit test per new family; registry meta-test.

### T15.6 Feature-evidence report (R13; System Specification §8.4)

Run through the P16 harness on development splits only: for every feature × target (`rev_5`, `bas_rev_5`, `lp_rev_5`, `y_h5`): univariate AUC or Spearman ρ, information value, monotone bin plot, stability by year, month-block bootstrap intervals; family drop-one ablation with a reference scorecard. Plain-language summary for the quant analyst: "which signals matter, how strongly, how stable". Written as `reports/features/feature_evidence.md` at the start of P17 (it needs P14 targets and the P16 harness) and listed here because it belongs to the feature work.

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/features/{f11_basis,f12_macro,f13_positioning}.py`, extensions to f1, f6, f7, f9 | Code |
| `data/derived/features/features_{us,in}.parquet` (v2) | Panels |
| `reports/features/{feature_dictionary.*, availability_matrix.md, feature_evidence.md}` | Reports |
| Tests per T15.5; `tests/acceptance/test_p15_acceptance.py` | Passing |

## 6. Tests and validation

As T15.5; plus a check that every feature in the tables above is registered or logged as omitted with a reason.

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-15.1 | Macro family registered and tested |
| AC-15.2 | Basis/carry family registered, mapped to every core ETF with an underlying |
| AC-15.3 | Positioning and Layer-1 driver features registered; festival, wedding and Budget dates verified with sources |
| AC-15.4 | Future-injection, import-guard, rebuild and meta tests pass |
| AC-15.5 | Feature-evidence report produced on development data (completed in P17 if P14/P16 are later) |

## 8. Verification checklist

- [ ] Hand-check two new features on one date (e.g. `f11_carry_spr` for MCX gold; `f12_gvz_z`).
- [ ] Confirm COT features use the release time, not the report date.

## 9. Risks and decision points

| Item | Handling |
|---|---|
| Weekly/monthly series look-ahead | Release-time `known_at` and injection tests |
| Too many correlated macro features | Scorecard selection prunes; evidence report shows redundancy |

## 10. Walkthrough requirements

Feature counts by family and market; omissions with reasons; injection-test design; transfer risks; **better alternatives considered**.

## 11. Handoff

P16 uses the v2 panels; the evidence report informs P17 feature selection (development data only).
