# Pre-Registration: ETF Arbitrage-Stress Early Warning System, commodity-first direction

> Part A is frozen. Any later change needs a logged decision and a new hash, and is impossible after sign-off (MI-11).
>
> Written in P16 by `esw prereg` (Part A v2; v1 of P11 is archived in `config/archive/`, D-031). Part B follows in P17,
> the explainability appendix in P18, sign-off (MI-11) before any held-out year is opened. Model estimate for internal
> research. Not investment advice.

## Part A: Data, questions, procedures, measures, pass marks (P16)

### A1. Data and universe
- `DATA_CUTOFF`: 2026-11-16
- Funds, by tier and group (System Specification §5.1). US:
  - core: US_COMM_FUT (15): BNO, CORN, CPER, DBA, DBC, DBO, GSG, SOYB, UGA, UNG, UNL, USCI, USL, USO, WEAT
  - core: US_COMM_PHYS (4): GLD, GLDM, IAU, SLV
  - contrast: US_BOND (8): AGG, BKLN, EMB, HYG, JNK, LQD, MUB, TLT
  - control: US_CTRL (5): DIA, IVV, IWM, QQQ, SPY
  - contrast: US_INTL (9): EEM, EWH, EWJ, EWW, EWZ, FXI, GREK, INDA, TUR
- India:
  - core: IN_GOLD (26): AONEGOLD, BBNPPGOLD, BSLGOLDETF, CHOICEGOLD, CRMFGETF, EGOLD, GOLD1, GOLD360, GOLDADD, GOLDAXIS, GOLDBEES, GOLDBETA, GOLDCASE, GOLDETF, GOLDIETF, GROWWGOLD, HDFCGOLD, IVZINGOLD, LICMFGOLD, MGOLD, MOGOLD, QGOLDHALF, RELGOLD, SBIGOLD, TATAGOLD, UNIONGOLD
  - core: IN_SILVER (16): ESILVER, GROWWSLVR, HDFCSILVER, MOSILVER, SBISILVER, SILVER, SILVER1, SILVER360, SILVERADD, SILVERAG, SILVERAXIS, SILVERBEES, SILVERBETA, SILVERCASE, SILVERIETF, TATSILV
  - control: IN_CTRL (6): BANKBEES, JUNIORBEES, NIFTYBEES, NIFTYETF, SBINIFTY50, SENSEXIETF
  - monitor: IN_DEBT (17): ABGSEC, BBETF0432, EBBETF0430, EBBETF0431, EBBETF0433, GILT10BETA, GILT5BETA, GILT5YBEES, GSEC10ABSL, GSEC10IETF, GSEC10YEAR, GSEC5IETF, LICNETFGSC, LTGILTBEES, LTGILTCASE, MOGSEC, SBI10YGILT
  - monitor: IN_INTL (6): HNGSNGBEES, MAFANG, MAHKTECH, MASPTOP50, MON100, MONQ50
- Excluded funds and reasons: `reference/instruments_*.csv`, column `exclude_reason`.
- Futures: MCX gold and silver (all contracts from May 2015; before that the nearest contract only: gold from Jul 2013, silver from Jan 2014), COMEX gold and silver (front month), NYMEX oil and gas. **NYMEX is description only:** its spot prices are published about ten days late, so a 1 to 5 day forecast would be over before it could be made.
- Reference files (SHA-256, LF line ends):
  - `reference/cost_schedule.csv`: `4cb9c769774bf5e620f45eeae4132c6224ef352a533b3bf9a69032326a19d746`
  - `reference/spread_evidence.csv`: `e44ad8d2c3350dbce6deefa28e27ad2a9d73c32e4436feab72f4eff3987c8c94`
  - `reference/expiry_calendar.csv`: `7ed0d0b018de7db0da921691279be9fc41d6bef85005ff745a17c14dec43a94f`
  - `reference/instruments_us.csv`: `42f77a2e672d02c2adde5a9542941e132e79ba610a75c1b7c976e837561df92d`
  - `reference/instruments_in.csv`: `a2bdc694327926fd7e543c24c9d87eba2f6cdde98a62601546c839bcb5337cbc`

