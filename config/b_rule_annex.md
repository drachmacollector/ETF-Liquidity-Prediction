# B-RULE annex: the rule-based bucket score (baseline for Part A v2)

Written 2026-12-22, before any v2 outcome (reversion, basis, trade P&L) was computed or examined. System Specification §8.3; P16 T16.4; requirement R12. It becomes final when the user approves Part A v2; until then a change needs a logged reason and must also come before outcomes are examined.

**Question it answers:** on a day when the gap is elevated, how likely is it to close by at least half within h days? More points = more likely to close.

| Signal | Bucket | Points | Economic reason |
|---|---|---|---|
| Gap size, \|z\| | 2–3 | 0 | |
| | 3–5 | 1 | Bigger gaps pay arbitrageurs more |
| | ≥ 5 | 2 | |
| Persistence: days with \|z\| > 2 in the last 5, today included | 1 | 2 | One-day gaps are often timing noise |
| | 2–3 | 1 | |
| | 4–5 | 0 | A gap that stays open has a cause |
| Supply strain in the underlying: futures below spot (backwardation) 3+ days, or domestic premium z > 3 (India) | no | 1 | Metal or futures are available, so arbitrage works |
| | yes | 0 | Hard to source, so the gap can last |
| | unknown | 1 | Treated as "no"; reported separately |
| Volume today ÷ 20-day median | < 2 | 1 | No unusual demand |
| | ≥ 2 | 0 | Demand is still pushing the gap |

Score = sum (0 to 6). Reversion probability = isotonic regression on the score, fitted on training folds only. As a trading rule: act when score ≥ 4. Horizons 1, 3 and 5 days use the same points.
