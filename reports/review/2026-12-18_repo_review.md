# Repository review, 18 December 2026

| Field | Value |
|---|---|
| Purpose | Find outstanding tasks, things to improve in finished work (P00–P11), and later tasks that can be done now without getting in the way of P12 |
| Where it was done | A cloud copy of the repository. The data (`data/raw`, `data/curated`, `data/derived`) live only on the user's laptop, and this copy cannot reach the data websites. Nothing was downloaded, rebuilt or changed |
| Rules respected | No held-out (lockbox) data looked at; no frozen definition changed |

## 1. Summary

- **The code is in good shape.** Lint and formatting are clean, all 162 unit tests pass, the reference tables and the incident catalogue validate with no errors, and no documentation link is broken.
- **There is one integrity gap to close before P16.** The code guard that protects the held-out data does not yet know the new India split (development up to 2023, held out from 2024). For now it blocks *all* Indian data, which is safe but too strict for the new plan.
- **There are a few small fixes.** Tests that need data fail instead of skipping when the data are missing; one library the code needs is not declared; there is a coming pandas deprecation; a few notes are out of date.
- **There are two data gaps worth fixing on the laptop:**
  - The largest Indian gold ETF (GOLDBEES) has prices from 2007 but NAV only from November 2016.
  - Mirae's own gold and silver ETFs have less than one year of history inside the India development period.
- **A good amount of later work can be done now, from here, without data.** This covers the reference tables (trading costs, contract specs, expiry rules) and the pure calculation code, each with its own tests: the basis maths, the reversion targets, the trade cost model and backtest engine, the four-period data guard and the wording guard. None of it gets in the way of the P12 downloads on the laptop.

## 2. Health check: what was run

| Check | Result | Comment |
|---|---|---|
| `ruff check .` | Clean | |
| `ruff format --check .` | Clean (159 files) | |
| Unit tests (`tests/unit`) | **162 passed**, 1 skipped | Run with the exact library versions in `uv.lock` |
| Acceptance and integration tests | 37 passed; 28 failed or errored | Every failure is "file not found" for data that live on the laptop. Expected here, but see finding F2 |
| `esw reference validate` | 0 errors, 2 warnings | The warnings are the known unverified duty and band rows (MI-09 D1, B1, B2) |
| `esw catalogue validate` | 0 errors | |
| Markdown links in `docs/`, `records/`, `reports/` | 0 broken | |
| Look-ahead patterns in feature and pricing code | None found | The only forward-looking code is in the data-quality flags of curation, which is allowed (cleaning, not features) |

## 3. Findings in finished work (P00–P11)

| ID | What | Why it matters | Fix | Size |
|---|---|---|---|---|
| **F1** | The held-out data guard (`esw.evaluation.dataset.build`) knows only the US split. Any Indian request needs `frozen=True`. `config/settings.yaml` has no `INDIA_DEV_END` / `INDIA_LOCKBOX_START`, although D-028 froze them | Today this is safe, because it blocks everything. But P14–P17 need Indian development rows (up to 2023), and someone may be tempted to pass `frozen=True` to get them, which would also open 2024+. The guard should allow India up to 2023, block 2024+, and apply the cross-market rule for pooled models | Add the four periods (US dev, US lockbox, India dev, India lockbox) to the guard and to the settings, with tests on both sides of each boundary. This is P16 task T16.1, brought forward | Small |
| **F2** | 28 acceptance and integration tests fail with "file not found" when the data folders are absent | A fresh copy of the repository looks broken. It also rules out an automatic test run on GitHub | Skip data-dependent tests, with a clear reason, when the data folders do not exist. On the laptop nothing changes: they still run and must pass | Small |
| **F3** | The MCX spot parser uses `pandas.read_html`, which needs `lxml`. `lxml` is not a declared dependency: it only arrives through the optional `yfinance` extra | Installing without that extra breaks the MCX spot parser (seen here) | Add `lxml` to the dependencies in `pyproject.toml` and refresh `uv.lock` | Tiny |
| **F4** | `f9_calendar.py` uses `dt.dayofweek`, which pandas has deprecated and will remove in pandas 4 | It would break the calendar features on a future upgrade | Rename it to `day_of_week`. The values are identical, so the feature panels do not change | Tiny |
| **F5** | Out-of-date text: (a) the dashboard stub `app/streamlit_app.py` points to an archived plan document; (b) `settings.yaml` says the alert thresholds are "set in P12" (now P17); (c) in `records/ISSUES.md`, I-008 is marked resolved but sits under "Open", while "Resolved" says "None yet"; (d) the MI-05 item boxes are unticked although MI-05 is VERIFIED | Confusing for anyone resuming the project | Correct the text. No behaviour changes | Tiny |
| **F6** | The 17 December rebuild runs (`20261217-*`) were made from uncommitted changes (`+dirty` in `runs/registry.csv`) | Those runs cannot be tied to an exact code version. They are not wrong, just harder to reproduce | Nothing to fix now. From here on, commit before running a build. P22 rebuilds everything anyway | — |
| **F7** | The v2.0 parameters (Spec §4.23: `HORIZONS`, `ELEV_Z`, `REV_FRAC`, `ROLL_DAYS`, `HOLD_MAX`, `PEER_GAP_BPS`, `CAP_FRAC`, …) are not yet in `settings.yaml` | The new code (P13–P16) will need them. If each module hard-codes its own copy, the values can drift apart | Add them now as a `params_v2` block marked "draft, frozen at P16". The values are copied from the spec, not changed | Tiny |

## 4. Data gaps (only fixable on the laptop)