### A2. Questions
- **Unusual premium** (`E`): |z| at least 2, outside the range of the last year, and at least 30 bps from normal (§4.17.1). **Closes** (`rev_h`): at least 50% of the distance to normal is gone within h trading days, h in [1, 3, 5]. Main horizon: 5 days.
- **Lasting breakdown** (`y_h`): label parameters `ABS_FLOOR_BPS` 200.0, `K_MULT` 3.0, `PERSIST_MIN` 3, `GAP_BRIDGE` 1, `BASE_WIN/MIN` 60/40, `SCALE_WIN/MIN` 250/120, `SCALE_FLOOR_BPS` 5.0, `FREEZE_MAX` 60, `COOLDOWN` 5. With creation and subscription stops: `y_comp_h`, shown beside it.
- **Indian premium over import cost** (`lp_rev_h`) and **futures mispricing** (`bas_rev_h`): the same rule on those gaps; never across a contract change; the last 2 days before expiry are left out; futures pooled by exchange (D-050).
- **Change in bps** (`dprem_h`): 10%, 50% and 90% points.
- **Trades** (§4.19, with the corrections of D-040):
  - Main trade: an Indian gold or silver ETF against the near MCX future. ETF dear: sell ETF, buy future (needs units already held). ETF cheap: buy ETF, sell future.
  - Signal on day t, entry at the close of t+1. Exit **one close after** half the gap has closed, or after 20 trading days.
  - Only if the premium itself and its distance from normal point to the same side, and the fund trades at least Rs 10 lakh a day (middle value of 20 days). One open trade per fund and side.
  - Profit is measured in traded prices, after taxes, fees, measured ETF trading costs, futures spread, contract changes, margin and funding. Order size Rs 1 lakh (measured costs); Rs 10 lakh is shown beside it (extrapolated costs).
  - Also reported, not tested: shorter holding times [1, 3, 5] and 10 days; pairs of ETFs; futures mispricing; buyers who wait; US funds at the lowest plausible cost.
- **Owning gold through the future** (`esw.trading.carry`): the near MCX gold future, rolled 5 trading days before expiry, with the cash in 91-day T-bills, against holding a gold ETF. *Holding-cost advantage* of one contract period = T-bill interest on the cash + the ETF's yearly cost (0.8%, assumed) - price step to the next contract - cost of changing contracts (5 bps half-spread and charges per leg). Exchange margin earns nothing.
- Counts at the freeze (held-out years: counts only):

| question (5 days)                       | group        |   development rows | development rate   |   held-out rows |
|:----------------------------------------|:-------------|-------------------:|:-------------------|----------------:|
| premium closes by half                  | IN_CTRL      |                497 | 96.0%              |             186 |
| premium closes by half                  | IN_DEBT      |                396 | 84.8%              |             577 |
| premium closes by half                  | IN_GOLD      |               2744 | 54.1%              |             673 |
| premium closes by half                  | IN_INTL      |                453 | 57.8%              |             313 |
| premium closes by half                  | IN_SILVER    |                112 | 48.2%              |             489 |
| premium closes by half                  | US_BOND      |               1165 | 88.2%              |             555 |
| premium closes by half                  | US_COMM_FUT  |               1534 | 98.0%              |            1524 |
| premium closes by half                  | US_COMM_PHYS |                698 | 100.0%             |             450 |
| premium closes by half                  | US_CTRL      |                240 | 100.0%             |              27 |
| premium closes by half                  | US_INTL      |               1648 | 99.7%              |             788 |
| breakdown starts                        | IN_CTRL      |              16043 | 0.2%               |            3954 |
| breakdown starts                        | IN_DEBT      |               5927 | 1.2%               |            6989 |
| breakdown starts                        | IN_GOLD      |              33024 | 2.3%               |           11662 |
| breakdown starts                        | IN_INTL      |               5463 | 2.0%               |            2372 |
| breakdown starts                        | IN_SILVER    |               1645 | 1.2%               |            7944 |
| breakdown starts                        | US_BOND      |              23860 | 0.5%               |           13672 |
| breakdown starts                        | US_COMM_FUT  |              30902 | 0.1%               |           25664 |
| breakdown starts                        | US_COMM_PHYS |              10819 | 0.2%               |            6859 |
| breakdown starts                        | US_CTRL      |              16327 | 0.0%               |            8595 |
| breakdown starts                        | US_INTL      |              28775 | 0.3%               |           15322 |
| Indian premium (Layer 1) closes by half | gold         |                289 | 48.4%              |              47 |
| Indian premium (Layer 1) closes by half | silver       |                287 | 32.8%              |              58 |
| futures mispricing closes by half       | comex_gold   |                181 | 100.0%             |              86 |
| futures mispricing closes by half       | comex_silver |                149 | 100.0%             |              94 |
| futures mispricing closes by half       | mcx_gold     |                102 | 98.0%              |              43 |
| futures mispricing closes by half       | mcx_silver   |                131 | 99.2%              |              55 |
| futures mispricing closes by half       | nymex_natgas |                130 | 90.0%              |              68 |
| futures mispricing closes by half       | nymex_wti    |                158 | 81.0%              |              84 |

