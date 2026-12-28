# Decision Log

Format, scope and approval rules: [`docs/process/Documentation_Logging_and_Phase_Gates.md`](../docs/process/Documentation_Logging_and_Phase_Gates.md) §5. IDs are sequential (`D-000`, `D-001`, …) except the reserved pre-registration IDs `D-P11-PREREG-A`, `D-P12-PREREG-B`, `D-P13-PREREG-EXPL`.

**Reserved / pending IDs:** D-001 (environment tool, P00).

---

### D-000 — Adopt the revised project direction and this documentation set as the single source of truth
- Date: 2026-11-17 · Phase: pre-P00 · Decided by: user (request) / documentation author
- Context: The v1 project (next-day premium intervals for Indian gold/silver ETFs) was superseded by the revised direction in `docs/source/` (breakdown-onset early warning, US-first, India transfer test).
- Decision: Archive all v0/v1 material; adopt the Research Document, System Specification, phase documents, process protocol and MI guides as the governing documents. Key reassessments of the proposal are recorded in Research Document §12 (Rule 6c-11 scope; label uses `max(floor, k·scale)` not "either"; empirical no-arbitrage band instead of bottom-up excess premium; EDGE spread estimator instead of quoted spreads/depth; no historical iNAV; two model variants (full US vs transferable core) because India lacks creation data; two-layer gap and the 1 Apr 2026 Indian NAV-basis break).
- Consequences: All build work follows the phase order and gates in System Specification §13.
- Affects documents: all (initial versions 1.0)
- Reversible: yes, through a logged decision

### D-002 — Use the installed Python 3.11
- Date: 2026-11-17 · Phase: pre-P00 · Decided by: documentation author (within delegated scope)
- Context: Python 3.11 is installed on the user's machine; v1 assumed 3.12. All planned libraries support 3.11.
- Decision: Target Python ≥ 3.11; do not require a new installation.
- Consequences: `requires-python = ">=3.11"`.
- Reversible: yes

