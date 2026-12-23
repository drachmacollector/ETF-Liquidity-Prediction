# P20: Trading-Signal Backtest and Business Value — "What Would It Have Earned?"

| Field | Value |
|---|---|
| Phase ID | P20 |
| Depends on | P19 |
| Unlocks | P21 evidence views, P22 |
| Estimated effort | 3–5 days |
| Manual interventions | None new (MI-14 input, if received, is reflected in the pre-registered trade set) |
| Canonical references | System Specification v2.0 §4.19, §4.21, §9.2, §9.5–§9.6; Part A v2 (H-TRADE); Research Document §19–§20 |
| Requirements served | R08, R09, R16, R17, B02, B05 |

> **Scope changed on 23 December 2026 (D-068, D-070).** The trading backtests of T20.1 to T20.3 were computed with the held-out exam in P19 (`reports/evaluation/lockbox_report_v2.md`; F55 to F57) and did not pass after costs. P20 now answers what Mirae asked in the meeting: premium call (G1), market alarm (G2), rupees (G3), price chain (G4). The tasks and criteria that count are in section 1a; sections 1 to 6 are kept as the original plan.

## 1a. Revised tasks and acceptance criteria

| Task | Content | Code |
|---|---|---|
| T20.G1 | Premium call: cases, events, by size, fund (Mirae first), market state; against simple rules; repaired size forecast | `esw.value.premium_call` |
| T20.G2 | Market alarm per metal: pressure and alarm stage, every time it was on, every break, false alarms, simple alarms beside it | `esw.value.market_alarm` |
| T20.G3 | Rupees overpaid and given away at the day's average price, checked in later prices, per fund; another fund for buyer and holder; actions | `esw.value.overpaid` |
| T20.G4 | Price chain for any two dates and any fund, with picture | `esw.value.price_chain` |
| T20.LOG | The signals in the forward log (`esw monitors`) | `esw.value.live` |
| T20.REV | Independent review of all of it, then one page and annex | `reports/value/` |

| ID | Criterion |
|---|---|
| AC-20.1 | G1 from the frozen exam forecasts, counted in cases and events, per fund, with every wrong call listed and a simple rule beside it |
| AC-20.2 | G2 with every spell and every break listed, false alarms counted, simple alarms beside it, and what was chosen after looking said openly |
| AC-20.3 | G3 with average prices, checked in later prices, per fund; actions for buyer, holder and Mirae with their average result |
| AC-20.4 | G4 adds up exactly for any fund and dates |
| AC-20.5 | Signals logged daily before the outcome is known |
| AC-20.6 | One page and annex; banned-word scan and disclaimer; independent review done and its must-fix points solved |

Not done from the original plan: T20.5 (value of internal data), because the US card holds no signal on new units, so there is nothing to compare (P19 walkthrough §5). Capacity (T20.3) is answered for the trades in P16 and P19; for G3 the money traded is shown per fund.

## 1. Purpose

Answer the Head of ETF Products' closing question with out-of-sample numbers: when the system said a premium (or a basis) was out of line and a contra position was available, **what did that position earn, on average, after every cost**, how often did it work, how much money could it absorb, and who benefits (the ETF holder, the would-be buyer, the AMC). This is the project's "action statement".

## 2. Scope

**In scope:** trading backtests from the stored lockbox predictions (P19) and, for context, development OOF predictions (labelled); H-TRADE verdicts; investor views; capacity; value of data; business-value report.

**Out of scope:** changes to signals, thresholds or costs after seeing lockbox results (any later change is a new research cycle).

## 3. Prerequisites

- [ ] P19 VERIFIED; pre-registration hash unchanged.

## 4. Implementation specification

### T20.1 Out-of-sample trade P&L

`esw.trading.backtest` on lockbox signals for every trade type, market and horizon: per-signal net bps, hit rate, mean and median with month-block intervals, equity curve per ₹1 crore / $1 million, Sharpe, max drawdown, turnover, exposure; gross, net and 2× cost stress; by year, asset class, liquidity bucket and regime (before/after 1 Apr 2026 NAV basis; before/after 7 Sep 2026 band regime).

### T20.2 Headline (R08, R17)

"Average net earning per signal" per market and trade type with a 95% interval and the number of signals; H-TRADE verdicts; comparison with B-ALWAYS and B-RULE signals (did the model add money over simple rules?).

### T20.3 Capacity and realism (R16)

Capacity-limited P&L at `CAP_FRAC`; lot rounding for MCX contracts; sensitivity to entry at the open vs close, holding periods 10 and 20 days, and borrow/brokerage assumptions; a note on what intraday desks would capture that daily data cannot (AS-12).

### T20.4 Investor views (R09, B05)

- Holder: value of T-RICH and T-PEER switches (with the capital-gains caveat, OQ-37).
- Buyer: premium avoided by T-BUYER (wait, FoF route, futures) and the daily same-metal **opportunity heat map** reconstructed historically (how much a buyer saved by choosing the cheapest liquid fund).
- AMC/product: breakdown warnings before FoF subscription halts (Oct 2025 by `known_at`), structural-premium monitor for international ETFs.

### T20.5 Value of data (B02)

`full_us` vs `core_transfer` breakdown models on the US lockbox; translated into "what internal creation/redemption and market-maker data could add" for Mirae.

### T20.6 Report

`reports/evaluation/business_value_report.md`: a one-page "What this would have meant for a desk / a holder / a buyer" first, then methods, results, sensitivity, caveats (hypothetical; daily data; costs vary by investor; past performance does not predict future returns; internal research).

## 5. Deliverables

| Path | Description |
|---|---|
| `src/esw/trading/{report,views}.py`; CLI `esw evaluate trading --frozen` | Code |
| `runs/<id>_trading_{us,in}/` | Runs |
| `reports/evaluation/business_value_report.md` + figures | Report |
| Tests: backtest reproducibility from stored predictions; acceptance | Passing |

## 7. Acceptance criteria

| ID | Criterion |
|---|---|
| AC-20.1 | Out-of-sample P&L for every trade type, market and horizon (gross, net, stress) |
| AC-20.2 | Headline average net earning per signal with CIs and counts; H-TRADE verdicts; comparison with rule-based signals |
| AC-20.3 | Capacity-limited results and sensitivities |
| AC-20.4 | Holder, buyer (incl. heat map) and AMC views |
| AC-20.5 | Value-of-data analysis |
| AC-20.6 | Business-value report with caveats; banned-word scan passes |

## 8. Verification checklist

- [ ] Recompute one trade's P&L by hand from stored prices and costs.
- [ ] Check that no threshold or cost was changed after P19.

## 9. Risks

| Item | Handling |
|---|---|
| Positive gross, negative net | Reported prominently; that itself is the answer to "can I make money" for that trade |
| Few India lockbox signals | Intervals shown; development results shown separately and labelled |

## 10. Walkthrough requirements

Headline numbers; best and worst trades; capacity; investor-view highlights; **better alternatives considered** (future work).

## 11. Handoff

P21 shows the track records in the brief and dashboard; P22 builds the report and deck.
