# Pitch deck presented on 16 December 2026: slide-by-slide summary and pitch-vs-build gaps

| Field | Value |
|---|---|
| Document ID | SH-02 |
| Source | `docs/ETF early warning presentation.pdf` (local, not committed; rendered from `ETF early warning presentation 2.html`, 14 pages, labelled 13 slides) |
| Purpose | Record exactly what Mirae Asset was shown, so that every commitment is either delivered or explicitly changed with a reason |

## 1. Slide by slide

| Page | Title | What it said | Status in the build (P00–P11) |
|---|---|---|---|
| 1 | ETF Arbitrage-Stress Early Warning System | Every trading day, for every ETF: "Will a large, lasting gap between price and NAV start in the next 1–5 days?" Outputs: a probability (34% shown), why (which part of the pipe is straining), and the closest past incident | Target built for 5 days only; explanations and analogues not built (old P13) |
| 2 | How ETF arbitrage works | The create/redeem loop; the project watches for the moment it stops working | Research Document §2 |
| 3–4 | Past incidents we protect against | Timeline in five families: creation blocked (UNG 2009, TVIX 2012, USO 2020, India overseas cap 2022+, Russia 2022); basket can't be sourced (India gold 2013, SLV 2021 near-miss, London silver Oct 2025, India silver Oct 2025); home market closed (EGPT 2011, GREK 2015, China A 2015, Russia 2022); bonds stop trading (taper 2013, LQD Mar 2020, India Mar 2020); crashes and trading limits (metals crash Jan–Feb 2026, India circuit locks 1 Feb 2026). "Across about 60 US ETFs and 20 years the rule finds dozens of smaller episodes" | Catalogue of 24 incidents built (P03; MI-08 review pending). EGPT, Russia, China A, TVIX have no NAV data in the panel |
| 5 | Proposed architecture | Collect → store (point-in-time) → measure (premium vs NAV, NAV rolled forward, local vs global price, normal band and z) → stress signals (9 families, ~60 features) and breakdown labels → AI core (LightGBM full US and US→India, calibration, SHAP, analogue finder) → outputs (watchlist, risk screen, daily brief, rule-based monitors); evaluation harness | Built through labels, features and harness. "NAV rolled forward" exists only as a gold post-strike move. 93 features in 10 families |
| 6 | Data sources | Tiingo, issuer sites, SEC filings; NSE/BSE, AMFI (NAV and monthly fund size), MCX/IBJA spot, SEBI/exchange/AMC events, CBIC/Budget duties; COMEX, EIA, FRED, India VIX | Built, except AMFI monthly AUM (D-018) and IBJA history (only a 30-day PDF). EIA curve ends April 2024 |
| 7 | ETFs covered and dataset size | US ≈ 60–70 (incl. SIVR, PPLT, PALL, EGPT, ASHR, VOO); India ≈ 80 (all gold and silver, Mirae FANG+, S&P 500 Top 50, Hang Seng TECH, Nasdaq 100; controls); 2004–2026, ≤ 400,000 US ETF-days; India 2007–2026 (silver from 2022) | US 38 included, India 68. SIVR, PPLT, PALL, EGPT, ASHR, VOO excluded (no NAV) |
| 8 | How the gap is measured | Premium formula; z = (today − usual) / usual wobble; local-market premium = domestic ÷ (global × ₹/$ × (1 + duty)) − 1; Layer 1 / Layer 2 diagram; "when NAV is hours or days old it is first rolled forward with futures and currency moves" | Built, except general NAV roll-forward |
| 9 | Features: US and India | US only: creation activity, capacity headroom, futures roll cost, timing, index rebalancing. Both: gap state, liquidity, NAV staleness, underlying, demand, market-wide, known constraints, calendar and context. India only: trades vs normal, festivals (Dhanteras, Diwali, Akshaya Tritiya), Budget weeks and band rules, circuit days left out | Built, except Akshaya Tritiya (dates not verified, D-022) |
| 10 | Prediction target | Premium beyond 2% **and** 3× the usual wobble; breakdown = 3+ such days in a row **or creations suspended**; predict on a normal day whether a breakdown starts within 5 days; 1-day blips ignored | Price rule built. "Or creations suspended" is only a secondary label |
| 11 | The model | LightGBM (~300 trees), calibration ("when it says 30% it happens ~3 in 10"), SHAP + analogues. Outputs: chance of a breakdown in **1, 3 and 5 days** (9% · 22% · 34%); levels NORMAL, **WATCH 15%+, HIGH 30%+**; main reason; closest past case | Not built (old P12–P13). Only H = 5 is a training target. At the measured base rate (0.11% of US development ETF-days) honest probabilities of 15–30% essentially never occur under this target |
| 12 | Testing and validation | Freeze the rules; walk-forward US 2010–2019; locked test US 2020–2026 opened once; India test (same model, unchanged); incident replays (e.g. silver Oct 2025) | Harness built; Part A pre-registration hashed but not signed |
| 13 | How we'll know it's working | Caught / false alarm / missed / correct quiet; scorecard: breakdowns caught, alerts that were right, warning time, false-alarm budget (~1 HIGH per ETF per quarter), honest probabilities, must beat "alert when today's gap is already big"; month-block resampling | Built in the harness (P11) |
| 14 | Sample output | Risk screen for an NSE silver ETF: 34% HIGH; premium vs NAV over 60 days with a normal band (−0.3% to +0.6%, today +1.8%); top reasons (local silver above global price, volume surge, gap building 4 days); closest incident: India silver ETFs, Oct 2025. "Mock-up with simulated values" | Not built (old P16) |