| ID | Gap | Effect | What would fix it |
|---|---|---|---|
| **D1** | **GOLDBEES** (Nippon, the largest Indian gold ETF): prices from 2007, NAV only from 7 Nov 2016 (I-003). **IDBIGOLD/LICMFGOLD**: prices from 2011, NAV only from Jul 2023 | The India development period (2014–2023) loses about 3 years of the biggest gold fund and about 9 years of a second one | Look up the predecessor ISINs (already in `symbol_history`) in AMFI `all_for_date` snapshots (e.g. 2012, 2015, 2018) to find the old scheme codes, then join the NAV histories. Needs AMFI access, so it's a laptop job |
| **D2** | **Mirae's own funds start late.** The Mirae gold ETF starts Feb 2023 and the silver ETF Jun 2023. Every Indian silver ETF starts in 2022 or later | Mirae's funds have under one year in the India development period; almost all their history is in the held-out 2024+ period. Silver has only about 2 years of development data | Not fixable. Models for Mirae's funds will have to learn from peer funds pooled together, and P19 will test them on Mirae's own 2024+ data. Worth saying plainly to Mirae up front |
| **D3** | USO and UNG have no daily shares outstanding (I-001) | Creation-activity features are missing for the two main US oil and gas funds | Less important under v2 (basis and reversion targets). Keep it as a known limitation unless USCF's page feed gives the series |

Possible tidy-up: open questions OQ-05, OQ-10, OQ-19 and OQ-24 may already be answered by work done in P07–P08 (for example, the 37 verified Indian unit splits). They should be checked and closed with evidence, on the laptop where the data are.

## 5. Work that can be done now, from here, without blocking P12

These items need no data and no downloads. They are either reference tables built from published rules, or calculation code tested on small made-up examples. The laptop then only has to run them on the real data.

### Group A: quick fixes (F1–F5, F7)

About one short session. F1 is the important one.

### Group B: P12 reference tables, from web research (primary sources first, every row with a `verified` flag and a source link)

| Item | Phase task | Note |
|---|---|---|
| `reference/cost_schedule.csv`: dated Indian and US trading costs (STT, CTT, stamp duty, exchange and SEBI fees, GST, borrow fee assumptions) | T12.7, OQ-31 | A first search shows the press disagreeing on whether the Budget 2026 STT rise applied to commodity futures or only to equity derivatives. That is exactly why each row needs the Finance Act or exchange circular, not news. Rows that can't be confirmed go to MI-09 as C-items |
| `reference/contract_spec.csv`, `settlement_method.csv` and the expiry rules: MCX gold and silver contracts (all sizes), COMEX gold and silver, NYMEX WTI and natural gas | T12.4 | The COMEX and NYMEX expiry calendars can be generated from the published rules. The MCX rules are marked for a cross-check against the futures data on the laptop (last trading day equals the last date with prices) |
| New FRED series in `reference/series_catalogue.csv`: `DTB3`, `SOFR`, `DFF`, `DFII10`, `T10YIE`, and gold and oil volatility `GVZCLS` and `OVXCLS` (used by P15) | T12.3 | The existing FRED downloader then fetches them on the laptop with no new code |

### Group C: later-phase calculation code, each with unit tests on small made-up examples

| Item | Phase task | What it gives |
|---|---|---|
| Basis maths: fair futures price, mispricing, implied rate, carry spread, term slope, backwardation run, near-contract choice with the roll and expiry exclusions | P13 T13.2 (§4.16) | Ready to run as soon as the MCX futures data arrive |
| Waterfall maths: each link term and the check that they multiply back to the total (residual under 1 bp) | P13 T13.1 (§4.15) | Same |
| Reversion targets `rev_h`, `rev_full_h`, `dprem_h`, with exactly the four test cases the plan lists | P14 T14.1 (§4.17) | The headline target ("will this premium come down?") |
| Trading module: cost model and backtest engine, tested on the two hand-worked examples the plan asks for (Indian T-RICH with CTT and stamp duty; US T-CHEAP with borrow fee), plus no-look-ahead tests | P14 T14.4, P16 T16.3 (§4.19) | The engine that will produce the "average earning per signal" number |
| Wording guard: one standard disclaimer and a scanner that fails on banned words ("guaranteed", "risk-free", …) | P18 T18.1, P21 T21.5 (§4.21) | Keeps every later output compliant automatically |

### Group D: one item that needs your approval

**Write the rule-based bucket score (B-RULE) now.** P16 says it must be fixed "before any outcome is examined". Now is the cleanest moment for that, because no v2 outcome has been looked at yet. Writing it now and recording its hash makes the comparison "did the model beat simple rules?" harder to doubt later. Because it becomes a pre-registered item, it needs your yes.

### Group E: calendar facts

Verified Akshaya Tritiya dates for 2007–2026, with sources (OQ-38, P15 T15.4, pitch item P07). The wedding-season definition is less clear-cut: I would propose one with sources and log it as a decision.

### Optional: automatic checks on GitHub

A small GitHub Actions workflow that runs lint and the unit tests on every push. It needs F2 first.

## 6. What I would not do from here

- Anything that needs the data: P12 downloads and parsers that must be tested against real files, building P13 tables, running any model or backtest.
- Any change to a frozen definition or parameter without your approval.

## 7. Working alongside the laptop

To avoid two sessions doing the same thing: this cloud session takes Groups A–C and E (plus D if approved), and the laptop takes downloads, parsers and builds. Each piece is pushed to `main` in small commits; pull before each laptop session. The only files both sides might edit are the records (`PROGRESS_LOG.md`, `STATUS.md`). Those are text appends and easy to merge.

*Model estimate for internal research. Not investment advice.* (No model results are in this report; the line is included by convention.)
