# Pre-Registration (v2 template) — ETF Arbitrage-Stress Early Warning System, commodity-first direction

> Written in P16 from this template (v2, 17 Dec 2026; the v1 template is in git history and was used for the superseded Part A v1, D-031). Part A is completed and hashed in P16, Part B in P17, the Explainability appendix in P18. After MI-11 sign-off the file is frozen: any later change invalidates both lockboxes. Model estimate for internal research. Not investment advice.

## Part A — Data, targets, procedures, metrics, hypotheses (P16)

### A1. Data and universe
- `DATA_CUTOFF`: ⟨date⟩
- Tiers (System Specification §5.1): core ⟨instrument lists by group⟩; contrast ⟨…⟩; control ⟨…⟩; monitor ⟨…⟩
- Basis underlyings and contract coverage: ⟨MCX gold/silver from …; COMEX …; NYMEX …⟩
- Excluded instruments and reasons: ⟨reference to `reference/instruments_*.csv` at commit …⟩

### A2. Targets
- Breakdown labels: ⟨§4.13 parameters⟩; horizons ⟨1, 3, 5⟩; composite variant ⟨operational-event types⟩
- Elevated state and reversion: `ELEV_Z` ⟨2.0⟩, `ELEV_MIN_BPS` ⟨30⟩, `REV_FRAC` ⟨0.5⟩; premium measure ⟨prem; prem_adj as robustness⟩
- Layer-1 and basis targets: ⟨definitions, exclusions (expiry days, unverified duty)⟩
- Trades: ⟨T-RICH, T-CHEAP, T-PEER, T-CARRY, T-BUYER as defined; MI-14 adjustments⟩; `ENTRY_LAG` ⟨1⟩; `HOLD_MAX` ⟨1, 3, 5⟩; costs ⟨cost_schedule commit; 2× stress⟩; capacity `CAP_FRAC` ⟨0.10⟩
- Counts and base rates at freeze, per split (development values; lockbox counts only): ⟨table⟩

### A3. Splits and procedures
- US development folds ⟨2010–2019; tuning 2010–2016; confirmation 2017–2019⟩; India development folds ⟨2014–2023; tuning 2014–2020; confirmation 2021–2023⟩
- Lockboxes: US ⟨2020-01-01 → DATA_CUTOFF⟩; India ⟨2024-01-01 → DATA_CUTOFF⟩; annual refits with frozen settings; opened once with `--frozen`
- Cross-market rule: ⟨pooled training uses US ≤ 2019 and India ≤ 2023 before MI-11⟩
- Embargo ⟨10⟩; calibration block ⟨last 20% of training dates⟩; rows excluded ⟨confirmed_locked; null targets; expiry-excluded basis days⟩

### A4. Metrics and statistics
- Classification: PR-AUC; Brier skill vs the best baseline; log loss; ECE; calibration slope/intercept; event recall, lead time and false alerts (breakdown)
- Continuous: pinball-loss skill vs persistence; interval coverage
- Trading: mean net bps per signal (primary), hit rate, median, Sharpe, max drawdown, turnover, capacity-limited P&L, gross vs net, 2× cost stress
- Bootstrap: calendar-month blocks; ⟨2000⟩ replicates; seed ⟨…⟩; paired; 95% percentile intervals; counts beside every metric
- Alert budgets per horizon: ⟨values; MI-14 input or "defaults, assumptions"⟩
- Signal-threshold rule (applied in P17): ⟨maximise mean net bps per signal subject to ≥ n development signals per market⟩

### A5. Best baselines (development OOF, run ⟨id⟩)
⟨per target × horizon × metric: B0, B1 ("gap already big"), B2, B3, B-RULE (annex hash ⟨…⟩), B-PERS/B-AR, B-ALWAYS⟩

### A6. Hypotheses and pass criteria
| ID | Hypothesis | Comparison | Pass criterion |
|---|---|---|---|
| H-REV | ⟨…⟩ | ⟨model vs best baseline on rev_5, per lockbox⟩ | ⟨paired 95% CI lower bound > 0⟩ |
| H-DPREM | ⟨…⟩ | ⟨…⟩ | ⟨…⟩ |
| H-BASIS | ⟨…⟩ | ⟨…⟩ | ⟨…⟩ |
| H-L1 | ⟨…⟩ | ⟨…⟩ | ⟨…⟩ |
| H-BRK | ⟨…⟩ | ⟨…⟩ | ⟨…⟩ |
| H-TRADE | ⟨…⟩ | ⟨mean net bps per signal, per market⟩ | ⟨95% CI lower bound > 0⟩ |
| H-WHERE | ⟨…⟩ | ⟨skill over B1: core commodity vs monitor/control tiers⟩ | ⟨paired 95% CI lower bound > 0⟩ |
| H-EXPL | ⟨…⟩ | ⟨tags vs catalogue⟩ | ⟨> majority-class rate, one-sided p < 0.05⟩ |
| H-CASE | ⟨Oct 2025 India silver; Feb 2026; Apr 2020 USO⟩ | descriptive | ⟨…⟩ |

### A7. Robustness analyses (reported regardless of results)
⟨excluding March 2020 (US); excluding Oct 2025 and Feb 2026 (India); prem_adj; timing-suspect removal; label grid; horizons; cost stress; entry at open; liquidity buckets; regimes (NAV basis 1 Apr 2026; band regime 7 Sep 2026)⟩

### A8. Contamination statement (D-033)
⟨list of Indian 2024+ values examined before the freeze, where and why; which India-lockbox results are therefore reported as descriptive⟩

### A9. Commitments
"Results will be reported whatever they are. No model, feature, target, threshold, trade definition or cost assumption will be changed after a lockbox is opened. Any analysis not listed here is reported as exploratory."

**Part A hash (SHA-256, recorded in DECISIONS as D-P16-PREREG-A):** ⟨…⟩

## Part B — Frozen model specification (P17)
- Per target × horizon: model family (scorecard / challenger), feature list, bins and points (scorecard), parameters (challenger), adoption outcome and evidence
- Calibration methods
- Thresholds: `THR_WATCH_h`, `THR_HIGH_h` (breakdown, per horizon); `THR_SIG_h` per signal state; each baseline at the same budgets
- Expected-net-edge model per trade type
- Model IDs and development run IDs
- Lockbox refit procedure; production procedure (P21)
- Development budget used: ⟨n of 3 revisions per target family; decision IDs; D-034 proposals and outcomes⟩

**Part A+B hash (D-P17-PREREG-B):** ⟨…⟩

## Appendix — Explainability rules (P18)
⟨reason-code templates file hash; tag rule incl. BAS, MAC, POS families; analogue library construction and point-in-time constraint; waterfall narrative templates⟩

**Final hash (D-P18-PREREG-EXPL):** ⟨…⟩

## Sign-off (MI-11)
- User: ⟨name⟩, ⟨date⟩ — "I have read this pre-registration (hash ⟨first 12 characters⟩) and authorise opening the US and India lockboxes."
