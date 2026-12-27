# Manual Actions Tracker

Guides: [`docs/manual/`](../docs/manual/MI-00_Index.md). Workflow: [`docs/process/Documentation_Logging_and_Phase_Gates.md`](../docs/process/Documentation_Logging_and_Phase_Gates.md) §8.

Statuses: `NOT_NEEDED_YET` · `REQUESTED` · `IN_PROGRESS_USER` · `DONE` · `VERIFIED` · `DECLINED` · `NOT_APPLICABLE`

| MI | Title | Needed by | Required? | Status | Requested | Done | Verified | Items / notes |
|---|---|---|---|---|---|---|---|---|
| MI-01 | Commit policy; optional GitHub remote | P00 | Decision required | VERIFIED | 2026-11-17 | 2026-11-17 | 2026-11-17 | D-003: commit + push after every phase; simple messages. Remote `origin` = github.com/drachmacollector/ETF-Liquidity-Prediction (confirmed reachable, `main` in sync) |
| MI-02 | Tiingo API key | P01/P04 | Required (unless fallback chosen) | VERIFIED | 2026-11-17 | 2026-11-17 | 2026-11-17 | Key in `.env`; `/api/test` and `/tiingo/daily/gld` return 200 (needs `Content-Type: application/json`) |
| MI-03 | FRED API key | P06 | Optional | NOT_NEEDED_YET | | | | CSV downloads work without a key (P01) |
| MI-04 | Manual US issuer downloads | P04 | **Essential items required** (D-009) | VERIFIED (essentials) | 2026-11-17 | 2026-11-17 | 2026-11-17 | Rows 1–3 done and checked (USO, UNG from 2009-01-02; GREK from 2015-04-13, covers the 2015 Athens closure). Extra: BNO, CPER. Rows 4–10 remainder: no user action needed now; P04 tries them automatically (D-010) and re-requests only what fails |
| MI-05 | Manual India data downloads | P05 | Required for Layer 1 | VERIFIED | 2026-11-17 | 2026-11-17 | 2026-11-17 | MCX polled spot, Ahmedabad: gold (10 g) 2005-06-06 → 2026-11-17, 14,679 polls on 5,758 days; silver (1 kg) 2005-05-14 → 2026-11-17, 14,739 polls. IBJA 30-day PDF kept as a cross-check. Bhavcopy row (optional) not needed: NSE archive now scripted from 2007 (D-010) |
| MI-06 | WRDS/CRSP access check | P01/P04 | Optional | DECLINED | 2026-11-17 | 2026-11-17 | 2026-11-17 | User: institution not registered with WRDS. Decision D-011 (free sources only) |
| MI-07 | Data terms-of-use acceptance | P01 | Required | VERIFIED | 2026-11-17 | 2026-11-17 | 2026-11-17 | D-004: blanket research-use acceptance; sources prohibiting automation become manual-only; EDGAR uses a generic identifier. Summary for the record: `reports/data/terms_of_use_summary.md` |
| MI-08 | Incident catalogue review | P03 (entry condition of **P14** in the v2.0 plan; D-016) | Required | VERIFIED | 2026-11-18 | 2026-12-17 | 2026-12-17 | Completed in `reports/catalogue/MI08_review.md` and D-035. Russia = STL; India COVID = MKT. Three >20-day analogue-anchor shifts retained as data-onset anchors. Existing rows cover EFP, USO, India gold 2013, India silver 2025, and metals crash 2026; `INC-US-2020-WTI-NEGATIVE` added as a distinct BAS event overlapping USO. Follow-up D-036: the review was done by AI assistants (GPT-6 Luna, re-checked by Claude) at the user's delegation; rows marked `ai_reviewed_user_delegated`; new `incident_layer` column; WTI row now lists USO, USL, DBO. |
| MI-09 | India duty and regulatory fact verification | P02; cost rows by P16 | Required for flagged rows | VERIFIED (P02 items) | 2026-11-17 | 2026-12-17 | 2026-12-17 | P02 items audited in `reports/data/MI09_verification.md` and D-035. Verified rows updated; unresolved D1/D5 and B1 historical/B2 remain `n` and excluded. Trading-cost C-items are deferred: P12 has not created `reference/cost_schedule.csv` or listed C-items yet. Follow-up D-036: D5 resolved by a documented assumption (3% education cess to 1 Feb 2018); duty verified from 17 Jan 2012 onwards. D1 resolved 2026-12-22 (D-047). Still open: B1, B2 (not blocking). C-items will be added in P12. |
| MI-10 | Stakeholder validation conversation | P11 | Optional | VERIFIED | 2026-12-03 | 2026-12-16 | 2026-12-17 | Done through the 16 Dec 2026 Mirae Asset review (D-032; `docs/stakeholder/Meeting_2026-12-16_Summary.md`). Alert budgets not discussed: defaults stay assumptions; open questions moved to MI-14. Earlier note: Part A was frozen with the default alert budgets (≤ 1 HIGH chain per ETF-quarter, ≤ 1 WATCH+ per ETF-month), stated as assumptions. Reply "MI-10 skipped" to keep them, or give the conversation notes (guide MI-10); input changes A4 and re-hashes Part A before MI-11 |
| MI-11 | Pre-registration sign-off; lockbox authorisation (US 2020+, India 2024+) | P18→P19 | Required (hard gate) | VERIFIED | 2026-12-23 | 2026-12-23 | 2026-12-23 | **Signed for the US and India part 1** (D-063); part 2 authorised by the user on the same day (D-066). Opened on 2026-12-23 (P19), part 2 with the user's written go-ahead of the same day. |
| MI-12 | Brief and signal wording review; final sign-off; optional hosting | P21/P22 | Review required | DONE (A 2026-12-23, C 2026-12-25); B on hold | 2026-12-23 | 2026-12-23 | | Part A: the user read brief and dashboard on 2026-12-23: "they look good enough. dashboard too". No change asked for. Part C: read `reports/final/Summary_2page.pdf` and skim `Technical_Report.pdf`; the deck is postponed (D-078). Part B: host the dashboard, yes or no? Recommendation no: it would show prices that are free for research only. Answer to part C, 2026-12-25: "well yeah i guess the project is finished", with the note that the user knows about 10% of it so far, will study it in detail and may ask for improvements (D-100) |
| MI-13 | MCX futures by hand | P12 | Fallback, not needed any more | VERIFIED | 2026-12-22 | 2026-12-22 | 2026-12-22 | The user's 2023 export confirmed the public sources exactly (254 of 254 days). Gold and silver are complete from public sources (D-042, D-046) |
| MI-14 | Mirae input on trades, costs, signal wording, alert budgets | Before the P16 freeze | Optional, recommended | DECLINED (for now) | 2026-12-17 | | | Guide MI-14: eight questions for the Head of ETF Products / Quant Analyst; answers go into Part A v2 | User, 2026-12-22: Mirae can only be asked after the second presentation, once the project is built. Until then every other source and stated assumptions are used (D-043) |
| MI-15 | Gold trading-cost screenshots | P18, before MI-11 | Optional, recommended | DONE (round 1); round 2 optional | 2026-12-23 | 2026-12-23 | 2026-12-23 | Guide MI-15; details below | |
| MI-16 | Move the daily run from the laptop to GitHub | after P22 | Optional, recommended | DONE by the user 2026-12-27 (key, token, timer); VERIFIED only when all three runs have come at their time. Open: yes or no to the switch after five trading days | 2026-12-25 | 2026-12-27 | | Guide: [`docs/operations/CLOUD_MOVE.md`](../docs/operations/CLOUD_MOVE.md) §2. The project is private since 2026-12-23 |

