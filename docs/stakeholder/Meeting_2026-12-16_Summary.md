# Stakeholder meeting, 16 December 2026: summary and asks

| Field | Value |
|---|---|
| Document ID | SH-01 |
| Meeting | Project review at Mirae Asset (India), 46 minutes: presentation (0–23 min), questions and feedback (23–46 min) |
| Mirae participants (roles) | Head of ETF Products (main reviewer, day-to-day technical guide from here on); Quant Analyst; Head of ETF Sales |
| Presented | `docs/ETF early warning presentation.pdf` (14 slides; summarised in [Pitch_Deck_Summary.md](Pitch_Deck_Summary.md)) |
| Raw sources (local, not committed) | `docs/ETF early warning presentation.pdf`, `docs/Meeting transcript — Mirae Asset AI prediction project interview.md` |
| Outcome | Project accepted with a refined direction; official letter to follow via HR; Head of ETF Products and the Quant Analyst give day-to-day guidance |
| Requirements derived | [Requirements_Traceability.md](Requirements_Traceability.md) (R01–R18, P01–P08) |
| Decisions it led to | D-027 to D-034 in [`records/DECISIONS.md`](../../records/DECISIONS.md) |

The transcript is machine-made and partly reconstructed after minute 27; timestamps below are approximate. Nothing in this summary is a quote unless it is in quotation marks.

## 1. What the panel understood the project to be

The Head of ETF Products restated the idea at the start: the project does **not** predict where an asset goes (e.g. silver from $42 to $50). It predicts the **discrepancy between the ETF price and the value of what it holds** (e.g. the ETF only moving to $48), and why it happens. This framing was confirmed and is kept.

He asked where the idea came from (the October 2025 Indian silver premium and the January–February 2026 gold/silver crash, neither of which was anticipated) and what the success rate is (23:00). No model had been trained, so no figure could be given. **The next conversation needs real, honestly measured numbers.**

## 2. Head of ETF Products: feedback and asks

| # | Time | Point | What it implies for the project |
|---|---|---|---|
| S1 | 27:41 | Go back to basics: predicting the **premium/discount relative to NAV** helps people directly (profit, buying opportunity) | Forecast the premium itself (will an elevated premium come down, and by how much), not only the start of a rare breakdown |
| S2 | 28:17 | "When the result comes, they'll ask where it works." The model should work well in the **US**: liquid, market-driven, deep market-maker capital (large dealers), large sample in bonds, commodities and offshore listings | Show results where the economics support them; make the US module first-class |
| S3 | 29:20 | **Indian equity ETFs**: premiums are largely steered by the AMC and market maker together and appear when market makers hit their funding limits; mispricing there comes from lack of funds, not from the factors in the model | Do not promise prediction for Indian equity/international ETFs; treat them as monitored, and test the claim with data |
| S4 | 30:26 | **Indian gold and silver are different**: bullion traders set spot and MCX prices and do the market making themselves; premium/discount there is driven by supply and demand, as in the US | Indian gold/silver ETFs are the Indian core of the project |
| S5 | 31:39 | Tilt the case study towards US markets, where more products are predictable; Indians increasingly buy US products through apps | US commodity results are a headline, not just a training set |
| S6 | 32:36 | His "selfish interest": can the project also predict **how the spot premium/discount shifts relative to futures prices**? | A spot–futures basis module with forecasts |
| S7 | 33:12 | People do not understand how premium/discount works. Gold and silver are quoted in London (XAU, XAG); in India customs duty and other costs add a **domestic premium/discount that shifts daily**, and the ETF is quoted on that | A daily, explainable decomposition of the price chain from London to the ETF screen |
| S8 | 34:07 | Example: globally gold fell by one amount, in India by a different amount (he cited roughly 50% vs 38%, a 12-point disconnect); there is also variation between street spot and MCX | Explain period-over-period disconnects between global and Indian prices; compare street (IBJA) spot, MCX spot and MCX futures |
| S9 | 34:44 | Commodities are the most dissociated from their underlying; supply and demand is the key driver; crude, gold/silver and metal ETFs are where the disconnect is; **the disconnect is largely a spot–futures disconnect**; "that will make it practical, I can use it" | Commodity focus; supply/demand features; basis as a core layer |
| S10 | 35:37 | Possibly too broad; consider making it **purely commodity-based**; commodities are more technical, give more signals, are easier to predict and justify. "That is your call." | Commodity-first scope (D-027) |
| S11 | 36:24 | Wants a **crisp problem statement**: "I have this arbitrage opportunity — can I make money from that?" | Restate the problem as an opportunity and its value |
| S12 | 37:54 | The practical closing statement: the ETF trades at a premium, futures exist; **take the contra position (short one, long the other) and show the average earning**. Who benefits: someone who already holds the ETF or wants to buy it. Arbitrage implies money to be earned; otherwise it stays academic | A contra-trade engine with a cost-adjusted P&L backtest; investor-specific views (holder, buyer) |
| S13 | 40:23 | "Think about how you want to conclude it — like an action statement. Ultimately our industry is about making money." | Every output ends in an action a desk or adviser could take |
| S14 | 41:04 | For Mirae: gold and silver in India — predict premium/discount, spot moving away from futures. If it goes well, it could go to senior management | Mirae gold/silver focus; a management-level deliverable |
| S15 | 42:12 | Use it as a prediction tool: "premium in gold is running high, it will come down, it is unsustainable"; possibly call a client: "premium has gone up — sell or hedge". "Long shot, but if trading signals can be given, fantastic." | Explicit, backtested signals (D-029) |
| S16 | 42:58 | Clarified to the Head of Sales that this is not an index-breakout tool | Scope stays on price–value gaps |

