# P16 Walkthrough — Evaluation and Trading Harness, Simple Methods, Pre-Registration

| Field | Value |
|---|---|
| Phase | P16 |
| Status at time of writing | See `records/STATUS.md` |
| Period | 2026-12-22 (helpers: gold study; rules, tax and margin research) |
| Author | Claude Code |

## 1. What was completed

| Task | State | In short |
|---|---|---|
| T16.1, T16.2 Data and test years | Done | 114 questions with one loader; held-out rows need a flag; test years US 2010-2019, India 2014-2023 |
| T16.3 Measures and backtest | Done | Changes in bps, fast ranges, cost known on the signal day |
| T16.4 Simple methods | Done | B0 to B3, points score, plus two trade rules: big gaps, and expected gain above known cost |
| T16.5 Runs | Done | `20261222-165043_baselines_dev_v2`; an earlier run gave the same 6,670 numbers |
| T16.6 Pre-registration | Done | `config/pre_registration.md`, hash in D-P16-PREREG-A; v1 archived |
| Added | Done | Stress test of the gold lead; who may use it, at what tax and margin |

## 2. Findings

F19 to F28 in `records/FINDINGS.md`. The main ones:
- Gold through futures and T-bills held up in the stress test, with a smaller gain from 2021 on.
- For a gold fund, always using futures gave nothing from 2021 to 2023; using them only when quoted cheaper gave +1.75% a year from 2015, but +0.2% from 2021.
- Gaps of 2% or more, Rs 1 lakh: +43 bps a trade after costs. At Rs 10 lakh nearly every rule loses.
- The points score does not pick better trades.

## 3. What the held-out years can prove (simulated from development years)

| Test | True gain | Chance to pass |
|---|---|---|
| Gold holding cost | 2% a year / 1% a year | 57% / 31% |
| Trades of Indian funds against the future (about 36 trades) | 40 bps / 80 bps | 32% / 70% |

## 4. Decisions

D-052 (main tests, D-039, D-040), D-P16-PREREG-A, D-053 (gold fund idea), D-054 (keep improving; what counts as proof).

## 5. Deviations and limits

| Item | Effect |
|---|---|
| Trades are booked on their exit day in the baseline run | Worst fall and Sharpe are left out of the report; P20 marks them daily |
| 5 bps futures half-spread is an assumption | Largest open cost item of the gold lead |
| Oil and gas forecasts dropped | Their prices are published ten days late |
| Position-limit figure and fund gain were first written wrongly in FINDINGS and corrected the same day | None remaining |

## 6. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Gold fund uses futures only when quoted cheaper | Approved (D-053), tested in real prices, in Part A as H-FUND |
| Holding times of 5 or 10 days | Reported beside 20; user chose 20 |
| Judge the gold lead on ETF prices only | Too noisy: 32% chance to confirm a true 2% |

## 7. How to reproduce

`esw build targets` (2 min) → `esw evaluate baselines-v2` (7 min) → `esw study carry` (20 s) → `esw prereg --baseline-run <id> --approval "..."`.

## 8. Handoff

P17 starts from the marks in Part A section A5. First job: make the metal-or-futures signal work in recent years.