## Item lists

### MI-04 — US fund NAV histories (requested 2026-11-17)

Guide: [`docs/manual/MI-04_Manual_US_Issuer_Downloads.md`](../docs/manual/MI-04_Manual_US_Issuer_Downloads.md). Save each file **without opening and re-saving it in Excel**. Put it in the folder shown, keeping the ticker at the start of the file name. Download the longest history offered.

| # | Priority | Ticker(s) | Where | What to click | Save to | Done |
|---|---|---|---|---|---|---|
| 1 | **Essential** | USO | https://www.uscfinvestments.com/uso | "Download Historical NAV Performance" (CSV, e.g. `uso-historicalnav-YYYYMMDD.csv`) | `data/manual_drop/us_iss_uscf/` | [x] 2026-11-17 |
| 2 | **Essential** | UNG | https://www.uscfinvestments.com/ung | same button | `data/manual_drop/us_iss_uscf/` | [x] 2026-11-17 |
| 3 | **Essential** | GREK | https://www.globalxetfs.com/funds/grek/ | NAV / price history download (longest range) | `data/manual_drop/us_iss_globalx/` | [x] 2026-11-17 (premium/discount file; NAV = price − premium) |
| 4 | High | BNO, UGA, USL, UNL | https://www.uscfinvestments.com/bno (then /uga, /usl, /unl) | same button | `data/manual_drop/us_iss_uscf/` | BNO [x]; others → P04 automation |
| 5 | Medium | CPER, USCI | https://www.uscfinvestments.com/cper , /usci | same button | `data/manual_drop/us_iss_uscf/` | CPER [x]; USCI → P04 automation |
| 6 | Medium | ASHR | https://etf.dws.com/en-us/ASHR-harvest-csi-300-china-a-shares-etf/ | NAV history download | `data/manual_drop/us_iss_xtrackers/` | [ ] |
| 7 | Medium | DBC, DBA, DBO, BKLN | invesco.com/us fund pages | "Prices & Performance" → historical NAV/price | `data/manual_drop/us_iss_invesco/` | [ ] |
| 8 | Medium | SIVR, PPLT, PALL | abrdn US ETF pages (search "abrdn Silver ETF Trust SIVR") | NAV history download | `data/manual_drop/us_iss_abrdn/` | [ ] |
| 9 | Low | CORN, WEAT, SOYB | teucrium.com fund pages | NAV history | `data/manual_drop/us_iss_teucrium/` | [ ] |
| 10 | Lowest (optional) | BND, VOO | investor.vanguard.com fund pages | "Price & performance" → historical prices (NAV and market price) | `data/manual_drop/us_iss_vanguard/` | [ ] |