### A3. Periods and procedure
- US development: test years 2010 to 2019 (tuning to 2016, confirmation after). India development: test years 2014 to 2023 (tuning to 2020, confirmation after).
- **Held out:** US 2020-01-01 to 2026-11-16; India 2024-01-01 to 2026-11-16. Opened once, after MI-11, with `--frozen`; yearly refits (US 2020 to 2026, India 2024 to 2026) with frozen settings, each on all earlier rows of the market.
- Until MI-11, models see US rows to 2019-12-31 and Indian rows to 2023-12-31 only, also when both markets are pooled.
- Training stops 10 trading days before a test year, and earlier if a row's outcome reaches into the test year. This covers trades held for 20 days (window 21 days). Calibration: last 20% of training dates.
- Left out: days on which the fund was confirmed locked at its price band; days without a usable outcome.

### A4. Measures
- Yes or no questions: PR-AUC (main), ROC-AUC, Brier skill against the best simple method, log loss, calibration error and slope. Breakdowns also: share warned, warning time, false alerts.
- Changes: pinball loss and its skill; share of outcomes inside the 10 to 90% range.
- Trades: average bps per trade after costs (main), share won, middle value, total, worst fall, trades per year, result with costs doubled, result before costs.
- Ranges: 95%, 2000 draws of whole calendar months, seed 20261117, the same draws for methods that are compared. For the holding-cost advantage: Student's t (as many degrees of freedom as whole blocks of three contract periods) times the block-bootstrap standard error.
- Alert limits per fund: HIGH at most 1 alert day a quarter, WATCH at most 1 a month. These, and all cost assumptions without a source, are ours: Mirae cannot be asked before the second presentation (MI-14, D-043).
- **How P17 sets the trade signal:** a model predicts the gain before trading costs; the cost known on the signal day is subtracted; a trade is made if at least M bps are left. M is taken from 0, 25, 50, 75, 100: the value with the highest total profit after costs on the tuning years 2014 to 2020 among those with at least 30 trades. The confirmation years do not change M.

### A5. Simple methods to beat (development years, run `20261222-165043_baselines_dev_v2`)
- B0 average of past years; B1 "alert when the gap is already big"; B2 table by size and age of the gap; B3 small model on 10 signals; B-RULE points for four signals (`config/b_rule_annex.md`, SHA-256 `9dc7cc091f1cc71d8f50c9930f79fc39c3ca0618446710cf70bc6827e661ee63`, written before any outcome was computed, D-039); B-PERS no change; B-AR a fixed share of the gap closes.
- Trades: B-ALWAYS every unusual gap; B-BIG gaps of 200 bps or more; B-EDGE expected gain from the size of the gap alone, against the known cost.
- Best per question, fixed here:

| target     | market   | pool   | pr_auc   | roc_auc   | brier    | pinball     |
|:-----------|:---------|:-------|:---------|:----------|:---------|:------------|
| rev_h5     | IN       | core   | B2 0.696 | B2 0.647  | B2 0.225 |             |
| rev_h1     | IN       | core   | B3 0.366 | B3 0.730  | B3 0.143 |             |
| rev_h3     | IN       | core   | B2 0.599 | B3 0.675  | B2 0.213 |             |
| rev_h5     | IN       | other  | B2 0.916 | B2 0.793  | B2 0.136 |             |
| rev_h5     | US       | core   | B3 1.000 | B3 0.890  | B3 0.004 |             |
| rev_h1     | US       | core   | B2 0.865 | B2 0.585  | B3 0.138 |             |
| rev_h5     | US       | other  | B3 0.993 | B3 0.866  | B3 0.028 |             |
| y_h5       | IN       | all    | B3 0.062 | B3 0.797  | B3 0.013 |             |
| y_h5       | US       | all    | B2 0.006 | B3 0.805  | B0 0.001 |             |
| lp_rev_h5  | IN       | metals | B2 0.389 | B2 0.515  | B0 0.238 |             |
| bas_rev_h1 | IN       | mcx    | B0 0.793 | B0 0.629  | B0 0.209 |             |
| bas_rev_h1 | US       | comex  | B2 0.858 | B1 0.413  | B3 0.108 |             |
| dprem_e_h5 | IN       | core   |          |           |          | B-AR 41.266 |
| dprem_e_h5 | US       | core   |          |           |          | B-AR 20.894 |

