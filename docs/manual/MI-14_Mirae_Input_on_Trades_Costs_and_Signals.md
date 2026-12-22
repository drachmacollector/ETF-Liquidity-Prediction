# MI-14 — Mirae Input on Trades, Costs, Signal Wording and Alert Budgets

| Field | Value |
|---|---|
| Needed by phase | Before the pre-registration Part A v2 is frozen (P16) |
| Required or optional | Optional, strongly recommended (the answers make the trading results credible to the people who asked for them) |
| Estimated user time | 30–45 minute conversation (or an email) + 15 minutes of notes |

## Why this needs you

In the 16 Dec 2026 review, Mirae's Head of ETF Products asked for a practical conclusion ("this is trading at a premium, futures are available, take the contra position: what is the average earning?") and for trading signals; the Quant Analyst asked for transparent models. Some design choices are theirs to inform, and the trading results are only as believable as the trades and costs they assume. Once Part A v2 is frozen, these choices cannot change for the lockbox test.

## Questions to ask (Head of ETF Products and/or Quant Analyst)

1. **Trades.** Which of these would a desk, a distributor's client or Mirae itself actually do? (a) A holder sells a rich gold/silver ETF and buys MCX futures; (b) a holder switches to a cheaper same-metal ETF; (c) a buyer buys a cheap ETF and sells futures; (d) cash-and-carry when MCX futures are rich vs spot; (e) a buyer waits or uses the FoF route when the ETF is rich. Any others?
2. **Holding horizon.** Are 1, 3 and 5 trading days the right horizons? Would 10 or 20 matter?
3. **Costs.** Typical all-in costs for an institutional or HNI client: brokerage on ETFs and MCX futures, impact cost on Indian gold/silver ETFs, margin funding. Anything we are missing (e.g. CTT, stamp duty, GST)?
4. **Shorting.** Can Indian gold/silver ETFs be borrowed or shorted beyond intraday in practice (securities lending)?
5. **Signal wording.** Is "Premium rich: sell/hedge candidate" acceptable for internal use? What wording would compliance require before anything reaches clients?
6. **Alert budget.** How many signals or alerts per week across all ETFs would the team read and act on?
7. **Internal data.** Could Mirae share (internally, for a later phase) creation/redemption activity, market-maker quotes or iNAV history for its own ETFs?
8. **Priorities.** Which products matter most: Mirae Gold ETF, Mirae Silver ETF, international ETFs (as a monitor), US commodity ETFs for the global business?

### Most urgent, for after the second presentation (D-043)

Early development-period results turn from loss to profit depending on the bid-ask spread (I-011). Please ask first:
- the usual quoted spread, in paise or %, for GOLDBEES, HDFC, SBI, ICICI and Mirae gold ETFs, and for the main silver ETFs, on a normal day and on a stressed day;
- the brokerage per side a desk or large client pays on ETFs and on MCX futures;
- whether a trade can be done near the closing average price.

## What to give the agent

Short notes in the chat or under MI-14 in `records/MANUAL_ACTIONS.md`: answers, numbers mentioned, and anything that should not be written in the repository (the agent records only what you choose to share, by role, not by name).

## What the agent does next

Translates the answers into the trade set, cost assumptions, signal vocabulary and alert budgets; shows you the proposal; on your approval writes them into Part A v2 with "Source: MI-14, <date>". If skipped, the defaults in System Specification §4.19–§4.23 stand and the report says they are assumptions.
