# Pre-Registration — ETF Arbitrage-Stress Early Warning System

> Written in P11 from `docs/process/templates/PRE_REGISTRATION_TEMPLATE.md` by `esw prereg`. Part A is
> completed and hashed in P11, Part B in P12, the Explainability appendix in P13. After MI-11 sign-off the file is
> frozen: any later change invalidates the lockbox gate. Model estimate. Not investment advice.

## Part A — Data, labels, procedures, metrics, hypotheses (P11)

### A1. Data
- `DATA_CUTOFF`: 2026-11-16
- US universe (included instruments by group):
  - US_BOND (8): AGG, BKLN, EMB, HYG, JNK, LQD, MUB, TLT
  - US_COMM_FUT (12): BNO, CPER, DBA, DBC, DBO, GSG, UGA, UNG, UNL, USCI, USL, USO
  - US_COMM_PHYS (4): GLD, GLDM, IAU, SLV
  - US_CTRL (5): DIA, IVV, IWM, QQQ, SPY
  - US_INTL (9): EEM, EWH, EWJ, EWW, EWZ, FXI, GREK, INDA, TUR
- India universe (included instruments by group; AMFI-code ISINs):
  - IN_CTRL (6): INF200KA1FS1, INF204KB14I2, INF204KB15I9, INF346A01034, INF732E01045, INF769K01EG9
  - IN_DEBT (17): INF0R8F01133, INF109KC14A8, INF109KC18O0, INF200KA1JT1, INF204KB1882, INF204KC1030, INF209KC1134, INF209KC1142, INF247L01AK4, INF754K01KO2, INF754K01LE1, INF754K01OB1, INF754K01QX0, INF767K01MV5, INF769K01KF8, INF789F1AZE6, INF789F1AZF3
  - IN_GOLD (23): INF082J01408, INF0R8F01042, INF109KC1NT3, INF174KA1HJ8, INF179KC1981, INF1J2R01114, INF200KA16D8, INF204KB17I5, INF205KA1BP1, INF209KB18D3, INF247L01FY4, INF251K01SU9, INF277KA1976, INF2KCX01012, INF579M01BB5, INF582M01KS4, INF666M01OE7, INF740KA1ZP2, INF754K01SE6, INF767K01SM1, INF769K01JP9, INF789F1AUX7, INF846K01W80
  - IN_INTL (6): INF204KB19I1, INF247L01AP3, INF247L01AU3, INF769K01HF4, INF769K01HP3, INF769K01HS7
  - IN_SILVER (16): INF0R8F01091, INF109KC1Y56, INF174KA1ZD3, INF179KC1DI2, INF200KB1217, INF204KC1402, INF209KB19F6, INF247L01FZ1, INF277KA1984, INF579M01BC3, INF666M01OF4, INF740KA1ZQ0, INF754K01SF3, INF769K01KG6, INF789F1AYK6, INF846K011K1
- Excluded instruments and reasons: `reference/instruments_us.csv` and `reference/instruments_in.csv`
  (`include = false` with `exclude_reason`) at the commit that adds this file; D-015 for the US exclusions.

### A2. Labels
- Parameters: `ABS_FLOOR_BPS` 200.0, `K_MULT` 3.0, `PERSIST_MIN` 3, `GAP_BRIDGE` 1, `HORIZON` 5, `BASE_WIN/MIN` 60/40, `SCALE_WIN/MIN` 250/120, `SCALE_FLOOR_BPS` 5.0, `FREEZE_MAX` 60, `COOLDOWN` 5
- Secondary labels: SEC 200.0 bps, 8 days; SEBI 100.0 bps, 7 days; no-quote 3 days (India); operational events of types creation_suspended, creation_limited, subscription_halt_fof, subscription_halt_etf_direct, industry_cap_stop, trading_halt, market_closure_unscheduled (effective date)
- Sensitivity grid: `ABS_FLOOR_BPS` ∈ [100.0, 200.0, 300.0], `K_MULT` ∈ [2.5, 3.0, 4.0], `PERSIST_MIN` ∈ [2, 3, 5] (27 label variants, built in P09) × `HORIZON` ∈ [1, 3, 5] (`y_h1`, `y_h3`, `y`)
- Event counts at freeze (dev / lockbox / India): 72 / 30 / 277 onsets. Of the development onsets, 19 have a scored pre-onset row in the 2010–2019 test folds (most others are in the training-only years 2004–2009), so development-period event metrics have low power (I-007).
- Labels are computed by `esw build labels` (P09); the label card is `reports/labels/label_card.md`.

### A3. Splits and procedures
- Development folds: test years 2010–2019; tuning folds 2010–2016; confirmation folds 2017–2019. Training rows: all US rows dated ≤ (first trading day of the test year) − `EMBARGO` trading days, purged of rows whose label window [t+1, t+9] reaches the test year; development rows whose label window reaches past `DEV_END` are dropped.
- Lockbox: 2020-01-01 → 2026-11-16; annual walk-forward refits (test years 2020–2026, each trained on all earlier US rows with the embargo) with the frozen configuration; opened once with `--frozen`.
- India: predictions from the US `core_transfer` model of the US fold whose training ends before the Indian test year (zero-shot); evaluation 2010-01-01 → 2026-11-16. India-recalibrated variant: rolling-origin calibration on earlier Indian years only; fallback to the US-fitted calibration when the earlier Indian years contain fewer than 3 onsets. Indian baselines B0–B2 fitted rolling-origin on earlier Indian years only, with the same fallback.
- Embargo 10 trading days; calibration block = last 20% of training dates (time-ordered); the model is fitted on the first 80%.
- Rows excluded from headline metrics: `lock_class = confirmed_locked`; `y` null.

