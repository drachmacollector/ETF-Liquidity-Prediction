# P09 Walkthrough — Labels: dislocation episodes and targets

| Field | Value |
|---|---|
| Phase | P09 |
| Status at time of writing | VERIFIED |
| Period | 2026-11-19 → 2026-12-03 |
| Sessions | 2 (2026-11-19 core code, uncommitted; 2026-12-03 review, completion, verification) |
| Author | Claude Code |
| Git commit at end | the P09–P11 commit of 2026-12-03 |

## 1. Entry conditions

- [x] P08 VERIFIED (2026-11-19).

## 2. What was completed

- T09.1 isolated `esw.labels` (recomputes baseline/scale; no `esw.pricing` or `esw.features` import; guard test) — done.
- T09.2 single-pass algorithm with pending-run hold-back (equivalent to the retroactive freeze), freeze up to FREEZE_MAX, structural absorption — done; equivalence now tested explicitly.
- T09.3 outputs incl. 27 sensitivity variants — done. T09.4 timing-suspect flag — done.
- T09.5 linking, unmatched reasons, anchor refinement — done (D-024). T09.6 gate — passed. T09.7 label card — done. T09.8 `esw build labels [--variant default|all]` — done.

## 3. Outputs

| Output | Path | Size | Notes |
|---|---|---|---|
| Daily labels | `data/derived/labels/daily_labels.parquet` | 315,012 rows | `y`, `y_h1`, `y_h3`, eligibility, cooldown |
| Episodes | `data/derived/labels/episodes.parquet` | 379 | linked incidents/events, SEC/SEBI trigger dates |
| Secondary triggers | `data/derived/labels/secondary_triggers.parquet` | sec, sebi, noquote, op_event | |
| Variants | `data/derived/labels/variants/<floor>_<k>_<pm>/` | 27 | counts in `reports/labels/variant_event_counts.csv` |
| Reports | `reports/labels/` | label card, counts, linking, anchors, 3 figures | |

## 4. Key results

- Onsets: US development 72 (4 groups, 12 years, 33 months), US lockbox 30, India 277 (18 structural, Indian international ETFs). Gate passed.
- Positive rate of `y`: 0.28% (US dev), 0.20% (lockbox), 1.28% (India).
- Timing-suspect episodes: 23 of 72 (US dev), 8 of 30 (lockbox), 40 of 277 (India); concentrated in gold/silver and international funds, as expected.
- 12 of 24 incidents linked. Unlinked: 6 have no instrument in the panel; 3 fall before the scale is defined (UNG 2007, UNG May 2009, GREK 2015); 4 are near misses under the frozen definition (gold EFP 2020 and SLV 2021, Oct 2025 and Jan 2026: isolated or sign-flipping crossings).
- Largest episode: IN:INF247L01AU3 from 8 Sep 2026, premium up to +23,500 bps (close 396 vs NAV 118 on 18 Sep 2026) after successive +20% limit-up days under the new band framework, with creations shut by the overseas-investment limit (INC-IN-2026-INTL); checked against prices and volumes, not a unit error.
- Power caveat for P11: most US development onsets are in 2006–2009 (2008 bond crisis); the 2010–2019 test folds hold about 20 onsets (I-007).

## 5. Decisions

| ID | Decision | Why |
|---|---|---|
| D-021 | Accept UNG 2009 onset 7 Aug 2009 | Measured; no tuning |
| D-024 | Analogue anchors = data onset − 1; three large shifts flagged for MI-08 | T09.5 |
| D-025 | Day-independent calendars; failure-safe rebuild | Rebuild test had deleted the curated store |

## 6. Deviations

| Planned | Actual | Reason | Impact | Decision |
|---|---|---|---|---|
| UNG 2009 onset within ±10 td | +22 td | data | none on definitions | D-021 |
| `secondary.py`, `linking.py` modules | functions in `build.py` | smaller code | none | — |
| `y = 0` needs "fully observed" window | implemented as "all rows valid" | strict reading | a few negatives lost on NAV gaps | — |

## 7. Issues

| ID | Issue | Status |
|---|---|---|
| I-007 | Few onsets in the 2010–2019 test folds | OPEN (reported in P11, pre-registration A2) |

## 8. Unresolved

- MI-08 (catalogue review) still pending; anchors with shifts > 20 trading days are listed for it.

## 9. Manual interventions

None required by P09. MI-08 and MI-09 remain REQUESTED.

## 10. Current state

Labels and reports built from the curated store rebuilt on 2026-12-03 (pricing panel identical to P08).

## 11. Reproduce

`python -m esw build pricing` (if needed) → `python -m esw build labels` (≈ 12 minutes, 28 labelling passes).

## 12. Handoff

P11 reads `daily_labels.parquet` and `episodes.parquet` only through `esw.evaluation.dataset`.
