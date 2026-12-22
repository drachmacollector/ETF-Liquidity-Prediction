# P14: Targets v2 — Premium Reversion, Layer-1 and Basis Targets, Multi-Horizon Breakdown, Trade Outcomes

| Field | Value |
|---|---|
| Phase ID | P14 |
| Depends on | P13; **MI-08 DONE** (entry condition carried from D-016: mechanism labels reviewed before any model exists) |
| Can run in parallel with | P15 (features must not use targets) |
| Unlocks | P16 |
| Estimated effort | 3–5 days |
| Manual interventions | MI-08 (combined catalogue review, incl. new commodity/basis incidents) |
| Canonical references | System Specification v2.0 §4.6–§4.8, §4.17–§4.19, §4.22–§4.23; Research Document §20 |
| Requirements served | R01, R04, R08, P01, P02 |

## 1. Purpose

Define, in the isolated label module, every outcome the v2.0 models and backtests are scored on: whether an elevated premium reverts and how much the premium changes (the Mirae panel's main question), the same for the domestic premium (Layer 1) and the futures mispricing, the breakdown onset at 1, 3 and 5 days with a composite variant, and the net P&L of each contra trade. Count events per split and gate before any model is trained.

## 2. Scope

**In scope:** extensions of `esw.labels` (and trade-outcome labels in `esw.trading.labels`, which may look ahead); target cards; event and base-rate gates per split; catalogue additions approved in MI-08.

**Out of scope:** features, models. Label code must not be imported by `esw.features` (import guard extended to `esw.waterfall`, `esw.basis` reading only, never writing labels).

## 3. Prerequisites

- [ ] P13 VERIFIED. [ ] MI-08 DONE.

## 4. Implementation specification

### T14.1 Premium reversion and premium change (§4.17.1–§4.17.3)

- Elevated state `E` from the pricing panel (baseline, scale and band are strictly backward-looking, so `E` is also a legitimate feature).
- `rev_h1/h3/h5`, `rev_full_h*`, `dprem_h1/h3/h5` per scorable row; `prem` and, as a robustness variant, `prem_adj` (P13).
- Synthetic unit tests: a spike that halves next day (`rev_h1 = 1`); a premium that persists (`0`); a missing row inside the window (null); a sign flip through the baseline (counts as reversion).

### T14.2 Layer-1 and basis targets (§4.18)

- `lp_rev_h*`, `dlp_h*` on `lp_bps_med5` (verified duty periods only).
- `bas_rev_h*`, `dmispr_h*` on the near contract's `mispr_bps` (expiry-excluded days null).
- Layer-1 and basis episodes via `esw.labels.episodes.label_instrument` (deterministic monitors and analogue anchors).

### T14.3 Breakdown onset per horizon and composite (§4.17.4; pitch P01, P02)

- `y_h1`, `y_h3`, `y` (H = 5) already exist (P09); confirm eligibility per horizon and add `y_comp_h1/h3/h5` from operational events (by `effective_at`; labels may look ahead).
- Recount onsets per split (§4.22): US dev, US lockbox, India dev, India lockbox.

### T14.4 Trade-outcome labels (§4.19; R08)

- For each trade type (T-RICH, T-CHEAP, T-PEER, T-CARRY, T-BUYER) and `HOLD_MAX` ∈ {1, 3, 5} (sensitivity 10, 20): entry at the close of t + `ENTRY_LAG`, exit at the target condition or `HOLD_MAX`, legs and costs from `reference/cost_schedule.csv` and the half-spread estimate; gross and net bps; capacity-limited notional.
- Implemented in `esw.trading` (cost model unit-tested against hand-worked examples: one Indian T-RICH with CTT and stamp duty, one US T-CHEAP with borrow fee).

### T14.5 Gates (counts only, never predictive analysis)

| Gate | Threshold |
|---|---|
| Elevated rows with defined `rev_5`, core tier, each development split | ≥ 1,000 rows and ≥ 100 distinct instrument-months |
| `rev_5` positive rate | Reported (expected 20–70%) |
| Basis mispricing elevated rows per exchange (development; pooled by D-050) | ≥ 200 |
| Breakdown onsets | As P09 (US dev ≥ 40); India dev reported |
| Trades per type (development) | ≥ 50 or the type is reported as exploratory |

If a gate fails: options memo (wider elevated definition from the pre-specified grid `ELEV_Z ∈ {1.5, 2, 2.5}`, longer horizon, pooled tiers), chosen on counts only; user decision; logged.

### T14.6 Target card

`reports/labels/target_card_v2.md`: definitions with parameters; counts and base rates per target, horizon, tier and split (lockbox splits: counts only); distributions of reversion time and premium change in development periods; trade-outcome summary statistics in development periods (gross and net) — **descriptive, not a backtest result**; limitations.

### T14.7 Catalogue additions (with MI-08)

The MI-08 review (D-035, D-036) already covers Mar 2020 EFP, Apr 2020 negative WTI (new row), 2013 India gold, Oct 2025 India silver and the Jan–Feb 2026 crash, and added `incident_layer`. Remaining candidates: the March 2020 oil-fund premiums (USL, UGA, DBO episodes unlinked in P09) and any large unlinked episodes found in development data. Add them with the P03 protocol and a logged decision (the user has delegated catalogue judgement, D-036).

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/labels/{reversion,composite}.py`, `src/esw/trading/{trades,costs,labels}.py` | Code |
| `data/derived/labels/{targets_v2,trade_outcomes}.parquet` | Targets (gitignored) |
| `reports/labels/{target_card_v2.md, event_counts_v2.csv}` | Reports |
| Tests: `tests/unit/test_reversion_targets.py`, `test_trade_costs.py`, `test_composite.py`, `tests/acceptance/test_p14_acceptance.py` | Passing |

## 6. Tests and validation

Synthetic paths for every target; cost-model hand examples; import guards; lockbox scan of report tables (only counts for lockbox splits).

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-14.1 | Reversion and premium-change targets built for all horizons; unit tests pass |
| AC-14.2 | Layer-1 and basis targets built; expiry and unverified-duty rows null with reasons |
| AC-14.3 | Breakdown h1/h3/h5 and composite targets built; onsets per split reported |
| AC-14.4 | Trade-outcome labels built for every trade type and horizon, gross and net; cost tests pass |
| AC-14.5 | Gates evaluated; passed or user decision recorded |
| AC-14.6 | Target card written; MI-08 additions applied with decisions |

## 8. Verification checklist

- [ ] Inspect five random reversion examples on premium plots (development period).
- [ ] Re-compute one trade outcome by hand.
- [ ] Confirm `esw.features` imports nothing from `esw.labels` or `esw.trading.labels`.

## 9. Risks and decision points

| Item | Handling |
|---|---|
| Reversion trivially predictable from `|z|` alone | Expected; B1 is the baseline to beat; the value is in calibration, magnitude and costs |
| Trade P&L dominated by costs in thin Indian ETFs | Reported by liquidity bucket; capacity limits |
| Overlap of reversion and timing artefacts (NAV clock) | `prem_adj` variant; timing-suspect breakdown |

## 10. Walkthrough requirements

Record: counts and base rates; gate outcome; trade-outcome descriptive statistics; **better alternatives considered** (e.g. hazard/time-to-reversion targets).

## 11. Handoff

P16 joins targets with features only inside the evaluation harness.
