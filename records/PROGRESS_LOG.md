# Progress Log (append-only)

Format and rules: [`docs/process/Documentation_Logging_and_Phase_Gates.md`](../docs/process/Documentation_Logging_and_Phase_Gates.md) §4. Newest entries at the bottom. Never edit earlier entries; add corrections as new entries.

---

## 2026-11-17 — Documentation — session 1 (planning, not build)
- Done: Archived superseded v0/v1 documents to `archive/` (with `archive/README.md`). Moved the two source proposals to `docs/source/`.
- Done: Wrote the Research Document (`docs/research/ETF_Stress_Research_Document.md`), the System Specification (`docs/technical/00_System_Specification.md`), 18 phase documents (`docs/technical/phases/P00`–`P17`), the documentation/logging/phase-gate protocol and templates (`docs/process/`), 12 manual-intervention guides (`docs/manual/`), and initialised `records/`.
- Research checks performed in this session: SEBI 26 Feb 2026 gold/silver valuation circular (exchange-polled spot from 1 Apr 2026); USO April 2020 premium figures from SEC filings (36% on 21 Apr 2020; 8.66% on 22 Apr; 1.45% on 1 May); UNG July 2009 suspension from 8-K filings; RSX creation suspension (3 Mar 2022) and halt (4 Mar 2022); LQD March 2020 discount (~5%) and BIS Bulletin No. 6; Rule 6c-11 2%/7-day text; SEBI direct-redemption triggers; overseas-ETF limit stops (Feb 2022, Apr 2024); Oct 2025 Indian silver episode details; EIA futures discontinuation (crude after Apr 2024); `bidask` EDGE package; GLD historical archive availability; conflicting reports on Feb 2026 import duty.
- Not done: no code, no data download (build starts at P00).
- Decisions: D-000, D-002 recorded.
- Next step: start P00 in a Claude Code session; request MI-01.

## 2026-11-17 — Documentation — session 2
- Done: Recorded the user's commit policy (D-003: commit and push after every verified phase, simple messages) and terms-of-use acceptance (D-004). MI-01 and MI-07 marked VERIFIED. Confirmed `origin` points to github.com/drachmacollector/ETF-Liquidity-Prediction and `main` is in sync.
- Updated: CLAUDE.md, P00 T00.9 and the phase-gate protocol to state the commit rule.
- Next step: start P00. First user step after that: MI-02 (Tiingo API key) in P01.

## 2026-11-17 — P00 — session 1
- Done: Python project set up with uv (`uv.lock`, `.venv`), package `esw` with settings (all System Spec §4.13 parameters), run tracking, ingest manifest, CLI (`version`, `doctor`, `paths`), `.gitignore`, `.env.example`, 47 tests.
- Evidence: `records/acceptance/P00_acceptance.md`; smoke run `runs/20261117-152551_smoke/`.
- MI-02: user added the Tiingo key; verified with two API calls (200). Tiingo needs `Content-Type: application/json`.
- Decisions: D-001 (uv). Ruff now excludes docs/archive/records/reports.
- Status: P00 VERIFIED. Next step: P01 source probes.

## 2026-11-17 — P01 — session 1
- Done: Probe framework and `esw probe` CLI; 32 probes across US prices/NAV, India prices/NAV/spot, market series and calendars (runs `20261117-155940_probe`, `20261117-161616_probe`; 273 matrix rows; 278 manifest lines). Parsers for every confirmed format with golden fixtures; feasibility report and source registry; `sources` block in settings.
- Primary texts read: Rule 6c-11 (excludes UITs and commodity trusts), SEBI 26 Feb 2026 circular (old NAV included a notional premium → D-005, docs v1.1), Mirae Silver ETF SID (direct-redemption triggers verbatim; inception 9 Jun 2023), NSE closing auction (F&O only from 3 Aug 2026).
- Key results: US scripted NAV for 28/49 candidates (SPDR Gold, iShares, SSGA); USCF/Global X and others manual; RSX/EGPT/ERUS NAV unavailable. NSE archive scriptable from 2016. AMFI API gives NAV upload timestamps. Feasibility gate PASS with manual dependencies.
- Issues: I-001 to I-005 opened. Decisions: D-005 to D-009.
- Note: one exploratory request tried a browser-like user agent; the environment blocked it; approach dropped; no results use it.
- Requested from user: MI-04 (essentials USO, UNG, GREK), MI-05 (domestic spot), MI-06 (optional).
- Status: P01 VERIFIED. Next: P02 (reference data), which does not wait on the manual items.

## 2026-11-17/18 — P02 — session 1
- User input: MI-04 (USO, UNG, BNO, CPER, GREK) and MI-05 (MCX gold/silver spot 2005–2026, IBJA 30 days) done; MI-06 not possible (no WRDS). User allowed browser-like automated access (D-010): CLAUDE.md, System Specification v1.2 §11, `PoliteSession(browser=True)` and the MI-04 guide updated.
- Checked the manual files: GREK file is correct (premium/discount; covers the 2015 Athens closure); USCF NAVs are **not** split-adjusted (D-014, corrects P01/OQ-04); MCX spot covers 2005-2026. New parsers + fixtures; `esw manual-register` logged 9 files.
- Built reference tables: instruments_us (50; 47 included), instruments_in (100; 68 included), symbol_history (293, dated from NSE bhavcopies), nav_clock (158), corporate_actions_manual (45), duty_india (19; 8 verified), band_regimes_india (14; 4 verified), series_catalogue (22), calendar overrides and Athens sessions. Loaders, pandera schemas, `esw reference validate` (0 errors), `esw reference build-calendars`.
- Found: NSE archive scriptable from 2007 on nsearchives host; BSE bhavcopy downloadable; 33 Indian funds changed symbol and 21 changed ISIN (lineages recorded); SETFNIF50 → SBINIFTY50 (2026-10-30); SILVRETF → SILVERAG on 2025-09-15; May 2026 duty rise to 15% reported.
- Decisions D-010–D-014. Issues: I-001/I-003/I-005 updated, I-006 opened. OQ-04, 06, 11, 13, 15, 18, 19 updated; OQ-24, OQ-25 added. MI-09 REQUESTED (11 items).
- Status: P02 VERIFIED. Next: P03 (incident catalogue); P04–P06 may run in parallel.

