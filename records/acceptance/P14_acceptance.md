# P14 Acceptance Report — Targets v2 and Trade Outcomes

| Field | Value |
|---|---|
| Phase | P14 |
| Prepared | Claude Code, 2026-12-22 |
| Overall result | **All criteria pass except AC-14.5, which waits for the user's decision (D-050)** |

## 1. Tests

Same run as P13 (`P13_acceptance.md` §1).

## 2. Criteria

| ID | Criterion | Result | Evidence |
|---|---|---|---|
| AC-14.1 | Closing and change targets, all horizons | PASS | `targets_v2.parquet`; five random cases recomputed from premiums alone |
| AC-14.2 | Indian premium and futures targets; expiry and unverified-duty rows empty | PASS | Tests; never measured across a contract change |
| AC-14.3 | Breakdown targets for 1, 3, 5 days and with creation stops | PASS | Counts per split in `reports/labels/event_counts_v2.csv` |
| AC-14.4 | Outcomes for every trade type and horizon, before and after costs | PASS | 572,615 rows; one trade recomputed from raw prices |
| AC-14.5 | Data gates passed or decision recorded | **OPEN** | 13 of 19 pass. The six futures-mispricing gates have 102 to 181 days where 200 are asked. Proposal: pool by exchange (D-050) |
| AC-14.6 | Target card written, catalogue updated | PASS | `reports/labels/target_card_v2.md`; D-048 |

## 3. Checklist

| Check | Result |
|---|---|
| Random closing cases checked | Done as a test, on numbers instead of plots |
| One trade recomputed by hand | Done as a test |
| Features import nothing from labels or trades | Import-guard test |
| Held-out years: counts only | Automatic scan of the card and the counts file |