### A4. Metrics and statistics
- Primary: PR-AUC; Brier skill score vs the best baseline; event recall at `THR_HIGH` and `THR_WATCH`; median lead time; false alert chains per eligible instrument-month (WATCH) and instrument-quarter (HIGH).
- Secondary: log loss, ECE (10 equal-count bins), calibration slope/intercept (logistic recalibration on logit p), ROC-AUC, secondary-trigger lead times (SEC, SEBI, operational events; `LEAD_WINDOW` 5), alert chains per week, premium cost avoided at HIGH (definition in `esw.evaluation.business`, OQ-26).
- Definitions: `esw.evaluation.metrics`, `esw.evaluation.events` (an alert chain is a run of consecutive scored trading days of one instrument with p ≥ threshold; an onset counts for recall only if it has at least one scored row in [onset − H, onset − 1]).
- Bootstrap: block = calendar month; 2000 replicates; seed 20261117; paired differences (all models scored on the same resampled months); 95% percentile intervals; onset and positive-row counts beside every metric; headline comparison repeated excluding March 2020.
- Alert budgets (D-026): HIGH ≤ 1 alert day (a scored day with p ≥ `THR_HIGH`) per eligible instrument-quarter outside episodes; WATCH ≤ 1 WATCH-or-higher alert day per eligible instrument-month; thresholds are set on development OOF predictions. Ties in the best-baseline choice for event recall go to fewer false alert chains, then higher PR-AUC. MI-10 input: not done when Part A was written (MI-10 requested); default budgets kept.

### A5. Best baselines (from development OOF, run `20261203-103713_baselines_dev`)
- PR-AUC: B2 (development OOF PR-AUC: B0 0.0015, B1 0.0046, B2 0.0059, B3 0.0057)
- Brier: B3; log loss: B3
- Event recall at the HIGH budget: B3 (development OOF recall: B0 0.00, B1 0.26, B2 0.26, B3 0.26)
- These choices are fixed here and are not re-chosen on the lockbox or on India.

### A6. Hypotheses and pass criteria

| ID | Hypothesis | Pass criterion |
|---|---|---|
| H1 | `full_us` discriminates onsets better than the best baseline on the US lockbox | Paired month-block bootstrap 95% CI of ΔPR-AUC (`full_us` − B2) has lower bound > 0 |
| H2 | `full_us` has probabilistic skill over the best baseline | 95% CI of the Brier skill score of `full_us` vs B3 has lower bound > 0 |
| H3 | `full_us` is calibrated on the lockbox | Calibration slope in [0.7, 1.3] **and** |mean p − mean y| ≤ 0.5 × lockbox base rate |
| H4 | `full_us` gives more early warnings than the best baseline at the same alert budget | Event recall of `full_us` at `THR_HIGH` minus the recall of B3 at its own development threshold meeting the same `ALERT_BUDGET_HIGH`: paired 95% CI lower bound > 0; median lead time reported |
| H5 | Controls stay quiet | `US_CTRL` HIGH alert chains ≤ 1 per 10 control instrument-years in the lockbox |
| H6 | Warning patterns transfer to India | `core_transfer` zero-shot PR-AUC on India > the best Indian baseline (by development-style rolling-origin PR-AUC): **strong pass** if the 95% CI lower bound of the difference > 0; **weak pass** if the point estimate > 0; otherwise fail |
| H7 | Root-cause tags are informative | Top-1 agreement of tags with the catalogue primary family on lockbox + India incidents > majority-class rate, one-sided binomial p < 0.05 |
| H8 | Alerts carry business value | Mean premium cost avoided at HIGH alerts > 0 with 95% CI lower bound > 0 (US lockbox); reported for India |
| H9 | Case study: Oct 2025 Indian silver | At least one Indian silver ETF reaches WATCH or HIGH on at least one trading day before the onset of its data-detected Oct 2025 episode (reported with the FoF-suspension `known_at` dates; descriptive, not statistical) |

### A7. Robustness analyses (to be reported regardless of results)
- Excluding March 2020; excluding timing-suspect episodes (and their pre-onset rows); the 27-point label grid and the horizon variants (H = 1, 3); lock-excluded vs included (India, `near_band`/`unknown` reported separately); results by group, mechanism family and year; tuning vs confirmation folds.

### A8. Commitments
"Results will be reported whatever they are. No model, feature, threshold or label change will be made after the lockbox is opened. Any analysis not listed here is reported as exploratory."

**Part A hash (SHA-256 of this file with Part B and the appendix empty, recorded in DECISIONS as D-P11-PREREG-A):** recorded in `records/DECISIONS.md` (a hash cannot be written inside the file it hashes).

## Part B — Frozen model specification (P12)

- Feature list `full_us` (IDs): ⟨P12⟩
- Feature list `core_transfer` (IDs): ⟨P12⟩
- LightGBM parameters (each model): ⟨P12⟩
- Calibration method: ⟨isotonic | sigmoid⟩
- Thresholds: `full_us` WATCH ⟨…⟩ HIGH ⟨…⟩; `core_transfer` WATCH ⟨…⟩ HIGH ⟨…⟩; each baseline at the same budgets ⟨…⟩
- Model IDs and development run IDs: ⟨P12⟩
- Lockbox refit procedure: ⟨T12.1 unchanged⟩
- Production procedure (P16): ⟨retrain on all US data to DATA_CUTOFF with frozen configuration⟩
- Development budget used: ⟨n of 3 revisions; decision IDs⟩

**Part A+B hash (D-P12-PREREG-B):** ⟨P12⟩

## Appendix — Explainability rules (P13)

⟨P13⟩

**Final hash (D-P13-PREREG-EXPL):** ⟨P13⟩

## Sign-off (MI-11)

- User: ⟨name⟩, ⟨date⟩ — "I have read this pre-registration and authorise opening the lockbox."
