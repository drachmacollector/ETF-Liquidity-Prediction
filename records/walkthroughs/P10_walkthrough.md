# P10 Walkthrough — Feature engineering: stress signals

| Field | Value |
|---|---|
| Phase | P10 |
| Status at time of writing | VERIFIED |
| Period | 2026-11-19 → 2026-12-03 |
| Sessions | 2 (2026-11-19 family code, uncommitted; 2026-12-03 review, fixes, tests, reports) |
| Author | Claude Code |
| Git commit at end | the P09–P11 commit of 2026-12-03 |

## 1. Entry conditions

- [x] P08 VERIFIED. Features were built without reading labels (import guard, source scan).

## 2. What was completed

- T10.1 registry, `pit` accessor (decision time τ(t) = 08:00 local on the next trading day; as-of joins by `known_at`) — done.
- T10.2 families F1–F10 — 93 features registered, 1 omitted (D-022). T10.3 peers with asset-class fallback — done.
- T10.4 panels `features_{us,in}.parquet`, dictionary, availability matrix, EDA — done. T10.5 tests 1–5 — done. T10.6 `esw build features [--market]` — done.

## 3. Outputs

| Output | Path | Rows | Notes |
|---|---|---|---|
| US panel | `data/derived/features/features_us.parquet` | 190,253 | + `*_missing`, `asset_class`, `scorable` |
| India panel | `data/derived/features/features_in.parquet` | 124,759 | |
| Reports | `reports/features/{feature_dictionary.md,.csv, availability_matrix.md, feature_eda.md, core_coverage.csv, scale_free_check.csv}` | | |

## 4. Key results

- Features by family (core / non-core): GAP 16/0, CRE 3/11, LIQ 8/1, STL 8/1, UND 10/1, DEM 9/1, MKT 8/0, CAL 4/3, CTX 3/6; 69 core.
- Core coverage on scorable rows 2010 → DATA_CUTOFF (AC-10.4): all core features ≥ 80% in both markets except, by construction, `f3_constraint_age` (null unless a constraint is active), `f6_lp_med5/chg20/z` (gold/silver only; missing-aware per spec) and `f6_und_rv20_z/ret5` in the US (78%: bond funds have no mapped underlying series).
- Scale-free check: 32 of 160 core feature × asset-class cells differ by more than 0.5 × IQR between the US and India. Main transfer risks: unstandardised levels (`f4_amihud20_log` depends on the currency, `f4_edge_spread21` is 2–7× wider in India, `f1_prem_bps_abs_level` for domestic equity), NAV-timing correlations (`f5_corr_px_nav20`, `f5_lead_corr60`: Indian NAVs are struck at the local close, so lead correlation ≈ 0), and fund age. P12 should consider these when building `core_transfer`; P15 reports them.
- Future-injection test: 7 decision dates (4 US, 3 India), every row with `known_at > τ(t)` perturbed (pricing rows after t, late NAV rows, series, capacity, events shifted); all features of all instruments on those dates unchanged. Rebuild equality: identical content hashes.

## 5. Decisions

| ID | Decision |
|---|---|
| D-022 | Omissions/deviations: `f6_roll_window` omitted; `f7_flow_lastmonth_pct`, `f10_log_aum` US-only non-core; peer fallback; coverage on scorable rows |
| D-023 | Point-in-time fixes: NAV-spike gap, ad hoc closures, constraint resolution/decay, trading-day age, settings-driven thresholds |

## 6. Deviations

| Planned | Actual | Reason | Decision |
|---|---|---|---|
| Every T10.2 feature | 93 of 94 | no dated roll calendars | D-022 |
| `peers.py` module | peers inside `f7_demand.py` | smaller code | — |
| `tests/unit/test_features_*.py` per family | one `tests/unit/test_features.py` with a case per family + registry meta-test | — | — |

## 7. Issues found in the previous session's uncommitted code (fixed)

- F3 constraints never ended when closed by a separate resolving event (e.g. UNG 2009 "creation limited" active until 2026).
- NAV-spike days were blank in the gap features because the spike flag uses t+1 (one-day look-ahead).
- Calendar look-ahead features could see unannounced closures (Hurricane Sandy 2012 etc.).
- `f9_days_to_holiday` crashed on calendars without weekday holidays; `f9_post_long_break` depended on datetime resolution; `f1_rt_dd_count20` hard-coded the label floor.

## 8. Unresolved

- Transfer risks above are for P12/P15. Indian AUM/flows remain unavailable (D-018).

## 9. Manual interventions

None.

## 10. Current state

Panels and reports from run `20261203-100457_features`; tests in §4 pass.

## 11. Reproduce

`python -m esw build features` (≈ 2–3 minutes).

## 12. Handoff

P11 joins features with labels only in `esw.evaluation.dataset`.