## 2. What the deck committed to (to be delivered or changed with a logged reason)

| ID | Commitment | Revised plan |
|---|---|---|
| P01 | Probabilities for 1, 3 and 5 days | Separate calibrated models per horizon (System Specification v2.0 §4.20) |
| P02 | Breakdown includes "creations suspended" | Composite label variant reported next to the price label |
| P03 | NAV rolled forward with futures and FX | Fair-NAV roll-forward and adjusted premium for every fund with a same-day proxy (§4.15) |
| P04 | SIVR, PPLT, PALL in the US universe | Re-attempted in P12 (core under commodity-first) |
| P05 | NORMAL / WATCH 15% / HIGH 30% | Levels kept. Thresholds come from calibration and the alert budget; the deck's percentages are declared illustrative. The new reversion targets have far higher base rates, so double-digit probabilities become realistic there |
| P06 | Must beat "alert when today's gap is already big" | Named baseline in every comparison |
| P07 | Festivals incl. Akshaya Tritiya; index rebalancing; Budget weeks | Dates verified in P15 |
| P08 | Risk screen with probability, 60-day premium vs band, reasons, closest incident | Dashboard ETF view, extended with the gap waterfall, basis and signal (P21) |

## 3. Discrepancies to be aware of when talking to Mirae

1. **Probabilities.** The deck's example (34%, HIGH) is a mock-up. Under the breakdown-onset target, a calibrated model will rarely exceed a few percent. The revised project leads with targets whose outcomes are common enough for meaningful probabilities (premium reversion, basis reversion) and keeps breakdown onset as a rare-event warning.
2. **Universe.** Six ETFs on slide 7 are not in the panel (no NAV source). Under commodity-first, SIVR, PPLT and PALL are re-attempted.
3. **NAV roll-forward.** Only US gold funds have a post-strike adjustment today.
4. **Silver ETFs from 2022** (slides 6–7): the build confirms Indian silver ETF history starts in 2022 (Mirae Silver ETF June 2023).
5. **Results.** No model has been trained; P11 development baselines show low skill for the onset target (PR-AUC ≈ 0.005 against a 0.0011 base rate). This is a motivation for the revised targets, not a hidden failure.
