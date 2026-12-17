# P16: Evaluation and Trading-Backtest Harness v2, Baselines v2, Pre-Registration Part A v2

| Field | Value |
|---|---|
| Phase ID | P16 |
| Depends on | P14, P15 |
| Unlocks | P17 |
| Estimated effort | 4–6 days |
| Manual interventions | **MI-14** (optional, recommended before the freeze: Mirae input on trades, costs, signal wording, alert budgets); MI-09 C-rows (costs) |
| Canonical references | System Specification v2.0 §4.19–§4.23, §8.3, §9; P11 harness; D-028, D-031, D-033 |
| Requirements served | R02, R08, R12, R17, P06 |

## 1. Purpose

Extend the P11 harness so that every v2.0 target and every trade can be evaluated honestly before any v2 model exists: four-way splits with lockbox guards for both markets, metrics for probabilities, quantiles and trades, the trading backtest engine, the baselines the models must beat (including the quant analyst's rule-based bucket score and the pitched "gap already big" rule), and the frozen pre-registration Part A v2 with a contamination statement.

## 2. Scope

**In scope:** `esw.evaluation` v2 (dataset, splits, metrics, bootstrap reuse), `esw.trading.backtest`, baselines v2, development baseline runs, Part A v2, archive of Part A v1.

**Out of scope:** v2 models (P17); any lockbox or India 2024+ predictions.

## 3. Prerequisites

- [ ] P14 and P15 VERIFIED; gates passed or resolved.

## 4. Implementation specification

### T16.1 Dataset and guards (§4.22)

Extend `esw.evaluation.dataset.build(market, period, target)` to the four splits; `LockboxError` for US ≥ 2020-01-01 or India ≥ 2024-01-01 unless `frozen=True`; purge development rows whose look-ahead crosses the split end; the cross-market rule (pooled training uses US ≤ 2019 and India ≤ 2023 only). Tests: synthetic rows on both sides of each boundary.

### T16.2 Folds

US development folds 2010–2019 (P11, unchanged); India development folds 2014–2023 (tuning 2014–2020, confirmation 2021–2023); lockbox folds US 2020–cutoff and India 2024–cutoff (defined, not run). Embargo 10, purge, calibration block 20% (reuse `esw.evaluation.splits`).

### T16.3 Metrics and trading backtest (§9.2, §9.5; R08)

- Quantile metrics (pinball loss and skill vs persistence, coverage).
- `esw.trading.backtest.run(predictions, signals_rule, trades, costs)`: out-of-sample signals only; one open position per instrument and trade type; entries/exits/costs per §4.19; outputs per-signal P&L, equity curve per ₹1 crore / $1 million, hit rate, mean/median net bps, Sharpe, max drawdown, turnover, exposure, capacity-limited P&L, gross vs net, 2× cost stress; month-block bootstrap intervals for mean net bps.
- Tests: toy price paths with known P&L; costs applied once per leg and side; no look-ahead (signal at τ(t), entry at t + `ENTRY_LAG`).

### T16.4 Baselines v2 (§8.3; R12, P06)

B0–B3 (P11, reused); **B1 is the pitched "alert when today's gap is already big"**; **B-RULE** rule-based bucket score: points per bucket of gap size (|z|), gap persistence (days |z| > 2 in 5), basis/backwardation state and volume surge, fixed **in this document's annex before any outcome is examined** (annex written at the start of P16 and hashed with Part A); B-PERS and B-AR for continuous targets; B-ALWAYS for trades.

### T16.5 Development baseline runs

All baselines on all v2 targets and horizons on both development splits; trading backtests of B-ALWAYS and B-RULE signals (development only); `reports/evaluation/baselines_dev_v2.md`.

### T16.6 Pre-registration Part A v2 (`config/pre_registration.md`)

1. Archive v1 to `config/archive/pre_registration_v1_partA.md` (D-031).
2. Write Part A v2 from `docs/process/templates/PRE_REGISTRATION_TEMPLATE.md` (v2): data and universe tiers; all target definitions and parameters (§4.17–§4.19, §4.23); splits and procedures; metrics and bootstrap; best baseline per target and metric (from T16.5); hypotheses H-REV, H-DPREM, H-BASIS, H-L1, H-BRK, H-TRADE, **H-WHERE**, H-EXPL, H-CASE with numeric pass criteria; robustness list; **contamination statement** (D-033) and the catalogue-review provenance (AI-reviewed at the user's delegation, D-036, which weakens H-EXPL); MI-14 input (or "not received; defaults are assumptions"); commitment text.
3. Hash; record as `D-P16-PREREG-A` in `records/DECISIONS.md`.

H-WHERE pass criterion (to be finalised in Part A v2): the paired difference in PR-AUC skill over B1 on `rev_5` between core-tier commodity ETFs and monitor/control-tier ETFs has a 95% interval above zero, in each market's lockbox.

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/evaluation/` v2, `src/esw/trading/backtest.py`, `src/esw/evaluation/baselines_v2.py` | Harness |
| `runs/<id>_baselines_dev_v2/`, `reports/evaluation/baselines_dev_v2.md` | Development baseline results |
| `config/pre_registration.md` (Part A v2), `config/archive/pre_registration_v1_partA.md` | Pre-registration |
| Tests: split guards, quantile metrics, backtest toy cases, B-RULE determinism; `tests/acceptance/test_p16_acceptance.py` | Passing |

## 6. Tests and validation

As above, plus: no run in P16 touches lockbox rows (scan run metadata); the B-RULE annex hash predates the first baseline run.

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-16.1 | Four-split dataset with guards and the cross-market rule; tests pass |
| AC-16.2 | Trading backtest engine with cost model and bootstrap; toy-case tests pass |
| AC-16.3 | Baselines v2 incl. B1 ("gap already big") and B-RULE run on every target and horizon (development) |
| AC-16.4 | Development baseline report with intervals and counts |
| AC-16.5 | Part A v2 complete (incl. H-WHERE, H-TRADE, contamination statement); hash recorded; v1 archived |

## 8. Verification checklist

- [ ] Read Part A v2: every hypothesis has a numeric criterion and a named comparison.
- [ ] Confirm the hash in DECISIONS matches the file.
- [ ] Confirm MI-14 outcome recorded.

## 9. Risks and decision points

| Item | Handling |
|---|---|
| Baselines already strong on reversion | Fine; the models must add calibration, magnitude and net P&L |
| Too many hypotheses (multiplicity) | Primary hypotheses named; others secondary; intervals reported, no p-hacking |

## 10. Walkthrough requirements

Baseline results; B-RULE annex; best baselines; hash; MI-14 outcome; **better alternatives considered**.

## 11. Handoff

P17 uses the harness unchanged; any change touching lockbox procedures re-hashes Part A before MI-11.
