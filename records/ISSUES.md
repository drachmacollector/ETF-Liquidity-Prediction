# Issue Log

Format: [`docs/process/Documentation_Logging_and_Phase_Gates.md`](../docs/process/Documentation_Logging_and_Phase_Gates.md) §6. IDs `I-001`, `I-002`, … Severity: low | medium | high | blocker. A `blocker` sets the phase to `BLOCKED_ON_ISSUE` in `STATUS.md`.

## Open

### I-001 — USCF NAV download has no shares outstanding [ACCEPTED 2026-12-23]
- Found: 2026-11-17 · Phase: P01 · Severity: medium
- Symptom: USCF's "Download Historical NAV Performance" CSV contains only Date and NAV.
- Impact: Creation-activity features (F2) are missing for USO and UNG, the anchor capacity incidents (2009, 2020). Capacity headroom (F3, from SEC filings) is unaffected.
- Options: shares outstanding from 10-Q/10-K (quarterly, too coarse); CRSP (MI-06); accept missing-aware features for these funds and state it. Decide in P04/P10.
- Update 2026-11-17 (P02): CRSP not available (D-011). Remaining options: P04 tries the USCF page data feed automatically (D-010) for daily shares; otherwise missing-aware features. GREK's Global X file also lacks shares outstanding.
- End of the project (P22): The sign "new units" stays missing for these funds; no card uses it, and the US is background only (D-075).

### I-002 — Tiingo free-tier rate limit (~50 requests/hour) [RESOLVED 2026-12-23]
- Found: 2026-11-17 · Phase: P01 · Severity: low
- Symptom: HTTP 429 for DIA, IVV, IWM, QQQ and VOO metadata during probing.
- Plan: P04 paces Tiingo at ≤ 45 requests/hour (`sources.us_prices.tiingo_requests_per_hour`); yfinance fallback exists for all five.
- End of the project (P22): Downloads are paced; the daily run stays far below the limit.

### I-003 — Nippon "BeES" ETFs have NAV history only from 2016-11-07 under current AMFI codes [RESOLVED 2026-12-22]
- Found: 2026-11-17 · Phase: P01 · Severity: low
- Symptom: GOLDBEES, NIFTYBEES, BANKBEES and JUNIORBEES start 2016-11-07 in mfapi and are absent from AMFI's 2010 snapshot (predecessor AMCs: Benchmark → Goldman Sachs → Reliance → Nippon).
- Impact: GOLDBEES, the largest gold ETF, lacks NAV before Nov 2016 unless predecessor codes are found. Nine other gold ETFs cover 2007–2011 onwards.
- Plan: P02 searches AMFI snapshots for predecessor scheme codes by name.
- Update 2026-11-17 (P02): NSE bhavcopies show the predecessor ISINs (GOLDBEES INF732E01102 until 2019-12-19; NIFTYBEES INF732E01011; BANKBEES INF732E01078; HNGSNGBEES INF732E01227); they are in `symbol_history.isin`. The same pattern affects LICMFGOLD (IDBI Gold ETF ISIN INF397L01554 until 2026-03-05) and other merged funds. The AMFI 2010 snapshot does not carry these ISINs, so the old AMFI codes are still unknown. P05: look up the predecessor ISINs in AMFI `all_for_date` snapshots (e.g., 2012, 2015, 2018) and stitch NAV histories; until then pre-2016 BeES NAV is missing. Prices are unaffected (bhavcopy by ISIN/symbol, from 2007).
- Update 2026-12-18: predecessor AMFI codes found in AMFI's daily NAV history report (GOLDBEES 105085 → 115744 → 140088; IDBI Gold 115939 → LIC MF 151961; the other BeES likewise). `reference/amfi_code_history.csv` and `esw ingest-in-nav-history` join them (D-037). Closes when the laptop rebuild confirms the curated NAV coverage.
- Resolved 2026-12-22: curated and priced on the laptop. GOLDBEES premium from 2007-03-19, LIC/IDBI gold from 2011-11-17. Premium around each hand-over checked: gold funds and BANKBEES are continuous. NIFTYBEES (-49 bps), JUNIORBEES (-91 bps) and HNGSNGBEES (+200 bps) change level in Aug 2011, so those three old links stay `verified = n` (control and monitor funds only).

### I-004 — Unit splits in Indian gold ETFs [RESOLVED 2026-11-18]
- Found: 2026-11-17 · Phase: P01 · Severity: medium
- Symptom: e.g., Kotak Gold ETF NAV ≈ ₹1,657 (Jan 2010) vs low hundreds now.
- Plan: P02 seeds corporate actions; P07 detects and reconciles (OQ-19).
- End of the project (P22): P07 confirmed 37 splits with price and NAV dates; no candidate is left (`records/acceptance/P07_acceptance.md`).

### I-005 — RSX, EGPT and ERUS NAV history unavailable from free sources [ACCEPTED 2026-12-23]
- Found: 2026-11-17 · Phase: P01 · Severity: medium
- Impact: The Russia 2022 and Egypt 2011 incidents become catalogue-only (no model data) unless CRSP is available (MI-06). Prices exist on Tiingo.
- Update 2026-11-17 (P02): MI-06 declined (no WRDS access, D-011). The three funds are `include = false` in `reference/instruments_us.csv`; incidents stay catalogue-only in P03.
- End of the project (P22): No free source was found. The incidents stay in the catalogue without prices.