## 3. Quant Analyst: feedback and asks

| # | Time | Point | What it implies |
|---|---|---|---|
| N1 | 24:16–25:15 | How much control is there over how the tree splits? An ML model classifies "in its own way" | Model transparency is a requirement, not a nice-to-have |
| N2 | 25:15 | The features have clear economic meaning; why not a **rule-based model**: bucket scenarios, assign a score, classify | A rule-based bucket score as a named baseline; a points-based scorecard |
| N3 | 27:19 | How were features narrowed down? How good is each one (e.g. timing) as a predictor? | A feature-evidence report: predictive power of every feature, with uncertainty |
| N4 | 36:49 | In finance people want to know **how the outcome was reached**; a logistic regression or simpler model explains the path | Interpretable primary model (D-030), GBM only if it clearly earns its place (D-034 allows better alternatives with justification) |
| N5 | 36:49 | Add **macro** features: gold and especially silver are macro-driven | A macro feature family |
| N6 | 40:35 | Hedge funds trade on this idea; there are dedicated ETF-arbitrage trading desks | The trading angle is credible; measure capacity and turnover, not only hit rate |

## 4. Head of ETF Sales

| # | Time | Point | What it implies |
|---|---|---|---|
| U1 | 39:25 | The US work could be extended to Mirae's other offices if useful | Frame the US module for Mirae's global business (Mirae Asset's US ETF arm is Global X) |
| U2 | 41:43, 44:12 | Day-to-day guidance from the Head of ETF Products and the Quant Analyst; they will tweak the direction as it develops; HR letter to follow; start indicated around July | Keep a stakeholder input channel (MI-14) and show interim results early |

## 5. What was not discussed

Alert budgets (how many alerts a desk can read), useful lead time, compliance wording and data the AMC could share internally were not discussed. The documented defaults remain assumptions (D-032). These go into MI-14.

## 6. Discrepancies between what was presented and what is built

Listed in [Pitch_Deck_Summary.md §3](Pitch_Deck_Summary.md). The main ones: probabilities were shown for 1, 3 and 5 days (only 5 days is built); WATCH 15% / HIGH 30% thresholds cannot occur at the measured base rate under the current target; "or creations suspended" is in the pitched label but not the built one; NAV roll-forward was pitched but is built only for US gold funds; several ETFs shown are excluded for lack of NAV data.

## 7. How the project responds (summary)

The revised direction (Research Document v2.0 §1, System Specification v2.0) keeps the verified foundation (P00–P11) and adds, for commodity ETFs first:

1. a **gap waterfall** that explains every rupee or dollar between the London/New York price and the ETF screen price (S7, S8);
2. a **spot–futures basis monitor and forecaster** (S6, S9);
3. **premium/discount forecasts**: will an elevated premium revert, and by how much, in 1, 3 and 5 days (S1, S15);
4. the **breakdown early warning**, now at 1, 3 and 5 days (pitch);
5. a **contra-trade engine** with a cost-adjusted, out-of-sample P&L backtest and an "average earning per signal" headline (S11–S13);
6. **explicit internal trading signals** (S15);
7. an **interpretable scorecard** with a feature-evidence report, with stronger models allowed only when they clearly win (N1–N5);
8. a pre-registered **"where it works"** test of the panel's own hypothesis (S2–S4).