Rows 6–10 and the rest of rows 4–5: **no action needed now** — P04 tries them automatically (D-010).

When done, tell the agent which rows you completed (e.g., "MI-04 rows 1–5 done"). If a site offers only recent history, download what is there and say so.

### MI-05 — Indian domestic gold and silver price history (requested 2026-11-17)

Guide: [`docs/manual/MI-05_Manual_India_Data_Downloads.md`](../docs/manual/MI-05_Manual_India_Data_Downloads.md).

| # | Priority | What | Where | Save to | Done |
|---|---|---|---|---|---|
| 1 | **Required** ✔ | Domestic **gold** daily price history, as far back as offered (ideally 2007 → today) | MCX "Spot Market Price" (or MCX Bhavcopy near-month GOLD futures); otherwise IBJA rates | `data/manual_drop/in_spot/` named `MCX_GOLD_<spot-or-bhav>_<from>_<to>.<ext>` or `IBJA_GOLD_<AM-or-PM>_<from>_<to>.<ext>` | [ ] |
| 2 | **Required** | Domestic **silver** daily price history (ideally 2021 → today; earlier if easy) | same | `data/manual_drop/in_spot/` with `SILVER` in the name | [ ] |
| 3 | Optional | NSE bhavcopy for 2010–2015 (only if you want pre-2016 Indian prices beyond yfinance) | NSE "All Reports" archives | `data/manual_drop/in_bhav/` | [ ] |

Tell the agent which source you used and the earliest date you could get.

### MI-06 — WRDS/CRSP check (optional, requested 2026-11-17)

Reply "WRDS: yes" or "WRDS: no" after checking with your institution (guide: [`docs/manual/MI-06_WRDS_CRSP_Access_Check.md`](../docs/manual/MI-06_WRDS_CRSP_Access_Check.md)). If yes, the agent will send the exact query specification.

### MI-09 — India import-duty and price-band facts (requested 2026-11-17)

Guide: [`docs/manual/MI-09_India_Duty_and_Regulatory_Fact_Verification.md`](../docs/manual/MI-09_India_Duty_and_Regulatory_Fact_Verification.md). The agent confirmed the 2012, 2019, 2021, 2023 and 2024 Budget changes and the NSE September 2026 band rules from primary documents. These items rest only on press reports or listings. Reply one line per item: `D3: confirmed`, `D6: corrected to 1 Jul 2022`, or `could not confirm`, with the URL you used. CBIC's notification site does not answer scripts; the gazette (https://egazette.gov.in) or CBIC (https://taxinformation.cbic.gov.in) usually has the notification text.