- Trades of Indian funds against the future on the development years, bps per trade:

| rule     | order      |   trades |   before costs |   after costs |   low |   high |
|:---------|:-----------|---------:|---------------:|--------------:|------:|-------:|
| B-ALWAYS | Rs 10 lakh |      245 |           77.4 |         -43.8 | -71.1 |  -18.6 |
| B-BIG    | Rs 10 lakh |      133 |          126.2 |         -13.8 | -46.8 |   22.1 |
| B-RULE   | Rs 10 lakh |      159 |           69.9 |         -54.9 | -83.7 |  -26.2 |
| B-EDGE   | Rs 10 lakh |      105 |          113.6 |          18.5 | -15.9 |   52.3 |
| B-ALWAYS | Rs 1 lakh  |      245 |           77.4 |           2.6 | -25.2 |   27.3 |
| B-BIG    | Rs 1 lakh  |      133 |          126.2 |          42.5 |  10.2 |   74.5 |
| B-RULE   | Rs 1 lakh  |      159 |           69.9 |          -6.5 | -36.3 |   25.3 |
| B-EDGE   | Rs 1 lakh  |      193 |           87.8 |          19.5 | -14.8 |   49.4 |

The 200 bps limit and the 20 days were chosen on these same years, so B-BIG is not an independent result there.

### A6. Pass marks

**Main tests.** They decide what the project may claim. Each is judged on its 95% range; the range corrected for three tests (98.3%) is shown beside it.

| ID | Claim | Measured on the held-out years | Pass |
|---|---|---|---|
| H-CARRY | The MCX gold future with T-bills is a cheaper way to own gold than a gold ETF | Holding-cost advantage, % a year, all contract periods that start in the Indian held-out years | Lower end above 0 **and** the gain against the traded price of GOLDBEES (month averages, base Dec 2023) above 0 as a point figure |
| H-TRADE | The signals of Part B earn money after costs | Average bps per trade after costs, Indian gold and silver ETFs against the future, Rs 1 lakh, up to 20 days | Lower end above 0, with at least 20 trades |
| H-REV | The model tells which unusual Indian premiums will close | PR-AUC for `rev_5`, Indian gold and silver, minus that of B2 (development: 0.696) | Lower end of the paired difference above 0 |

**Other tests.** Reported with the same care; they support or limit the main claims.

| ID | Claim | Measured on the held-out years | Pass |
|---|---|---|---|
| H-SIMPLE | Trading every Indian gap of 200 bps or more earns money after costs, without a model (B-BIG) | As H-TRADE | Lower end above 0 |
| H-FUND | A gold fund saves money by holding the future with T-bills instead of metal, only when the future is quoted cheaper (`esw.trading.carry.fund_switch`) | % a year on the money that may switch, against metal at the Indian spot price (month averages, base Dec 2023); 5 bps half-spread, 10 bps for each metal purchase or sale; range from blocks of three months | Lower end above 0 |
| H-SELECT | The model picks better trades than the size of the gap alone | Total profit after costs of the Part B signals minus that of B-EDGE, same days and funds | Lower end of the paired difference above 0 |
| H-DPREM | The model forecasts the change of an unusual premium | Pinball skill for `dprem_5`, Indian gold and silver, unusual days, against B-AR (harder than "no change") | Lower end above 0 |
| H-BRK | The model warns of lasting breakdowns better than the best simple method | PR-AUC for `y_5` minus that of B3 (India) and B2 (US); share warned at the HIGH limit shown beside it | Lower end above 0, per market |
| H-WHERE | Premiums of commodity ETFs are more predictable than those of other Indian ETFs | ROC-AUC for `rev_5`, India: gold and silver minus all other funds. ROC-AUC because it does not depend on how often gaps close | Lower end above 0 |
| H-L1 | The premium of Indian metal over import cost is predictable | ROC-AUC for `lp_rev_5` | Lower end above 0.50 |
| H-BASIS | A futures mispricing that closes the next day can be told apart | ROC-AUC for `bas_rev_1`, minus that of B0, MCX and COMEX separately | Lower end above 0, and ROC-AUC above 0.50 |
| H-EXPL | Root-cause tags agree with the incident catalogue | Share of agreement against always naming the most common cause | One-sided p below 0.05 |
| H-CASE | Oct 2025 Indian silver, Feb 2026 metals, Apr 2020 oil fund | Description only | none |