### D-003 — Commit policy: commit and push after every phase, with simple messages
- Date: 2026-11-17 · Phase: pre-P00 (MI-01) · Decided by: user
- User's words: "yes commit after every phase. also keep the commit messages simple and easy to understand. a repository has already been made https://github.com/drachmacollector/ETF-Liquidity-Prediction"
- Decision:
  1. Commit at the end of every phase, once it is VERIFIED (acceptance report and walkthrough written).
  2. Push to `origin` (https://github.com/drachmacollector/ETF-Liquidity-Prediction, branch `main`) after each phase commit.
  3. Commit messages are short, plain English, start with the phase ID, and say what was achieved, e.g. `P04: download US ETF prices and NAV history`. No jargon, no long bodies; one optional second line if something important needs saying (e.g., `Some files were downloaded by hand (MI-04).`). No attribution lines.
  4. Small record-keeping updates between phases (status, logs) may be committed with the same style, e.g. `Update project records`.
  5. Before every commit, check that no `.env`, `data/raw/`, `data/manual_drop/` or other gitignored paths are staged.
- Consequences: optional forward-test log (P16) can use GitHub commit timestamps.
- Reversible: yes

### D-004 — Data terms of use accepted for research use
- Date: 2026-11-17 · Phase: pre-P01 (MI-07) · Decided by: user
- User's words: "terms have been accepted."
- Decision: All planned sources (Research Document §9) may be used for non-commercial research and this demonstration. Raw vendor data are never committed or redistributed. If P01 finds a source whose terms prohibit automated access, it is switched to manual-only (MI-04/MI-05) and the user is told. SEC EDGAR requests use a generic project identifier only (no personal email) unless the user decides otherwise.
- Consequences: P01 still writes `reports/data/terms_of_use_summary.md` for the record; MI-07 does not block P04–P06.
- Reversible: yes

### D-001 — Use uv for the environment and lockfile
- Date: 2026-11-17 · Phase: P00 · Decided by: agent (within delegated scope)
- Context: P00 T00.1 prefers `uv` if it installs; fallback is venv + pip.
- Decision: `uv` 0.13.9 installed via pip. Environment: `.venv/` created by `uv sync --all-extras --python 3.11`; lockfile `uv.lock` (104 packages). Run commands with `.venv/Scripts/python.exe -m esw …` or `python -m uv run esw …`.
- Consequences: Recreate the environment with `python -m pip install uv` then `python -m uv sync --all-extras`.
- Reversible: yes

### D-005 — Indian NAV before 1 Apr 2026 included a notional delivery premium (correction)
- Date: 2026-11-17 · Phase: P01 · Decided by: agent (correction of a factual statement, evidence-based)
- Context: The Research Document assumed NAV = import parity before Apr 2026 (`LP_NAV ≈ 0`). SEBI's circular of 26 Feb 2026 (para 1) says the old valuation added transport, duty, taxes "and factoring notional premium or discount"; the Mirae Silver ETF SID describes it as "a notional premium that is usually charged for delivery of silver to the place where it is stored".
- Decision: `LP_NAV` before 2026-04-01 = a small, slow-moving notional delivery premium (estimated empirically in P08), not 0. Research Document → v1.1 (§4.1, §4.3); System Specification → v1.1 (§4.4).
- Consequences: P08 estimates the notional premium from NAV vs parity; the Oct 2025 interpretation (squeeze premium largely outside NAV) stands.
- Reversible: yes

### D-006 — Data source choices and fallbacks (from the P01 probes)
- Date: 2026-11-17 · Phase: P01 · Decided by: agent (within delegated scope; follows the D-004 access rules)
- Decision: US prices: Tiingo (primary, ≤ 45 requests/hour) → yfinance (fallback); Stooq dropped (browser check). US NAV: SPDR Gold archive, iShares and SSGA scripted; USCF, Invesco, Global X, Xtrackers, abrdn, Teucrium and Vanguard manual (MI-04); RSX/EGPT/ERUS unavailable unless CRSP (MI-06). India prices: NSE archive host (archives.nseindia.com) from 2016-01-01; before 2016 yfinance `.NS` or manual (MI-05); BSE dropped. India NAV: AMFI API (with upload timestamps) → mfapi.in. Domestic spot: manual (MI-05). India VIX: yfinance `^INDIAVIX`. Credit spread: FRED `BAA10Y` (ICE BofA OAS truncated). Futures curve: EIA to 2024-04-05, yfinance single contracts afterwards. No source is accessed by imitating a browser or bypassing bot protection.
- Consequences: Recorded in `config/settings.yaml: sources` and `reference/source_registry.csv`.
- Reversible: yes

### D-007 — Classify Indian ETFs by scheme name, not AMFI category
- Date: 2026-11-17 · Phase: P01 · Decided by: agent
- Context: AMFI files similar ETFs under inconsistent categories (GOLDBEES under "Other Scheme - Gold ETF"; ICICI Silver ETF under "Other ETFs"; ABSL Gold ETF under "Equity ETF").
- Decision: `esw.ingest.candidates.classify_india()` assigns IN_GOLD/IN_SILVER/IN_INTL/IN_DEBT from the scheme name, restricted to ETF categories and excluding FoFs and index funds. P02 hand-verifies the result.
- Reversible: yes

### D-008 — Indian NAV `known_at` = AMFI upload timestamp (IST)
- Date: 2026-11-17 · Phase: P01 · Decided by: agent
- Context: The AMFI API returns an upload time per NAV (labelled "Z" but it is IST wall-clock time). Most uploads are 22:00–23:00 IST; some are after midnight (02:00 observed).
- Decision: System Specification §7 updated: use the upload timestamp; fallback t 23:59 IST where unavailable. Decision time τ(t) = 08:00 IST on t+1 is unchanged and still after all observed uploads.
- Reversible: yes

### D-009 — Universe feasibility gate: PASS with manual dependencies
- Date: 2026-11-17 · Phase: P01 · Decided by: agent (gate rule in P01 T01.8)
- Decision: The gate passes when FEASIBLE_MANUAL instruments count, as T01.8 allows. The essential manual items (USCF: USO and UNG; Global X: GREK) become an **entry condition for completing P04**. If they cannot be obtained, the loss of coverage (capacity-type futures incidents; closure-type international incidents) goes to the user for a decision before P07.
- Reversible: yes

### D-010 — Automation first: browser-like clients allowed for public data files
- Date: 2026-11-17 · Phase: P02 (between P01 and P02) · Decided by: user
- User's words: "it is completely and absolutely okay for you to do this, anything that would lessen the manual steps and automate the implementation process is more than welcome."
- Context: In P01 the agent dropped a browser-like user-agent fallback and routed several sources to manual downloads (MI-04/MI-05).
- Decision: Automated download is tried first. A browser-like user agent and headers, session cookies and page-issued tokens may be used to fetch publicly downloadable files (`PoliteSession(browser=True)`). Rate limits and back-off still apply. SEC EDGAR keeps the declared generic project user agent (D-004). Manual interventions are raised only when automation fails.
- Consequences: CLAUDE.md, System Specification §11 (v1.2), `esw.ingest.http` and the MI-04 guide updated. Immediate gains in P02: the NSE archive host `nsearchives.nseindia.com` serves bhavcopies back to 2007 (P01 had 2016), and the BSE bhavcopy is downloadable. P04 retries the remaining MI-04 issuer files automatically.
- Reversible: yes

### D-011 — No CRSP (MI-06 declined: institution not registered with WRDS)
- Date: 2026-11-17 · Phase: P02 · Decided by: user (fact) / agent (consequence)
- Decision: Continue with free sources only. RSX, EGPT and ERUS stay `include = false` (I-005) and their incidents are catalogue-only in P03. USO/UNG shares outstanding stay missing (I-001); creation-activity features are missing-aware for these funds. The EDGE spread estimator is not validated against CRSP quotes (P10 assumption AS-04 stays an assumption).
- Reversible: yes (if CRSP access appears before P07)

### D-012 — P02 universe and identifier rules
- Date: 2026-11-17 · Phase: P02 · Decided by: agent (within P02 scope)
- Decision:
  1. US: every §5.2 candidate has a row. `FEASIBLE` and `FEASIBLE_MANUAL` rows are `include = true`; those whose NAV file has not arrived are marked "NAV pending" and flip to `false` in P04 if automation and MI-04 both fail. RSX, EGPT, ERUS are `false` (I-005).
  2. India: the instrument key is the **current** ISIN. A fund's NSE symbol and ISIN can change (AMC mergers, renames); P02 links them into one lineage from NSE bhavcopies and records every (symbol, ISIN) period in `symbol_history` (new column `isin`). Listing date = first bhavcopy appearance of the lineage, found by bisection of monthly samples.
  3. India controls: NIFTYBEES, SBINIFTY50 (formerly SETFNIF50), BANKBEES, JUNIORBEES, SENSEXIETF and Mirae NIFTYETF. Debt ETFs other than liquid/overnight are included (optional group). Gold/silver ETFs that were delisted or merged stay in the table as `include = false` for survivorship.
  4. Extra column `cik` in `instruments_us` (SEC registrant) for EDGAR work in P03/P04.
- Reversible: yes

### D-013 — Duty and price-band table conventions
- Date: 2026-11-17 · Phase: P02 · Decided by: agent
- Decision: (a) A duty change announced in a Budget speech is in force from the day after the speech (customs notifications issued on Budget day). (b) A row is `verified = y` only when the rate is in a primary document read by the agent (Budget speech or its annex, exchange circular); rates seen only in secondary reports stay `n` and are listed in MI-09. (c) Layer 1 is computed only for verified duty periods; lock class is `unknown` for unverified band rows (System Specification §4.4, §4.11). (d) The May 2026 duty increase (to 15%) is recorded as reported but unverified.
- Reversible: yes

### D-014 — Correction: USCF NAV download is not split-adjusted
- Date: 2026-11-17 · Phase: P02 · Decided by: agent (evidence)
- Context: P01 (OQ-04, primary_text_notes §5) quoted the USCF page saying NAV history is adjusted for the 2020 reverse split. The CSV received in MI-04 is raw: USO NAV jumps from 2.04 to 17.22 on 2020-04-29 and UNG shows four jumps (2011, 2012, 2018, 2024). BNO's NAV halves on 2013-08-28, one trading day before its price ex-date (2013-08-29).
- Decision: Treat the USCF file as unadjusted. All US splits are seeded in `reference/corporate_actions_manual.csv` with `applies_to` saying which raw series shows the jump (iShares NAV files are adjusted, so iShares splits apply to price only). OQ-04 amended.
- Reversible: yes

### D-015 — US NAV coverage after P04: accepted gaps and exclusions
- Date: 2026-11-18 · Phase: P04 · Decided by: agent (P04 AC-04.1/AC-04.3 allow exclusion or a logged explanation)
- Decision: (1) USO, UNG, UGA, USL start NAV on 2009-01-02 (USCF API and MI-04 files both start there): accepted; UNG 2009 and USO 2020 are covered, 2006-2008 USO is not. (2) DBC, DBA, DBO, BKLN, QQQ: Invesco's API gives NAV/TNA only from 2016-09-29: accepted (development-period rows before 2016 have no NAV and are not scored). (3) SPY/DIA NAV from 2003-12-01 (SSGA). (4) SIVR, PPLT, PALL, CORN, WEAT, SOYB, BND, VOO and ASHR set `include = false` (issuer NAV pages not automatable; optional MI-04 rows 6, 8-10). The P01 gate still passes (4/12/8/9/5 included per US group).
- Reversible: yes (re-include if MI-04 files arrive)

### D-016 — P03 closed as VERIFIED_WITH_PENDING (MI-08 label review becomes an entry condition of P12)
- Date: 2026-11-18 · Phase: P03 · Decided by: agent, under the user's instruction of 2026-11-18 ("go on implementing as many phases as possible ... I plan to do all the remaining manual tasks all together in one go")
- Context: P03 needs the user's review of mechanism labels (MI-08). Its purpose is that labels are fixed by people before any model exists. P07-P11 use incident dates and operational events, not the mechanism labels; labels are first used in P13 (root-cause validation), and models first exist in P12.
- Decision: P03 is `VERIFIED_WITH_PENDING`: every other P03 criterion is met; MI-08 is REQUESTED and is an **entry condition of P12**. Labels are not changed by the agent before MI-08; any change after MI-08 needs a logged decision. The user may reject this and ask to stop at P07 instead.
- Reversible: yes

### D-017 — No futures curve after 2024-04-05
- Date: 2026-11-18 · Phase: P06 · Decided by: agent
- Context: EIA stopped its NYMEX contract 1-4 series on 2024-04-05 (OQ-08). P01 assumed yfinance single contracts could continue the curve, but yfinance drops expired contracts: only still-live contracts (from Nov 2026) have history, and those were not the front months in the past.
- Decision: `wti_c1..c4`, `hh_c1..c4` end 2024-04-05; roll-yield/contango features (F6 `f6_roll_yield`) are missing after that date (missing-aware). Continuous front-month series (`CL=F`, `NG=F`) cover the whole span.
- Reversible: yes (if a free contract-level source is found)

### D-018 — India: AMFI monthly AUM and FBIL reference rate not acquired
- Date: 2026-11-18 · Phase: P05/P06 · Decided by: agent
- Decision: AMFI scheme-wise monthly AUM (JavaScript page, no stable file) and the FBIL/RBI INR reference rate are not acquired. No core feature depends on AUM; Layer 1 parity uses FRED DEXINUS / yfinance INR=X instead of the RBI rate (documented approximation).
- Reversible: yes

### D-019 — NSE gold/silver price band before Feb 2026 verified from exchange data; inferred lock class
- Date: 2026-11-19 · Phase: P08 · Decided by: agent (evidence)
- Context: The band rules were unverified (MI-09 B1), so every pre-September-2026 Indian day had `lock_class = unknown`.
- Evidence: in NSE bhavcopies, gold and silver ETF daily lows/highs equal 0.8 / 1.2 times the T-2 NAV (AMFI) within 0.2% on 47 instrument-days from Jul 2020 to Jan 2026, never on a T-1 basis. On 1 Feb 2026 silver ETFs closed exactly at 0.8 times T-1 NAV (14 locks; 5 lows on 2 Feb) while gold ETFs touched 0.8 times T-2 NAV (15).
- Decision: NSE `gold_silver` +/-20% on T-2 NAV is `verified = y` for 2020-07-01 to 2026-01-31 (source: the exchange's own prices). 2007-2020 and Feb-Sep 2026 stay unverified (MI-09 B1, B3; the Feb 2026 interim looks metal-specific). The panel adds `lock_class_inferred` (`inferred_locked` when the close sits at +/-20% of T-1 or T-2 NAV at the day's extreme) next to the specified `lock_class`; it is not used for `valid`.
- Finding: Indian international ETFs show 1,119 inferred upper-band locks (2018-2026): their premiums were capped by the +/-20% band.
- Reversible: yes

### D-020 — Known-fact check SILVERAG Oct 2025 not reproduced; accepted with evidence
- Date: 2026-11-19 · Phase: P08 · Decided by: agent (P08 T08.3 requires investigation, not tuning)
- Expected (Research Doc I4): close vs NAV at least +300 bps between 9 and 16 Oct 2025. Measured: max +200 bps (14 Oct); +151 (9 Oct), -183 (10 Oct).
- Investigation: the data are right (bhavcopy and AMFI agree with mfapi). Reported 5-10% premiums were against intraday iNAV. Several peers did exceed +300 bps against NAV on 9 Oct (Tata 1,550, Zerodha 753, HDFC 690, UTI 606, ABSL 429), but the Mirae NAV moved with the domestic market (154 to 173 over 9-14 Oct). The squeeze shows mainly in Layer 1: domestic silver spot vs import parity +443 bps (9 Oct) rising to +2,047 bps (13 Oct).
- Decision: keep definitions; record the measured value; the incident note in `reference/incidents.csv` is updated. The acceptance test asserts the measured range.
- Reversible: n/a (measurement)

### D-021 — UNG 2009 episode starts 7 Aug 2009 (AC-09.3 window not met for UNG); accepted with evidence
- Date: 2026-12-03 · Phase: P09 · Decided by: agent (P09 forbids tuning label parameters for nicer results)
- Expected: onset within ±10 trading days of the documented start (creation suspension, 7 Jul 2009).
- Measured: under the frozen definition (floor 200 bps, K = 3, s ≈ 50–57 bps, PERSIST_MIN 3) July 2009 shows only isolated crossings (13 Jul +256 bps, 15 Jul +390 bps, 29 and 31 Jul ~+205 bps, each followed by days near +100 bps). The persistent episode begins on 7 Aug 2009 (+365 bps, rising to +1,300 bps by 18 Aug), 22 trading days after 7 Jul. The data agree with the 8-K narrative: the premium built up gradually after the suspension and became persistent in August.
- Decision: keep the definitions; record the measured onset. The acceptance test checks that the UNG episode exists between 7 Jul and 28 Aug 2009. USO 2020 (onset 7 Apr 2020) and LQD 2020 (onset 9 Mar 2020) meet the ±10-day window.
- Reversible: n/a (measurement)

### D-022 — P10 feature-set deviations from the T10.2 table
- Date: 2026-12-03 · Phase: P10 · Decided by: agent (P10 T10.2 allows omissions with a logged reason)
- (1) `f6_roll_window` omitted: USCF/Teucrium roll calendars are not published as dated tables; any window would be invented. (2) `f7_flow_lastmonth_pct` and `f10_log_aum` are US-only and not core: Indian monthly AUM was not acquired (D-018), so the "same definition in both markets" condition of the core set fails. (3) `f9_india_festival_window` covers Dhanteras/Diwali only (Akshaya Tritiya dates not verified). (4) Peer features fall back to the asset class within the market when the subgroup has fewer than 2 eligible peers (P10 §9 risk handling); this lifts US peer coverage on scorable rows from 51% to ~100%. (5) AC-10.4 coverage is measured on scorable rows (gap and scale defined at τ(t); otherwise `INSUFFICIENT_DATA`, Spec §4.12) from 2010-01-01; full-panel shares are reported beside it.
- Reversible: yes

### D-023 — Point-in-time corrections found while reviewing the P10 feature code
- Date: 2026-12-03 · Phase: P10 · Decided by: agent (Spec §7 point-in-time rules)
- (1) NAV-spike days: the pricing panel marks a NAV spike using the NAV reversal on t+1 (P07), so `prem_bps`/`z` were blank on exactly those days, a one-day look-ahead. Features now recompute the gap on spike days from data of t (`features.build._pit_gap`); earlier spike flags are known by τ(t) and stay excluded from the baseline. 14 rows affected. (2) Unscheduled exchange closures: the XNYS calendar contains ad hoc closures (2004 Reagan, 2007 Ford, 2012 Sandy, 2018 Bush, 2025 Carter); `f9_days_to_holiday` and `f9_month_end_window` now see them only once announced (conservative announcement dates in `f9_calendar.ADHOC`). (3) Constraint events: a constraint ended only by its own `ended_known_at`, so constraints closed by a separate resolving event (e.g. OE-IN-2022-MIRAE-01 by -02) stayed active for years. A constraint now ends at the earlier of `ended_known_at` and the first later resolving event of the same instrument (`creation_resumed`/`registration_effective` for creation constraints and risk warnings, `subscription_resume_fof` for subscription halts); with neither, it lapses after 90 calendar days, except `industry_cap_stop`. `f3_constraint_age` counts trading days (spec), not calendar days. (4) `f1_rt_dd_count20` reads ABS_FLOOR_BPS and K_MULT from settings instead of hard-coded values.
- Reversible: yes

### D-024 — Analogue anchors refined to the data-detected onsets (P09 T09.5)
- Date: 2026-12-03 · Phase: P09 · Decided by: agent (T09.5 instruction; logged change to `reference/incidents.csv`)
- `analogue_anchor_date` = onset − 1 trading day of the earliest linked episode, for the 12 incidents with a linked episode. Previous values (approximate onset − 1 calendar day): INC-US-2008-BOND 2008-09-30 → 2008-09-17; INC-US-2009-UNG 2009-07-06 → 2009-08-06; INC-US-2013-TAPER 2013-06-18 → 2013-06-19; INC-US-2020-BOND 2020-03-08 → 2020-03-06; INC-US-2020-USO 2020-04-20 → 2020-04-06; INC-IN-2013-GOLD 2013-07-21 → 2013-08-21; INC-IN-2020-COVID 2020-03-08 → 2020-02-27; INC-IN-2022-INTL 2022-02-01 → 2022-03-11; INC-IN-2024-INTL 2024-03-31 → 2024-03-27; INC-IN-2025-SILVER 2025-10-08 → 2025-10-03; INC-IN-2026-CRASH 2026-01-31 → 2026-01-16; INC-IN-2026-INTL 2025-10-31 → 2026-04-15.
- Three shifts exceed 20 trading days (UNG 2009, IN 2013 gold, IN 2026 international: the last is open-ended, so any later episode links). They are flagged in the label card for the user's catalogue review (MI-08). Mechanism labels are untouched (D-016).
- Reversible: yes

### D-025 — Curated rebuild made safe and day-independent
- Date: 2026-12-03 · Phase: P09 (maintenance of P02/P07 code) · Decided by: agent
- Context: the rebuild-determinism test deleted `data/curated/` and then failed, because the calendar end date was "today + 30 days" and the XSHG calendar in `exchange_calendars` only covers to 2026-12-31. The store was rebuilt from staged data; `DATA_CUTOFF` is unchanged (2026-11-16) and the rebuilt pricing panel is identical to the P08 panel (`assert_frame_equal`).
- Decision: calendars end at DATA_CUTOFF + 30 days (today + 30 only before the cutoff is frozen), clipped to each library calendar's recorded range; `esw rebuild` moves the old store aside and restores it if the build fails.
- Reversible: yes

### D-026 — P11 harness choices: alert budget counted in alert days; best-baseline tie-break; development end purge
- Date: 2026-12-03 · Phase: P11 · Decided by: agent (operationalising Spec §4.13 at the freeze; values unchanged; for the user's review at MI-11)
- (1) Alert budget: System Specification §4.13 says "≤ 1 HIGH alert per eligible ETF-quarter" (the settings comment said "alert chains"). Counted in chains, a constant always-on alert is a single chain and passes the budget: in the first development run, climatology (B0) switched a whole asset class on permanently and "won" event recall. The budget is therefore counted in **alert days** (scored days at or above the threshold) per eligible instrument-quarter (HIGH, ≤ 1.0) and instrument-month (WATCH, ≤ 1.0). Alert chains remain the unit for false-alert rates and alerts per week (P11 T11.3). (2) "Best baseline" for event recall: highest recall at the HIGH budget; ties broken by fewer false alert chains per instrument-quarter, then by PR-AUC (B1, B2 and B3 each warn 5 of 19 development onsets; B3 has the fewest false chains). (3) Development rows whose label window reaches past DEV_END are dropped, so no development label depends on lockbox data; P11/P12 datasets refuse lockbox or Indian rows unless built with `frozen=True`.
- Reversible: until MI-11 (a change re-hashes Part A)

### D-P11-PREREG-A — Pre-registration Part A frozen
- Date: 2026-12-03 · Phase: P11 · Decided by: agent (P11 T11.8); user sign-off at MI-11
- File: `config/pre_registration.md` (Part A complete, Part B and appendix empty), written by `esw prereg --baseline-run 20261203-103713_baselines_dev`; stored without end-of-line conversion (`.gitattributes`).
- SHA-256: b9930d16fbd196a23cd53243ae608fe9b9032e57d9e2ba26c6433c979dd952a7
- Best baselines (development OOF): PR-AUC B2; Brier B3; log loss B3; event recall at the HIGH budget B3 (D-026 tie-break).
- Pending inputs that would re-hash Part A before MI-11 (each with a logged decision): MI-10 (alert budgets; defaults kept, stated as assumptions); OQ-26 (premium-cost-avoided reference day); I-007 (power).
- Reversible: until MI-11

---

## Revised direction after the Mirae Asset review (17 Dec 2026)

Context for D-027 to D-034: on 16 Dec 2026 the project was presented to Mirae Asset (Head of ETF Products, Quant Analyst, Head of ETF Sales). Their feedback is summarised in [`docs/stakeholder/Meeting_2026-12-16_Summary.md`](../docs/stakeholder/Meeting_2026-12-16_Summary.md) and turned into requirements in [`docs/stakeholder/Requirements_Traceability.md`](../docs/stakeholder/Requirements_Traceability.md). The user chose among options the agent put to them; their choices are recorded as given.

### D-027 — Commodity-first scope
- Date: 2026-12-17 · Phase: between P11 and P12 · Decided by: user
- User's choice: "Commodity-first (Recommended)": "Core = US commodity ETFs (gold, silver, oil, gas, broad) + all Indian gold/silver ETFs. Bond, international and control ETFs stay only as contrast/control for the breakdown-warning module. Indian international ETFs (incl. Mirae FANG+) become a deterministic premium monitor, not a model target. We also test the Head of ETF Products' 'where it works' claim empirically."
- Why: the Head of ETF Products argued that premiums in commodity ETFs (US and Indian gold/silver) are driven by supply and demand, while Indian equity ETF premiums are steered by market-maker funding (meeting items S2–S4, S9, S10).
- Consequences: universe tiers in System Specification v2.0 §5; new phases P12–P22; the "where it works" hypothesis (H-WHERE) is pre-registered so the claim is tested, not assumed.
- Reversible: yes (D-034)

### D-028 — India development/lockbox split
- Date: 2026-12-17 · Decided by: user (touches the lockbox)
- User's choice: "India lockbox from 2024 (Recommended)": "India development data = 2007–2023 (includes silver ETFs 2022–23, the 2013 gold episode, Mar 2020). India lockbox = 2024-01-01 → cutoff (Apr 2024 overseas stop, Oct 2025 silver, Feb 2026 crash, Apr 2026 NAV-basis change). US lockbox (2020+) unchanged. Needs your sign-off as it touches the lockbox."
- Decision: `INDIA_DEV_END = 2023-12-31`, `INDIA_LOCKBOX_START = 2024-01-01`. Indian rows dated ≤ 2023-12-31 may be used for modelling choices (they are no longer part of the lockbox). Indian rows from 2024-01-01 and US rows from 2020-01-01 stay locked until MI-11.
- Why: Indian gold/silver ETFs became a primary target; models built for them need Indian development data.
- Consequences: System Specification v2.0 §4.22; the dataset guard (`LockboxError`) is extended in P16; prior exposure to Indian 2024+ data is disclosed (D-033).

### D-029 — Explicit trading signals allowed (internal use)
- Date: 2026-12-17 · Decided by: user
- User's choice: "Explicit trading signals": "Directional signals (e.g., 'premium unsustainable: hedge/sell') for internal use, with backtested P&L. Requires relaxing the current no-advice language rule in CLAUDE.md."
- Decision: outputs may carry directional signal states (System Specification v2.0 §4.21), each shown with its backtested, cost-adjusted record. Still banned in every output: "guaranteed", "risk-free", "assured", "sure profit" and return promises. Every output carries "Model estimate for internal research. Not investment advice." Any client-facing use needs Mirae compliance review (SEBI research-analyst and investment-adviser rules; MF advertising code). Replaces the CLAUDE.md rule "no buy/sell/recommend wording".
- Reversible: yes

### D-030 — Interpretable scorecard as the primary model; gradient boosting as challenger
- Date: 2026-12-17 · Decided by: user
- User's choice: "Scorecard primary, GBM challenger (Recommended)": "Interpretable logistic/points scorecard as the headline model, LightGBM as a pre-registered challenger, both reported; a feature-evidence report (per-feature predictive power with confidence ranges). The GBM is adopted only if it clearly beats the scorecard."
- Consequences: System Specification v2.0 §8; P17. Qualified by D-034.

### D-031 — Supersede pre-registration Part A v1 and the old P12–P17 phase plan
- Date: 2026-12-17 · Decided by: agent (follows D-027–D-030)
- Context: Part A (hash `b9930d16fbd196a23cd53243ae608fe9b9032e57d9e2ba26c6433c979dd952a7`, D-P11-PREREG-A) was never signed (MI-11), so it may be replaced. Its target, universe and hypotheses no longer match the project.
- Decision: Part A v1 is superseded. It stays in git history and is archived as `config/archive/pre_registration_v1_partA.md` when P16 writes Part A v2 (new decision ID `D-P16-PREREG-A`). The old phase documents P12–P17 are moved to `archive/v2_breakdown_only_phases/`; new phase documents P12–P22 replace them. P00–P11 stay VERIFIED; their outputs are reused.
- Reversible: n/a

### D-032 — MI-10 satisfied by the 16 Dec 2026 meeting
- Date: 2026-12-17 · Decided by: agent (MI-10 guide: a stakeholder conversation with the Mirae ETF team)
- Decision: MI-10 is DONE. Lead time and alert budgets were not discussed, so the defaults (≤ 1 HIGH alert day per eligible ETF-quarter, ≤ 1 WATCH+ per ETF-month) stay documented assumptions. Open stakeholder questions (feasible trades, costs, signal wording, alert budgets, internal data) move to the new MI-14.

### D-033 — Disclosure of Indian 2024+ data already examined
- Date: 2026-12-17 · Decided by: agent (honest-reporting rule)
- Context: before D-028 all Indian data were locked, yet some Indian 2024+ values were examined as measurement checks, never for modelling choices: P08 known facts (SILVERAG 9–16 Oct 2025 maximum +200 bps; MAFANG April 2026 median +1,815 bps), the NAV-basis break report (Apr 2025–Nov 2026), P08 lock-class findings (1 Feb 2026), and P09 label counts and the top-20 episode table (incl. Indian international ETFs 2024–2026 and silver ETFs Jan–Feb 2026).
- Decision: Part A v2 includes a contamination statement listing these exposures. Any India-lockbox result that could plausibly have been shaped by them (e.g. the Oct 2025 silver replay) is reported as descriptive, not as confirmatory evidence. Recorded as I-010.
- Addendum 2026-12-18: while checking AMFI file formats and code continuity (D-037), a few 2024+ NAV values were printed (latest NAV per current code; Gold BeES on 2025-08-25 and 2026-11-16). Used only to check parsing; no modelling choice.
- Addendum 2026-12-22 (P12): SIVR premium values of 2025-26 (D-041); for spreads only, Dec 2026 one-minute bars and the Dec 2026 NSE cost file (spread levels, no prices or premiums analysed; the low-cost case uses them); a few 2024-26 MCX rows and match rates between sources while checking file formats (D-046). No modelling choice.

### D-034 — Standing directive: results over the plan
- Date: 2026-12-17 · Decided by: user
- User's words: "Just because the planning docs specify a particular path to be followed dont necessarily constrain yourself to that. If after implementing something you have suitable reason to believe that a different implementation or architecture or model (for instance logistic regression, just becasue navjeet mentioned it as an example, that doesn't mean you need to constrain yourself to that. If you have reason to believe that you can get better results by something else, justify your reasoning, make a plan, ask for approval & explain why, and if given the go ahead you have full creative freedom to do so) then do not exclude it. I know certain decisions were taken by the user, but if it turns out that they arent providing the best possible result, you're allowed to propose changes or pivots. The biggest end goal is to 1. Build something that can in the end help in making money and 2. Have an actual impact. Whatever may be the cost or the time required. We need results. Thats what matters. There is no time constraint for this project."
- Decision: the planning documents (including D-027–D-030) set the starting path, not a ceiling. When evidence suggests a better implementation, architecture, model, target or direction, the agent writes a short justified proposal (evidence, expected gain, what changes, effect on the pre-registration), asks for approval, and after approval proceeds with full freedom. Integrity rules still hold: proposals that touch the lockbox or the pre-registration are made before the affected held-out data are opened, and every change is logged.
- Consequences: CLAUDE.md "Guiding principles"; process document §5; each phase walkthrough has a "Better alternatives considered" section.


### D-035 - MI-08 catalogue review and MI-09 P02 fact verification
- Date: 2026-12-17 | Phase: MI-08 / MI-09 | Decided by: user (delegated completion request; review performed by agent)
- MI-08: set `INC-US-2022-RUSSIA` primary family to STL (stale/unavailable underlying NAV is primary; creation suspension contributes) and `INC-IN-2020-COVID` to MKT (market-wide stress is primary; liquidity drain contributes). Retain the three data-onset analogue anchors flagged in D-024; they describe linked measured episodes and do not replace approximate documented incident dates. Existing rows cover EFP, USO, India 2013 gold, India 2025 silver, and 2026 metals incidents. Reclassify EFP from near-miss to incident for the v2 basis catalogue. Add `INC-US-2020-WTI-NEGATIVE` (20-28 Apr 2020, BAS, not a near-miss) alongside the overlapping USO creation incident; the row cites EIA and CFTC records. Other reviewed examples retain UND for domestic physical scarcity and MKT for the metals crash; MAC/POS require case-specific evidence.
- MI-09: confirm D2-D4, D6, D7, B3 and B4 against government/exchange records; correct D7 to distinguish Notification 15/2026-Customs (BCD) from 16/2026-Customs (AIDC). D1, D5, B1 historical coverage, and B2 remain unverified and excluded from dependent calculations. P02 verification record: `reports/data/MI09_verification.md`.
- Cost C-items are deferred to P12/P16 because the cost schedule and flagged-item list do not yet exist.
- Reversible: yes, through a logged decision

### D-036 — MI-08 and MI-09 follow-up: review provenance, incident layers, negative-WTI row, education cess, data rebuild
- Date: 2026-12-17 · Phase: MI-08 / MI-09 (before P12) · Decided by: agent, under the user's delegation ("I'll be leaving this to your judgement"; near-miss fix "I'll go with what you've recommended"; stale tables and the WTI row left to the agent)
- **Review provenance.** The MI-08 review recorded in D-035 was carried out by another AI assistant (GPT-6 Luna) at the user's request, not by the user; the user delegated the judgement because the labels need domain expertise. Claude re-checked every call on 17 Dec 2026 and agrees with all of them (Russia → STL; India COVID → MKT; EFP and negative WTI → BAS; the three data-onset anchors kept). `review_status` is now `ai_reviewed_user_delegated` for all 25 rows (not `user_approved`), `reviewed_by` says who reviewed. Consequence: the catalogue's mechanism labels are AI-labelled and AI-reviewed, so H-EXPL (tag agreement) is weaker evidence than a human-reviewed benchmark; Part A v2 (P16) states this next to the contamination statement (D-033).
- **Near-miss meaning and incident layer.** `near_miss` keeps its original meaning: y = no persistent ETF price–NAV dislocation followed. A new column `incident_layer` (ETF, BASIS, LAYER1, UNDERLYING; several allowed) records where in the price chain the incident sits. So the March 2020 COMEX–London gap is a BASIS incident that was an ETF near-miss (`near_miss` back to y, as measured in P09), and Oct 2025 London silver is an UNDERLYING incident that was an ETF near-miss. Validator updated (`esw.reference.catalogue`).
- **Negative-WTI row.** `INC-US-2020-WTI-NEGATIVE` now lists US:USO, US:USL and US:DBO (the WTI futures funds; USL had an unlinked +734 bps premium episode on 15–27 Apr 2020) and mechanisms M4;M8 (the Cushing delivery-point price broke away from global oil under storage limits, amid market-wide stress). Its analogue anchor is set by the P09 linking rule on the next label build. The unlinked March 2020 oil-fund episodes (USL, UGA, DBO) remain candidates for P14 T14.7.
- **Import duty, MI-09 D5 and education cess.** The 10% rate from 13 Aug 2013 is confirmed (PIB, Notification 41/2013-Customs). A Lok Sabha answer states that the 3% education cess applies to these customs duties; the cess on imports was abolished from 2 Feb 2018. The duty table therefore applies the 3% cess (of the duty) from 17 Jan 2012 to 1 Feb 2018 (gold 2% → 2.06%, … 10% → 10.30%; silver 6% → 6.18%, 10% → 10.30%), splits the 2013–2019 rows at 2 Feb 2018 (10% thereafter, Social Welfare Surcharge taken as exempt, consistent with the 2019 row), and marks them verified. This amends the D-013 rule: a row may be `verified = y` when the base rate is confirmed from a primary source and the surcharge treatment is a documented assumption worth at most 1 percentage point. Effect: Layer 1 now exists for Indian gold/silver from 2012 to date, including the 2013 domestic-premium episode. Pre-17 Jan 2012 specific duties (D1) stay unverified; P13 may add support for per-unit duties.
- **Data rebuild.** The curated store, pricing panel, labels (incl. the 27 variants) and features were rebuilt from the updated reference tables so that downstream data match them (results in the progress log, 17 Dec 2026).
- Reversible: yes, through a logged decision

### D-037 — Join predecessor AMFI scheme codes (GOLDBEES, IDBI/LIC gold, BeES controls); AMFI daily NAV report as a pre-2010 source
- Date: 2026-12-18 · Phase: P05 data improvement (I-003; before P12) · Decided by: agent, at the user's request to find the missing GOLDBEES NAV history
- **Finding.** Schemes that changed AMC kept their NSE symbol (and, from 2011, their ISIN) but got a new AMFI scheme code, so the project held NAV only under the current codes. AMFI's own daily NAV history report (`portal.amfiindia.com/DownloadNAVHistoryReport_Po.aspx?frmdt=<date>`, all schemes for one date) carries the old codes. All 7,558 daily files from 2006-04-01 to 2026-12-16 were read from an unmodified public mirror (`github.com/captn3m0/historical-mf-data`) in the cloud session, because AMFI and mfapi are not reachable from there.
- **Decision.** New reference table `reference/amfi_code_history.csv` (17 rows; each code with its dates, the scheme name and ISIN at the source, and the link evidence). GOLDBEES = 105085 (Benchmark, 2007-03-16 → 2011-08-18) → 115744 (Goldman Sachs, ISIN INF732E01102, 2011-08-22 → 2016-11-03) → 140088. LICMFGOLD = 115939 (IDBI Gold ETF, 2011-11-16 → 2023-07-28) → 151961. NIFTYBEES, BANKBEES, JUNIORBEES and HNGSNGBEES follow the same Benchmark → Goldman Sachs → Nippon chain. Links are accepted when the ISIN matches `symbol_history` and the NAV return across the hand-over matches peer funds; the four Benchmark → Goldman Sachs links of the equity/Hang Seng BeES have no ISIN and no peer check here, so they are `verified = n` until a premium-continuity check against NSE prices on the laptop.
- **Not a predecessor.** R*Shares Gold ETF (107015), which merged into Gold BeES in Nov 2016, is a separate instrument (already `include = false`): its NAV return into 140088 is +2.36% against −0.39% for peers, while the Goldman Sachs code gives −0.41%.
- **Known feature of the data.** Gold BeES's official NAV steps down by about 43 bps against other gold ETFs on 22 Aug 2011, the first day under Goldman Sachs, and stays there (UTI Gold ETF gap +2 bps before, −40 to −47 bps for the next 16 months). It is a property of the published NAV (probably a valuation change at the transfer), not a joining error. Its premium therefore shifts by about +0.4% that day, well below the 200 bps dislocation floor.
- **Pipeline.** `esw ingest-in-nav-history` fetches the old codes through the existing AMFI API (2010+, with upload times) and mfapi adapters, fetches AMFI daily reports for weekdays before 2010 (`in_amfi_report`; `--mirror` uses the GitHub mirror of the same files), and re-stages Indian NAV with every code clipped to its own dates. Curation uses the daily-report rows only where the AMFI API and mfapi have none; `known_at` = t 23:59 IST (Spec §7 fallback, no upload time in the report). `inception_date` (first-NAV proxy) of the six instruments and the `nav_clock` start of GOLDBEES, LICMFGOLD and HNGSNGBEES are moved to the first NAV date. Instruments without a history row are unaffected.
- **Effect (from the mirror; confirmed on the laptop after the rebuild).** NAV-days added inside the India development period (≤ 2023): GOLDBEES 2,367 (2007–2016, incl. the 2013 domestic-premium episode), IDBI/LIC gold 2,829 (2011–2023), NIFTYBEES/BANKBEES/JUNIORBEES 2,418 each, HNGSNGBEES 1,636. Indian gold ETFs gain about 15% more development NAV-days (34,098 → about 39,300); 2013 goes from 9 to 11 gold funds, including the largest.
- **Held-out data.** Only rows ≤ 2023 are added. Checking file formats and code continuity printed a few 2024+ NAV values (the latest NAV of each current code; two Gold BeES rows of 2025-08-25 and 2026-11-16). They were used only to check that the files parse, not for any modelling choice (added to the D-033 disclosure).
- Reversible: yes (remove the history rows; the current codes are untouched)

### D-038 — MCX futures come only from official browser exports
- Date: 2026-12-22 · Phase: P12 · Decided by: agent
- mcxindia.com answers 403 (access control) to scripts, also with browser headers. NSE has no public commodity bhavcopy at the addresses tried. A public GitHub copy of MCX gold contracts was found and previewed in a temporary folder, but it was collected by getting past that access control, so it is not used: the temporary copy was deleted and nothing derived from it is in the repository.
- Consequence: MI-13 requested (gold and silver). The MCX basis module and the futures hedge leg wait for it. The gap waterfall without the futures link, Layer 1, premium reversion, ETF-to-ETF switching and all US work do not.
- Reversible: yes

### D-039 — Rule-based score (B-RULE) written before outcomes
- Date: 2026-12-22 · Phase: P12 (P16 T16.4 brought forward) · Decided by: agent; user approval with Part A v2
- `config/b_rule_annex.md`, SHA-256 (LF line endings) `9dc7cc091f1cc71d8f50c9930f79fc39c3ca0618446710cf70bc6827e661ee63`. Written before any v2 outcome was computed.
- Reversible: until outcomes are examined

### D-040 — Trade-definition fixes proposed for Part A v2 (not yet adopted)
- Date: 2026-12-22 · Phase: P12 (P14/P16 code written early) · Proposed by: agent · **Needs user approval with Part A v2**
- Found while building `esw.trading` and `esw.labels.reversion` (synthetic tests only). The code supports both the spec and the proposal; the spec stays the default until approved.
- (1) Exit one close after the target is seen (`exit_exec_lag = 1`). The spec sells at the same close, but that day's NAV is published only that night. (2) Judge trades by P&L, not by `rev_h`: a gap that closes on day t+1 cannot be traded by someone who enters at that close. (3) Trade only when the premium's sign agrees with the signal and `dir_conflict` is false. (4) Purge and embargo must cover ENTRY_LAG + HOLD_MAX in the 10- and 20-day sensitivities (11 and 21 days against EMBARGO 10). (5) Basis targets are null across a contract roll. (6) The cost-schedule key includes `side`. (7) A fund holder who switches pays one sale and one purchase, not a round trip on both funds: report this holder view beside the round-trip trade.
- To check before the FoF route is used: whether Indian funds of funds value their ETF units at market price (then the premium is not avoided).

### D-041 — US commodity universe and silver spot after P12
- Date: 2026-12-22 · Phase: P12 (T12.6, OQ-35) · Decided by: agent
- CORN, WEAT and SOYB are included: Teucrium publishes daily NAV and price since launch, and its price equals Tiingo's close on at least 99.9% of days. Three wrong Tiingo bars for CORN (2014-01-10, 2014-05-19, 2014-09-05) are replaced through `reference/px_corrections.csv`.
- SIVR stays excluded: its NAV can only be rebuilt from a public index and SEC filings (within 7 bps at quarter-ends to 2021), so it is a model, not an issuer NAV. PPLT and PALL stay excluded: no daily NAV history is published.
- US silver spot = SLV NAV / ounces per share, with ounces fitted to 10-K figures up to 2019 (error at most 3.4 bps, also after 2019). It is set at London noon, so a single day's gap to COMEX is mostly clock noise (median absolute 80 bps).
- Held-out data: while probing, the agent saw some 2025-26 SIVR premium values and compared the SIVR index with filings after 2019 to find where it breaks. Only the SIVR cut-off date rests on that; SIVR is not modelled. Added to the D-033 disclosure.
- Reversible: yes

### D-042 — GitHub copy of MCX gold futures approved (amends D-038)
- Date: 2026-12-22 · Phase: P12 · Decided by: user: "there was no need to delete the github mcx gold prices that you found. That is a completely acceptable way to collect data and is actively encouraged. Manual downloading can also be done to verify and cross check."
- Data collected and published by others may be used, with its origin recorded, and is checked against official exports where possible. The agent still does not work around MCX's own block.
- Check: the user's official MCX report for 2023 (lots and value per day). On all 256 days the copy's GOLD lots never exceed the official total and equal it exactly on 99 days (median ratio 0.999; the rest is far-dated contracts the copy leaves out). The official average traded price lies inside the copy's daily range on 99.6% of days.
- Coverage: 81 GOLD (1 kg) contracts, 2013-07-11 to 2026-11-24. Before 2024 most contracts start about three months before expiry, so the near contract is complete and the next one is partial. Silver is still missing (MI-13).

### D-043 — P12 stays open until silver futures are in; no data requests to Mirae yet
- Date: 2026-12-22 · Phase: P12 · Decided by: user: "don't close P12 without the silver data and any more that you may need ... there's no time constraint ... I can't ask mirae for data right now ... Until then you gotta use the publicly available data"
- Clarified by the user the same day: "public data only ... was not a hard constraint. Any data that you're able to retrieve by yourself and via certain downloading by me is allowed. I just meant I can't ask mirae for it right now." Sources that need a login or a browser are written up as manual actions for the user; the agent does not get around a site's block.
- P12 closes only with MCX silver futures loaded (public copy or browser export). MI-14 is deferred until after the second Mirae presentation; Part A v2 (P16) states trade, cost and alert assumptions as assumptions. ETF spreads are estimated from the best evidence obtainable without Mirae (I-011).

### D-044 — Three closed Indian gold ETFs added
- Date: 2026-12-22 · Phase: P12 · Decided by: agent, under the user's instruction to get any further data the project needs (D-043); proposed on 2026-12-18 in `reports/data/goldbees_nav_history.md`
- R*Shares Gold (RELGOLD, 2007-2016), MOSt Shares Gold (MGOLD, 2012-2015) and Canara Robeco Gold (CRMFGETF, 2012-2019) join the India gold group with NAV from AMFI codes 107015, 117141 and 117076 and prices from NSE bhavcopies. Each ends on its last trading day.
- Why: leaving out closed funds biases results toward survivors, and it adds development data. Only rows up to 2019 are added, so no held-out data are touched. No result was used to choose the funds.
- The missing NAV days of the IDBI gold ETF (Mar to Jun 2018, about 80) are filled from AMFI daily reports.
- Reversible: yes (`include = false`)

### D-045 — Frozen MCX spot prices are treated as missing
- Date: 2026-12-22 · Phase: P12 (amends the `D(t)` rule of System Specification §4.4) · Decided by: agent
- Found while checking IBJA street prices: MCX repeats its last polled price when it cannot poll. In the development period 185 gold days and 214 silver days equal the previous day to the rupee, mostly 17 to 30 Mar 2012 and 10 Mar to 12 Apr 2016 (jewellers' strikes), 23 Mar to 2 Jun 2020 (48 days) and 23 Apr to 21 May 2021 (lockdowns), and holidays.
- Rule: a domestic spot equal to the previous day's is missing (`lp_null_reason = stale_domestic_spot`). It uses earlier days only, so it is point in time. Layer 1, basis and waterfall change on those days; premiums, labels and the P12 trade studies do not use the spot.
- To consider in P13: use the IBJA street price on such days where it exists. IBJA silver sits 1.6 to 2.2% above MCX in 2014-2016 and 0.1 to 0.3% from 2018, so it needs a level adjustment.
- IBJA data: 2014 to 2019 nearly complete, 2020 to early 2025 patchy. Six source typos are corrected or removed in `reference/street_corrections.csv`. IBJA asks users of its rates for valuation or products to subscribe: internal research only; Mirae would need its own licence.

### D-046 — MCX futures from Samco's open bhavcopy archive; silver complete
- Date: 2026-12-22 · Phase: P12 (T12.2, OQ-27) · Decided by: agent (sources allowed by the user, D-042, D-043)
- The broker Samco republishes the exchange's daily MCX bhavcopy through an open download form (no login, no block): every commodity and expiry, 2015-05-01 to 2026-12-21, 2,921 distinct trading days. It is now the main MCX source. The GitHub gold copy fills 2013-07 to 2015-04 and missing days; a Kaggle copy of Investing.com's near-contract silver series fills silver from 2014-01 to 2015-04 and missing days (near contract only, no open interest, no expiry days).
- Checks (development period): the user's official 2023 MCX export equals Samco's volumes on all 254 shared days for GOLD, GOLDM, GOLDGUINEA and GOLDPETAL; against the GitHub copy (3,407 rows) volume and open interest are identical and 99.0% of closes are equal; near silver is within 3% of MCX spot on 93% of days (the rest mostly while the spot was frozen, D-045).
- Known limits: closes on days without trades can differ from MCX's current values by tens of bps, mostly from late 2023; the expiry-day close can differ too. Basis work should use traded contracts and skip expiry day.
- `reference/mcx_printed_expiries.csv` holds the 148 expiry dates the exchange printed; the expiry calendar uses them (the rule was right for all but 3 of 140).
- MI-13 is closed: no manual download is needed.

### D-047 — P13 measurement fixes: spot at the ETF close, street price for gaps, per-unit duty, COMEX basis, IAU clock
- Date: 2026-12-22 · Phase: P13 (amends System Specification §4.4 and §4.16) · Decided by: agent. Measurement only: no target, parameter or trade rule changes. All checks on development data.
- (1) **Indian spot price.** MCX polls about 13:00 and 17:00; the rule "last poll before 15:30" gave the 13:00 price. The day's price is now interpolated between the polls around 15:15, the middle of the half hour that makes the ETF close. Noise of ETF against spot falls 22% (gold) and 40% (silver), future against spot 8 to 11%; spot against import cost changes by 4% or less. The late poll is known the same evening. A poll that repeats the previous one is not used (refines D-045).
- (2) **Street price for gaps.** On days when MCX is frozen or missing, the IBJA afternoon rate stands in, moved to MCX's level by the median ratio of the last 60 common days. Error on days with both: typically 11 bps (gold) and 24 bps (silver). Column `spot_source` marks these days.
- (3) **Import duty 2007 to Jan 2012.** The per-unit duties are confirmed in the Finance Ministry's explanatory notes of 2009 and 2010 (gold Rs 100, 200, 300 per 10 g; silver Rs 500, 1,000, 1,500 per kg; changes on 7 Jul 2009 and 27 Feb 2010). New column `specific_inr` (3% cess included). Layer 1 and the waterfall now start in 2007 instead of 2012. MI-09 D1 is resolved.
- (4) **COMEX basis.** Front month only, so no term slope; `backw` uses a 5-day median because London and New York prices are hours apart. The India-only part of the basis (`gap_in_us_bps`) is the difference of the 5-day mispricings in bps of price; the yearly rate of §4.16 explodes when the COMEX contract is days from expiry.
- (5) Futures prices of days without trades are not used in the basis.
- (6) **IAU NAV clock:** COMEX settlement until Nov 2010, London afternoon price from Dec 2010, measured from prices.
- (7) `lp_null_reason` `duty_not_ad_valorem` is now `duty_unknown`; a missing spot no longer hides the import cost in the waterfall.
- Reversible: yes

### D-048 — How the P14 trade outcomes and targets are built
- Date: 2026-12-22 · Phase: P14 · Decided by: agent. Nothing frozen changes; the points of D-040 still wait for the user's approval with Part A v2.
- (1) **Order sizes.** India: Rs 1 lakh and Rs 10 lakh, the sizes for which cost evidence exists, instead of the Rs 1 crore of §4.19.1, which most funds do not trade in a day.
- (2) **Both exit rules** are stored for every trade: the Spec's (sell at the close at which the target is seen) and the D-040 proposal (one close later). Reports use the later, realistic one.
- (3) **US trades** are hedged with the fund's own basket (its NAV) and charged the lowest plausible cost, because single US contracts are not in our data. US results are therefore upper bounds.
- (4) **T-BUYER** covers waiting. The fund-of-funds route needs fund-of-funds NAVs, which we do not hold; the futures route is covered by the owner's study in (6).
- (5) **Basis targets** are never measured across a contract change (D-040 item 5).
- (6) **Added: the owner's version of T-CARRY** (`esw.trading.carry`): own the metal through the ETF, or through the near future with the cash in T-bills, whichever is cheaper at each contract change. The rule compares two numbers known the day before and has nothing fitted.
- (7) **Trade outcomes are built for the development period only.** P19 builds the held-out years with the frozen flag. Target tables cover all dates; reports show only counts for held-out ones.
- (8) **Catalogue (T14.7):** two incidents added (SLV in May 2011; Indian gold ETFs below NAV in 2015-2016) and three closed funds added to the 2013 gold incident. The oil-fund premiums of March 2020 are left for P19: describing them now would mean looking at held-out premiums.
- Reversible: yes

### D-049 — P15 features: additions, omissions, definitions
- Date: 2026-12-22 · Phase: P15 · Decided by: agent
- Added beyond the plan: `f1_local_gap_bps` (ETF price against Indian metal, from the P13 finding), `f7_prem_peer_bps`, `f11_curve_carry` (term slope minus T-bill; no clock noise), `f11_mispr_med5`, and five calendar features.
- Not added: `f6_wf_parity_to_spot` (identical to `f6_lp_med5`).
- US rates in the basis table are now the last value published before the decision time (they were one day early). The basis and Layer-1 tables carry `known_at`, and features join them by it.
- The flow signal leaves out each fund's first year (launch growth).
- Festival and Budget dates come from `reference/calendar_events_in.csv`, checked in two sources each; the wedding season is an approximate almanac rule (OQ-38 closed). Sources: `reports/data/india_calendar_sources.md`.
- The four slow peer features now take seconds instead of minutes, with identical results; a full feature build takes under a minute per market.
- Reversible: yes

### D-050 — Basis gate of P14 fails per market: pool by exchange (APPROVED)
- Date: 2026-12-22 · Phase: P14 (T14.5) · Proposed by: agent · **Decided by: user**, same day: "as far as D-50 goes yeah that seems like a good idea to group them. go ahead with it."
- The gate asks for 200 unusual days in the futures mispricing per market in the development period. Found: MCX gold 102, MCX silver 131, COMEX gold 181, COMEX silver 149, WTI 158, natural gas 130.
- Options, judged on counts only: (a) **pool by exchange**: MCX 233, COMEX 330, NYMEX 288, all pass, definition unchanged; (b) lower the threshold from 2.0 to 1.5 units, more days but weaker signals; (c) drop the basis forecast.
- Decision: (a). MCX 233, COMEX 330 and NYMEX 288 days pass; definitions and targets are unchanged, and P17 fits one futures-mispricing model per exchange. Treat it as a side result. One-day mispricing is mostly noise from prices taken hours apart: 93 to 99% of MCX and COMEX cases close within 3 days, and trading them earned 2 bps (gold) before costs of 44. The useful basis result is the slow one: the futures curve against the T-bill yield (`esw.trading.carry`).
- Reversible: yes, before the P16 freeze

### D-051 — Indian spot in the live store fills itself from IBJA; no script on mcxindia.com
- Date: 2026-12-22 · Phase: P13 (live log) · Decided by: agent, after the user asked for an automatic fetch, for example with Playwright
- mcxindia.com refuses every script, also on its robots and terms pages (HTTP 403). A browser robot would work only by passing as a person, so it was not built or tried. D-038 stands. The user finds a browser visit acceptable, since the data are public, and agreed to go with the other source if it does the job.
- Instead `esw monitors` reads ibjarates.com, which is open to scripts: the page and its 30-day sheet, two requests with our own user agent. They cover about four months, so missed weeks are filled later.
- The midday and afternoon rates are blended to 15:15 by the clock (weight 0.65 on the afternoon) and moved to MCX's level. Typical error on 2014 to 2023: 7 bps gold, 16 bps silver (afternoon rate alone: 10 and 22). Simulated on 17 Nov to 22 Dec 2026 without the user's export: 16 and 20 bps, worst day 100 and 120; the old NAV estimate had 21 and 38, worst 149 and 196. NAVs remain the fallback for days without an IBJA rate.
- A manual MCX export still takes precedence where present. The frozen store is unchanged: it uses the afternoon rate (D-047). Taking over the blend there could be done with the next planned rebuild.
- IBJA asks users of its rates for valuation or products to subscribe: internal research only (D-045).
- Reversible: yes

### D-052 — Main tests, trade definition and simple methods for Part A v2 (APPROVED)
- Date: 2026-12-22 · Phase: P16 · Proposed by: agent · **Decided by: user** in the project chat, before the freeze
- **D-039 approved:** the points score stays exactly as written.
- **D-040 approved:** all seven fixes to the trade rules (settings `EXIT_EXEC_LAG: 1`).
- **Three main tests approved:** H-CARRY (gold through the MCX future with T-bills costs less than a gold ETF), H-TRADE (signals for Indian gold and silver ETFs against the future earn money after costs, Rs 1 lakh, up to 20 days, `HOLD_MAIN: 20`), H-REV (the model tells which gaps close better than the best simple method). Other tests support or limit these.
- **H-WHERE** uses ROC-AUC, which does not depend on how often gaps close. **H-BASIS** covers MCX and COMEX, one day ahead. Oil and gas are dropped as forecasts: their spot prices are published about ten days late.
- **Holding time, asked twice.** The first question said that every simple rule lost or barely broke even at 1 to 5 days. That was wrong: the cost-aware rule (B-EDGE) earned +49 bps on 63 trades at 5 days and +31 bps on 152 trades at 10 days, against +19 bps on 193 trades at 20 days. The question was corrected and asked again with these figures; the user chose 20 days. 5 and 10 days are reported beside it.
- Two simple trade rules added as marks to beat: B-BIG (gaps of 200 bps or more) and B-EDGE (expected gain from the size of the gap against the cost known on the signal day).
- H-CARRY is measured by the holding cost at each contract change, because it is the quietest honest measure: it confirms a true 2% a year in about 57 of 100 cases, against 32 for the ETF price. The gain against the traded price of GOLDBEES must be positive too.
- **Later the same day the user wrote:** "I know i did approve off on these questions but to be quite frank i've understood quite little about the questions that you posed to me." The approval is therefore treated as provisional: the points were explained again in plain words, and P16 is not marked VERIFIED until the user confirms. No held-out year is open, so nothing is lost by changing them.
- **Confirmed by the user on 2026-12-22** after the plain explanation: "yes okay im fine with the points and the questions now."
- Reversible: until MI-11, with a logged reason and a new hash

### D-P16-PREREG-A — Pre-registration Part A v2 frozen
- Date: 2026-12-22 · Phase: P16 · Decided by: user approval (D-052); sign-off of the whole file at MI-11
- File: `config/pre_registration.md`, written by `esw prereg --baseline-run 20261222-165043_baselines_dev_v2`; exact bytes kept (`.gitattributes`). Part A v1: `config/archive/pre_registration_v1_partA.md` (D-031).
- SHA-256: a46049431e7b49510b2249dfb7ceaa70a4f29f8f3146a95dbe591744dbd35c6f
- This replaces the first version of the same day (`46b005a393b4…`), which did not contain H-FUND. No held-out year was opened in between.
- MI-14: not received; Mirae cannot be asked before the second presentation (D-043). Costs and alert limits without a source are stated as assumptions.
- Reversible: until MI-11

### D-053 — Proposal: make "metal or futures?" for a gold fund a main product (APPROVED)
- Date: 2026-12-22 · Phase: P16 · Proposed by: agent (D-034) · **Decided by: user** ("yes okay")
- Evidence: F28. Always using futures gave a fund nothing from 2021 to 2023; using them only when the quoted cost is lower stayed positive in every period tested (first look, switching cost assumed).
- What changes: P17 first tests the switch in real prices and builds a per-contract signal; Part A gets this rule as a named test (new hash). Held-out years stay closed.
- **Correction after the approval.** The user approved on the first look (+1.1% a year from 2018, +0.7% from 2021). Tested in real traded prices the figures are +0.9% and +0.2%, with zero inside the range; the whole period from 2015 is +1.75% (0.6 to 2.9). The user was told. It stays the lead idea; in Part A it is H-FUND among the other tests, not a fourth main test.
- Status: APPROVED

### D-054 — Keep improving until something useful works, and how that fits with the held-out years
- Date: 2026-12-22 · **Decided by: user:** "even if they dont work out, you're still allowed to change the rules/dates/years/points/architecture etc anything and again test on that, keep testing and evaluating until we get an actually impactful project outcome."
- **On development years (US to 2019, India to 2023):** anything may be changed and tested again. Part A may be changed too until MI-11, with a logged reason and a new hash. The limit of three design revisions per target family (P17 §9) is lifted; every trial is logged, because the best of many trials looks better than it is.
- **After the held-out years are opened:** work goes on as well, but a rule that was changed after seeing those years cannot be proved on the same years. Such results are shown as "improved after the first test" and are checked on data that came later: the live record kept since 17 Nov 2026.
- To offer the user before MI-11: open the held-out Indian years in two parts (for example 2024 to mid-2025 first), so that a second, still unseen part is left for an improved version. The price is a weaker first test.

### D-055 — Daily metal-or-future rule replaces the rule of D-053 on development years
- Date: 2026-12-23 · Phase: P17 · Decided by: agent under D-054. **The change of H-FUND in Part A needs the user's approval.**
- Rule: compare the MCX gold future with metal itself, T-bill interest included, average of ten days, price of the future taken at the middle of the day's range. Enter above the cost of one change in and one out (36 bps in the main cost case), leave below 0, contract change 5 trading days before expiry, each change spread over five days. The two limits follow from the costs; the ten and the five days were chosen among a few values.
- Why: F29, F30. The old rule had 0.2% a year from 2021; the new one about 1.0% with settings chosen on earlier years only.
- Tested before the choice: 2,400 combinations of settings, prices and costs (`reports/models/trials_money.csv`).
- Reversible: yes

### D-056 — Trade rule: only the dear side, for people who hold the ETF
- Date: 2026-12-23 · Phase: P17 · Decided by: agent under D-054. **The change of H-TRADE in Part A needs the user's approval.**
- Rule: premium positive and at least 200 bps above usual, one ETF trade costs at most 30 bps that day, out at the next close, back after 20 trading days. Contract that fits the order. The sale money earns the T-bill yield except for the margin.
- What changes against P16: (1) the interest on the sale money is counted, because a seller who owns the ETF gets the cash; about 40 bps a trade; (2) the side "buy a cheap ETF, sell the future" is dropped: unreliable; (3) small contracts instead of the 1 kg contract, with a dearer spread for the smallest.
- The planned method (a model predicts the gain, the known cost is subtracted) was tried in 244 versions and dropped (F33).
- Reversible: yes

### D-057 — `models/` in `.gitignore` limited to the top folder
- Date: 2026-12-23 · Phase: P17 · Decided by: agent. The old line also hid `src/esw/models` and `reports/models`.

### D-P17-PREREG-B — Pre-registration Part B frozen, Part A changed in three tests (APPROVED)
- Date: 2026-12-23 · Phase: P17 · **Decided by: user** in the project chat ("yes appoved"), after a plain-words explanation; sign-off of the whole file at MI-11
- File: `config/pre_registration.md`, written by `esw prereg-b --models-run 20261222-193050_models_dev --approval "..."`. The draft was removed; it stays in git history.
- SHA-256: 3f6ba5581f1b65c8caa4135e20ed85e1cbc993646df161bcfe29aca67216fbd7
- Replaces the hash of D-P16-PREREG-A. H-FUND uses the daily rule (D-055); H-TRADE covers only the dear side with interest on the sale money, decided at Rs 1 lakh, gold and silver (D-056); H-SELECT compares that rule with trading every gap of 2% or more. As a consequence the trade signal in A4 is a fixed rule, and the stated expectations follow the new rules.
- No held-out year was opened. From here on rules, settings, alert levels and code of B6 change only with a logged reason, a new hash and the user's approval. A test compares them with the frozen text.
- Reversible: until MI-11

### D-058 — Cause tags from rare evidence, not from card points
- Date: 2026-12-23 · Phase: P18 · Decided by: agent; part of the appendix the user is asked to approve
- The plan took the cause from the points of the breakdown card. The cards hold 6 to 8 signals, none about blocked units and almost none about an outdated NAV, the causes of most listed incidents. New rule: for each cause, how rare was today's evidence in earlier years? The rarest is the tag, if as rare as 1 day in 20.
- The rule was committed (294ff9f) before it was compared with the incident list and was not changed afterwards. Result: 5 of 10; points rule 0 of 10; largest-swing rule 5 of 10.
- Macro signals name no cause: the incident list has no such cause, so it could not be checked.
- Reversible: until the freeze

### D-059 — Explanations: two simplifications against the P18 plan
- Date: 2026-12-23 · Phase: P18 · Decided by: agent
- Trees were adopted nowhere, so no output shows them. Their contributions (exact SHAP values) are stored beside the card's points but not written as sentences.
- For the gap forecast, the dear-ETF trade and the gold rule, the closest past case is an earlier day, trade or contract with a known outcome, not a catalogue incident: it answers "what happened last time?". Warnings keep the closest incident.
- Reversible: yes

### D-060 — Terms of H-SIMPLE (OQ-40) (APPROVED)
- Date: 2026-12-23 · Phase: P18 · **Decided by: user** ("yes looks good. go ahead with it.")
- Same terms as the main trade (B3): small contracts, interest on the sale money, 20 trading days, both sides, no limit on the trade cost. The P16 terms are shown beside it. Development: +18 bps at Rs 1 lakh (-51 to 74) against +43 (10 to 75) on the old terms.
- Why: the comparison with our rule is fair only on equal terms. It makes this test harder to pass.

### D-061 — Open the Indian held-out years in two parts (D-054) (APPROVED)
- Date: 2026-12-23 · Phase: P18 · Decided by: agent; the user left the choice to the agent
- Why two: a failed rule can then be improved and still be tested on unseen months. The frozen rules lose nothing, they are judged on all months in any case. Trying both ways is impossible: opening everything at once leaves nothing unseen.
- Rejected: one step. Faster, but after a failure only new live data could test a better rule.
- January 2024 to June 2025 first, July 2025 to 16 November 2026 later, on the user's written go-ahead. The frozen rules are judged on all months in any case. A rule changed after part 1 is judged on part 2 alone.
- Chance to confirm a true 2% a year for the gold rule: about 70 of 100 with all months, about 1 in 3 with part 1 or part 2 alone (`notebooks/p18_exploration/two_part_odds.py`).

### D-P18-PREREG-EXPL — Appendix P18 frozen; pre-registration complete (APPROVED)
- Date: 2026-12-23 · Phase: P18 · **Decided by: user** in the project chat, after a plain-words explanation. This is not the sign-off MI-11: the held-out years stay closed.
- File: `config/pre_registration.md`, written by `esw prereg-expl --two-parts --approval "..."`. The draft was removed; it stays in git history.
- SHA-256: 135bb4c8a7b3b2852f6737b5cf579736879056de9ef5d2283757d509aabb99aa
- Replaces the hash of D-P17-PREREG-B. New: the appendix (reasons, tags, closest cases, H-EXPL), the terms of H-SIMPLE (D-060), the opening in two parts (D-061, lines in A3 and A9). Part B is unchanged.
- From here on the code listed in E5 changes only with a logged reason, a new hash and the user's approval. A test compares it with the frozen text.
- Reversible: until MI-11

### D-062 — Records are part of the work (user rule)
- Date: 2026-12-23 · **Decided by: user**: status, decisions, issues and findings must be updated after every chat and phase, by every agent, "as that is the best way to transfer context". Written into `CLAUDE.md`, section "Recording work".

### D-063 — MI-11: signed by the user
- Date: 2026-12-23 · Phase: P18 to P19 · **Decided by: user**, word for word: "MI-11: I have read the pre-registration (hash 135bb4c8a7b3) and authorise opening the held-out years: US, and India part 1 (January 2024 to June 2025)."
- Covers the US from 2020-01-01 to 2026-11-16 and India from 2024-01-01 to 2025-06-30. **India from 2025-07-01 on stays closed** until a separate written go-ahead.
- The quoted hash is that of D-P18-PREREG-EXPL and matched the file. Writing the sign-off into the file is the last edit; nothing else changed.
- SHA-256 after sign-off: ee10d1e19284d7cba5742b411c294539d20b5488bb3b870a9fd5441db60fd64d
- From now on nothing in the pre-registration can change. No held-out year had been opened when this was recorded.
- Reversible: no

### D-064 — The held-out years are opened on a capped copy of the data
- Date: 2026-12-23 · Phase: P19 · Decided by: agent (solves I-017 within D-061 and D-063)
- The copy for India ends on 30 June 2025: curated tables cut, all derived tables built again. The normal store refuses every Indian row after that day. The frozen code runs unchanged, because the copy's settings move the last readable day and the test years; `frozen=True` is not used.
- Outcomes that would need a price after 30 June 2025 are missing and left out, for our models and the simple methods alike.
- H-EXPL is judged on both markets together, as E4 says; the lines per market are description.
- Rejected: an end date as a function argument (too easy to forget in one place; outcomes near the end would hold later prices).
- Reviewed independently before the opening: three must-fix points, all fixed (commit c03a67d).

### D-065 — Two more rules, written down before part 2 is opened (APPROVED)
- Date: 2026-12-23 · Phase: P19 · Proposed by: agent · **Decided by: user**, word for word in D-066
- Evidence: F53. The frozen rules stay and are judged on all months. The new ones have their own names and are judged on part 2 alone (A3, A9).
- **H-FUND-2, calm gold rule:** as B2, but back to metal only when the 10-day gap is below minus the entry limit (one change in and one out). Judged with metal at 0.10% and, beside it, at 0.28%. Pass: lower end above 0 against metal. "Always futures" is shown beside it: if both are equal, we may only claim "hold the future". In part 1 they were equal.
- **H-TRADE-2, dear ETF, gold only:** B3 unchanged but without silver, Rs 1 lakh. Pass: lower end above 0, at least 20 trades from at least 6 different months, and still positive without its best episode. Chosen after seeing silver lose; stated openly.
- The range corrected for two new tests is shown beside both.
- What the choice costs: nothing for the frozen rules. Part 2 has 17 months, so a good rule may still stay "not proven".
- Disclosure: the AI knows public news about part 2, among it the silver squeeze of October 2025 and the crash of early 2026.

### D-066 — Both rules added, India part 2 authorised once they are fixed
- Date: 2026-12-23 · Phase: P19 · **Decided by: user**, word for word: "yes add both rules and take any other decisions recommended. but also remember that you're always allowed to pivot back and change your decisions if it turns out that they arent working or the results arent good. (also i hope everything is being recorded and documented in the suitable .md files)"
- This answers the two questions put to the user: "Do you want me to add both rules, only the calm gold rule, or none? And do you authorise opening India from 1 July 2025 to 16 November 2026 once the rules are fixed?" The advice given was yes to both, with the rules written down and tested first.
- Order: rules and pass marks written with a hash, code tested on years already open, independent review, then one opening.
- The freedom to change course stays (D-054). After part 2 no unseen Indian month is left: a rule changed later can be judged only on new live data (forward log since 17 Nov 2026).

### D-067 — Added rules frozen before India part 2 is opened
- Date: 2026-12-23 · Phase: P19 · Decided by: agent on the user's approval (D-066)
- File: `config/pre_registration_added_rules.md`. The signed pre-registration is unchanged.
- SHA-256: d5543e1a830c21054a6d0aa7528a97aa63798ef189cccecc4341d0e57717b249
- Holds: H-FUND-2 (calm gold rule), H-TRADE-2 (dear ETF, gold only), their pass marks, and clarifications for the frozen rules made before the opening: whole months only (34, as A6), October 2025 and February 2026 count and every money verdict is also shown without them, one run for all months.
- Reviewed independently before the freeze: three must-fix points (two loose sentences, a hash check that could pass empty) and nine smaller ones, all done. The new code repeats every table of part 1.

### D-068 — Change of course after all held-out months are open
- Date: 2026-12-23 · Phase: P19 · Decided by: agent on the user's standing permission ("you're always allowed to pivot back and change your decisions if it turns out that they arent working", D-066; D-054)
- **Kept:** the daily gold signal, as "when to use futures, when to stay away" (claim: loss avoided against always holding futures); the forecast of how much an unusual gap will change; the Indian breakdown warnings, as information.
- **Dropped as recommendations:** the dear-ETF trade against the future, in both versions (H-TRADE, H-TRADE-2); the calm gold rule (H-FUND-2); always holding the future (H-CARRY); waiting as advice; trading every 2% gap (passes only with October 2025 and February 2026). They stay in the reports.
- **New main lead for buyers:** your gold ETF is 2% dearer than usual today, so buy the cheapest liquid other gold ETF instead (F60). Exact form for the live test: signal and choice on day t (premium above 0 and 200 bps above usual; other fund = lowest premium plus trading cost there and back among funds that trade at least Rs 10 lakh a day, at least 50 bps cheaper than the own fund), purchase at the next close, difference after 20 trading days in traded prices less the difference in trading cost, averaged per episode (signals within 5 trading days = one episode).
- Live test: from 24 December 2026 on in the forward log. First judgement after 10 episodes; pass = lower end of the 95% range over episodes above 0. Below 10 episodes only the count and the average are shown. The gold signal is logged beside it as before.
- Why no new test on old data: no unseen month is left. A result found now is an idea until live days confirm it.
- Rejected: repeating or changing the frozen verdicts; building on silver trades of October 2025, which only one wild month supports.

### D-069 — Premium rotation: rule fixed on data to 2023, before it is run on 2024 to 2026
- Date: 2026-12-23 · Phase: P20 · Decided by: agent (user, same day: "figure out a way to get some genuinely positive result")
- Idea: always own the metal; when the fund held is dear against a cheaper one of the same metal, sell it and buy that one. Both trade at the same moment, so no futures and no clock noise. This is the contra trade the Head of ETF Products asked for (transcript 37:54), for someone who holds the ETF.
- **Rule, fixed now:** each evening, distance of every fund's premium from its usual level; only funds that trade at least Rs 1 crore a day; if the fund held is more than 150 bps dearer in this sense than the cheapest, sell and buy at the next close. Start with GOLDBEES (gold) and SILVERBEES (silver). Costs: measured trading cost of both funds for the order size and charges of both trades.
- Chosen on 2010 to 2023 from 40 settings (`notebooks/p20_exploration/rotation_design.py`): gold, Rs 1 lakh, +1.0% a year against GOLDBEES (0.1 to 1.9), positive in 2010-14, 2015-19 and 2020-23. Silver had too few days before 2024 to choose anything; it gets the same rule.
- Not a clean exam: the years 2024 to 2026 have been seen for other questions, and F60 already pointed this way. The rule itself has not been run on them.

### D-070 — The goal, restated by the user; success is measured by what Mirae asked for
- Date: 2026-12-23 · Phase: P20 · **Decided by: user**: "We need to add someting of REAL CONSIDERABLE VALUE. there's no point in this project if i cant deliver what I presented to them and mainly what they asked me to deliver"; "genuinely positive result that is not just plain common sense. something that hadnt been done before this project"; "We NEED to end up with something positive. No matter what it takes and what we have to do."
- Written into `CLAUDE.md`, section "THE GOAL", as G1 to G7, each tied to the meeting transcript.
- Mistake corrected: P16 to P19 judged the system almost only by trades after costs. Mirae's first questions were others: will the premium come down, could October 2025 and January-February 2026 have been seen coming, why does India move differently. There the frozen forecasts did well on unseen years (F63 to F66).
- What stays: figures must be true and checked. That is what makes them worth something to Mirae.

### D-071 — Premium rotation is not a product
- Date: 2026-12-23 · Phase: P20 · Decided by: agent. The rule of D-069 on 2024 to 2026: gold +3.0% a year (-2.9 to 11.8), silver -0.2 (-3.7 to 4.3), carried by a few weeks. Not recommended as a standing rule. F60 (a single choice for a buyer on a dear day) stays.


### D-072 — Rules of the premium call, the market alarm and "another fund", fixed for the live log
- Date: 2026-12-23 · Phase: P20 · Decided by: agent on the user's standing permission (D-066, D-070). Written before the first live evening (data of 23 December 2026).
- **Premium call (G1):** a gold or silver ETF whose premium is unusual (definition E of the specification: twice its usual swing and outside its one-year range) and at least 1% above its usual level. Forecast for 1, 3 and 5 trading days = frozen points card of P17, fitted on all earlier years, plus the middle error of the last 200 cases whose outcome is known; between nothing and all of the gap. The number 200 was chosen on 2014 to 2023.
- **Market alarm (G2):** per metal. PRESSURE = ETF trading (5-day average against the middle of the 60 days that ended 5 days before) and the price of the metal in India against import cost (distance from usual in units of its swing) both in the top tenth of all earlier evenings of both metals since 2010. ALARM = at least half of the funds at HIGH on the frozen breakdown card. Break = middle fund 2% or more from its usual premium. Judged as: right if a break day comes after the first evening, while the signal is on or within 10 trading days after its last evening.
- **Said openly:** the two pressure signals were picked after October 2025 and January 2026 had been looked at. Their limits come from earlier evenings, but there is no exam behind them. In 2014 to 2023 the pressure stage warned of none of 22 breaks (those came from import rules, tax changes and spring 2020).
- **On pressure evenings the premium call carries a warning** ("the premium can rise first"): 71% right against 96% on calm evenings.
- **Another fund (F60):** as in D-068. In silver the line says that it has not paid reliably.
- Live proof starts with the data of 23 December 2026. First judgement after 20 calls in at least 5 events, and after 5 spells of the alarm. Until then: counts only.
- Rejected: an alarm on the gap alone (since 2024 one warning, one day ahead, 12 false alarms); alarms fitted with more signals (no better on 2014 to 2023); COMEX and MCX futures against spot, flows into US silver funds and fund-of-funds stops as signals for October 2025 (they moved together with the premium or after it).
- Money (G3) is measured with the day's average traded price, not the close.

### D-073 — Corrections after the independent review of P20 (amends D-072 and D-068)
- Date: 2026-12-23 · Phase: P20 · Decided by: agent. The review recomputed every figure (all matched) and found no look into the future, but six statements that said more than the numbers. All of it was changed before the first live evening.
- **Days with an old NAV do not count** in the premium call, the breaks and the rupees: London closed while the NAV was struck there (until 31 March 2026), or the NAV of most funds unchanged. Such a gap closes by itself. Calls 412 -> 368 (95% -> 94%), Mirae 20 -> 18 of 18, overpaid Rs 3,070 -> 2,940 crore, given away 7,120 -> 6,480 crore; the "20% gap" of 1 February 2026 was an old NAV, the largest real one is 9.2% on 30 January.
- **Another fund:** the other fund must trade at least Rs 1 crore a day (before: Rs 10 lakh). 11 of 11 episodes, Rs 1,060 on Rs 1 lakh; also shown: single purchases (65 of 76) and purchase a day later (Rs 460).
- **Holder:** recommended only to those who pay little or no tax on the sale.
- **Wording:** ETF price and NAV after a call (ETF +2.4%, NAV +5.0%); share of the two storms in the money (64%); no success of the pressure signal in 2014 to 2023; Mirae against rivals from both sides, with middle values; "visible the evening before" taken off the page, because outside the two storms it is 9%.
- **Log:** an Indian day counts as done only with its P20 signals, so a failure is made up for at the next run; the record in each line counts only outcomes known that evening.
- Rejected: leaving out October 2025 or January 2026 from the headline (they are what Mirae asked about); instead the table without them is shown.

### D-074 — The forward log runs by itself
- Date: 2026-12-23 · Phase: after P20 · **Decided by: user** ("set up an automated timer or smth that runs this daily"); details by the agent.
- Windows task "ESW forward log" on the user's laptop: 23:30 Monday to Friday, 07:15 Monday to Saturday, missed runs are made up for. Runs `scripts/daily_log.py`: download, log, commit only the log and its run records, push to `main` (never by force), Windows notification. Guide: `docs/operations/DAILY_LOG.md`.
- Why twice: 91% of the Indian metal NAVs are out by 23:30, 95% by 08:00; US funds only in the morning. The morning run checks the last Indian day again.
- Phone: Claude Duet checks at 07:30 whether the log arrived, Remote Control can start the run from the Android app (`docs/operations/PHONE_CHECK.md`, user's wish).
- Rejected: a cloud job (the data store and its history exist only on this laptop), changing the laptop's power settings (it is not woken on battery).

### D-075 — How brief, dashboard and scorecard work (P21)
- Date: 2026-12-23 · Phase: P21 · Decided by: agent on the user's standing permission (D-066, D-070) and the task of this chat. Written before the first live evening.
- **One set of tables, computed once** (`data/desk/`, `esw desk`): brief, signal sheet, dashboard and scorecard read them and compute no signal of their own. Headline figures come from `esw.value.report.facts`, other exam figures from the stored exam tables; fixed text holds no figure of a result.
- **Any evening since 2024 can be shown as it was.** Records count only outcomes known that evening. Test: the brief must stay the same letter for letter when all later rows and outcomes are removed. Exam years and later days are never added up.
- **Every evening gets a breakdown chance.** The exam leaves out evenings on which a breakdown turned out to be running, which nobody knew then. The brief says "running" only from what was visible: beyond the limit on 3 of the last 4 days (Spec §4.12).
- **Scorecard of the live log:** counts only the last line of each evening, signal and fund written before 08:00 of the next trading day. Later changes are ignored, a signal withdrawn in time is no signal, late lines stand in a table of their own, missing evenings are listed. Judged as in D-072 and D-068; metal or future once per contract. First judgement after 20 calls in 5 events, 5 alarms, 10 episodes; before that only counts.
- **Changed against the phase plan:** no US brief and no US signal sheet (99% of US gaps close by themselves; the US is one background page); no separate `forward_log.csv` (the model signals are in `monitors.csv` since D-072); cause tags are not shown at all (no better than luck, I-016); in silver the cheaper fund is shown as information, not as a candidate (F72); the breakdown card stays, with the remark that for gold it adds nothing over the size of the gap.
- **The text version of the brief is committed every evening** (`outputs/forward_log/brief.md`), after the log. The repository was public then; private since D-077.
- Rejected: automatic detection of a new import duty (it looks like any wild day; the system asks instead); one record over exam and live days together; showing the 5-day forecast for funds below the 1% limit.

### D-076 — Rupees are counted on the metal bought, not on the money spent (corrects D-073)
- Date: 2026-12-23 · Phase: P21 · Decided by: agent after the independent review of P21. A premium is measured from NAV. Rs 1 lakh at a 10% premium buys metal worth Rs 90,909 and overpays Rs 9,091; until now the money spent was multiplied by the premium, which gives Rs 10,000.
- Changed everywhere: sums of P20, Mirae against rivals, the comparison in the brief, the calculator. A call now says "for metal worth Rs 1 lakh a buyer pays Rs 2,650 more than usual".
- Effect: buyers overpaid Rs 2,855 crore (before 2,938), sellers gave away Rs 6,767 crore (before 6,476), after a market signal Rs 1,748 crore (before 1,798). GOLDETF against TATAGOLD after a dear day Rs 1,030 (before 1,060). No conclusion changes; "about Rs 2,900 crore" stays, "about Rs 6,500 crore" becomes 6,800. The gain from another gold ETF (Rs 1,060) comes from traded prices and does not change.
- Also decided after the review: breakdown records are shown per metal (at HIGH the card said 22% and 20% happened in silver, but 4% in gold); the closest incident only at WATCH or HIGH; holidays only on evenings from 22 December 2026 on, because we do not know when older ones were announced; the metal-or-future line judged is the one of the evening before the contract change.

### D-077 — GitHub project private; the cloud move comes after the project is finished; times with AM and PM
- Date: 2026-12-23 · Phase: after P21 · **Decided by: user** ("repo has been made private"; "dont switch it all to cloud. lets first fully finish the project completely from our side before we do that"; "use AM PM instead of the 24 hr format").
- **Private project:** checked the same evening: private, no forks, the public link answers "not found", the upload from the laptop works without a password window. Effects: Claude Duet can no longer read the log (new ways in `docs/operations/PHONE_CHECK.md`); the sentence "sent to a public archive" on the Track record page was no longer true and was changed (I-033).
- **Proof of time without a public project:** the date of a commit is set by the laptop. GitHub keeps its own list of arrivals (project page, Activity), which can be shown to Mirae's quant on the screen.
- **Daily run in the cloud: yes, but after P22.** Until then the Windows task does it. Everything needed is in `docs/operations/CLOUD_MOVE.md` (MI-16): files measured, steps, draft of the workflow, GitHub's rules, way back. The first step then is to test whether NSE and the other sources answer a computer of GitHub. No data are uploaded before.
- **Times** are written with AM and PM wherever a person reads them (dashboard, brief, guides, notification, log protocol, chat). Columns for machines (`logged_at_utc`) and older records stay as they are.
- Rejected for now: making the switch at once; adding Mirae's people to the private project (they could download data that are free for research only).

### D-078 — No deck, no speaker notes, no presentation now
- Date: 2026-12-23 · Phase: P22 · **Decided by: user** ("no decks or speaker notes or presentations to be made right now ... there's no point in making it now as there are many weeks possibly months before we present the project. remove them. Just verify and validate and do the other finishing steps that are listed for this phase").
- A deck of 13 slides and speaker notes had been drafted in this chat. Both were removed before anything was committed, with their templates and pictures. Nothing of them is left in the project.
- **What P22 is now:** checks (clean copy, figures by an independent reviewer, documents against code, requirements), two-page summary, final report, user guide, model and data card, records, sign-off. AC-22.3 without the deck; B04 and the deck part of R11 are postponed, not dropped.
- **When the presentation comes near:** the user asks for the deck in a new chat. The figures are ready in `src/esw/final/ledger.py`, each with its file and place; the pictures of the dashboard come from `src/esw/final/pictures.py`. The points to make and the questions to expect are in `records/FINDINGS.md` section 5.

### D-079 — How summary and report are made (P22)
- Date: 2026-12-23 · Phase: P22 · Decided by: agent on the user's standing permission (D-066, D-070).
- **One list of figures** (`esw.final.ledger`): each with printed text, exact value, file and place. The texts are templates that ask for a figure by its name. A number that is neither in the list nor a date, a unit or a code name stops the build. `reports/final/traceability.csv` says where each figure stands. `esw report final` makes everything again, also after later changes of the project (25 seconds with pictures).
- **Pictures** of the dashboard and PDF files are made by the Chrome or Edge of the computer through a small Node script (`scripts/page_shots.mjs`): no new Python package, the Playwright plugin stays off.
- Rejected: figures typed into the text and checked by a sample of 20 only (finds one wrong number in many); publishing the report as a web page (the user sends files, D-077).

### D-080 — Final state of the requirements, and what the claims review changed (P22)
- Date: 2026-12-23 · Phase: P22 · Decided by: agent on the user's standing permission (D-066, D-070).
- **Requirement table** closed: every row DELIVERED, CHANGED, NOT DELIVERED or POSTPONED with its reason (`docs/stakeholder/Requirements_Traceability.md` section 4). Written down here because no decision held it yet: the forecast of oil and gas mispricing was dropped in P16, since the official prices appear about ten days late (F27).
- **A second reviewer checked every sentence** of summary and report. All 15 must-fix points were checked against the tables and accepted. The most important:
  - the risk screen in silver is right only on average: 47 of 123 in the two storms, 3 of 124 outside them (F82);
  - before October 2025 only the younger part of the alarm gave warning; the part fixed beforehand came on the day of the break;
  - for gold and silver alone the breakdown card has no proven lead over a simple method;
  - "most of the calls in two storms" was false: 47%;
  - "make money" became "saved": another gold ETF is a smaller loss, not a profit;
  - the summary now names the result of the tests: 5 of 16 met, none of the 3 main ones;
  - the reviewers are AI assistants; no person has recomputed the figures yet. The report says so.
- **Not changed:** the rule "another gold ETF" keeps days with an old NAV, because the live log runs with it since 23 December 2026. The report shows the result with and without them (I-035).
- The specification got a section 15: signals added since P20, and where the build differs.

### D-081 — Corrections after the figures review of P22
- Date: 2026-12-23 · Phase: P22 · Decided by: agent on the user's standing permission (D-066, D-070). The reviewer rebuilt about 60 figures and tables with own code, most of them straight from the raw NSE and AMFI files. All calculations agreed; one definition was wrong, one record was a day late, and several sentences said more than their figure.
- **Loss of the buyers after 20 trading days: Rs 3,190 crore, not 3,950.** The yardstick was "metal in the unit times metal price", but before April 2026 the first factor is NAV over import cost and moves with the premium inside the NAV. Now the price of metal in India alone. Only the two tables with this yardstick change; run `20261223-161539_value` replaces `20261223-122552_value`. "Half of it from 20 and 21 January 2026" stays true (Rs 1,560 crore).
- **Record of the breakdown card:** an outcome counts from the ninth trading day on, as the comment in the code always said, not from the tenth. On 14 October 2025 the page now says 1 of 34 instead of 0 of 33. Totals up to today do not change.
- **One measure, one name.** "At least half gone within five days" (fixed beforehand) means on at least one of the five days: 94% of our calls, 99% of US gaps. After exactly five days it is 85% in both. The report now says which one it means.
- **Also said now:** a case at HIGH is one fund on one evening (247 cases in silver fall on 81 evenings); Mirae's overseas ETFs had 19 lasting breakdowns; the whole gain of the gold signal came in 2024; "given away" by sellers is less certain than "overpaid" by buyers, Rs 1,670 of 6,767 crore fall on 2 February 2026, when the NAV stood above metal; a plain table did slightly better than our breakdown card in gold.
- Not changed: the rounding of the price chain (one link can be off by a tenth so that the links add up; the reviewer's other choice would be further off), 8 of 90 contra trades that began on an old NAV (the test fails with and without them).

### D-082 — Nothing is made for Mirae now; the project is opened again to get better results (proposal P23)
- Date: 2026-12-23 · Phase: after P22 · **Decided by: user** ("we're not drafting anything for the mirae teams right now ... if these docs are for yourself to give more context for any future chats then great"; "can we do more? or instead can we do better? ... any tweaks, modifications, changes? to anything be it our data, our model, our rules, our testing").
- **Summary and report** (`reports/final/`) stay as internal memory only. No sign-off is asked for, MI-12 parts B and C rest. P22 stays IMPLEMENTED and is closed when the user calls the project finished. The tag is not set.
- **The rule "no new searches for trades or signals" is lifted by this question.** What stays: the years 2024 to 2026 are used up. A new rule is judged only on data nobody has looked at.
- **First looks of the same evening** (F88 to F94, `notebooks/p23_exploration/`). Proposal, waiting for the user's go:
  1. **Live prices in the afternoon** instead of a signal at 11:30 PM: premium, fund to take and risk at about 2:15 PM, while one can still act (G1, G3).
  2. **Contra trade tested again with prices of the same minute** (ETF and MCX future both at 2:15 PM). The three main tests compared a 3:30 PM price with an 11:30 PM price. Needs a FYERS account of the user (G3, G5). *(Corrected in D-084: free sources are enough.)*
  3. **Earning as fund house or market maker:** create units and sell them dear. Never tested before (G3).
  4. **Risk screen learned anew:** gold and silver apart, with the storms of 2025 and 2026 among its lessons (G2).
  5. **Exam:** the same Indian funds with prices by the minute from 2018 to 2023, if FYERS has them, and live days. Rules written down first. *(Corrected in D-084: the free FYERS plan does not reach that far; the exam uses NSE's day files of 2010 to 2023.)*
- Rejected: changing the frozen tests until they pass on 2024 to 2026 (Mirae's quant would find it, and it would not hold live); US metal trusts (F93); forecasting the premium of overseas ETFs (F94).

### D-083 — Only the ETFs the Head of ETF Products named; fallback before anything changes
- Date: 2026-12-23 · Phase: before P23 · **Decided by: user** ("its better if we consider the etfs that the Product Head mentioned in the meeting only ... Do keep a fallback to this known point ... if you're certain that the overseas etfs are something we should consider and will get us a better result then go for it").
- **We are not certain, so they stay out.** Funds of the project: Indian gold and silver ETFs (30:26, 41:04), Mirae's two first; US commodity ETFs (31:39, 34:44) as today. Mirae's overseas ETFs: no forecast, no new work; first look hardly better than a coin (F94), and the Head himself named another cause (29:20). ETFs in Japan, China and Korea: not in the product, not in the models, and not as an exam either; an exam there was part of the first draft of D-082 and is dropped (F92 stays as a note, outcomes still not looked at).
- **Fallback:** tag `fallback-2026-12-23` and a copy of tables and runs; way back in `docs/operations/FALLBACK.md`. P23 builds beside the old system; the three live signals and their log are not changed.

### D-084 — The plan for better results: P23 to P28 in one file, no FYERS needed
- Date: 2026-12-23 · Phase: before P23 · Decided by: user ("dont start here. Document and plan everything in detail in a file, including plans for further phases after this if needed"), content by the agent.
- **Plan:** `docs/technical/phases/P23_to_P28_Better_Results_Plan.md`. P23 afternoon signal, P24 contra trade with prices of the same hour and creating units, P25 risk screen and alarm, P26 US oil and gas ETFs (spot against future), P27 put together and checked, P28 off the laptop. One phase per chat. Nothing is built yet.
- **Corrected: FYERS.** Its documents, read more closely: minute prices of past MCX contracts from 2018 only with the paid Prime plan (Rs 499 a month plus GST, waiting list); the free plan reaches back one year for ETFs and two for MCX, the login expires daily, and the terms forbid databases. The agent had told the user otherwise the same evening, on the basis of one page. The plan therefore uses free sources: Dukascopy (world gold and silver by the minute, sample days of 2013, 2018, 2025 and 2026 answered) and Yahoo by the hour.
- **Exam of the afternoon rule:** NSE's day files of 2010 to 2023 (signal from the day's average price, purchase at the close). About 68 gold and 7 silver episodes, counted without looking at results. A confirmation, not a blind exam, because the neighbouring evening rule was seen on these years.
- **New idea in the plan, not looked at:** US oil and gas ETFs fall behind the oil price because of the futures they hold. It answers the Head's wish for US results and his "spot and futures disconnect". Two ETFs would have to be added (USL, UNL): ask the user at the start of P26.
- Modest on P25: 31 of 39 silver breakdowns fall into two storms, so no better model can be proven there; the aim is honest chances.
- Saved at once, because the source deletes old days: hourly and 5-minute prices, `data/raw/in_yf_intraday/first_look_2026-12-23/`.

### D-085 — How P23 is built: prices, comparison per gram, NSE's page as second source
- Date: 2026-12-23 · Phase: P23 · Decided by: agent on the user's standing permission (D-066, D-070).
- **Price store** `data/curated_hours/` (ignored by git), made from all folders in `data/raw/in_yf_intraday/`: 39 funds, hourly and 5-minute bars, COMEX and rupee. Built twice with the same content.
- **Per gram instead of against yesterday's NAV.** The NAVs of the funds of one metal do not always describe the same hour or method; over 20 days single silver NAVs drifted up to 14% apart in autumn 2025. The rule compares price per gram of metal, with the metal in a unit read from 60 days of NAVs. Decided before any result was computed.
- **NSE's own web page answers scripts now** when the page is opened first (cookies): one call gives the last price of all ETFs, another gives live fund value (iNAV), bid and ask, and units issued for one fund. One older address of NSE refuses (403) and is not used. In the live run: one call for all prices, at most eight for single funds, seconds apart.
- Rejected: BSE prices (Yahoo has none by the hour).

### D-086 — The afternoon rule is written down (hash)
- Date: 2026-12-23 · Phase: P23 · Decided by: agent; pass marks as proposed in the plan (D-084).
- `config/afternoon_rule.md`, sha256 `8248287e03ce60e953a814943db7fc0369c66f48a5ab7e29f717b2744af716b4`. Before it only the number of signals was counted: E1 gold 54 episodes, silver 2; hourly years gold 5, silver 3. E1 can therefore say nothing about silver.

### D-087 — What the review of P23 changed, and what stays
- Date: 2026-12-24 · Phase: P23 · Decided by: agent on the user's standing permission (D-066, D-070), after one independent reviewer with own code.
- **The rule and its 197 test cases stay as frozen.** Nothing was re-chosen after the result. New are only checks beside the main test and better labels, all marked as added afterwards.
- **Quote Rs 2,040 against Rs 1,110, not 2,180.** One purchase of the main figure has no next close (GOLDAXIS on 23 July 2020, after a unit split, at its price limit). On the same 193 purchases: +2,042 the same afternoon, +1,110 at the next close.
- **The day's average contains the closing half hour, which is also the purchase.** Without that half hour the same-afternoon figure is about Rs 1,430 to 1,850. So we say "about Rs 1,100 (a day later) to Rs 2,000 (same day)", and "a day earlier is worth roughly Rs 500 to 1,000", never "twice as much".
- **Biggest other fund:** as good as our choice of the other fund (+2,165 against +2,183). The value lies in leaving the dear fund. The message goes on naming the fund of the rule.
- **"Trading costs doubled" is shown for the holder who switches**, not for the buyer: the dear fund is usually the one that costs more to trade, so doubling costs makes the buyer look better.
- **The live message warns** when less than Rs 10 lakh of the named fund changed hands in the hour before. The rule itself is unchanged.
- **NAV hour for the value estimate:** from April 2026 4:00 PM, the best of twelve clock times for both metals (the official hour is not known). Middle error 0.2% in gold and 0.4% in silver, but 1.4% in silver in the three storm months. It passes the mark of the rule file (below 0.5%), is shown with its error, and never decides a signal.
- Rejected: changing the frozen rule to take the biggest fund, or to buy at the next opening (F97), because both were seen only after the result.

### D-088 — P24: where the minute prices come from, and how the future at 3:15 PM is estimated
- Date: 2026-12-24 · Phase: P24 · Decided by: agent on the user's standing permission (D-066, D-070).
- **HistData instead of Dukascopy as the main source:** one file per year, about half an hour instead of ten. Dukascopy (one request every 6 seconds) checks 40 days drawn by chance and fills the hours HistData lacks from March to July 2023.
- **Future at 3:15 PM = world metal of 3:00 to 3:30 PM times the ratio future / world metal, on the line between MCX's true opening price (9:00 AM) and its true settlement at night** (`esw.contra.clock`). Better than the plan's first way, which uses the night only.
- MCX settles at the average of the last half hour: read in circulars on delivery days and fitting our prices; MCX's own text on the daily settlement was not found.
- The accuracy mark (below 0.3%) is met, see F102. Trade rules are not written yet.

### D-089 — The rules of P24 are written down (hash)
- Date: 2026-12-24 · Phase: P24 · Decided by: agent on the user's standing permission (D-066, D-070).
- `config/contra_rule.md`, sha256 `e95c3b57c943ac1a2a95e32b224f96d796d151ecd08ecde1dd9a63e4cffea5c2`. Before it only signals were counted (A 68 trades in 37 episodes, B 120 in 50, C 155 in 54; 2015 to 2023). With night prices the copy gives the 71 trades of H-TRADE exactly.
- Stricter than the plan: B and C must pass a 98.3% range, because three rules are tried.
- The notices of June 2026 (no direct gold ETF purchases above Rs 25 crore) did not apply to market makers, those of October 2026 concern funds of funds (`reference/creation_rules_in.csv`). Only silver, 9 to 27 October 2025, is shown apart.

### D-090 — Creating units: a second reading, added after the result
- Date: 2026-12-24 · Phase: P24 · Decided by: agent (D-066, D-070).
- The rule takes Indian metal as the cost of a unit. In 2024 and 2025 Indian metal was often cheaper than import cost, while the fund takes only bars of the London standard. So the page also shows the dearer of NAV and metal value as cost (as in F90), marked as added after the result. The verdict of the written rule stays: mark not met.

### D-091 — What the review of P24 changed, and what we say about the contra trade
- Date: 2026-12-24 · Phase: P24 · Decided by: agent (D-066, D-070), after one independent reviewer with own code from the raw files.
- **Two faults repaired, rule unchanged:** the stored world prices came from an older version of our clock (I-046); after holidays the NAV was moved from MCX's last day instead of its own day, against the text of the rule (I-047). Added at the same time, found by the reviewer in prices and confirmed in the press: MCX opened at 10:00 AM until the end of 2018 and closed at 5:00 PM from 30 March to 22 April 2020.
- **Result before and after the repair, 2015 to 2023, Rs on Rs 1 lakh:** A +332, then +276; B +380, then +717; C +207, then +543. The reviewer had +276, +717 and +543 with own code. Before it no rule met the mark, afterwards B and C do. The years 2024 to 2026 were therefore run again; this is said on the page.
- **What we say:** the main test (A, a day later) fails. B and C meet the written mark, but we do not recommend them: nothing gained since 2021 in the choice years, one gain in five episodes since April 2026, more losses than gains in 2024 to 2026, and small changes (future 0.3% dearer, another share for the closing half hour, Rs 10 lakh) bring the range back to 0. No further versions are tried.
- **What follows:** nothing goes live now. A paper log of rule B beside the afternoon signal would be the only honest proof; the user decides (OQ-44).
- Rejected: hiding the first run; keeping "all three fail"; calling B a success.

### D-092 — The paper log starts; the order of the next phases; USL and UNL may be used
- Date: 2026-12-24, about 2:00 AM · Phase: after P24 · **Decided by: agent, on the user's word** ("I'll leave the decisions upto you. go with what you would recommend ... pick whatever path leads to the best and most positive and impactful results").
- **Paper log: yes** (OQ-44). Rule B of `config/contra_rule.md`, no orders, from 24 December 2026, `docs/operations/PAPER_LOG.md`. It costs nothing, and every day without it is a day of proof lost. Fixed before the first line: a line counts when written before the close of the next trading day; first judgement after 10 episodes. It is recommended to nobody meanwhile.
- **Order: P26, then P25, then P27.** P26 (US oil and gas ETFs) has the largest possible gain: the Head of ETF Products expects results in the US (28:17) and named "spot against futures" (34:44), nothing of it exists yet, and its explanation part is exact arithmetic, so it gives something useful even if no trade works. P25 is small and makes the chances of the risk screen honest. P27 comes last, because it puts everything together once.
- This replaces "P27 if P24 fails" in the old prompt and the stop rule of the plan, which applies only if P23 fails as well.
- **USL and UNL** (US oil and gas ETFs) may be used in P26. The plan asked for the user's word; the general word above is read as covering it, because they are US commodity ETFs. The user is told and can take it back.
- Rejected: closing the project now (P27); more versions of the contra trade.

### D-093 — The rules of P26 are written down (hash)
- Date: 2026-12-24 · Phase: P26 · Decided by: agent on the user's standing permission (D-066, D-070, D-092).
- `config/oilgas_rule.md`, sha256 `eb5ceff0ed598ac955ea67c6a51482dc3b2cf07a632302e802681809e7bd0d3c`. Committed before any forecast or pair result of 2020 to 2026 was computed. Learning years: to 2019.
- **The forecast has nothing fitted:** distance between the two contracts today, less interest, plus fee. Judged against the best of three simple methods.
- **The pair has failed on the learning years already** (no rule, oil or gas). 2020 to 2026 is shown once and changes nothing.
- **Contract prices after 5 April 2024:** copies of oilprice.com in the Internet Archive, equal to the agency's settlements to the cent on all 15 overlapping copies.
- Rejected: testing the forecast on contract prices rebuilt from the fund's own NAV. They contain the answer; Brent looked perfect that way in a first trial.
- Costs measured, not guessed, where possible: borrowing fee at one large broker, last twelve months, middle 5.0% (USO) and 1.7% (UNG); USL spread 0.54% on a quote page of June 2026.

### D-094 — What the review of P26 changed, what we say, and a live log for oil and gas
- Date: 2026-12-24 · Phase: P26 · Decided by: agent on the user's standing permission (D-066, D-070, D-092), after one independent reviewer with own code from the raw files.
- **The figures held.** Rule and marks unchanged. Repaired: calendar of Yahoo's Brent series from 2019 (I-049), one unconfirmed Brent copy dropped (26 to 25 months, error 0.29 to 0.30, both told on the page), blank instead of "0.0" where there is no rest, two tests that could not fail. The exam was run again after the repair: `20261224-095741_oilgas_exam`; before it `20261224-094754_oilgas_exam`. USO, UNG and pair figures are the same in both.
- **Correction to the rule file** (frozen, so written here): "the change of contracts is still ahead" is not true for USO since February 2024. On the decision day it had already moved 46% (2024, 2025) and 84% (2026) of its money. Its good figures since 2024 are therefore mostly arithmetic; the page says so. For UNG, BNO and USO before 2020 a quarter is made on that day.
- **What we say:** the split is exact; the distance between two contracts tells a holder of UNG how far the fund will fall behind (both marks met on unseen years); for USO mark (a) was missed in 2020 to March 2024, when it held several months; no pair pays.
- **Live log:** `outputs/forward_log/oilgas.csv`, one line per fund and US day from 24 December 2026, written by the 7:15 AM run after everything else (`docs/operations/OILGAS_LOG.md`). It costs nothing and gives one independent case per fund and month. The evening log, the afternoon log and the paper log are untouched.
- Rejected: further versions of the pair; a rule for USO with its holdings of 2020 to 2023 (that time is over); a paid price source.

### D-095 — The rules of P25 are written down (hash)
- Date: 2026-12-24 · Phase: P25 · Decided by: agent on the user's standing permission (D-066, D-070, D-092).
- `config/screen_rule.md`, sha256 `2411abd6ef8362f28309fc87e816c043011fe096bc8975767d347fbd201755c6`. Committed before any corrected chance, relearned card or alarm version was computed with true outcomes; the code was tried on shuffled outcomes only. It is a second look: the shares per level, metal and market state were known, and the idea of using the market state comes from them.
- **Different from the plan:** few cases are pulled towards both metals together in the same market state, not towards the metal's own average, because silver had almost no cases of its own before October 2025.
- **Data check:** 6 of the 8 gold breakdowns and 1 of the 16 silver ones that began in 2026 last three days only because of the old NAV of 1 February 2026; one silver breakdown of 31 December 2025 only because of that of 1 January 2026. The definition stays; every main figure is also shown without them.

### D-096 — What P25 gave, what the review changed, and a trial log
- Date: 2026-12-24 · Phase: P25 · Decided by: agent on the user's standing permission (D-066, D-070, D-092), after one independent reviewer with own code.
- **By the written rule P25 fails:** the correction chosen on 2016 to 2023 (no market state, all years) meets none of the three marks; learning the card again does not beat it firmly; no version of the alarm meets its mark. Frozen card, levels, alarm and logs stay as they are.
- **What we say:** take HIGH seriously only while the market of that metal is tense (PRESSURE or ALARM). Since 2024 false HIGH evenings outside the storms 213 → 88, all 29 warned storm breakdowns kept, but whole false warnings only 111 → 77, and 3 of 4 warnings outside the storms and 16 of 67 of 2016 to 2023 would be lost. The reviewer pointed to it after the result was known: always say so.
- **Trial log against the letter of the rule:** the rule allowed a log only for the chosen version, and only if it beat today's card in gold and silver with the stretch left out; it did not (silver worse). The version with calm and tense apart, picked after the result, is logged all the same from the evening of 24 December 2026 (`outputs/forward_log/screen.csv`, `docs/operations/SCREEN_LOG.md`). It decides nothing, and the same lines judge the reading above. It is not shown as a chance on the dashboard; there stands only a count, calm and tense apart.
- **Changed after the review:** "no version halves the false alarms" (wrong for evenings); false evenings inside the storms are shown (calm and tense apart: 211 → 324); the unfavourable squared errors known on the day are shown (silver no gain, October 2025 worse); outside the storms silver HIGH was right in only 2 of 60 cases in a tense market; the small lead of the relearned card is gone when 75 trading days are left out after a storm.
- Rejected: showing a corrected chance now; changing the frozen levels; more versions (two events cannot tell them apart).

### D-097 — How P27 puts P23 to P26 together
- Date: 2026-12-24 · Phase: P27 · Decided by: agent on the user's standing permission (D-066, D-070, D-092) and the task of this chat.
- **Nothing new was searched.** Rule files, cards, live logs, limits and signals are unchanged.
- **One place for the figures of P23 to P26:** `esw.brief.added` reads them from the tables of those phases; dashboard, report and summary take them from there, so none is typed and none can differ.
- **First page "Now":** the afternoon signal with the age of its prices in minutes, whether one can still act, the last evening, three figures of the record, the state of the logs in one line. New pages: Contra trade, Units needed, US oil and gas ETFs. The risk page got the reading of P25 with its counts and its price. All ten old pages stay.
- **On a past evening the reading of HIGH stands folded away**, marked "not known on that evening", because it was found on 24 December 2026.
- **The split of the US funds runs to yesterday** (`data/desk/oilgas_split.parquet`): research rows to 16 November 2026 unchanged, after it the same code on the live store with the quoted prices that the oil and gas log downloads every morning. Only settled prices count.
- **Brief:** one new block since 24 December 2026, at most two dear funds told one by one, one more print size, so that it stays on one page. Older briefs are the same letter for letter.
- **One scorecard over all logs**, `reports/forward/all_logs.md`, last step of both daily runs; it can fail without harm. A day counts as "in time" only when both metals (or all three US funds) were answered; "partly" when some were. The evening log's line on metal or future is counted apart, because it waits for MCX's file of the next morning.
- **NSE's live fund value against the NAV** is compared there and in the brief by itself, from the first evening on.
- Rejected: showing the corrected chance or its hit rate on the dashboard (D-096); a calculator for the contra trade (it would invite use of a trade that does not pay); the good span alone for new units.

### D-098 — What the two reviews of P27 changed
- Date: 2026-12-24 · Phase: P27 · Decided by: agent, after two independent reviewers (figures with own code; every sentence as Mirae's quant and product head).
- **Figures:** all but two statements agreed. Wrong: "UNG fell 1% or more behind in 31 of 31 months" (it was 29; in all 31 by at least 0.8 points), and the result of the afternoon rule told as if it belonged to the evening rule "another gold ETF" (that one had +Rs 700, 16 of 19, in 2010 to 2023). Both corrected in report and summary.
- **How the results are told from now on, in addition to D-087, D-091, D-094, D-096:** 53 of 56 belongs to the same day, a day later it is 49 of 56. The test of the afternoon signal used the day's average price; without the closing half hour the same-day figure is about Rs 1,400 to 1,800. UNG since April 2024: 8 months, miss 1.18 against 3.98, always beside the good figure. New units: one block was enough on 31 of 40 days up to 2024, on none of 6 since 2025, and on 28 of the 31 the whole day's trading was worth less than the block. The reading of HIGH is for silver; in gold HIGH means little in either market. The chance at HIGH is never called "right on average".
- **Silver:** the afternoon signal names another silver ETF as information only, not as a candidate, on the page and in the brief. The log line itself is part of the frozen programme and stays; it says that silver is not proven.
- **Requirement table made stricter:** R13 and R16 CHANGED, B04 NOT DELIVERED (postponed by the user), the missing fund-of-funds route named in R09.
- Taken over from the reviewers: everything they called must-fix, and nearly all smaller points.

### D-099 — Three commits of 18 December now carry the user's name; new commit IDs
- Date: 2026-12-25 · Decided by: user (the aim: Claude no longer in the list of contributors on GitHub).
- Three commits of 18 December 2026 came from a Claude Code session in the cloud, which commits as "Claude". Their author is now Nakul. `main` and the tag `fallback-2026-12-23` were force-pushed, the old branch `claude/nifty-lamport-evokiw` (fully part of `main`) was deleted on GitHub.
- **Every commit since then has a new ID: 166 of 199.** Files, dates and messages are the same in every commit (compared one by one). Only author names and IDs changed.
- **IDs written before 25 December 2026** (live logs, `runs/`, manifests, records) stay as written; a record is not changed afterwards. `records/commit_ids_2026-12-25.csv` gives the new ID for each old one.
- The complete old history is kept outside the repository: `D:\Code\Mirae\ESW_old_history_2026-12-25.bundle` (open with `git clone <file>`). Never push it: Claude would be listed again.
- Rejected: changing the old IDs inside the logs (they are evidence); a `.mailmap` file (GitHub does not use it for its list).

### D-100 — The project is finished; study and improvements follow
- Date: 2026-12-25 · Decided by: user: "well yeah i guess the project is finished but i only know like 10% of it".
- MI-12 part C done, P22 and P27 VERIFIED, tag `v3.0-research-complete`. P23 stays IMPLEMENTED until five afternoons in a row were in time.
- What the yes does not say: that the user has read report and summary in full. They will study every part before making the presentation, and may ask for repairs and improvements. The tag marks a state, it closes nothing. A change after it is logged as before; a new release gets a new tag (`v3.1-...`), the old one is not moved.
- The rules stay: lockboxes used up, live logs only grow, nothing for Mirae before the user asks.

### D-101 — The cloud move must be free; what the check of the plan changed
- Date: 2026-12-25 · Decided by: user ("wont be paying any money, everything has to be free"); the rest by the agent. The move itself has **not** been started.
- **Free: yes.** GitHub gives 12 dollars' worth of computing a month to a private project on the free plan; we need about half of it (an estimate). Without a payment card nothing can be billed, the runs just stop. Never add a card.
- **Changed in `docs/operations/CLOUD_MOVE.md`:** all three runs move together, also the 2:32 PM run; the timer is cron-job.org (free), because GitHub's own timer started other projects 4 to 9 hours late in the week before Christmas; folders of P23 to P27 added; what must be carried from run to run; commits in the user's name (D-099).
- **Rejected:** a rented server (costs money); Oracle's free server (asks for a payment card, may be switched off when idle), unless the user wants it.
- If a data source refuses GitHub's computers and there is no other free way, the runs stay on the laptop and gaps are accepted.

### D-102 — The cloud move has started; how the trial is run
- Date: 2026-12-25 · Decided by: user ("start the cloud move", which was also the yes to uploading the data of the guide to the private project); the details by the agent.
- **Trial first.** The cloud writes to the branch `cloud-test`, the laptop to `main`. After five trading days side by side the user decides about the switch.
- **Invesco refuses GitHub's computers (HTTP 406). Accepted, no trick around it**, as with MCX. Lost: the NAVs of DBC, DBA and DBO, which never had a line of their own. A trial without them gave the same lines for 24 December. Rejected: imitating a browser more closely; staying on the laptop because of three side funds.
- A cloud run with a problem ends as failed, so that GitHub sends a mail. The missing line on metal or future in the evening is normal and is no failure.
- The packed data keep their last 4 versions; a run that breaks off does not replace them.
- Morning run at 7:15 AM as on the laptop, not at 7:05 AM: a run takes under 2 minutes there.

### D-103 — The project is to become public; what is kept on the laptop only
- Date: 2026-12-29 · Decided by: user ("just gitignore all the important stuff that shouldnt be made public. I need to make this particular repo public only"). Changes D-077 once the switch is made. **Not public yet.**
- **Taken out of the project, local copies kept, in `.gitignore`:** `archive/` (old drafts, some name people of Mirae); test files with prices of IBJA, MCX and Tiingo; `runs/*/units_signal_days.csv` (daily prices with domestic spot). One first name in an older entry of this file was replaced by the role.
- **Rule on data eased** (user, same day: "the project rule seems dumb really you can edit it"; changes the sentence "never committed or redistributed" of D-004): small extracts and tables made from prices are no obstacle, so old versions of them in the history need no cleaning. The sources' own terms do not change with our rule; for the whole price sets in the releases the user decides.
- **Stays, on the user's word:** the summary of the meeting of 16 December (roles only, no names).
- **`.gitignore` does not reach** the old versions in the history or the two releases with the packed data (`store`, `live`), which the cloud trial needs. The releases need a decision before the switch; cleaning the history is optional (I-064).
- Tests that need the removed files are skipped where the files are missing; the P01 test no longer asks for the Tiingo file.

### D-104 — The project is public; everything else stays as it is
- Date: 2026-12-29 · Decided by: user ("just leave it as it is, the repo has been made public, dont break anything now, i do not want to ruin our results"). The user made the switch. Replaces the private part of D-077.
- The two data releases and the history are left as they are; the open choices were put to the user before. The cloud trial goes on unchanged.
- From now on everything pushed, and the protocol of every cloud run, can be read by anyone.
