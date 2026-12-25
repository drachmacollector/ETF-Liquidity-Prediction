# Open Questions Tracker

Seeded from Research Document §13 (which holds the full "why it matters / how to resolve / default" text). Update this table when a question is resolved or a default is adopted; put the evidence path in **Resolution**.

Status: `OPEN` · `RESOLVED` (answered with evidence) · `DEFAULTED` (default adopted, with decision ID) · `CARRIED` (moved to limitations/future work in P17)

| ID | Short question | Blocks | Status | Resolution / evidence | Date |
|---|---|---|---|---|---|
| OQ-01 | Exact scope of Rule 6c-11 (UITs, commodity trusts) | P17 | RESOLVED | Rule defines ETF as a registered open-end management company: excludes UITs and commodity trusts/pools. `reports/data/primary_text_notes.md` §1 | 2026-11-17 |
| OQ-02 | NSE/BSE closing-price methodology for ETFs | P05 | RESOLVED | Close = 15:00–15:30 VWAP; closing auction from 2026-08-03 applies to F&O stocks only; ETFs expected unchanged [R]; P05 checks the 3 Aug 2026 boundary. primary_text_notes §4 | 2026-11-17 |
| OQ-03 | Per-issuer NAV and shares-outstanding history availability | P04 | RESOLVED | Per-issuer availability in `reports/data/universe_feasibility.md` and `source_probe_report.md` §1 | 2026-11-17 |
| OQ-04 | Are issuer NAV histories split-adjusted? | P07 | RESOLVED (amended P02) | iShares: adjusted (no NAV jumps). **USCF CSV, SPDR Gold (GLDM), SSGA (JNK): raw** (D-014; USO ×8.44 on 2020-04-29). Tiingo: raw close + splitFactor. Seeded in `reference/corporate_actions_manual.csv` with `applies_to` | 2026-11-17 |
| OQ-05 | Shares-outstanding timing convention per issuer | P10 | OPEN | | |
| OQ-06 | NAV valuation time per US ETF | P08 | RESOLVED | GLD NAV at 10:30am NY (LBMA PM basis); SLV on London silver price; bond/equity 16:00 ET. P02: per-instrument rows in `reference/nav_clock.csv`; rows marked [K] (futures settlement times, foreign closes, PGM) not yet checked against prospectuses — P08 checks empirically | 2026-11-17 |
| OQ-07 | RSX/ERUS/EGPT/GREK NAV history obtainable? | P04 | RESOLVED | RSX/EGPT/ERUS NAV unavailable (pages removed; no Wayback NAV files). CRSP only (MI-06). Issue I-005 | 2026-11-17 |
| OQ-08 | WTI/Henry Hub futures curve after April 2024 | P06 | RESOLVED | EIA crude and gas futures end 2024-04-05; yfinance single contracts (e.g., CLZ26.NYM) afterwards | 2026-11-17 |
| OQ-09 | Long-history credit-spread series | P06 | RESOLVED | Use FRED BAA10Y (from 1986); ICE BofA OAS truncated to 2023 on FRED | 2026-11-17 |
| OQ-10 | Indian gold/silver NAV method before/after 1 Apr 2026, per scheme | P08 | OPEN | | |
| OQ-11 | Does the Sep 2026 band framework apply to international ETFs? | P16 | OPEN (narrowed) | NSE circular 122/2026 splits only commodity vs other ETFs, so overseas equity ETFs read as ±10% / 5% flex to ±20%. Row kept `verified = n`; MI-09 B2 17 Dec 2026 (MI-09 B2): still not explicit in NSE 122/2026; row stays unverified. Monitor tier only under D-027, so it does not block the core. | 2026-12-17 |
| OQ-12 | Overseas-cap utilisation published anywhere? | P10 | OPEN | | |
| OQ-13 | MCX/IBJA domestic spot history downloadable? | P05 | RESOLVED | MCX polled spot (Ahmedabad) received by hand: gold 2005-06-06 → 2026-11-17, silver 2005-05-14 → 2026-11-17 (MI-05 VERIFIED). P05 tries automated refresh (D-010) | 2026-11-17 |
| OQ-14 | Text of SEBI 26 Feb 2026 circular and AMFI implementation policy | P08 | RESOLVED | Circular read: polled spot of exchanges settling physical derivatives, from 2026-04-01; AMFI uniform-policy text not yet located (kept under OQ-10). primary_text_notes §2 | 2026-11-17 |
| OQ-15 | India gold/silver import-duty history 2007–2026 | P05 | RESOLVED (2012 onwards) | `reference/duty_india.csv`: 8 of 19 rows verified from Budget speeches/annexes (2012, 2019, 2021, 2023, 2024); Budget 2026-27 made no change; a May 2026 rise to 15% is reported (unverified). Layer 1 only for verified periods; MI-09 D1–D7 17 Dec 2026 (D-035, D-036): rows from 17 Jan 2012 verified from PIB, CBIC, e-gazette and Budget documents, incl. the 3% education cess to 1 Feb 2018 and the May 2026 rise (Notifications 15 and 16/2026-Customs). Only pre-17 Jan 2012 per-unit duties (D1) remain unverified. | 2026-12-17 |
| OQ-16 | Current wording of SEBI direct-redemption triggers | P09 | RESOLVED | Verbatim in Mirae Silver ETF SID: discount >1% for 7 continuous days; no quotes 3 days; bid size < half creation unit averaged over 7 days. primary_text_notes §3 | 2026-11-17 |
| OQ-17 | Clause mapping 2024 → 2026 MF master circular | P17 | OPEN | | |
| OQ-18 | Historical band rules per exchange/date (incl. Feb 2026 interim) | P07 | OPEN (narrowed) | From 2026-09-07 verified (NSE circular 122/2026). Feb 2026: BSE used T-1 NAV on 1 Feb 2026 only (reports). Pre-2026 ±20% on T-2 NAV start date unknown. MI-09 B1–B4 17 Dec 2026 (MI-09 B3, B4): 1, 2 and 3 Feb 2026 session-specific bases confirmed from NSE circulars 74, 79, 85/2026 and BSE notices; T-2 rule from 4 Feb; BSE 7 Sep 2026 notice confirmed. Open: the rule before Jul 2020 (NSE) and before Feb 2026 (BSE) (B1). | 2026-12-17 |
| OQ-19 | Corporate actions in Indian ETFs | P07 | OPEN (seeded) | 22 NAV unit-split candidates (×10/×50/×100, 2015–2026) seeded `verified = n`: NSE close does not jump on the same days, so price and NAV change basis on different dates (often with an ISIN change). P07 dates both | 2026-11-17 |
| OQ-20 | Did US silver ETFs dislocate in Oct 2025 / Jan–Feb 2026? | P19 | RESOLVED | No lasting breakdown. SLV at most 4.3% below NAV on 17 Oct 2025; 19.3% below on 30 Jan 2026 for one day, because the NAV is struck hours before the close (replays `INC-US-2025-SILVER`, `INC-US-2026-METALS`) | 2026-12-23 |
| OQ-21 | Date and wording of Mirae's overseas-ETF investor caution | P17 | OPEN | | |
| OQ-22 | Useful lead time and alert budget for Mirae's teams | P16 | OPEN (narrowed) | 16 Dec 2026 review: Mirae wants premium/discount and basis forecasts with actionable trades; lead time and budgets not discussed → MI-14 | 2026-12-17 |
| OQ-23 | Tiingo terms and rate limits for this use | P04 | RESOLVED | Tiingo works with the key; free tier ~50 requests/hour (I-002) | 2026-11-17 |
| OQ-24 | Exact purity and polling convention of the MCX spot file (995 vs 999 gold; which poll is "the" daily price) | P05/P08 | OPEN | File gives commodity, unit, location (Ahmedabad) and 2–5 polls a day, no purity | |
| OQ-25 | Was Invesco QQQ converted from a UIT to an open-end fund, and when? | P17 (Rule 6c-11 coverage claim) | OPEN | SEC ticker file lists QQQ as a fund series (S000101292); `legal_form` kept `uit`, `rule_6c11 = unknown` | |
| OQ-26 | Premium cost avoided (P11 T11.3): the written formula is sign × (prem on the alert day − prem on the episode end day, or alert + 10 days if sooner). For a premium episode the end day is still a dislocation day, so the value is usually negative. Is the intended reference the first day after the gap closes, or the episode peak? | P11 → MI-11 | CARRIED (D-031) | Implemented literally in `esw.evaluation.business` and pre-registered as written (H8); the user can change it at MI-11 before the lockbox opens (a change re-hashes Part A) v2.0: superseded by the trade-outcome definitions (System Specification §4.19), which fix the reference point explicitly. | |
| OQ-27 | MCX gold/silver futures daily history: downloadable since when? | P12 | RESOLVED | Every contract from 2015-05 (Samco); gold near contract from 2013-07; silver near contract from 2014-01 (D-046) | 2026-12-22 |
| OQ-28 | Free COMEX/NYMEX contract-level history (and energy curve after Apr 2024)? | P12 | OPEN | Default: front continuous + expiry calendar | |
| OQ-29 | IBJA daily rate history downloadable? | P12 | RESOLVED | Through Internet Archive copies: 2014 to 2019 nearly complete, patchy 2020 to early 2025 (D-045, `coverage_futures.md`) | 2026-12-22 |
| OQ-30 | Indian rates (91-day T-bill, MIBOR, repo): sources and publication times | P12 | RESOLVED | 91-day T-bill auction yields 1993-2026 from an open RBI republication; known 19:00 IST on auction day. MIBOR and repo not needed for the basis | 2026-12-22 |
| OQ-31 | Dated Indian trading-cost schedule incl. 2026 changes | P16 | RESOLVED (minor rows open) | `reference/cost_schedule.csv`; no STT on gold/silver ETFs; the 2026 STT rise covers securities futures only, CTT stays 0.01%. Brokerage is an assumption (C1, C2) | 2026-12-22 |
| OQ-32 | Can Indian gold/silver ETFs be shorted beyond intraday? | P20 | OPEN | MI-14 Q4 | |
| OQ-33 | Physical creation cost and time in India | P20 | OPEN | MI-14 | |
| OQ-34 | Trades, horizons, signal frequency and wording Mirae would use | P16 | OPEN | MI-14 | |
| OQ-35 | Silver spot proxy for the US basis (SLV ounces per share) | P13 | RESOLVED | SLV NAV / ounces per share fitted to 10-Ks, error <= 3.4 bps (D-041) | 2026-12-22 |
| OQ-36 | Did MCX silver futures go into backwardation around Oct 2025? | P19 | RESOLVED | Yes: in October 2025 the near silver future stood about 1.2% below silver in India (middle value), while the next contracts still cost more. Description only | 2026-12-23 |
| OQ-37 | Taxes on switching between gold/silver ETFs or to futures | P20 | OPEN | | |
| OQ-38 | Verified Akshaya Tritiya and wedding-season dates | P15 | RESOLVED | `reference/calendar_events_in.csv` (two sources per date); wedding season is an approximate almanac rule (D-049) | 2026-12-22 |
| OQ-39 | Should an Indian ETF close at the band limit that is also the day's low/high count as `confirmed_locked` (no circuit indicator in bhavcopy)? On 1 Feb 2026, 14 of 16 silver ETFs closed exactly at the verified lower limit but are `near_band` under Spec §4.11 because they traded higher earlier | P14 | OPEN | Affects only a few India-lockbox rows; decide (logged) before P16 freezes Part A v2 | 2026-12-17 |
| OQ-40 | H-SIMPLE is measured "As H-TRADE", but H-TRADE changed in P17. Does H-SIMPLE keep the P16 costs (1 kg contract, no interest) or take those of B3? | P18, before MI-11 | RESOLVED | Proposal: report both, judge by the B3 costs, as H-SELECT does. Approved: terms of B3 (D-060), frozen in D-P18-PREREG-EXPL | 2026-12-23 |
| OQ-41 | Should the daily run move from the user's laptop to the cloud (GitHub's computers)? | after P22 | RESOLVED (yes, after the project is finished) | User, D-077. Still to be tested then, first of all: do NSE, AMFI, IBJA, RBI and the others answer a computer of GitHub? Steps in `docs/operations/CLOUD_MOVE.md` | 2026-12-23 |
| OQ-42 | Is the laptop usually awake and online at about 2:30 PM on working days? | P23 | OPEN | At 7:15 AM it is not: the user sleeps and the laptop is off (25 December 2026). 2:30 PM not answered. Default: not always; a day without a line counts as missed |
| OQ-43 | Can the people Mirae has in mind buy another fund house's ETF, or only Mirae's own? | P23 | OPEN | Default: the message shows Mirae's fund first and the other one as information |
| OQ-44 | Shall the contra trade of the same day (rule B of P24) run as a paper log beside the afternoon signal? | P24 | RESOLVED (yes, D-092) | Default: no. It would be the only honest proof, costs nothing, and needs months or years |

## State at the end of P22 (2026-12-23)

| Questions | State |
|---|---|
| OQ-22, OQ-32, OQ-33, OQ-34 | Only Mirae can answer them, after the second presentation (D-043, MI-14): useful lead time and number of alerts, short selling of ETFs, cost and time of creating units, wording |
| OQ-05, OQ-10, OQ-11, OQ-12, OQ-17, OQ-18, OQ-21, OQ-24, OQ-25, OQ-28, OQ-39 | Not answered; no figure of the final report depends on them. The defaults written beside each stay in force |
| OQ-19 | Answered in P07: 37 splits confirmed (I-004) |
| OQ-26 | Not needed any more: the rupees of P20 replaced this measure (D-070, D-076) |
| OQ-37 | Answered as far as we use it: tax is left out of every result, and the switch is a candidate only for those who pay little or none (D-073) |