**What we expect, stated in advance.**
- H-CARRY: development figure 1.8% a year (0.9 to 2.7), only 0.8% from 2021. If the true gain is 2% a year, the 34 held-out months confirm it in about 57 of 100 cases; at 1%, in about 31. A positive figure with a range that includes 0 means "not confirmed", not "wrong".
- H-FUND: development figure 1.75% a year from 2015 (0.6 to 2.9), but only 0.9% from 2018 and 0.2% from 2021, both with 0 inside the range. We expect a small positive figure that may well not pass.
- H-TRADE and H-SIMPLE: with about 35 to 55 trades the range will be about 55 bps wide on each side. A true gain of 40 bps would pass in about 1 of 3 cases.
- H-REV for US funds is not tested: 99.7% of unusual gaps close within 5 days, so there is nothing to tell apart. US results are reported as description.
- H-WHERE: on development data the simple methods rank other Indian funds *better* (0.79) than gold and silver (0.65). We expect this claim to fail.
- H-L1 and H-BASIS: the simple methods found next to nothing on development data. The one exception, 0.63 for MCX, only says that silver gaps close faster than gold ones, which B0 already knows.

### A7. Also reported, whatever the outcome
- Without March 2020 (US); without Oct 2025 and Feb 2026 (India); before and after the NAV change of 1 Apr 2026 and the price-band change of 7 Sep 2026.
- Premium without the clock effect; incidents with suspect timing removed; the 27 label variants; horizons 1 and 3; results by fund group, side, year and size of the fund.
- Trades: Rs 10 lakh; costs doubled; the high cost case; exit as first planned (D-040); only funds costing 10 bps or less; a holder who switches once and pays one sale and one purchase.
- H-CARRY: gain against GOLDBEES with its own range; average of GOLDBEES, HDFC, SBI and Kotak; against the NAV; the rule that picks the cheaper route at each contract change; contract costs doubled; 15 bps half-spread; 15% margin; without the ETF's yearly cost; for H-FUND, always using futures, 25 bps metal cost and 2 and 15 bps half-spread (a gold ETF may hold futures up to 50% of its assets, `reports/trading/futures_route_rules_tax_margin.md`); after tax for a person, a company and a fund; silver.

### A8. What was already seen (D-033)
- Indian values from 2024 on that were looked at before this freeze, never for a modelling choice: silver ETF premiums of 9 to 16 Oct 2025; the MAFANG premium of Apr 2026; the NAV-basis report (Apr 2025 to Nov 2026); locked days of 1 Feb 2026; counts and the 20 largest episodes of the P09 label build; single NAV, SIVR and MCX rows while checking file formats; ETF spreads of Dec 2026; the live monitors from 17 Nov 2026 on (after `DATA_CUTOFF`); margin rules and temporary margins of 2025 and 2026. Results for Oct 2025 silver and Feb 2026 metals are therefore description, not evidence.
- The work was done by an AI model whose training includes public news about these years. It cannot be shown that this had no influence. The live record kept since Nov 2026 has no such weakness and will carry more weight as it grows.
- The incident catalogue's causes were labelled and reviewed by AI at the user's request (D-036), which weakens H-EXPL.
- Choices made after seeing development results: the 20-day holding time, the Rs 1 lakh order, the 200 bps limit, the holding-cost measure, and dropping US trades and pairs of ETFs. Only the held-out years can confirm them.
- The 20 days were chosen by the user knowing that B-EDGE earned more in total at 10 days (+31 bps on 152 trades) and more per trade at 5 days (+49 bps on 63 trades) than at 20 (+19 bps on 193 trades), while the other rules earned more the longer they held.

### A9. Approval and commitments
- User approval of D-039, D-040, the holding time and order size of the main trade, H-CARRY as a main test, and the wording of H-WHERE and H-BASIS: given on 22 Dec 2026 in the project chat, and confirmed there after a plain-language explanation, before any held-out year was opened (D-052, D-053)
- "Results will be reported whatever they are. No model, signal, target, threshold, trade definition or cost assumption will be changed after a held-out year is opened. Any analysis not listed here is reported as exploratory."

**Part A hash (D-P16-PREREG-A):** recorded in `records/DECISIONS.md`; a file cannot hold its own hash.

## Part B: Frozen model specification (P17)

⟨P17⟩

**Part A+B hash (D-P17-PREREG-B):** ⟨P17⟩

## Appendix: Explainability rules (P18)

⟨P18⟩

**Final hash (D-P18-PREREG-EXPL):** ⟨P18⟩

## Sign-off (MI-11)

- User: ⟨name⟩, ⟨date⟩: "I have read this pre-registration (hash ⟨first 12 characters⟩) and authorise opening the US and India lockboxes."
