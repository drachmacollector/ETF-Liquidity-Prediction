# P15 Walkthrough — Features v2 and First Evidence

| Field | Value |
|---|---|
| Phase | P15 |
| Status at time of writing | See `records/STATUS.md` |
| Period | 2026-12-22 (calendar research by a helper) |
| Author | Claude Code |

## 1. Entry conditions

- [x] P13 verified.

## 2. What was completed

| Task | State | In short |
|---|---|---|
| T15.1 Macro | Done | 11 signals: real yields, expected inflation, dollar, rupee, T-bills, gold and oil volatility, price ratios |
| T15.2 Basis and carry | Done | 10 signals, each fund linked to its own futures market |
| T15.3 Positioning and Indian drivers | Done | 3 signals on CFTC positions and fund flows; 7 more on duty changes, street price, peers and Indian gold |
| T15.4 Calendar | Done | 66 festival and Budget dates checked in two sources each; wedding season as an approximate rule |
| T15.5 Tests | Done | Future data cannot leak into any feature: tested on the features and on the tables they come from |
| T15.6 Evidence | First version | `reports/features/feature_evidence.md`; to be refreshed in P17 |

131 features in total (93 before).

## 3. Findings

- **India, does a gap close?** Fairly predictable. New gaps close, old ones stay (AUC 0.74 for the days already open). 11 of 98 signals hold up.
- **India, does the trade earn?** Much harder. 2 of 97 signals hold up: the size of the premium and the ETF's distance from Indian gold.
- **US:** nothing to predict; 99% of gaps close within 5 days.
- These are single signals on development data. The samples overlap.

## 4. Decisions

D-049.

## 5. Omissions and limits

| Item | Reason |
|---|---|
| `f6_wf_parity_to_spot` | Identical to an existing feature |
| Term slope for US gold and silver | No free second contract |
| Basis signals for grain, copper and basket funds | No matching futures market in our data; left empty |
| Street-price signal | Patchy between 2020 and early 2025 |
| 13 of 84 shared features are filled on less than 80% of days | Mostly the basis family, empty for shares and bonds by design |

## 6. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Measure the ETF against Indian gold instead of its NAV | Added as a signal; one of the two that hold up for earnings |
| Futures curve against T-bills instead of future against spot | Added; it has no clock noise |

## 7. How to reproduce

`esw build features` (about 1 minute) → `esw report evidence`.

## 8. Handoff

P16 uses the new panels. For P17: predict the gain before costs, subtract the cost known in advance, and trade only when enough is left.