| Item | Table / row | Fact to confirm | Where to look |
|---|---|---|---|
| D1 | `duty_india` gold & silver 2007-01-01 → 2012-01-16 | Specific duties before 17 Jan 2012 (gold Rs per 10 g; silver Rs per kg) and the dates they changed (reported: gold Rs 100 → 200 → 300; silver Rs 1,000 → 1,500) | Budget speeches 2008–2011; CBIC tariff notifications |
| D2 | gold 2012-01-17 → 2012-03-16 (2%); silver 2012-01-17 → 2013-08-12 (6%) | Notification 02/2012-Customs (16 Jan 2012, in force 17 Jan 2012): gold 2%, silver 6% ad valorem | CBIC / e-gazette |
| D3 | gold 2013-01-21 → 2013-06-04 | Gold 4% → 6% from 21 Jan 2013 (notification number) | CBIC / e-gazette |
| D4 | gold 2013-06-05 → 2013-08-12 | Gold 6% → 8% from 5 Jun 2013 | CBIC / e-gazette |
| D5 | gold & silver 2013-08-13 → 2019-07-05 | 10% from 13 Aug 2013; whether education cess or SWS added to the effective rate in 2013–2019 | CBIC / e-gazette |
| D6 | gold 2022-06-30 → 2024-07-23 | Notification 33/2022-Customs: effective 30 Jun or 1 Jul 2022; total 15% (12.5% BCD + 2.5% AIDC, SWS nil) | CBIC / e-gazette / PIB |
| D7 | gold & silver from 2026-05-13 | Reported Notification 16/2026-Customs: 10% BCD + 5% AIDC = 15% from 13 May 2026 | CBIC / e-gazette / PIB |
| B1 | `band_regimes_india` NSE & BSE, all groups, 2007-01-01 → 2026-09-06 | Before Sep 2026: fixed ±20% band on T-2 NAV — since when, and whether it differed earlier | NSE/BSE circulars (ETF price bands) |
| B2 | NSE `international` from 2026-09-07 | Whether overseas equity ETFs follow the equity rule (±10%, 5% flex to ±20%) under NSE circular 122/2026 (OQ-11) | NSE circular 122/2026; SEBI circulars of 15 Jun and 28 Aug 2026 |
| B3 | BSE `gold_silver` 2026-02-01 and 2026-02-02 → 2026-09-06 | BSE moved gold/silver ETF bands to T-1 NAV on Sunday 1 Feb 2026 "for today only"; reverted on 2 Feb? Did NSE do the same? | BSE notices of 1 Feb 2026; NSE circulars |
| B4 | BSE `gold_silver` from 2026-09-07 | BSE circular implementing the same SEBI rules (date, bands) | BSE notices |

### MI-13 — closed 2026-12-22

Nothing to download. Gold from Jul 2013 and silver from Jan 2014 come from public sources (D-046). The user's "Detail report" for 2023 proved them right.

### MI-09 — Trading-cost items (C-items, added 2026-12-22; not blocking)

Rows with `verified = n` in `reference/cost_schedule.csv` (C1-C22, C25), `contract_spec.csv` (C23) and `settlement_method.csv` (C24). Only the first two move results:

| Item | What is needed | Who |
|---|---|---|
| C1, C2 | Real brokerage per side: gold/silver ETFs (assumed 5 bps) and MCX futures (assumed 2 bps) | Public tariffs now; Mirae after the second presentation |
| C3-C25 | Older exchange, SEBI and tax rates, stamp duty before July 2020, MCX margins, US fee assumptions. Each is worth well under 1 bp per trade except margins | Agent, as sources turn up |

### MI-15 — Gold trading-cost screenshots (round 1 done 2026-12-23; round 2 optional)

Guide: `docs/manual/MI-15_Gold_Trading_Cost_Screenshots.md`. Files go to `data/manual_drop/trading_costs/`. Round 1 any day, round 2 from 28 Jan to 4 Feb 2027. Checked on 23 Dec 2026: the public pages of Rupeezy and Groww show no buy and sell prices without a login; Kite's depth screen is documented, but not whether MCX needs the commodity segment.

Round 1 received and checked: two screenshots of MCX's own quote page (February and April 2027, 10:58 IST) and Augmont's list price (10:56:03 IST; date from the file). MCX's public page shows five levels without an account, so no broker app is needed. Results: F39. Still useful: the same two MCX screenshots from 28 Jan to 4 Feb 2027, and a price for large amounts of metal. Reminders are set in the user's Claude account for 28 Jan, 1 Feb and 3 Feb 2027, 15:00 IST.
