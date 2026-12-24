# P26 Walkthrough — US Oil and Gas ETFs: Spot against Future

| Field | Value |
|---|---|
| Phase | P26 |
| Status | VERIFIED |
| Period | 2026-12-24, 2:55 PM to about 4:00 PM |
| Author | Claude Code (helper: one independent reviewer) |

## 1. What was completed

| What | Where |
|---|---|
| Contract prices, NAVs, calendar of contract changes | `esw.oilgas.curve`; after April 2024 `esw.oilgas.archive` |
| Fee ratios 2006 to 2025 with source | `esw.oilgas.filings`, `fees`; `reference/uscf_fees.csv` |
| Exact split between any two days | `esw.oilgas.split`; table `data/derived/oilgas/split_daily.parquet` |
| Forecast of falling behind | `esw.oilgas.forecast` |
| Pairs USO and USL, UNG and UNL | `esw.oilgas.pair` |
| Rule, runs, page | `config/oilgas_rule.md`, `esw.oilgas.run`, `report`; `reports/oilgas/oilgas_tests.md` |
| Live log | `esw.oilgas.live`, `docs/operations/OILGAS_LOG.md` |

## 2. Results

F110 to F115. In one sentence: we can say to the cent why an oil or gas ETF did not follow the price in the news, and for gas a month ahead how far it will fall behind, but nobody earns that distance with a pair of ETFs.

## 3. Surprises

- **A perfect forecast that was no forecast** (I-048): the rebuilt Brent price contained the answer.
- **It works in both directions.** In 2026 USO doubled while oil rose by half.
- **USO changes its contracts earlier than it did.** Since 2024 most of the change is made before our decision day.
- **Selling USO short costs about 5% a year**, ten times our old assumption.
- **The Internet Archive holds what no free source sells:** full tables of contract prices, equal to the agency's to the cent.

## 4. Decisions and deviations from the plan

D-093, D-094. The plan's "later contracts from the ETFs' own holdings" was dropped, because prices read from the fund contain the answer. The live log was added.

## 5. Better alternatives considered

- Paid contract prices: would add Brent before 2023 and gas after April 2024. Not needed for the answers.
- A forecast for USO from its holdings of 2020 to 2023: that time is over.
- More versions of the pair: excluded by the rule.

## 6. Requirements delivered

S2 and S5: a result for the US. S6 and S9: spot against futures, for the ETFs where it matters most. S7 and S8: the split, as for India. S12: an honest answer to "contra position, average earning". G4, G5, G6.

## 7. How to check it yourself

Open `reports/oilgas/oilgas_tests.md`. Any two dates: `python -c "from esw.config import get_settings; from esw.oilgas import split as S, curve as C; print(S.split(S.daily(get_settings(), 'USO', C.LAST_DAY), '2016-02-08', '2016-03-08'))"`. Again from the start: `python -m esw.oilgas.run learn`, `... run exam`, `python -m esw.oilgas.report`.

## 8. For the next phases

For the dashboard in P27: the split with two dates to choose, today's lines of `outputs/forward_log/oilgas.csv`, one sentence on the pair. P25 does not need anything from P26.
