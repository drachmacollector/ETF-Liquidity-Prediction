# P19: Lockbox Evaluation (US 2020+ and India 2024+), Event Replays and "Where It Works"

| Field | Value |
|---|---|
| Phase ID | P19 |
| Depends on | P18 **and MI-11 DONE** |
| Unlocks | P20, P21 evidence views, P22 |
| Estimated effort | 4–6 days |
| Manual interventions | MI-11 must be DONE before any step |
| Canonical references | `config/pre_registration.md` (Parts A v2, B, appendix); System Specification v2.0 §4.22, §9; archived P14 and P15 (procedures reused) |
| Requirements served | R02, R03, R17 |

## 1. Purpose

Run the frozen system once on both lockboxes, deliver verdicts for every pre-registered hypothesis, test the Mirae panel's "where it works" claim, run the pre-registered robustness analyses, and replay the key incidents day by day with the outputs the system would have shown each morning.

## 2. Scope

**In scope:** lockbox refits per year with frozen settings (US 2020–2026; India 2024–2026); predictions for every target and horizon; explanations; all hypothesis verdicts except H-TRADE (P20 computes trading results from these predictions); robustness; replays; US→India zero-shot breakdown comparison; value-of-data comparison for the breakdown module.

**Out of scope:** any change to models, features, targets, thresholds or rules.

## 3. Prerequisites (hard gate)

- [ ] MI-11 DONE with the user's sign-off text recorded.
- [ ] SHA-256 of `config/pre_registration.md` equals `D-P18-PREREG-EXPL`. If not, stop.
- [ ] `src/`, `config/`, `reference/` committed and clean.

## 4. Implementation specification

### T19.1 Lockbox predictions

`esw evaluate lockbox --frozen --market US|IN`: per lockbox year, train with all earlier permitted rows (now including earlier lockbox years, standard walk-forward), calibrate, predict; baselines the same way; explanations. One run folder per market; the command refuses without the hash check or `--frozen`.

### T19.2 Pre-registered analyses

Verdict table (metric, comparison, estimate, 95% CI, counts, pass/fail) for H-REV, H-DPREM, H-BASIS, H-L1, H-BRK, H-EXPL; results by tier, asset class, market, year and horizon; reliability diagrams; recall vs alert budget; lead times; excluding March 2020 (US) and excluding Oct 2025 and Feb 2026 (India); `prem_adj` and timing-suspect robustness; label sensitivity grid for the breakdown target.

### T19.3 Replays

`reports/replays/<incident>.md` + figure, from 20 trading days before to the end of each episode: prices, NAV, premium and band, waterfall links (India), basis and carry spread, probabilities per horizon, levels, signals, reasons, analogue, operational events by `known_at`. Minimum: USO Apr 2020; LQD/HYG Mar 2020; GLD/IAU Mar 2020 EFP; Apr 2024 Indian international stop (monitor tier); **Oct 2025 Indian silver** (all silver ETFs, Mirae highlighted; FoF suspensions by `known_at`; descriptive per D-033); **Jan–Feb 2026 crash** (lock classes); plus the three largest unlinked lockbox episodes.

### T19.4 "Where it works" (H-WHERE; R02)

Paired comparison of skill over B1 on `rev_5` (and on `y_h5`) by tier and market as pre-registered; plain-language conclusion for the Mirae panel, including what the result says about Indian equity and international ETFs.

### T19.5 Report

`reports/evaluation/lockbox_report_v2.md`: verdicts first; methods recap; results; robustness; replays; limitations; exploratory section clearly separated.

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/evaluation/lockbox.py`, `src/esw/reporting/{replays,figures,tables}.py` | Code |
| `runs/<id>_lockbox_{us,in}/` | Runs |
| `reports/evaluation/lockbox_report_v2.md`, `reports/replays/*.md` | Reports |
| Tests: frozen guard, acceptance | Passing |

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-19.1 | US lockbox run executed once with frozen settings; hash check in the run README |
| AC-19.2 | India lockbox run executed once with frozen settings |
| AC-19.3 | Verdicts for every pre-registered hypothesis except H-TRADE, with estimates, CIs and counts |
| AC-19.4 | H-WHERE verdict and plain-language conclusion |
| AC-19.5 | Replays for every listed incident with data (or a reason) |
| AC-19.6 | Robustness analyses complete; frozen files unchanged after the run |

Results are not acceptance criteria; failed hypotheses are valid outcomes.

## 8. Verification checklist

- [ ] Recompute one headline metric from stored predictions with an independent script.
- [ ] Confirm one lockbox run per market in the registry (a rerun only after a crash, logged).
- [ ] Check the Oct 2025 replay uses `known_at` for every event marker.

## 9. Risks

| Item | Handling |
|---|---|
| Bug found after the run | Fix only bugs that make the procedure differ from the pre-registration; rerun; log both |
| Few India lockbox onsets (breakdown) | Counts shown; reversion and basis targets carry most India evidence |

## 10. Walkthrough requirements

Verdict table; surprises; replay highlights; H-WHERE conclusion; **better alternatives considered** (proposals now apply only to future work or a new research cycle).

## 11. Handoff

P20 computes trading P&L and business value from the stored lockbox predictions.