### I-006 — Bhavcopy lists only traded securities: listing dates of thin ETFs are approximate [RESOLVED 2026-11-18]
- Found: 2026-11-17 · Phase: P02 · Severity: low
- Symptom: monthly samples miss ETFs with no trades on the sample day (e.g., ICICI's Sensex ETF appears first in Aug 2014 under SPICE although it listed in 2003). `listing_date` is the first appearance found by bisection, so for thin ETFs it can be late.
- Plan: P05 scans every bhavcopy and replaces `listing_date` with the first appearance in the full history; the inception date (first NAV) is the fallback for NAV-clock coverage.
- End of the project (P22): Listing dates come from the full set of daily files since P05 (first day in a file, or the first NAV).

### I-007 — Few episode onsets in the 2010–2019 development test folds [ACCEPTED 2026-12-23]
- Found: 2026-12-03 · Phase: P11 · Severity: medium
- Symptom: 72 US development onsets pass the P09 gate, but most lie in 2006–2009 (2008 bond crisis), which are training-only years. The 2010–2019 test folds hold 91 positive rows (about 20 onsets with a scored pre-onset row).
- Impact: development-period event metrics and model-vs-baseline comparisons have wide intervals; P12 tuning on PR-AUC is noisy. The lockbox (30 onsets) carries most of the evidence.
- Options: accept and report (CIs and onset counts beside every metric; done in P11 and stated in pre-registration A2); widening the universe would need new data (P01/P04) and a logged decision before P11 freezes. Decision for the user at MI-11.
- Update 2026-12-17 (v2.0): mitigated by the revised direction. The new headline targets (premium, basis and Layer-1 reversion; trade outcomes) have far higher base rates, India now has its own development period (D-028), and breakdown onset remains a secondary, rare-event module. Power is re-checked by the P14 gates.
- End of the project (P22): Reported beside every result; the lasting breakdown of US funds missed its mark in P19 for the same reason.

### I-008 — Cross-sectional z features used peers' late NAV [RESOLVED 2026-12-03]

- Found by the future-injection test (T10.5) on Indian dates: `f7_peer_z_median`, `f7_peer_z_dispersion`, `f7_peer_share_absz_gt2` and `f8_breadth_absz_gt2` counted the z of other instruments whose NAV for t is published after τ(t).
- Fix: those instruments are excluded from the cross-section (`nav_late`). Features rebuilt (run `20261203-*_features`, latest). US feature panel unchanged cell for cell, so the P11 baseline run and the Part A hash are unaffected; only Indian values moved.
- The test now draws dates with at least the median cross-section and 5 Indian dates (>= 105 pairs).

### I-009 — Pitch to Mirae differs from the build in several places [RESOLVED 2026-12-23]
- Found: 2026-12-17 · Phase: between P11 and P12 · Severity: medium
- Symptom: the 16 Dec 2026 deck promised probabilities for 1, 3 and 5 days, WATCH 15% / HIGH 30% levels, "or creations suspended" in the breakdown label, NAV roll-forward for stale NAVs, and SIVR/PPLT/PALL/EGPT/ASHR/VOO in the universe. The build has H = 5 only, an onset base rate (0.11%) at which 15–30% probabilities essentially never occur, op events only as secondary labels, a gold-only post-strike adjustment, and those six ETFs excluded.
- Resolution plan: every item is mapped in `docs/stakeholder/Pitch_Deck_Summary.md` §2 and `Requirements_Traceability.md` (P01–P08) to a phase and acceptance criterion; P22 audits them. Closed when P22 AC-22.4 passes.

### I-010 — Indian 2024+ data were partly examined before the India lockbox was defined [RESOLVED 2026-12-23]
- Found: 2026-12-17 · Phase: between P11 and P12 · Severity: medium
- Detail: D-033 lists the exposures (P08 known facts for Oct 2025 and Apr 2026, NAV-basis report, P08 lock findings for 1 Feb 2026, P09 counts and top episodes). None was used for a modelling choice.
- Update 2026-12-23 (P19): while building the replays, a helper printed the texts of `reference/incidents.csv`, among them the listed Indian incidents after June 2025 with their peak sizes (Oct 2025, Nov 2025, Feb 2026). No price, forecast or result of those months was shown.
- Handling: contamination statement in Part A v2; affected India-lockbox results (notably the Oct 2025 silver replay) reported as descriptive. Reported in P19: verdicts are shown with and without October 2025 and February 2026.
- End of the project (P22): Disclosed in the pre-registration (A8, N5), in the exam report and in section 3 of the final report.

### I-011 — Bid-ask spreads of Indian ETFs are not measured [ACCEPTED 2026-12-23]
- Found: 2026-12-22 · Phase: P12 · Severity: high
- Symptom: the only spread estimate comes from daily open/high/low/close (EDGE). It gives about 50 bps for SLV and 294 bps for GOLDBEES in 2021, which is far too high for busy funds.
- Impact: early after-cost studies change sign between the 5 bps floor and this estimate, so whether the trades earn money cannot be settled from the data in hand.
- Update 2026-12-22: measured for Rs 1 lakh orders from NSE's monthly impact-cost files (41 months, 2010-2023; `esw.trading.spread`, walk-forward error about 18%). Still open: larger orders (extrapolated), days with a large premium (the published figure is a six-month average), and months with no file (Jun 2016 to Feb 2019, Jul 2021 to Apr 2023).
- Options to narrow it further, none needed for P12: record live order books through a free broker API the user opens; NSE historical order data (paid).
- End of the project (P22): Stated as a limit in summary, report and dashboard: costs of large orders are not tested. Only a broker's order book or Mirae's own data can narrow it further.

### I-012 — Label build and rebuild times [ACCEPTED 2026-12-23]
- Found: 2026-12-22 · Severity: low
- `esw build labels` took 52 minutes; the 27 variants now run in 6 processes. The primary labels and the feature build still run in one process.
- Update 2026-12-22 (P15): the feature build takes about a minute for both markets (peer features rewritten, same results). The 27 label variants remain the slow part (27 minutes on a busy machine); from now on a variant is only recomputed when its rows, parameters or code change.
- End of the project (P22): The primary labels take under half a minute, all 27 variants about half an hour; a variant is only computed again when its data or code change.

### I-013 — MCX spot in the live store is inferred after 17 Nov 2026 [RESOLVED 2026-12-22]
- Found: 2026-12-22 · Phase: P13 · Severity: low
- MCX's spot page cannot be downloaded by a script. After the last export the live store takes the Indian spot from the NAVs of the ETFs, which are built on it since April 2026 (funds agree within 9 bps for gold, 23 for silver).
- Fix: a fresh manual export of the MCX spot prices (guide MI-05) replaces the inferred days automatically.
- Update 2026-12-22: the user exported 17 Nov to 22 Dec. All inferred days are replaced; the forward log did not change, because no monitor had fired on them. Against the real prices the estimate was typically 21 bps off in gold and 38 in silver, at worst 149 and 196, more than the spread between funds had suggested. Later days now come from IBJA automatically (D-051), typically 16 bps (gold) and 20 bps (silver) from MCX. No regular export is needed.

### I-014 — Six errors in the first version of the explanations [RESOLVED 2026-12-23]
- Found: 2026-12-23 by an independent review · Phase: P18 · Severity: medium (texts only; no rule, model or result of an earlier phase used this code)
- (1) Raw code names in texts when a figure was missing. (2) Gold records counted a contract one day after its end, but its result is measured until two trading days after. (3) Texts of 2015 quoted results of 2021 to 2023. (4) Incidents still running were called "past". (5) "No comparable case" on days without a 5-day outcome yet; it would have hit every live day. (6) Silver trade cost up to 27 bps too high in the text.
- Fix: all six in `esw.explain`; tests at the end of `tests/unit/test_explain.py`. Runs `20261223-061538_explain_dev` and `20261223-062059_explain_dev` hold the errors: do not use them.
- Lesson: a value averaged over days *around* an event is known only when the last of those days is over. Check this in P19 to P21 too.

### I-015 — US breakdown warnings carry almost no information [RESOLVED 2026-12-23]
- Found: 2026-12-23 · Phase: P18 · Severity: medium
- A breakdown followed within 5 days on 0.8% of HIGH days in US funds, against 17% in India (F42). The levels are frozen and stay as they are.
- Update P19: on 2020 to 2026 a breakdown followed on 6.7% of HIGH days, but 24 of 29 breakdowns lie between February and July 2020 (F51). The plan for P21 stays.
- To do in P21: show US warnings as background, not as signals. In P19: report US and India separately, as Part A already asks.
- End of the project (P22): Done in P21: US as one background page without warnings.

### I-016 — Cause tags are no better than luck [RESOLVED 2026-12-23]
- Found: 2026-12-23 · Phase: P18 · Severity: low
- 5 of 10 incidents, against 4 of 10 by always naming the same cause (F41, D-058). Not tuned afterwards, because ten incidents would only teach the rule those ten.
- Update P19: 3 of 8 on the held-out years, still luck.
- To do in P21: word it as a hint ("likely cause"), never as a finding.
- End of the project (P22): Done in P21: cause tags are not shown anywhere (4 of 11 right on all incidents of the test years).

### I-017 — The code could not open India only to June 2025 [RESOLVED 2026-12-23]
- Found: 2026-12-23 while recording MI-11 · Phase: P19 · Severity: **high**
- `frozen=True` opens every Indian row up to `DATA_CUTOFF` (16 Nov 2026), in `esw.evaluation.dataset`, `esw.evaluation.tasks`, `esw.models.inputs`, `esw.trading.carry` and `gold_switch`; `esw.trading.dear_etf` has no such switch yet. One careless call would open part 2 for good.
- Constraint: `models/inputs.py`, `gold_switch.py` and `dear_etf.py` are frozen (B6) and must not change.
- Proposed fix: a capped copy of the curated and derived tables without any Indian row after 2025-06-30 (all date columns, also outcomes, publication dates and futures), and settings that point to it. P19 reads only this copy. Outcomes that reach past 30 June 2025 (up to 21 trading days for trades, 9 for breakdowns) are missing there and are left out of the interim result. Tests: no later Indian row in any table; the full store refuses `frozen=True` for India.
- Until this is fixed and tested: no call with `frozen=True`.
- Fixed 2026-12-23 (`esw.evaluation.held_out`): the curated tables are cut at 30 June 2025 and all derived tables are built again from the cut copy (`data/held_out/in_part1/`), so an outcome that needs a later price does not exist there. `frozen=True` is no longer used for the evaluation. The normal store now refuses every Indian row after that day, with any flag or setting. A rebuild cut at 30 June 2023 gave the same values as the normal store in 508,130 trade outcomes, 78,138 target rows and all prices; only I-018 differs. Tests: `tests/unit/test_held_out.py`.

### I-018 — Futures positions reported together are taken in chance order [RESOLVED 2026-12-23]
- Found: 2026-12-23 by comparing the capped copy with the normal store · Phase: P19 · Severity: low
- After a US government shutdown several weekly CFTC reports are published at the same moment. `esw.features.pit.asof_series` sorts by publication time only, so which of them counts as the latest depends on the length of the table. Found in Indian fund-days from March 2019 to March 2020: `f13_cot_mm_net_z` differs on 2,957 fund-days, mostly by less than 0.01, at most 0.25.
- Effect: no card and no money rule uses it. It is one of two indicators of the cause tag "a rush of buying or selling".
- Not fixed before the opening, because the tags are frozen. Fixed in P21 (`esw.features.pit.asof_series`): sorted by publication time, then by report date. A rebuild gives the 331,597 stored fund-days unchanged; only shortened tables could differ. Test: `tests/unit/test_pit_rules.py`.

### I-019 — The US rehearsal would have crashed; found before the opening [RESOLVED 2026-12-23]
- Found: 2026-12-23 by the independent review · Phase: P19 · Severity: high
- The US data copy lacked one table, cause tags were judged per market instead of together, and a check at the end could mark a good run as failed. Also: a crash if a market has no incident with data, a killed run that left no trace, after-tax rates divided by calendar years instead of months, Indian T-bill yields in the US copy.
- Fix: all, with tests; then both openings were rehearsed through the real command on older years.
- Accepted: the US cause evidence for the India fund INDA uses the Nifty index after June 2025. No Indian fund, premium or result is involved.
- Runs that are rehearsals only: `20261223-083639_rehearsal_store_us`, `20261223-083945_rehearsal_store_in`.

### I-020 — MCX file of 30 January 2026 missing on a day of a contract change [RESOLVED 2026-12-23]
- Found: 2026-12-23 by the independent review · Phase: P19 · Severity: low
- The full MCX file for that day is not in the Samco archive; the second source (nearest contract only) fills it, with the April gold future 8% below metal on a day gold fell about 10%. H-CARRY is -1.5% a year with it and about -2.3 if the contract is changed one trading day later. No verdict changes.
- To do in P20: look for the official file; if found, report both figures. The held-out run is not repeated for this.
- Settled in P21 from the data: the second source gives the April gold future a settlement of 152,345, and the next session (1 February) opened at 151,610, 0.5% lower. The 8% below metal is real: gold fell during the night, after the metal price of the afternoon. The figures of H-CARRY stay as reported. For silver the second source has no price of that day; the brief then shows the price of the day before and says so.

### I-021 — Scratch tables with 2024+ rows in the folder for development years [RESOLVED 2026-12-23]
- Found: 2026-12-23 by an old guard test · Phase: P20 · Severity: low. `market_gauge.parquet` and two more tables of P20 lay in `data/derived/explain/`, which must end in 2023.
- Fix: moved to `data/derived/value/`; scripts changed. The live module `esw.value.live` is now a named caller of `frozen=True` and refuses any store but `data/live*`.

### I-022 — First version of the P20 figures said too much [RESOLVED 2026-12-23]
- Found: 2026-12-23 by the independent review · Phase: P20 · Severity: high (wording and one data problem; no figure was computed wrongly)
- Days with an old NAV counted as premiums (44 calls, the "20%" of 1 February 2026); 55% "visible the evening before" was one storm; Mirae compared with rivals only on days that favour Mirae; "15 of 15" were averages; nothing on tax; no word on 2014 to 2023.
- Fix: D-073. Runs not to be quoted: every `_value` run before `20261223-104112_value`.
- Also fixed: a failed signal could have been lost for good (`monitors/log.py`), and the record sentence of backfilled lines used later outcomes. The log compares values, not texts, so 13 backfilled lines of 25 to 27 November 2026 keep the old sentence ("196 of 200"); they are no evidence anyway.

### I-023 — Breaks of a single day are not announced [RESOLVED 2026-12-23, as far as it can be]
- Found: 2026-12-23 · Phase: P20 · Severity: medium. The alarm missed the duty cut of 23 July 2024 and 4 and 23 March 2026. A duty change cannot be seen in prices; Budget days are known, so the brief of P21 should name them. For the March days look at the speed of the world price overnight.
- P21: brief and dashboard name Budget days (also those only expected), contract ends and holidays, and how often the duty changed without a Budget (5 of 10 times since 2012). After a Budget, and when gold and silver both jump 4% against import cost, the daily run asks whether the duty changed.
- Overnight world price checked (`notebooks/p21_exploration/overnight_world_price.py`): no help. Since 2024 silver moved 5% or more in 55 nights, one of them brought a new break (4 March 2026); gold none. Single-day breaks stay unannounced, and every page says so.

### I-024 — The automatic run could not read the IBJA price sheet [RESOLVED 2026-12-23]
- Found: 2026-12-23 by starting the new Windows task once for real (D-074) · Severity: medium. The PDF reader `pdftotext` comes with Git and is on the PATH only in a Git window. In the task the Indian street price was missing; the spot price would have come from the NAVs instead (D-051).
- Fix: `esw.ingest.ibja` also looks beside Git; tested. Lesson: test an unattended run the way it will run, not from the usual window.

### I-025 — The Indian calendar ended on 31 December 2026 [RESOLVED 2026-12-23]
- Found: 2026-12-23 while building the tables of P21 · Phase: P21 · Severity: **high**. The calendar library knows Indian trading days only to the end of 2026.
- Effect 1, about to happen: from 1 January 2027 the live log would have written nothing for India, without any error. Shown by moving the live store 14 days ahead: before the fix the log stopped at 31 December.
- Effect 2, already there: `metal_or_future` had been missing since 14 December, because the February contract seemed to have fewer than 12 trading days left. Nobody noticed. From 24 December the MCX basis would have moved to the wrong contract too.
- Fix: later days are weekdays without the holidays of the NSE circular 173/2026 of 22 December 2026 (`reference/calendar_holidays_in.csv`, same list at BSE); the live store looks 400 days ahead. The frozen store is unchanged (same 7,290 days). The log fills a missing gold signal by itself, the daily run reports a missing daily signal. The 7 gold lines of 14 to 22 December were added as late lines. Tests: `tests/unit/test_calendar_live.py`.
- To do every December: add the new holiday list (runbook).
- Lesson: check every table that ends on a fixed date, and let a daily run complain about what is missing, not only about what failed.

### I-026 — The annex named the wrong city for the world price [RESOLVED 2026-12-23]
- Found: 2026-12-23 · Phase: P21 · Severity: low (one sentence). `value_annex.md` §4 spoke of "the London price used here"; the price chain uses the New York close of the evening before. Corrected; no figure changes. The hour matters: on a single wild day moves after that close appear under "price in India". Brief and dashboard say so.

### I-027 — A changed alarm stage was not logged when its number stayed the same [RESOLVED 2026-12-23]
- Found: 2026-12-23 by the independent review of P21 · Severity: **high**. `esw.monitors.log.new_lines` compared only value and name. The value of `market_alarm` is the share of funds at HIGH, which can be 0 for calm and for PRESSURE. If the morning run had seen PRESSURE after "calm" in the evening, the log would have kept "calm". The same for another fund in `buy_other_fund` and the 1- and 3-day figures of a call.
- Fix before the first live evening: direction and the three figures count too. No line of the log was wrong because of it. Test in `test_monitors.py`.

### I-028 — The T-bill yield stopped in September [RESOLVED 2026-12-23]
- Found: 2026-12-23 by the independent review of P21 · Severity: medium to high. The republished file of auction results ends on 23 September 2026 with 5.39%; the auction of 23 December gave 6.11%. The gold signal and the fair value of futures used the old yield: about 0.1% too little interest per contract.
- Effect: with the right yield the gold signal of 22 December is "no change", not "metal"; all other evenings since 17 November stay "metal". Corrected lines added to the log (late).
- Fix: the live store reads every later auction from RBI's press releases (`esw.ingest.rates_in.rbi_auctions`); two auctions in both sources agree to the last digit, price and yield are checked against each other. If no auction is newer than 15 days the daily run says so.
- The frozen store keeps the old value for 1 October to 16 November 2026. Brief and dashboard take these evenings from the live store, with the right yield (`esw.brief.desk.LAST_BILL`): the signal is "metal" on all of them with either yield, the distance changes by less than 0.05%. The list has no auction between 14 and 28 October 2026 (not looked into; no effect on live days). In the exam "always the future" would look about 0.1% better over that time. The exam is not repeated.
- Lesson: a source that answers is not yet a source that is up to date. Check the last date of every input, not only failures.

### I-029 — A surcharge of 2018 to 2021 is missing in the duty table [OPEN, accepted]
- Found: 2026-12-23 by the independent review of P21 · Severity: low. Notification 12/2018-Customs (read) sets a surcharge of 3% of the duty on gold and silver from 2 February 2018. The duty stayed 10.30% instead of falling to 10%, and was 12.875% instead of 12.5% from 6 July 2019 to 1 February 2021 (3% of 12.5%; the notes to Budget 2021 say the surcharge was then set at 10%).
- `reference/duty_india.csv` is not changed: the frozen cards were fitted with it, and the shift of 0.3 to 0.4 points matters for them only in the weeks around three dates. The price chain and the list of duty changes in the dashboard are shown with the right duty (`esw.brief.desk.true_duty`). No chain or figure from 2022 on is affected; chains in older reports that end between 2018 and 2021 show up to 0.4 points under "price in India" instead of "import duty".
- The change of 17 January 2012 (fixed amount to 2%) was missing in the count: 6 of 10 changes since 2012 came without a Budget.

### I-030 — The daily run may be missed when the laptop sleeps [OPEN]
- Found: 2026-12-23, on a question of the user · Severity: medium (an evening missed until 08:00 is no evidence any more). Guide and D-074 said that sleep on mains power is fine. That was never tested. The laptop has only "S0" sleep; many users report that timers do not wake such machines, Microsoft's pages do not settle it. Closing the lid puts it to sleep, on mains power too; on battery wake timers are off.
- Second fault, fixed: after a timed wake-up Windows goes back to sleep after 2 minutes, a run takes about 5. `scripts/daily_log.py` now asks Windows to stay awake during the run (`keep_awake`, with a test).
- Until solved: mains power, lid open, screen locked. Guide corrected. Lasting solution: run in the cloud after P22 (D-077, MI-16, `docs/operations/CLOUD_MOVE.md`).
- Lesson: "Windows is allowed to wake it" is a setting, not a proof.

### I-031 — Faults of the first dashboard, found by clicking and looking [RESOLVED 2026-12-23]
- Found: 2026-12-23 while building P21, by looking at every page in a browser, by a click test and by the second reviewer · Severity: medium; none reached Mirae.
- What was wrong and is fixed: the charts of the alarm history were empty; the risk screen ignored every second choice of a fund; the buttons for the price chain did not set the dates; a fund without a NAV showed "Rs nan"; an evening without signals crashed the table; new data did not appear until a restart (Streamlit leaves arguments that begin with `_` out of its memory key; the time stamp had such a name in `app/ui.py`); several sentences held typed figures instead of computed ones.
- Tests in `tests/acceptance/test_p21_acceptance.py` cover choices, buttons, missing NAV, an empty evening and new tables without a restart. The charts were checked by eye only.
- Lesson: a page that opens without an error is not yet a page that works. Look at it and click everything.

### I-032 — Sentences that were true by the letter but misleading [RESOLVED 2026-12-23]
- Found: 2026-12-23 by the figures reviewer in a second look · Severity: medium, two of them stood on the first page.
- The headline named the dearest fund among the busier ones without saying so (8 October 2025: TATSILV 5.9%, while GOLD360 stood at 10.1%), and passed over Mirae's own fund when that was the dearest (23 July 2024, 4.7%). "12 times, 6 false" stood behind "silver alarm" but counts gold and silver. F74 left out that the card had fallen back to WATCH on the evening before the breakdown. "NSE's figures end in December 2023" said more than we know: the last ones we have are of that month. "First silver warning" for 23 September 2025: there had been two before.
- Also fixed: an alarm without a share of funds would have written a new log line at every check of the same day.
- Tests for headline, gold yield and log. Lesson: a reviewer must also check what a sentence leaves out.

### I-033 — Private project: public link and "public archive" no longer true [RESOLVED 2026-12-23]
- Found: 2026-12-23 when the user made the project private (D-077) · Severity: medium (one untrue sentence for Mirae, one dead phone check).
- Changed: Track record page ("sent to GitHub, which notes the time of arrival itself"), phone guide, records. Data sources on GitHub that the code reads belong to others and stay public; the daily run does not read this project's own links.

### I-034 — Two columns of the test-year store are older than a later fix [ACCEPTED 2026-12-23]
- Found: 2026-12-23 by building everything again in a clean copy · Phase: P22 · Severity: low
- `data/held_out/in_all` was built before I-018 was fixed (reports of US futures traders published at the same moment). In the new build `f13_cot_mm_net_z` differs on 8,440 fund-days from 31 December 2025 on, by up to 4 usual swings, and `f13_cot_mm_net_chg` on 234. I-018 had said that only shortened tables can differ: this is one.
- Effect: none on any forecast, trade, call, alarm or rupee; no card and no rule uses the two signs, and the repeated exam gives the same figures. They are one of two marks of the cause tag "a rush of buying or selling", which is not shown anywhere, and one of many marks behind "closest known incident" on the risk screen: there the name would change on 42 of 7,569 gold and silver fund-days since January 2026, all at WATCH or HIGH. That line is a comparison, not a forecast.
- Left as it is, so that the store stays the one the exam was run on. The normal store and the live store are right.

### I-035 — "Another gold ETF" counts days with an old NAV [ACCEPTED 2026-12-23]
- Found: 2026-12-23 by the claims reviewer of P22 · Severity: medium (a statement in the report was not true for this rule)
- Since D-073 such days are left out of calls, breaks and rupees, but `esw.value.overpaid.other_fund` still uses the distance that includes them. 6 of 76 purchases and 3 of 11 episodes stand on such a day.
- Without them: 8 of 8 episodes better, on average Rs 1,240 instead of Rs 1,060 on Rs 1 lakh. So the fault makes the result smaller, not larger.
- The rule is not changed, because the live log runs with it. The report shows both. In the live system such days are rare since NAVs follow the Indian price (1 April 2026).

### I-036 — The first draft of report and summary said more than the figures [RESOLVED 2026-12-23]
- Found: 2026-12-23 by the claims reviewer of P22 · Severity: high (wording; all printed figures were right)
- 15 must-fix points, see D-080. The worst: "most of the calls" for 47%; a hit rate in silver that comes almost only from two storms; ten days of warning before October 2025 without saying that they come from the part found afterwards.
- Also corrected: the sentence on the levels WATCH and HIGH on the risk screen (it is one evening at HIGH per fund and quarter on average over all Indian funds, not one false alarm), and "public log" on the page "How it works" (rest of I-033).
- Lesson: right figures do not make a true sentence. An average over storm and calm hides both.

### I-037 — The buyers' loss was measured with a yardstick that moved with the premium [RESOLVED 2026-12-23]
- Found: 2026-12-23 by the figures reviewer of P22 · Severity: **high** (one printed figure about a quarter too high: Rs 3,950 crore)
- `esw.value.overpaid.lost_to_metal` used `k` of the price chain as "metal in a unit". Before 1 April 2026 `k` is NAV over import cost: for SILVERBEES it rose 3.3% from 1 October 2025 to 17 February 2026, although a fund's metal per unit can only shrink.
- Fix: the price of metal in India alone; test `test_the_loss_is_measured_against_the_price_of_metal`. New figure Rs 3,190 crore (D-081). Older reports, notes and runs before `20261223-161539_value` hold the old one.
- Two earlier reviews had recomputed the figure with the same `k` and found it "right".
- Lesson: a reviewer who takes a table from us repeats our mistake. Start from the raw files.

### I-038 — The record of the breakdown card counted one day late [RESOLVED 2026-12-23]
- Found: 2026-12-23 by the figures reviewer of P22 · Severity: low (`<` instead of `<=` in `esw.brief.records.breakdown`; the test had the same slip)
- Effect: on some past evenings one or two cases were missing (14 October 2025: 0 of 33 instead of 1 of 34; 21 January 2026: 20% of 114 instead of 21% of 115). Never a look ahead, no effect on signals or totals.

## State at the end of P22

Open: I-030 (sleeping laptop; solved by the move to GitHub's computers, MI-16). All others are resolved or accepted, each with its reason.

## P23

### I-039 — The rule says "a fund at its price limit is left out", the code never does it [ACCEPTED 2026-12-24]
- Found: 2026-12-24 by the reviewer of P23 · Severity: low
- `esw.afternoon.study` asks for `lock_class == "confirmed_locked"`, which never occurs for gold and silver ETFs. On 9 of 197 test cases one of the funds touched its limit that day.
- Effect: without those days +1,970 instead of +2,042 on Rs 1 lakh, 52 of 55 episodes better. In no case was the fund to buy at its ceiling (reviewer).
- Not changed, because the rule is frozen and the result known; the check stands beside the result. In the live run a fund at its ceiling cannot be recognised.

### I-040 — Two figures of the first P23 table did not belong together [RESOLVED 2026-12-24]
- Found: 2026-12-24 by the reviewer · Severity: medium (wording; the figures were right)
- "+2,183 against +1,110" compared 194 with 193 purchases; the one more was a split day worth +Rs 16,329. Now every comparison uses the same purchases.
- "Trading costs doubled" for the buyer was no stress test (D-087). Three signals (RELGOLD, 26 to 28 October 2016) have no result after 20 days, because the fund stopped trading; this is now said on the page.
- Lesson: compare only on the same cases, and ask of every stress test whether it can make the result worse at all.
- Runs with the first columns only, not to be quoted: `20261223-182055_afternoon`, `20261223-183428_afternoon`, `20261223-183515_afternoon`. Final: `20261223-183615_afternoon`. The cases are the same in all.

### I-041 — The 5-minute gold prices were right, the first-look script was wrong [RESOLVED 2026-12-23]
- `notebooks/p23_exploration/within_day_gaps.py` compared prices of different unit size (GOLDCASE Rs 22, GOLDBEES Rs 113). When a fund had no trade in a bar, the middle fund changed and everybody else looked dear. With equal unit sizes 1.8% instead of 47% of fund-days. F91 is otherwise unchanged; its other figures use hourly bars, where nearly all funds trade.

### I-042 — Three full test runs started at once by mistake [RESOLVED 2026-12-23]
- A list of test files came out empty (a Windows path inside `awk`), so `pytest` ran without a list, three times side by side, including the test that rebuilds `data/curated`.
- Stopped after about two minutes, before that test began. One file was left damaged: `data/desk/meta.json` held a false date (1 January 2030), because a dashboard test writes it for a moment and puts it back at its end, which a stopped run does not reach. The first check of changed files missed it, because the test also sets an old time stamp. Found by the next test run; tables made again with `esw desk`. The live log, the stores and the brief were not touched.
- Lesson: never start `pytest` with a computed list without checking that it is not empty. After a stopped test run, run the acceptance tests again before trusting the tables.

### I-043 — Two small faults of the evening brief on a completely calm evening [RESOLVED 2026-12-24]
- Found: 2026-12-24 by the P21 tests on the evening of 23 December 2026 · Severity: low
- The small chart wrote "-0.0%" instead of "+0.0%" (`esw.brief.look`): fixed. The test expected at least one signal on the last evening; when nothing is dear and the MCX file comes in the morning, there is none: test corrected for the last evening only. Signals and log unchanged.

### I-044 — HistData's clock is not what HistData says [RESOLVED 2026-12-24]
- It says New York winter time all year. The files show New York's wall clock until 2018 and London's wall clock minus 5 hours from 2019 (hour at which the week ends; COMEX month by month from August 2024). Unnoticed, summer prices would have been one hour off. Corrected in `esw.ingest.histdata.read_zip`; the stored table still had the old clock until I-046.
- Lesson: test the clock of every source against a second one, by month.

### I-045 — Many evening hours are missing in HistData, March to July 2023 [ACCEPTED 2026-12-24]
- Dukascopy filled March to 14 April, then answered too slowly and was stopped. On the other nights (about 40 to 50) the ratio of the morning is used instead of the line between morning and night.

### I-046 — World prices were stored with the old clock: one hour off every summer [RESOLVED 2026-12-24]
- Found by the reviewer of P24 · Severity: high (it changed results)
- The download ran in the background while the clock was being corrected, and wrote the table at its end with the old version it had loaded. The code was right, the file was not. "3:15 PM" was 2:15 PM in summer.
- Table made again; `tests/acceptance/test_p24_acceptance.py` compares the stored file with what the code reads today and with the second source by month.
- Lesson: after changing code that makes a table, make the table again and test the file, not only the code. Never change a module while a job that uses it is running.

### I-047 — After holidays the NAV was moved from the wrong day [RESOLVED 2026-12-24]
- Found by the reviewer · Severity: high for rules B and C. When MCX traded on a day without a NAV of the fund, the move began on MCX's last day instead of the NAV's own day. That gave false signals: B had 119 trades in 2015 to 2023, right are 88.
- `esw.contra.trade.fund_value_move` now takes the day and the day of the NAV; tested.
- **Runs not to be quoted:** `20261223-194622_contra_choice`, `20261223-194708_contra_second`, `20261223-194708_contra_units`, `20261223-194857_contra_units`.

### I-048 — A forecast that was right because it contained the answer [RESOLVED 2026-12-24]
- Found: 2026-12-24 by the agent before the rule was written · Severity: high if it had stayed
- There are no free prices of single Brent contracts for the past. The price of the next contract can be rebuilt from the fund's own NAV, and a first trial with it looked nearly perfect. But that price is made of the same NAV and quoted prices as the result, so the forecast was the result written differently.
- Forbidden in the rule (part B, point 5). Brent is judged only on archive copies. The rebuilt price is used only to switch the pair on or off after April 2024.
- Lesson: before believing a very good forecast, write down from which prices "said" and "true" are made.

### I-049 — Yahoo's Brent price changes to the new contract one day earlier since 2019 [RESOLVED 2026-12-24]
- Found by the reviewer of P26 · Severity: medium (live log only)
- Until January 2019 Yahoo showed the old Brent contract one day after its end; since February 2019 it does not. Our code supposed the old habit for all years, because it had been measured on years to 2019 only.
- Effect: none on the exam. The live log would have named the wrong Brent contracts about once a month, first on 31 December 2026. Repaired before the first line was written (`esw.oilgas.curve.late`); tested against the NAV for all three funds.
- Lesson: a habit of a source measured on old years must be checked on new ones too.

### I-050 — Our estimate of Mirae's fund value was missing on the first live afternoon [OPEN, harmless]
- 24 December 2026, 2:32 PM: Yahoo's 5-minute prices of world gold and silver ended at 10:25 AM India time. The code asks for a price within 3 hours and left the column `mirae_value_est` empty. The signal and NSE's live fund value do not need it. Watch whether it happens on normal days as well (this was the day before Christmas).

### I-051 — Side checks of P25 learned from 2016 on, the main version from 2014 on [RESOLVED 2026-12-24]
- Found by the agent: the same version gave 11.1 in one table and 13.2 in another · Severity: low, no mark and no main figure changed.
- `run.checks` got the table already cut to 2016. It now gets all cases. Run not to be quoted for the side checks: `20261224-101251_screen`. Final: `20261224-102341_screen`.
- Lesson: when two tables hold the same version, compare them.

### I-052 — First wording of P25 left out the simplest version and unfavourable figures [RESOLVED 2026-12-24]
- Found by the reviewer · Severity: high for the message. The page said that no version halves the false alarms without losing storm warnings; nobody had tried "HIGH only while the market is tense". It also showed the squared error only where it looked good. Both repaired (D-096).
- Lesson: before "no version can", try the plainest rule the own table suggests; show every measure of a version, not the best one.

### I-053 — Breakdowns that last three days only because of an old NAV [ACCEPTED 2026-12-24]
- 6 of the 8 gold and 1 of the 16 silver breakdowns that began in 2026 need Sunday, 1 February 2026 (London closed, old NAV); one silver breakdown of 31 December 2025 needs 1 January 2026. The definition is frozen and stays; P25 shows figures with and without them. Gold at HIGH since 2024: 9 of 236 with, 3 without. F74 and F82 count them.

### I-054 — The 7:15 AM run of 24 December came at 11:58 AM [OPEN]
- **Corrected on 25 December 2026:** the laptop did not sleep, it was switched off (Windows' own record: off from 2:14 AM to 11:49 AM; the same on 23 and 25 December). No setting can wake it then. Harm: one line of six, metal or future, on Monday to Thursday evenings; after a Friday or before a holiday there is time until 8:00 AM of the next trading day. Way out: MI-16.
- The evening log of 23 December was safe since 11:36 PM, but its line on metal or future waits for MCX's file of the morning and was written at 12:04 PM: late, no evidence. Found by the reviewer of P27, because no scorecard counted this line. Now it is counted apart.
- The paper log (3:30 PM) and the oil and gas log (8:00 PM) have more time. The remedy is the same as in I-030: laptop awake at 7:15 AM, or the move to the cloud (MI-16).

### I-055 — Two statements of the first P27 texts were wrong [RESOLVED 2026-12-24]
- Found by both reviewers · Severity: high for the message, no table was wrong. "UNG: said 1% or more in 31 months and did so in 31" (true for 0.5%, the written mark; for 1% it is 29). The afternoon rule's Rs 1,100 to 2,000 stood behind "another gold ETF*", which is another rule. Corrected (D-098), tested.
- Lesson: when a mark has two limits (said 1%, counted from 0.5%), say both. Name the rule before its figure.

### I-056 — The first scorecard over all logs could hide a missing answer [RESOLVED 2026-12-24]
- Found by the reviewer with made-up logs: one metal without an answer counted as "in time" and the page said "no day is without an answer"; one extra fund added late made a whole evening late; the block of the brief could say "no premium call" while one stood above it, or without a NAV. All judged per metal and fund now, with tests.

### I-057 — On a new computer the risk screen of P25 needs the desk tables first [RESOLVED 2026-12-24]
- Found by building everything in a clean copy: `esw.screen.run` stops without `data/desk/`. The order stands in the runbook: `esw value build`, `esw desk --base`, then `esw.screen.run`.

### I-058 — Claude was listed as a contributor on GitHub [RESOLVED 2026-12-25]
- Found by the user. Cause: a session in the cloud (18 December 2026) commits under its own name; the attribution setting of the laptop only removes lines in the message. Fix: D-099.
- Lesson: before the first commit of any cloud session, also for the cloud move (P28, MI-16), set `git config user.name` and `user.email` to the user's, and check with `git log -1 --format='%an | %cn'`.

### I-059 — A test of P23 broke with every new trading day [RESOLVED 2026-12-25]
- The results page of the afternoon exam counts the fund-days of its price check (17,599). The count was taken from the price store, which grows every evening (17,638 after 24 December), so page and code no longer agreed. No result was touched. The check now stops at 23 December 2026, the last day of the exam; the page is unchanged.
- Lesson: a page about a finished exam must read its data up to a fixed day.

### I-060 — The first paper line of the contra trade says "no answer possible" [ACCEPTED 2026-12-25]
- 24 December 2026, gold and silver. Yahoo holds no 5-minute prices of world gold and silver from 10:25 AM to 8:00 PM India time of that day (asked three times, also with the prices outside main hours). The rule needs a price before 3:00 PM and writes "not possible" without it. The same gap explains the empty own estimate of the afternoon (I-050).
- Not a fault of the code, nothing changed; the line stays. If it happens on a normal day too, look for a second source.
- The oil and gas log answered only for USO on that day: Yahoo's quoted price of Brent and US gas had already gone over to the next contract, and the rule says "not possible" then. Expect this every month in the last days before a contract ends.

### I-061 — Invesco does not answer GitHub's computers [ACCEPTED 2026-12-25]
- HTTP 406 with an empty page, with and without a browser's name; from the laptop the same request works. In the cloud the NAVs of DBC, DBA and DBO are missing (D-102).
- The run does not report it: `esw.monitors.live._us` only counts files and names a source only when it breaks off. The same would hold for another US issuer that refuses. Look at the number of US funds in the run summary (16 on the evening of 24 December, 19 two days later with Invesco).

### I-062 — The data file in the release `live` had a time in its name that had not come yet [RESOLVED 2026-12-25]
- The first upload was named 6:00 AM UTC, but made at 5:24 AM UTC. The newest name is taken, so the next run would have started from the old file. No line was written from it. The file was removed; the next run took the right one.
- Lesson: names of data files carry the real UTC time; `cloud_store.py put` does that by itself.

### I-063 — Yahoo corrects the quoted oil and gas prices about an hour later [OPEN, small]
- Morning of 25 December 2026: at 10:04 AM Yahoo's quoted price of Brent and US gas for 24 December was that of the next contract, at 10:55 AM that of the near one. So BNO and UNG were "not possible" in the log, and possible an hour later. The lines stay (missed lines are never filled in).
- This corrects I-060, which put it down to the change of contract alone. Watch whether it happens at 7:15 AM too. A second try later in the morning would be a change of the live run and needs a logged decision.

### I-064 — Making the project public would publish data that may not be passed on [ACCEPTED by the user 2026-12-29, D-104]
- The releases `store` (310 MB) and `live` (4 files of 70 MB) become public together with the project. Old versions of the files removed in D-103, and two private mail addresses of the author, stay in the history.
- Before the switch, the user decides on the releases: move them to a second, private project (the cloud runs then need one more token), delete them (ends the cloud trial, the laptop goes on), or publish them against the terms of Tiingo and NSE.
- Optional: rewrite the history of `main`, `cloud-test` and the tags without the old drafts and with the GitHub no-reply address, force-push. All commit IDs change again (as in D-099).
- No password or key was found in the present files or in the history (29 December 2026).

### I-065 — Windows flashed on the screen during the afternoon run [RESOLVED 2026-12-29]
- Seen by the user at 2:32 PM. The task runs without a console, and `esw.runlog.git_commit` called git twice without hiding it; each call most likely opened its own window for a moment. No log or result was touched.
- Fix: both calls now use the same "no window" setting as `scripts/daily_log.py`. Same commit ID returned when run without a console; 8 tests of `test_runlog.py` pass. To be confirmed by eye on 30 December, 2:32 PM.
- Lesson: every program started from an unattended run needs the "no window" setting.