## 2026-11-18 — P03-P06 — session 1
- User: continue through as many phases as possible; batch manual tasks at the end.
- P03: catalogue built from EDGAR (acceptance times; found EDGAR's "Z" is real UTC) and press sources: 24 incidents, 48 operational events, 596 capacity rows; second pass 22/24 agreement. VERIFIED_WITH_PENDING; MI-08 requested and made an entry condition of P12 (D-016).
- P04: Tiingo for all 50 US candidates; issuer NAV via SPDR, iShares, SSGA, USCF page API (D-010), Invesco API (curl), Global X manual. 9 funds excluded (D-015). VERIFIED.
- P05: 4,918 NSE bhavcopies 2007-2026; AMFI NAV with upload times (100% agreement with mfapi); MCX spot; India VIX. VERIFIED.
- P06: 49 market/FX/futures/index series; curve ends 2024-04-05 (D-017). VERIFIED.
- Decisions D-015 to D-018. MI-08 REQUESTED. Next: P07 curation.

## 2026-11-18 — P07 — session 1
- Curated PIT store built and validated; 24 Indian split candidates resolved (37 verified rows); NAV-spike rule tightened; DATA_CUTOFF 2026-11-16; rebuild deterministic. VERIFIED. Next: P08.

## 2026-11-19 — P08 — session 1
- Pricing panel (315k rows, 106 instruments); known facts reproduced except SILVERAG Oct 2025 (explained, D-020); NSE T-2 NAV band verified from prices 2020-2026 and inferred locks added (D-019); NAV-basis break supported. VERIFIED. Next: P09.

## 2026-12-03 — P09/P10 — session 2 (review and completion)
- Reviewed the previous session's uncommitted P09/P10 work against the System Specification and phase documents before continuing.
- Found and fixed: F3 constraints never ending when a separate resolving event closed them; a one-day look-ahead on NAV-spike days in the gap features; calendar features seeing unannounced closures; peer features undefined for small subgroups (asset-class fallback); operational-event linking by substring; two F9 robustness bugs; an acceptance test citing an unrecorded decision (D-021 now written). D-021 to D-025.
- The rebuild-determinism test deleted `data/curated/` and then failed (calendar end = today + 30 days; XSHG covers only to 2026). Rebuilt the store; pricing panel identical to P08. Calendars now end at DATA_CUTOFF + 30 days; `esw rebuild` restores the old store on failure (D-025).
- P09: `esw build labels`, label card, unmatched-incident reasons, analogue anchors refined (D-024; three large shifts flagged for MI-08). Gate passed (US dev 72, lockbox 30, India 277). VERIFIED.
- P10: `esw build features`, reports, unit tests per family + registry meta-test, future-injection and rebuild-equality tests. 93 features (69 core); transfer risks noted. VERIFIED.

## 2026-12-03 — P11 — session 1
- Built the evaluation harness (`esw.evaluation`: dataset with lockbox guard, folds/embargo/purge, metrics, event metrics, month-block bootstrap, leakage detector, baselines B0–B3, report, pre-registration writer); CLI `esw evaluate baselines`, `esw prereg`.
- Development run `20261203-103713_baselines_dev`: 80,401 OOF rows, 91 positives, 19 onsets (base rate 0.11%). PR-AUC B0 0.0015, B1 0.0046, B2 0.0059, B3 0.0057 (wide CIs; I-007). Best baselines: PR-AUC B2; Brier/log loss B3; recall at HIGH budget B3.
- Found while verifying: a chain-counted alert budget lets a constant always-on alert pass (B0 "won" recall) → budget counted in alert days per the spec text (D-026); recall ties broken by fewer false chains.
- Pre-registration Part A written and hashed (D-P11-PREREG-A); `.gitattributes` keeps its bytes. OQ-26 (cost-avoided reference day) opened.
- Status: P11 VERIFIED_WITH_PENDING (MI-10 requested, optional). P12 not started: MI-08 is its entry condition (D-016). Stopped here for user input: MI-08, MI-09, MI-10.

### 2026-12-03 — Test suite closure for P09–P11

- Full suite: 233 passed, 1 failed (future injection, IN). The failure exposed I-008: peer and market-breadth z features counted instruments whose NAV for t arrives after τ(t). Fixed; features rebuilt; US panel unchanged cell for cell, so the P11 baseline run and the Part A hash (re-checked) stand.
- Re-run after the fix: future injection US and IN, feature unit tests: 16 passed. Acceptance suites: passed. `ruff check` clean.
- Committed `ce33bb4` (P09–P11) and pushed. Blocked on MI-08 (P12 entry condition).

## 2026-12-17 — Documentation — revised direction after the Mirae Asset review (v2.0)
- Input: the user presented the project to Mirae Asset on 16 Dec 2026 (Head of ETF Products, Quant Analyst, Head of ETF Sales). Deck and transcript are kept locally and gitignored. Their asks: forecast the premium/discount itself and whether it is sustainable; focus on commodities (US commodity ETFs, Indian gold/silver), where supply and demand drive premiums; add the spot–futures basis; explain the global → India price chain; give a practical money-making conclusion (contra trade, average earning) and trading signals; use simple, explainable models; add macro features; show feature evidence; report real results.
- Decisions: D-027 (commodity-first), D-028 (India dev ≤ 2023, lockbox 2024+), D-029 (explicit internal trading signals), D-030 (scorecard primary, GBM challenger), D-031 (Part A v1 and old P12–P17 superseded), D-032 (MI-10 done via the meeting), D-033 (disclosure of Indian 2024+ exposure), D-034 (standing directive: results over the plan; propose better alternatives with evidence and approval).
- Done: `docs/stakeholder/` (meeting summary, pitch summary, requirements traceability R01–R18, P01–P08, B01–B05); Research Document v2.0 (new §1; Part II §17–§23; OQ-27–OQ-38; AS-09–AS-14); System Specification v2.0 (§4.15–§4.23, tiers, tables, PIT rules, scorecard-first modelling, trading metrics, H-WHERE, outputs, phase map); new phase documents P12–P22 (old P12–P17 archived); MI-08–MI-12 updated, MI-13 and MI-14 added; process rules, walkthrough and pre-registration templates; CLAUDE.md, README, docs index; records (STATUS, MANUAL_ACTIONS, OPEN_QUESTIONS, ISSUES I-009, I-010).
- Not done: no code, config or data changes. `config/pre_registration.md` (Part A v1) is untouched until P16 archives it (D-031).
- Commits: several small commits pushed during the session (user instruction).
- Next step: P12 (probe and acquire MCX futures, IBJA, rates, macro, COT; cost and contract reference tables; retry abrdn/Teucrium). Waiting on user: MI-08 (before P14), MI-09, MI-14 (optional, before P16).
- Verification: a script checked that every requirement row in the traceability matrix points to an existing acceptance criterion, phase task and specification section (37 ACs, 37 tasks, 24 spec references, 31 rows) and that all markdown links resolve: no problems. Stale wording fixed in the Research Document (§6.4 language, §11.7 lockbox).
- Environment: `esw` was not importable because the venv's editable install still pointed to the repository's old location (`D:\Code\Mirae\src`). Reinstalled with `uv pip install --python .venv/Scripts/python.exe -e . --no-deps` (only `.venv/` changed); `pytest -q tests/unit` → 163 passed.


## 2026-12-17 — MI-08 / MI-09 completion and data rebuild (before P12)
- MI-08: catalogue review done by another AI assistant (GPT-6 Luna) at the user's delegation (D-035), re-checked by Claude, which agrees with every call (D-036). Rows marked `ai_reviewed_user_delegated`. New column `incident_layer` (ETF, BASIS, LAYER1, UNDERLYING); `near_miss` keeps its meaning (no persistent ETF price–NAV gap), so the March 2020 EFP is a BASIS incident and an ETF near-miss. `INC-US-2020-WTI-NEGATIVE` now covers USO, USL, DBO (M4;M8); it links to USO#0 and USL#1, anchor 2020-04-06. Validator updated.
- MI-09 (P02 items): D2–D4, D6, D7, B3, B4 confirmed and corrected (D-035). D5 resolved by a documented assumption: 3% education cess on customs duty from 17 Jan 2012 to 1 Feb 2018 (Lok Sabha answer), 10% from 2 Feb 2018 (D-036). Still unverified: D1 (pre-2012 per-unit duty), B1 (older band rules), B2 (international ETFs). Cost C-items come with P12.
- Rebuilt from the updated reference tables (runs 20261217-153335_curate, -153430_pricing, -153611_labels, -162822_features). Effects: Indian gold/silver development days with Layer 1 rose from 13,387 (31%) to 35,757 (84%); the 2013 domestic premium is now measured (H2 2013 gold median +563 bps, max +1,372 bps); Indian gold/silver Feb–Sep 2026 band classes are now known (5,752 unconstrained, 16 near-band, 4 unknown; previously all unknown). US panel and all known-fact checks unchanged; episode counts unchanged (US dev 72, US lockbox 30, India 277). India 2024+ was looked at only as counts (data checks), not for any modelling choice.
- Records: P03 and P11 → VERIFIED (MI-08 and MI-10 done); STATUS, MANUAL_ACTIONS, OPEN_QUESTIONS (OQ-11, OQ-15, OQ-18), acceptance notes updated; spec §6.3 and P13/P14/P16 notes updated.
- Not committed in this session: the user commits manually.
- Next: P12. Nothing blocks it; MI-14 optional before the P16 freeze.
- Tests: full suite 233 passed, 1 failed before the fix: `test_ac_08_5_locks` expected inferred locks on 1 Feb 2026, which only exist when the band rule is unknown; the rule is now verified (MI-09 B3), so the test now checks the specified classification (14 silver ETFs closed at the verified lower limit at the day's low, `near_band`). Opened OQ-39 on whether such closes should count as locked. `ruff check .` clean.

## 2026-12-18 — Repository review (cloud session, no data)
- Reviewed records, code, tests and plans P12–P22 in a cloud copy without `data/` (data stay on the user's laptop). Report: `reports/review/2026-12-18_repo_review.md`.
- Checks: `ruff check` and `ruff format --check` clean; unit tests 162 passed, 1 skipped (locked versions); data-dependent acceptance tests fail only for missing data; reference and catalogue validation 0 errors; no broken markdown links.
- Findings: the evaluation guard does not yet encode the India dev/lockbox split (blocks all Indian rows); data-dependent tests fail instead of skipping without data; `lxml` undeclared; pandas `dayofweek` deprecation; stale notes; v2 parameters not in settings. Data gaps: GOLDBEES NAV from 2016-11 only, IDBIGOLD NAV from 2023-07 only; Mirae gold/silver ETFs have < 1 year in the India development period.
- Nothing changed in code, data or definitions. Next: user decides which proposed groups (A–E) to do from the cloud session.

## 2026-12-18 — GOLDBEES NAV history recovered (cloud session; I-003, D-037)
- User asked to find a way to get the missing GOLDBEES NAV history. AMFI and mfapi are blocked from the cloud session; the unmodified public mirror of AMFI's daily NAV report (github.com/captn3m0/historical-mf-data, 7,558 files 2006-04-01 → 2026-12-16) was read instead.
- Found the predecessor AMFI codes: GOLDBEES 105085 → 115744 → 140088; IDBI/LIC gold 115939 → 151961; NIFTYBEES, BANKBEES, JUNIORBEES, HNGSNGBEES likewise. Links checked by ISIN and by NAV moves against peer gold ETFs across each hand-over; R*Shares Gold ETF ruled out as a predecessor; one real −43 bps NAV level step for Gold BeES on 22 Aug 2011 documented. Write-up: `reports/data/goldbees_nav_history.md`.
- Built: `reference/amfi_code_history.csv` (schema and cross-check), predecessor codes in `esw.ingest.india` (clipped to their dates), parser for AMFI's daily report (both layouts, incl. the Aug 2025 change), source `in_amfi_report` (+ mirror), curation fallback, CLI `esw ingest-in-nav-history`; inception and nav_clock start dates updated for six instruments. Tests: 8 new unit tests with real-file fixtures; unit suite 170 passed; ruff clean; reference validation 0 errors. End-to-end fetch → log → stage tested in a scratch copy via the mirror.
- To do on the laptop: run `esw ingest-in-nav-history`, `esw curate`, `esw build pricing/labels/features`, the full test suite; check the four Benchmark → Goldman Sachs equity links (verified = n) for a premium jump in Aug 2011; then close I-003.
- Proposed, not done: add three closed gold ETFs (R*Shares Gold, Canara Robeco Gold, MOSt Gold Shares) to the universe for survivorship (user decision).

## 2026-12-22 — P12/P13 — session 1 (in progress)
- Acquired: 91-day T-bill auction yields 1993-2026 (RBI data republished openly), CFTC positioning 2006-2026 (gold, silver, WTI, gas). GOLDBEES and BeES predecessor NAV download finished (783 AMFI daily files).
- Blocked: MCX futures (site refuses scripts, D-038). MI-13 requested. LBMA prices also refuse scripts; a silver proxy from SLV's NAV is being built instead.
- Built and tested: point-in-time wiring for the new tables, waterfall and basis calculations. Waterfall residual is zero on about 31,000 development fund-days.
- Exploratory, development data only, gross of costs, overlapping trades, not a backtest: (1) US commodity ETFs: elevated gaps close within 5 days about 99% of the time, but next-day entry captures about 0 bps, so they are mostly clock artefacts. (2) Indian gold ETFs: switching from a rich fund to the cheapest liquid peer (premium gap >= 2%, entry next close, traded prices on both legs) made +45 bps over 5 days and +68 bps over 10 days on average (1,541 trades, 118 months). B-RULE was fixed before these were computed (D-039).
- **Correction to the switching result above (same day).** The +45/+68 bps figures were gross and averaged overlapping trades. With dated costs, one open switch per fund and month-block intervals (`esw.trading.switching`, development data, gold ETFs, both funds >= Rs 10 lakh/day, 20-day hold):
  - Desk pair trade (four trades): loses in every estimated-spread case. With the 5 bps spread floor the best case is +34 bps at gap >= 2% (interval -1 to +67, n = 252).
  - Holder switching once (two trades): estimated spread -24 bps, floor spread +58 bps at gap >= 2% (intervals -61 to +13 and +23 to +92). At Rs 1 crore/day liquidity no case is clearly positive. Median capacity only Rs 3-4 lakh a trade (Rs 13-15 lakh at the 1 crore floor).
  - Buyer who is buying anyway and picks the cheapest liquid fund instead of GOLDBEES when the gap is >= 1%: +46 bps over 20 days (interval +24 to +68, 1,352 fund-days, 134 months), no extra purchase cost; positive in 16 of 17 years at gap >= 0.5% but only +11 bps in 2023. A wider spread when the cheaper fund is sold later is not deducted.
  - The daily-price spread estimate (EDGE) is too high for busy funds (about 50 bps for SLV, 294 bps for GOLDBEES in 2021), so real costs lie between the two cases. Real quotes or a broker's figures would settle it (MI-14).
- P12 tables done: cost schedule (183 rows), contract specs, expiry calendar (US verified; MCX by rule), settlement methods. Seven macro/energy series, Teucrium funds, silver spot proxy (D-041). Trading engine, reversion targets and the four-period data guard (D-040). GOLDBEES NAV now from 2007-03-16. Still running: IBJA street prices.
- User exported MCX's 2023 activity report and approved the GitHub gold copy (D-042). 81 GOLD contracts staged and curated (`futures_daily`), confirmed against the official volumes.
- Basis table built (`esw.basis.build`): MCX gold 2013-07 on, WTI and natural gas 2004-12 to 2024-04. Known fact reproduced: MCX gold futures about 2% below local spot in H2 2013 (import curbs). From 2015 to 2023 futures sit 0-70 bps below fair value.
- **ETF against MCX future** (`esw study hedged`, run 20261222-114117; gold ETFs, dev 2013-07 to 2023-12, entry next close, exit one close after the target or at 20 days, one trade per fund, funds >= Rs 10 lakh/day). Exploratory; many settings were tried.
  - Gross: rich ETF, gap >= 2%: +101 bps (46 to 142), n = 81. Cheap ETF: +157 bps (105 to 211), n = 63. At a 10-day hold the rich side was positive before costs in all 11 years, the cheap side in 8 of 9.
  - Net with the 5 bps spread floor: +59 bps (4 to 100) and +82 bps (32 to 132). Net with the estimated spread: -23 bps (-75 to 26) and +3 bps (-78 to 81). Smaller gaps roughly break even at best.
  - Median capacity about Rs 5-6 lakh per trade at development-period volumes. The real ETF spread decides whether this earns money.
- P12 continued: IBJA street prices 2014 on (12,433 rows); frozen MCX spot treated as missing (D-045); three closed gold ETFs (D-044); IDBI gold NAV gap of 2018 filled; P12 stays open for silver futures (D-043).
- **ETF trading costs measured (I-011).** NSE Clearing's monthly impact-cost files (41 months, 2010-02 to 2023-12) give the one-way cost of a Rs 1 lakh order: GOLDBEES 3-4 bps, SBI/HDFC/Kotak gold 4-15 bps, thin funds 40-250 bps. Estimator `esw.trading.spread`, evidence `reference/spread_evidence.csv`, report `reports/data/india_etf_spreads.md`. Larger orders are extrapolated.
- **Both trade studies rerun with measured costs; these replace all earlier net figures** (runs `*_study_hedged`, `*_study_switching`; gold ETFs, dev to 2023, 20-day hold, gap >= 2%):
  - ETF against MCX future, Rs 1 lakh orders: rich +33 bps (-17 to 71, n = 81), cheap +53 bps (3 to 102, n = 63). Rs 10 lakh orders: -22 (-70 to 20) and -10 (-58 to 39). Smaller gaps: about zero or negative.
  - Funds costing 10 bps or less to trade: +35 bps at Rs 1 lakh (-18 to 91, n = 34), +13 bps at Rs 10 lakh (-39 to 70).
  - Holder switching once at Rs 1 lakh: +34 bps (-2 to 67); loses at Rs 10 lakh. Desk pair trade loses in every case.
  - Reading: gaps do close in traded prices, but a fixed "gap is big" rule does not clearly beat realistic costs. A model has to pick the trades (P16-P17), and costs must enter the signal.
- Final P12 rebuild with closed funds, street prices, frozen-spot rule and the 2018 NAV gap: labels (India 361 episodes, US dev 72, US lockbox 31) and features rebuilt. Trade studies rerun on the complete fund list: little change (rich +32, cheap +53 bps at Rs 1 lakh; -26 and -12 at Rs 10 lakh). Current figures are kept in `records/FINDINGS.md`. The reference checks now understand closed funds.
- MCX silver found: Samco's open archive of MCX daily files (D-046), all contracts 2015-05 to 2026-12; the user's official export confirms it exactly. Basis and waterfall rebuilt with silver.
- First silver studies (dev 2022-2023): rich side positive after costs on 10 to 11 trades, cheap side negative; too few to conclude. Silver futures term slope 7 to 9% a year against T-bills at 3 to 8%.
- **P12 VERIFIED.** Tests: 340 unit, 78 acceptance, 5 integration. Next: P13 in a new chat (`records/HANDOFF.md`).

## 2026-12-22 — P13, P14, P15 — session 2
- P13: waterfall and basis reports, COMEX basis, fair NAV, rule-based monitors with a separate live store and a forward log. Spot price now taken at the ETF's closing time, street price used on days when MCX was frozen, import duty confirmed back to 2007 (D-047).
- Found: ETF discounts to NAV in 2015-2016 came from the NAV, not the ETF. Gold futures rise about 3 points a year less than T-bills. US metal premiums are mostly a clock effect; Indian ones are not.
- P14: targets for closing gaps, Indian premium, futures mispricing and breakdowns; outcomes of every trade type after measured costs; two catalogue incidents added (D-048). Six futures gates miss their count: D-050 asks the user.
- New owner's study: gold through the MCX future with T-bills beat four gold ETFs by 1.9 to 2.2% a year from 2015, after costs, before tax.
- Negative results: ETF pairs and one-day futures mispricing lose after costs; "ETF against Indian gold" is no better as a simple trade signal.
- P15: 38 new features and verified festival and Budget dates (D-049). First evidence: closing is predictable in India, earning is not, except for gap size and distance from Indian gold.
- Speed: trade outcomes and feature builds now take about a minute each. The label build stays slow (I-012).
- Held-out data: only counts of usable rows were shown. Tables for all dates were rebuilt; forward-log days after 16 Nov 2026 were looked at as planned.
- Next: the user's answer on D-050, then P16 (approval of D-039 and D-040).
- Same day: the user approved D-050 (futures data pooled by exchange). All 16 gates pass. **P14 VERIFIED.** Next: P16.
- MCX spot export for 17 Nov to 22 Dec received, checked and loaded into the live store; frozen data unchanged (I-013).
- `esw monitors` now fills the Indian spot price by itself from IBJA (D-051); no monthly export needed (I-013 resolved).

## 2026-12-22 — P16 — session 3
- Monitors run; no new complete trading day, so the forward log did not grow.
- Built: one loader for all 114 questions with the held-out guard, Indian test years, measures for changes in bps, a trading cost known on the signal day, simple methods and trade rules, reports, Part A v2.
- Gold lead stress-tested by a helper; one timing slip in the "cheaper route" rule fixed (2.4 to 2.6% a year; target card refreshed). Rules, tax and margins researched in SEBI and tax papers.
- Evidence: runs `20261222-165043_baselines_dev_v2` (repeats `163245` exactly), `20261222-165820_study_carry`; reports in `reports/evaluation/` and `reports/trading/`.
- User approved D-039, D-040 and the main tests; the holding-time question was corrected and asked again. Part A frozen, hash in D-P16-PREREG-A.
- The user then said they had understood little of the questions, and that the project must end in a way to make or save money. The approval is treated as provisional and the points were explained again in plain words.
- Found while checking: for a gold fund, always using futures gave nothing from 2021 to 2023. Using them only when quoted cheaper stayed positive (first look, D-053 proposed). A too rosy line in FINDINGS was corrected.
- Not done: P17. P16 is IMPLEMENTED, not VERIFIED, until the user confirms.
- Later: the user confirmed D-052 and D-053 and asked to keep improving until something useful works (D-054). The metal-or-futures idea was then tested in real prices (`esw.trading.carry.fund_switch`): strong from 2015, weak from 2021, less than the first look the user had seen. Added to Part A as H-FUND, new hash. **P16 VERIFIED.** Next: P17 in a new chat.

## 2026-12-23 — P17 — session 4
- Monitors run for 22 Dec; new daily monitor `metal_or_future` starts with the next run.
- Gold: the old rule was weak because T-bills paid little in 2021 and because it looked at the wrong gap, too seldom, with prices hours apart. New daily rule: about 1.8% a year from 2015, 1.0% from 2021 (careful figures); main version 2.2 and 1.5.
- Trades: prediction models dropped after two false positives; the dear-ETF rule stands at +76 bps for Rs 10 lakh, 21 trades, not proven.
- Forecast cards by a helper, checked independently. No trees adopted. Alert levels in settings.
- Evidence: runs `20261222-184245_study_money_rules`, `20261222-183654_study_gold_switch`, `20261222-193050_models_dev`; not to be used: `20261222-183654_study_money_rules`, `20261222-191932_models_dev` (failed).
- Part B drafted; waiting for the user's approval. P17 is IMPLEMENTED, not VERIFIED.
- Later the same day: the user approved Part B and the three changed tests ("yes appoved"). Frozen, hash in D-P17-PREREG-B; draft removed. `esw prereg` now refuses to overwrite the frozen file, and a test compares frozen code and settings with the text. 459 unit and 183 acceptance tests pass; integration tests not repeated (no pipeline change). **P17 VERIFIED.** Next: P18 in a new chat. OQ-40 to settle before MI-11.
- MI-15 round 1: the user's screenshots of MCX's quote page and a dealer's rates. Futures cost less than assumed (1 to 3 bps a leg), metal more (28 bps list price); plan figure for the gold rule stays near 0.8% a year from 2021 (F39). Frozen costs unchanged.

## 2026-12-23 — P18 — session 5
- Monitors run: one new US line, nothing unusual. No new MI-15 screenshots.
- Built `esw.explain`: reasons, records, closest past cases, risks, cause tags, price-chain texts (F40). The frozen cards were refitted and give the stored forecasts exactly.
- Cause tags: rule fixed and committed before the comparison; 5 of 10 incidents, no better than luck. The planned points rule got 0 of 10 (D-058, F41).
- Warnings: useful in India, close to empty in the US (F42).
- OQ-40 worked out (D-060, F44); opening India in two parts proposed (D-061); MI-11 request written.
- An independent review found six errors in the texts, among them a gold record that knew a result one or two days early; all fixed with a test each (I-014).
- Evidence: run `20261223-063714_explain_dev`. Not to be used: `20261223-061538_explain_dev`, `20261223-062059_explain_dev` (before the fixes).
- The user approved the freeze and left the choice of one or two steps to the agent: two (D-061). Appendix frozen, hash in D-P18-PREREG-EXPL. **P18 VERIFIED.** The user made record keeping a fixed rule (D-062, `CLAUDE.md`).
- Tests: 489 unit, 205 acceptance, 14 integration; the data-store rebuild test was not repeated (no data code changed).
- **MI-11 signed by the user** for the US and India part 1 (D-063). While recording it: the code can only open all Indian years at once (I-017); nothing was opened.
- Two old tests now accept the hash after the signature; a new one checks that only the signature lines were added to the frozen text.
- Next: P19 in a new chat, starting with I-017.

## 2026-12-23 — P19 — session 6
- Monitors run: no new complete trading day.
- I-017 solved: a capped copy of the data for India to 30 June 2025, everything derived built again from it; the normal store refuses later Indian rows (D-064).
- Evaluation code written and rehearsed: all 78 development forecast files repeated exactly, all known money figures repeated. An independent review found three points that had to be fixed first, one of them a crash (I-019).
- **Opened once: US 2020 to November 2026 and India January 2024 to June 2025.** Runs `20261223-084731_lockbox_us`, `20261223-085302_lockbox_in_part1`.
- Results (F45 to F54): gold rule +1.7% a year (-0.1 to 3.8); dear-ETF trade +77 bps in gold, -139 in silver, +5 together; size of the gap change and Indian breakdown warnings met their marks; US breakdown warnings just missed; where it works: the opposite of the panel's claim.
- Two better rules proposed for part 2 (D-065). India from July 2025 on stays closed.
- Reports: `reports/evaluation/lockbox_report_v2.md`, annex, 14 replays.
- A second independent review recomputed the results (all match) and had five wrong and ten unclear statements in the report corrected, among them the reason given for the silver losses.
- Tests: 519 unit, 214 acceptance, 14 integration; the data-store rebuild test was not repeated (no data code changed). **P19 VERIFIED** for the US and India part 1.
- Next: the user decides on D-065 and on opening part 2.

## 2026-12-23 — P19 part 2 — session 6, continued
- The user approved both added rules and the opening of India part 2 (D-066). Rules, pass marks and code hashes frozen first (D-067), after a third independent review (three must-fix points).
- **Opened once: India, all months January 2024 to 16 November 2026**, run `20261223-092953_lockbox_in_all`. The months of part 1 came out exactly as before.
- Final results (F55 to F61): none of the three main tests met; both added rules failed; H-DPREM, H-BRK India, H-BASIS and H-SIMPLE met, the last only with two wild months. The gold signal left the future in time.
- A fourth review found that "waiting saved money" was wrong in rupees; the claim was withdrawn. Its hint led to F60, buy another gold fund, which the reviewer then failed to break.
- Change of course (D-068). Part 1 report kept as `lockbox_report_part1_interim.md`.
- Tests: 527 unit, 217 acceptance, 14 integration; the data-store rebuild test was not repeated (no data code changed). **P19 VERIFIED.**
- Next: P20 (business value, in rupees), then P21 with the live test of F60.

## 2026-12-23 — P20 started — session 6, end
- The user rejected a result made of failed tests and restated the goal (D-070). It now stands first in `CLAUDE.md` as G1 to G7, tied to the meeting transcript.
- Premium rotation tried: rule fixed on data to 2023, then run on 2024 to 2026: not robust (F62, D-071).
- First looks at what Mirae asked for, on unseen years with the frozen forecasts: premium call (F63), market alarm as it would run live (F64), Rs 3,100 crore overpaid (F65), price chain for 2026 (F66). Strong, not yet reviewed.
- P20 is IN_PROGRESS. Next: check and build out F63 to F66 (`records/HANDOFF.md`).

## 2026-12-23 — P20 — session 7
- Monitors run: no new trading day.
- G1: 412 exam calls are 47 events; all dear days 88%. Size forecast repaired with the last 200 known cases (chosen on 2014 to 2023).
- G2: pressure signals found (heavy ETF trading, metal dear in India); on 10 trading days before October 2025. An alarm fitted on many signals was no better.
- G3: with the day's average price the claim "SILVERAG cheaper than SILVERBEES" fell. Loss confirmed in later prices.
- New package `esw.value`, commands `esw value build` and `esw value chain`, three new monitors. Live path equal to the exam forecasts (difference 0) and to a run on shortened data.
- D-072 written before the first live evening. Independent review: figures all match, six must-fix points on meaning; corrected in D-073, among them days with an old NAV.
- Newest days (17 Nov to 22 Dec 2026), used for no rule: 15 of 15 premium calls right, pressure signal wrong twice.
- Two old guard tests found scratch tables in the wrong folder (I-021).
- Tests: 555 unit, 223 acceptance, 14 integration. **P20 VERIFIED.** Next: P21 in a new chat.
- After P20: the user asked for an automatic daily run. Task, script, guide and tests added (D-074); new option `esw monitors --refresh`.
- Phone check on the user's wish: `docs/operations/PHONE_CHECK.md` with prompts for Claude Duet (morning check) and Remote Control (start the run); the daily run also writes `outputs/forward_log/latest.md`. Neither can replace the run on the laptop, because the data exist only there.

## 2026-12-23 — P21 — session 8
- Daily log checked: two test runs, no live evening yet (the first is the data of 23 December, run at 23:30).
- Found while building: the Indian calendar ended on 31 December 2026; the log would have stopped, the gold signal was already missing for 7 days. Fixed from the NSE circular of 22 December (I-025).
- Built: `esw.brief` (desk tables, evening view, records as known, coming dates, brief, signal sheet, scorecard), dashboard `app/` with ten pages, commands `esw desk`, `brief`, `daily`, `report forward`, runbook, start file. The Windows task makes the brief after the log is saved.
- Open issues closed: I-018, I-020, I-023.
- Two independent reviews. Figures: all core figures match, nine must-fix points (rupees on the metal bought D-076, stage changes in the log I-027, T-bill yield I-028, missing NAV, holidays, duty of 2018 I-029, records per metal). Reading: nine must-fix points (results on the first page, the crash evening, fund choice, overseas funds). All done.
- Value figures rebuilt (run `20261223-122552_value`): overpaid 2,855 instead of 2,938 crore, given away 6,767 instead of 6,476; conclusions unchanged. Not to be quoted any more: `20261223-104112_value`, `20261223-114129_value`.
- The Windows task was started for real at 18:11: data, log check, brief, commit and push in 4 min 54 s.
- Second look by the figures reviewer: nine points right, six smaller ones found and fixed (dearest fund in the headline, alarm count for both metals, F74 with the evening of 15 October, T-bill yield on the gold page for October and November 2026, two labels). The log no longer writes a new line when an alarm without a share of funds is checked again.
- Tests: 601 unit, 250 acceptance, 15 integration, the rebuild of the data store included (unchanged). **P21 VERIFIED.** Next: P22 in a new chat.
- The user accepted brief and dashboard (MI-12 part A) and asked whether the daily run always needs the laptop. Checked: a sleeping laptop is not reliable (I-030), guide corrected; the run now keeps the laptop awake while it works. Moving it to the cloud waits for the user's answer (OQ-41).
- The user made the GitHub project private and wants the cloud move only after the project is finished (D-077). Phone guide rewritten, "public archive" removed from the dashboard (I-033), times with AM and PM wherever people read them. Rehearsal in a separate copy: 0.46 GB are enough for the daily run, results byte for byte the same (F80). Guide `docs/operations/CLOUD_MOVE.md`. Faults of P21 that were only in commit messages written up as I-031 and I-032.

## 2026-12-23 — P22 — session 9
- Daily log checked at 9 PM: no live evening yet, the first one is written at 11:30 PM. No day missing.
- All ten dashboard pages looked at. One sentence was outdated ("public log", rest of I-033): corrected.
- A deck of 13 slides and speaker notes were drafted; the user stopped it (the presentation is weeks to months away). Removed before anything was committed (D-078). The questions to expect moved to `FINDINGS.md` section 5.
- New package `esw.final`: one list of figures with file and place, two-page summary, final report, pictures of the dashboard, PDF files; command `esw report final`. A typed number stops the build (D-079).
- Clean copy with a new environment: 8,383 raw files unchanged, 60 of 60 tables, both exams and the value study the same. One old difference without effect found (I-034).
- Two independent AI reviewers. Figures: about 60 recomputed, all calculations agree, one yardstick wrong (Rs 3,950 -> 3,190 crore, I-037), one record a day late (I-038). Claims: 15 must-fix sentences, all corrected (D-080, I-036).
- Value study computed again: run `20261223-161539_value`. Not to be quoted any more for the loss against metal: `20261223-122552_value` and all before.
- Requirements closed (31 rows), specification section 15, user guide, model card, data card, project state, readiness list. Old issues and open questions got a final state.
- Tests: 621 unit, 261 acceptance, 15 integration. **P22 IMPLEMENTED**; VERIFIED and tagged after the user's sign-off (MI-12 part C).
- Next: sign-off; then live evenings; the cloud move and the deck only when the user says so.

## 2026-12-23 — after P22 — session 9, continued
- User: nothing for Mirae now, sign-off rests; question whether data, model, rules or tests can be changed to get better results (D-082).
- Seven first looks in an hour (F88 to F94, `notebooks/p23_exploration/`). Promising: act the same afternoon, prices of the same minute for the contra trade, creating units with such prices. Dropped: US metal trusts, gaps within the day in calm markets, forecasting overseas ETFs.
- FYERS lists prices by the minute of expired MCX contracts from 11 October 2018, 10 requests a day in the standard plan (read in its documents, not tested). Upstox and Dhan: not for expired MCX contracts, as far as their pages say.
- User: only the ETFs the Head of ETF Products named, and a fallback to this point (D-083). Tag `fallback-2026-12-23` set, tables and runs copied and checked.
- Plan written for P23 to P28 (D-084); nothing built. FYERS corrected: free plan too short, terms restrictive, not needed. Free minute prices of world gold and silver found (Dukascopy). Hourly prices of 30 funds saved to the raw store.
- Next: P23 in a new chat.

## 2026-12-23/24 — P23 — session 10
- Evening log checked: the first live evening (23 December) was written at 11:36 PM, in time; gold and silver calm, no dear fund. None missing. The line "metal or future" comes with the 7:15 AM run.
- Price store within the day (39 funds), source check, 5-minute "fault" explained (I-041). NSE's own page answers scripts: second source, live fund value, bid and ask (D-085).
- Afternoon rule written down and committed before any result (D-086, commit `8ef3e10`). E1 and E2 met, E3 met by the reviewer. Result F95 to F101.
- Independent reviewer with own code: all 197 cases the same; 3 must-fix points, answered in D-087. Two of our sentences were too strong ("2,183 against 1,110", "twice as much").
- Live run at 2:32 PM, scorecard, guide; rehearsed as the Windows task starts it. The code of the live run gives the same signals as the tests on six past days.
- Mistake: three full test runs started at once (I-042); one table file with a false date, made again. Evening brief: "-0.0%" corrected (I-043).
- Runs: `20261223-183615_afternoon` final. Not to be quoted: `20261223-182055_afternoon`, `20261223-183428_afternoon`, `20261223-183515_afternoon`; `20261223-183403_afternoon` failed.
- Tests on the final code: 636 unit (1 skipped), 266 acceptance, 21 integration, none failed; the rebuild of the data store gives the 18 tables exactly as before; lint clean.
- **P23 IMPLEMENTED.** VERIFIED after five afternoons in time. Next: P24 in a new chat.

## 2026-12-24 — P24 — session 11 (stopped by the usage limit)
- Logs at 12:50 AM: evening of 23 December in time, none missing. No afternoon yet, the first run is on 24 December at 2:32 PM; AC-23.4 stays open and NSE's fund value cannot be compared yet.
- T24.1 to T24.3: minute prices (HistData 2014 to November 2026, Dukascopy as check), future at 3:15 PM, error measured (D-088, F102, I-044, I-045). The two world sources differ by 0.03% (gold) and 0.08% (silver) in the middle.
- T24.6 begun: scheme documents of GOLDETF and SILVERAG downloaded to `data/raw/in_sid/` (not yet in the ingest log); `reference/creation_rules_in.csv` not written.
- Not done: rule file, all trade results, part B, unit tests, review, acceptance, walkthrough.

## 2026-12-24 — P24 — session 11, second part (1:11 AM to about 1:40 AM)
- Rules written and committed (D-089, commit `0bb040e`), then the tests. First result: no rule meets the mark.
- Independent reviewer, own code: every figure reproduced, and two faults found that changed the result: world prices one hour off in summer (I-046), NAV moved from the wrong day after holidays (I-047). Repaired, tested, run again; the reviewer's repaired figures equal ours. Told on the page and in D-091.
- Final: main test A not met (+276, -193 to +754). B and C meet the written mark, are not firm, not recommended. Creating units: mark not met. Units needed for GOLDETF and SILVERAG per dear day (F108). Creation rules with sources (F109).
- Final runs: `20261223-200413_contra_choice`, `20261223-200429_contra_second`, `20261223-200321_contra_units`. Not to be quoted: see I-047.
- One old test (P01) corrected: it broke on a failed download logged without a path.
- **P24 VERIFIED.** Nothing live was changed. Next: P27 in a new chat, or P25/P26 if the user wants them first.

## 2026-12-24 — after P24 — session 11, third part (about 2:00 AM)
- The user left the decisions to the agent (D-092): paper log yes; next P26, then P25, then P27.
- Built: `esw.contra.paper`, called by `scripts/daily_log.py` after the evening log is safe; guide `docs/operations/PAPER_LOG.md`. Rehearsed on 20 October to 22 December 2026 without writing: 39 days with an answer, 5 not possible (holidays, a US holiday), no paper trade. On 16 October to 13 November the live path finds the same gaps as the test code (tested).
- First lines are due with the first morning run that has MCX's file of 24 December.

## 2026-12-24 — P26 — session 12 (2:55 PM to about 4:00 PM)
- Logs: evening of 23 December in time, none missing (the 7:15 AM run came at 11:58 AM). First afternoon signal at 2:32 PM, in time: nothing dear. Paper log: no line yet, the first is due with MCX's file of 24 December. AC-23.4: 1 of 5 afternoons, P23 stays IMPLEMENTED. NSE's live fund value and the NAV of the same day cannot be compared yet: 121.48 (GOLDETF) and 144.42 (SILVERAG) at 2:32 PM, NAV comes at night. Our own estimate was empty (I-050).
- Data check on years to 2019: contracts, interest and fee explain a day's NAV to 0.013% (USO) and 0.022% (UNG) in the middle. 15 days with wrong NAVs in the issuer's file. Fees from 47 annual reports (`reference/uscf_fees.csv`).
- New source: copies of oilprice.com in the Internet Archive (WTI, Brent, gas contracts after April 2024), equal to the agency to the cent on 15 overlapping copies.
- Rule written and committed (D-093, `9fae146`), then 2020 to 2026 opened once. Results F110 to F115.
- Independent reviewer: figures reproduced from the raw files; four must-fix points, all repaired (D-094, I-049); exam run again with the same USO, UNG and pair figures.
- Live log for oil and gas built, called by `scripts/daily_log.py` after the other logs; rehearsed without writing.
- Final runs: `20261224-094306_oilgas_learn`, `20261224-095741_oilgas_exam`. Before the review: `20261224-094754_oilgas_exam`.
- **P26 VERIFIED.** Next: P25 in a new chat.

## 2026-12-24 — P25 — session 13 (3:30 PM to about 4:00 PM)
- Logs: evening of 23 December in time, none missing (24 December is due at 11:30 PM). Afternoons 1 of 5 in time (24 December), none missed; AC-23.4 open, P23 stays IMPLEMENTED. Paper log and oil and gas log: no line yet, both due with the first morning run after 24 December. NSE's fund value: only 24 December, whose NAV is not out yet; at 2:32 PM it stood within 0.03% of the price of both funds. Our own estimate empty that day (I-050).
- Data check: cases equal the exam; live store gives the same outcomes as the research store; old NAV of 1 February 2026 behind 6 of 8 gold breakdowns of 2026 (I-053).
- Rule written and committed (D-095, `6367568`), code tried on shuffled outcomes only, then run. All three marks missed. Side checks repaired (I-051), marks unchanged.
- Independent reviewer, own code from the raw files: every recomputed figure the same; six must-fix points on what we said, all closed (D-096, I-052). The best practical answer (HIGH only in a tense market) came from there.
- Built: `esw.screen`, page `reports/screen/screen_tests.md`, trial log called by `scripts/daily_log.py`, one sentence on the risk page of the dashboard.
- Runs: final `20261224-102341_screen`; same marks in `20261224-101552_screen` and `20261224-101251_screen` (first run, side checks not to be quoted).
- **P25 VERIFIED.** Next: P27 in a new chat.

## 2026-12-24 — P27 — session 14 (4:15 PM to about 5:00 PM)
- Logs at 4:15 PM: evening of 23 December in time, none missing; afternoon of 24 December in time, none missing (AC-23.4: 1 of 5, P23 stays IMPLEMENTED); paper log, oil and gas log and corrected chances have no line yet, all due tonight or tomorrow morning. NSE's live value at 2:32 PM: GOLDETF 121.48 (price 121.46), SILVERAG 144.42 (144.37); the NAV of the day comes tonight, the comparison now writes itself. Our own estimate empty again on this one afternoon (I-050).
- Built: first page "Now", pages Contra trade, Units needed, US oil and gas ETFs, reading of HIGH, block of the brief, scorecard over all logs, report and summary with P23 to P26, requirement table, guides (D-097).
- Clean copy with a new environment: tables of P02 to P26 built again from the downloaded files, the same (F122). Found there: the risk screen of P25 needs the desk tables first (I-057).
- Two independent reviewers: figures with own code, all but two statements agreed; sentences, 15 must-fix points. All repaired (D-098, I-055, I-056).
- Nothing was searched, no rule, card or live log was changed.
- **P27 IMPLEMENTED.** The user decides whether the project is finished.

## 2026-12-25 — session 14, continued (morning)
- The user did not answer yet whether the project is finished; first the list of contributors on GitHub was put right (D-099, I-058): three commits now carry the user's name, 166 commits have new IDs, list of old and new IDs in `records/commit_ids_2026-12-25.csv`.
- The run of 24 December, 11:30 PM, worked. The 7:15 AM run of 25 December had not come by 9:50 AM (laptop switched off, as in I-054); the line on metal or future for 24 December was still open then. 25 December is an NSE holiday, so its time ends on 28 December, 8:00 AM.
- One line of code changed: the page of the afternoon exam reads its price check up to 23 December only (I-059). No rule, card or live log was changed. Acceptance tests P22 to P25 and P27 pass.

## 2026-12-25 — closing
- The user called the project finished (D-100). P22 and P27 VERIFIED, MI-12 done, tag `v3.0-research-complete`.
- The late morning run (9:56 AM) worked: metal or future of 24 December in time. First lines of the paper log and the oil and gas log looked at (I-060): no fault.
- The user asked how to do without the 7:15 AM run and what happens when they travel. Cause found: the laptop is switched off at night (I-054 corrected). Recommended: the cloud move (MI-16), in a chat of its own.

## 2026-12-25 — plan of the cloud move checked (late morning)
- Read again at GitHub: free amount, price, storage, terms. Looked at the public runs of two projects that fetch NSE files on GitHub's computers: NSE's archive answers, GitHub's timer is hours late. Plan brought up to date (D-101). Nothing uploaded, nothing switched on.
- The user finds the two-page summary too dense and wants to study the technical and financial background first, topic by topic, in very simple words, in a later chat. No files made for it now, on the user's wish.

## 2026-12-25 — P28 — cloud move started (10:45 to about 11:15 AM)
- Sources tested from GitHub's computers: 17 of 18 answer, Invesco refuses (I-061).
- Data packed and uploaded to two releases of the private project (checked before: private, no `.env`, no stakeholder files): `store` 326 MB, `live` 73 MB.
- Evening of 24 December replayed with only these files, on the laptop and on GitHub: same signals, same brief; other differences come from the later hour (I-063). Without the key the US lines are missing there. Afternoon of 24 December replayed on GitHub: same lines.
- Workflow `daily-log` on `main`, started by hand once for each kind of run: both went through, 1.5 minutes and 1 minute. The first ended as "please check", as it should, because the key for US prices is not there yet.
- Tests: 17 passed (`test_cloud.py`, `test_daily_log.py`). The laptop's tasks and scripts were not changed.
- Waits for the user: MI-16, guide section 2, steps 1 to 5.

## 2026-12-27 — P28 — key for US prices set
- The user added the key at GitHub. Cloud run by hand at 10:14 PM: all sources, no problem reported, under 2 minutes, nothing new to write (last day 24 December). Token and timer are still open (MI-16).
- Later that evening the user set token and timer at cron-job.org. Its test started a daily run at 10:32 PM: no problem. The afternoon job was not tested; its first real run is due on 28 December, 2:32 PM. First run by the clock: 28 December, 7:15 AM.

## 2026-12-29 — preparing the project to become public
- Looked for keys, names, mail addresses and prices in files, history and releases. Files that should not be public taken out and put in `.gitignore` (D-103). Releases and history still open (I-064). The project is still private.

## 2026-12-29 — project public
- The user made the project public and wants the rest left alone (D-104). Looked only: releases, key for US prices and the last four cloud runs are in order. No code, signal, log or result changed.

## 2026-12-29 — no more flashing windows
- The two git calls of `esw.runlog` are hidden now (I-065). No signal, log or result changed.
