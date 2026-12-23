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
- **Held out:** US 2020-01-01 to 2026-11-16; India 2024-01-01 to 2026-11-16. Opened after MI-11, with `--frozen`, as set below; yearly refits (US 2020 to 2026, India 2024 to 2026) with frozen settings, each on all earlier rows of the market.
- **Opening (P18):** the US years are opened once. The Indian years are opened in two parts: 2024-01-01 to 2025-06-30 first, the rest later, only after the user's written go-ahead. The verdict on every test uses all held-out months and the rules frozen here, whatever part 1 shows. A rule changed after part 1 is a new rule: it is written down before part 2 is opened, judged on part 2 alone and shown beside the frozen one, never in its place.
- Until MI-11, models see US rows to 2019-12-31 and Indian rows to 2023-12-31 only, also when both markets are pooled.
- Training stops 10 trading days before a test year, and earlier if a row's outcome reaches into the test year. This covers trades held for 20 days (window 21 days). Calibration: last 20% of training dates.
- Left out: days on which the fund was confirmed locked at its price band; days without a usable outcome.

### A4. Measures
- Yes or no questions: PR-AUC (main), ROC-AUC, Brier skill against the best simple method, log loss, calibration error and slope. Breakdowns also: share warned, warning time, false alerts.
- Changes: pinball loss and its skill; share of outcomes inside the 10 to 90% range.
- Trades: average bps per trade after costs (main), share won, middle value, total, worst fall, trades per year, result with costs doubled, result before costs.
- Ranges: 95%, 2000 draws of whole calendar months, seed 20261117, the same draws for methods that are compared. For the holding-cost advantage: Student's t (as many degrees of freedom as whole blocks of three contract periods) times the block-bootstrap standard error.
- Alert limits per fund: HIGH at most 1 alert day a quarter, WATCH at most 1 a month. These, and all cost assumptions without a source, are ours: Mirae cannot be asked before the second presentation (MI-14, D-043).
- **How the trade signal was set (P17):** the planned method (a model predicts the gain, the known cost is subtracted) was tried in 244 versions and dropped, because its results fell apart under small changes (F33). The signal is the fixed rule of B3.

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

- Trades of Indian funds against the future on the development years, bps per trade (1 kg contract, no interest on the sale money, so not directly comparable with B3):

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
| H-TRADE | Selling an Indian gold or silver ETF that is dear, and buying the future instead, earns money after costs (rule in B3) | Average bps per trade after costs, against keeping the ETF; Rs 1 lakh, contract that fits the order; Rs 10 lakh beside it | Lower end above 0, with at least 20 trades |
| H-REV | The model tells which unusual Indian premiums will close | PR-AUC for `rev_5`, Indian gold and silver, minus that of B2 (development: 0.696) | Lower end of the paired difference above 0 |

**Other tests.** Reported with the same care; they support or limit the main claims.

| ID | Claim | Measured on the held-out years | Pass |
|---|---|---|---|
| H-SIMPLE | Trading every Indian gap of 200 bps or more earns money after costs, without a model (B-BIG) | Both sides, on the terms of B3: same contracts, costs, interest, dates and 20 trading days, but no limit on the cost of the trade; Rs 1 lakh. The terms of P16 (1 kg contract, no interest, exit when half the gap has closed) are shown beside it | Lower end above 0 |
| H-FUND | A gold fund saves money by the daily metal-or-future rule (B2) | % a year on the money that may switch, against metal at the Indian spot price (month averages, base Dec 2023); costs of B2; range from blocks of three months | Lower end above 0 |
| H-SELECT | The rule of B3 picks better trades than the size of the gap alone | Average bps per trade after costs of H-TRADE minus that of B-BIG, both with the costs, contracts and interest of B3 | Lower end of the difference above 0 |
| H-DPREM | The model forecasts the change of an unusual premium | Pinball skill for `dprem_5`, Indian gold and silver, unusual days, against B-AR (harder than "no change") | Lower end above 0 |
| H-BRK | The model warns of lasting breakdowns better than the best simple method | PR-AUC for `y_5` minus that of B3 (India) and B2 (US); share warned at the HIGH limit shown beside it | Lower end above 0, per market |
| H-WHERE | Premiums of commodity ETFs are more predictable than those of other Indian ETFs | ROC-AUC for `rev_5`, India: gold and silver minus all other funds. ROC-AUC because it does not depend on how often gaps close | Lower end above 0 |
| H-L1 | The premium of Indian metal over import cost is predictable | ROC-AUC for `lp_rev_5` | Lower end above 0.50 |
| H-BASIS | A futures mispricing that closes the next day can be told apart | ROC-AUC for `bas_rev_1`, minus that of B0, MCX and COMEX separately | Lower end above 0, and ROC-AUC above 0.50 |
| H-EXPL | Root-cause tags agree with the incident catalogue | Share of agreement against always naming the most common cause | One-sided p below 0.05 |
| H-CASE | Oct 2025 Indian silver, Feb 2026 metals, Apr 2020 oil fund | Description only | none |

**What we expect, stated in advance.**
- H-CARRY: development figure 1.8% a year (0.9 to 2.7), only 0.8% from 2021. If the true gain is 2% a year, the 34 held-out months confirm it in about 57 of 100 cases; at 1%, in about 31. A positive figure with a range that includes 0 means "not confirmed", not "wrong".
- H-FUND: development figure of the new rule 2.2% a year from 2015 (1.3 to 3.2) and 1.5% from 2021 (0.4 to 2.7); careful figures 1.8% and 1.0%. If the true gain is 2% a year, the held-out months confirm it in about 70 of 100 cases; at 1%, in about 20.
- H-TRADE: development figure +73 bps at Rs 1 lakh (gold and silver, 71 trades; 21 to 117), only +18 on the 23 trades from 2021. A true gain of 80 bps would pass in about half of all cases. H-SIMPLE: on the terms of B3 the development figure is +18 bps at Rs 1 lakh (-51 to 74, 157 trades) and 0 at Rs 10 lakh; on those of P16 it was +43 (10 to 75). We expect it to fail. H-SELECT uses the same B-BIG trades.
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
- With the opening in two parts (A3) this commitment stands for every rule, model and level frozen here. A new rule written after part 1 is an addition: it has its own name, is judged on part 2 only, and replaces no verdict.

**Part A** was frozen in P16 (D-P16-PREREG-A) and changed in P17 before any held-out year was opened: H-TRADE, H-FUND, H-SELECT, the trade signal in A4 and their expectations (D-055, D-056).

## Part B: Frozen model specification (P17)

### B1. Forecasts
- **Scorecard for every question.** Signals in groups, points per group, one card for all three horizons, so a longer horizon never gets a lower chance. Trees (LightGBM) were tried for every question and never beat the card by the rule of §8.2; they are reported beside it.
- Development run `20261222-193050_models_dev`, report `reports/models/model_dev_report_v2.md`. 1,374 settings were tried.
- Signals, directions and settings per question (SHA-256, LF line ends):
  - `config/model_configs/bas_rev_IN_mcx.yaml`: `f985ed9bec7ccc37fe31e498489d995398d017a090b3a748470aaf36aba30105`
  - `config/model_configs/bas_rev_US_comex.yaml`: `7e89d57d933540681effaf64c7cb5a52b83872107fdddfb9729898c0bffbc4f1`
  - `config/model_configs/lp_rev_IN_metals.yaml`: `c51a0d202d12af7ed8bd398e2fdab5bd7c542c7a195b5d0da5ac0d9d4d174c46`
  - `config/model_configs/rev_IN_core.yaml`: `a99d45a42124c4bc60e9c22a39f5ef3d780c6522b816ee3ac73c002bb5a09edc`
  - `config/model_configs/rev_IN_other.yaml`: `dfa36fbc6b92e7b2ecfec63b83a480b1dbaca329827893d693805185c19c3233`
  - `config/model_configs/rev_US_core.yaml`: `c0e0958ddcdbb05cd4126c5d3a667f2ae748f12b495bd46ea19a92e3105d8a0a`
  - `config/model_configs/rev_US_other.yaml`: `c72bed456729ae63aa2ac604a6fc57a1c06787fa9c0d5c8515c59fb582b4c5c1`
  - `config/model_configs/thresholds.yaml`: `ee6feb3fc1f0bf8490d7b94655be8d0df6c6301a9dbc30ecb387075a4c4df2da`
  - `config/model_configs/y_IN_all.yaml`: `7287e8a9f07fc293d03dfd9772699848bef98fc5faf4438a388f17b49f8d0bf1`
  - `config/model_configs/y_US_all.yaml`: `523e2c961a1117757bdebfdb0a742657b51203ca731c59475bc9aa6f3bbfdb54`
- Points are not adjusted afterwards: calibration made the forecasts worse on the tuning years.
- **Breakdowns in India:** the best simple method (B3) is shown beside the card, because the card showed no gain on the confirmation years.
- One signal (`x_recent_close`, in the US, import-premium and futures cards) uses the outcomes of earlier gaps, also of the same year, but only once their whole window is over.
- Alert levels:

| market   |   days ahead |   WATCH |    HIGH |
|:---------|-------------:|--------:|--------:|
| IN       |            1 | 0.01107 | 0.03162 |
| IN       |            3 | 0.03349 | 0.08897 |
| IN       |            5 | 0.05604 | 0.1468  |
| US       |            1 | 0.00328 | 0.00879 |
| US       |            3 | 0.00972 | 0.02582 |
| US       |            5 | 0.01611 | 0.04218 |

- No forecast is used to pick trades: the chance that a gap closes did not go with the gain of a trade (F38).

### B2. Metal or futures? (H-FUND, `esw.trading.gold_switch`)
- Gap: T-bill interest to expiry minus the price of the MCX gold future over metal, average of 10 days, known the day before. Future: middle of the day's range. Metal: Indian spot price.
- Metal to future above the cost of one change in and one out; back below 0. Main costs: 5 bps half-spread per futures leg, 10 bps per purchase or sale of metal, charges of the cost schedule; exchange margin earns nothing.
- Contract change 5 trading days before expiry; a new position takes the first contract with more than 12 trading days left. Every change in five equal parts on five days.
- Reported beside it: always futures; all cases of `reports/trading/gold_switch_dev.md` section 3; holders of GOLDBEES, SBI and HDFC; silver.

### B3. The ETF you hold is dear (H-TRADE, `esw.trading.dear_etf`)
- Premium positive and at least 200 bps above its usual level; fund trades at least Rs 10 lakh a day (middle value of 20 days); one ETF trade of the order size costs at most 30 bps that day.
- At the next close sell the ETF and buy the near future; back after 20 trading days; one open trade per fund. No early exit.
- Rs 1 lakh: 8 g gold and 1 kg silver contracts, 10 bps half-spread. Rs 10 lakh: 100 g gold and 5 kg silver, 5 bps.
- The money from the sale earns the T-bill yield, except 7% margin. Before tax.
- The other side (buy a cheap ETF, sell the future) is reported, not used.

### B4. Buyers (`esw.trading.buyers`; reported, not tested)
- Cheapest fund: lowest premium plus trading cost there and back, among funds that trade at least Rs 10 lakh a day, against GOLDBEES, held 20, 60 and 250 days.
- Waiting 5 and 20 days when a fund is 100, 200 or 300 bps dear, measured against gold in India.

### B5. Refits
- Held-out years: the cards are refitted at the start of each calendar year on all earlier rows of the market (A3), with the same signals, directions and settings. Groups and points come from the refit; alert levels stay fixed. The rules of B2 to B4 have nothing to refit.
- Daily use (P21): cards refitted once a year in January.

### B6. Code at the freeze (SHA-256, LF line ends)
  - `src/esw/trading/gold_switch.py`: `e7c2755cb190a7cd3080a5d04801cebcd48fa1e480fab62a7b833d19eadb0deb`
  - `src/esw/trading/dear_etf.py`: `1e4ab919b2ca02688296441a1b3a72a5547e4226a55bc5ee987f32ce291f02b0`
  - `src/esw/trading/buyers.py`: `5be4848774ad26c6e2afee5e4525226b9c15c74d6e1349a7bdc2e7a2f78b7f9a`
  - `src/esw/models/inputs.py`: `14105383c504737e2fc677fb0ddcb4c82e2155ad6dc31b570be773c681a6bd82`
  - `src/esw/models/scorecard.py`: `f4199ab3454286cd504ca5459224213f227ba951481cf13139d9c19e62eb397e`
  - `src/esw/models/quantile.py`: `13866ca3b51ac308986ed2834b29076fc8f978eb264c5d827c6d4c84fb2942ca`
  - `src/esw/models/train.py`: `35c87f2315facb3c47c0bda697a1d0d9bd0c400520c62741f8cd3721dfbbfa25`

### B7. How much was tried
- Money rules: about 3,400 combinations of settings, prices and costs (`reports/models/trials_money.csv`). Forecasts: 1,374 (`reports/models/trials_forecasts.csv`). The confirmation years were visible while we worked. Development figures are therefore flattering; the held-out years decide.

### B8. Approval
- User approval of Part B and of the changes to Part A: given by the user in the project chat on 2026-12-23 ("yes appoved"), after a plain-words explanation of the three changed tests. Sign-off for the held-out years (MI-11) is separate and still open.

**Part A+B hash (D-P17-PREREG-B):** recorded in `records/DECISIONS.md`.

## Appendix: Explainability rules (P18)

### E1. Reasons, records, cases
- Every signal shows: signal, up to three reasons, its record, the closest past case, the main risk. All sentences come from `templates.yaml`.
- Forecast cards: signals with the most points, one per group of signals; below 0.5 points only the first is shown.
- Records and past cases use only forecasts, trades and contracts that had ended before the day. Below 20 forecasts or 5 trades or contracts, no figure.
- Closest past day of a gap: smallest sum of differences in points, same side, at least 20 trading days back; also how many of the 20 closest closed.

### E2. Cause tags
- Not the points of the card, as first planned: the cards hold no signal for blocked units, and that rule agreed with 0 of 10 development incidents.
- Rarity of a cause: share of all earlier fund-days of the market (before 1 January of the year) on which its indicator was at least as high, times the number of its indicators. A documented stop of new units or unplanned market closing counts as 0.001. Tag: the rarest cause if at most 0.05, else none; second cause by the same limit.
- Indicators, chosen by reasoning before the comparison with the incident list:
  - CRE: `f3_constraint_active`, `f2_prem_no_creation5`
  - STL: `f5_unsched_closure_active`, `f5_absdiv_mean5_z`
  - UND: `f6_lp_z`, `f6_und_rv20_z`
  - LIQ: `f4_edge_spread21_z`, `f4_amihud20_z`
  - DEM: `f7_turnover_surge5`, `f13_cot_mm_net_z`
  - MKT: `f8_global_vix_z`, `f8_local_vol_z`
  - BAS: `f11_mispr_z`, `f11_backw_run`

### E3. Closest incident
- Signature: strength of the evidence per cause, average of the last 5 trading days; for an incident, its funds in its first 5 trading days. Cosine distance, +0.5 for the other side, +0.25 for another kind of fund. Only incidents the public knew before the day. Above 0.5: "not really similar".

### E4. H-EXPL on the held-out years
- Incidents: all in `reference/incidents.csv` marked for checking that began in the held-out years and whose funds have data (11 in the list). Listed cause against the tag over the first 5 trading days, all its funds together.
- Mark to beat: always naming the most common listed cause among these same incidents (3 of 11). To pass, 7 of 11 must agree.
- Development: 5 of 10, against 4 of 10; not better than luck. **We expect H-EXPL to fail.** The tags are shown as a hint.
- Reported beside it: the 5 days before the incident, the first or second cause, the points rule, the largest-swing rule.

### E5. Code at the freeze (SHA-256, LF line ends)
  - `src/esw/explain/templates.yaml`: `fc3467c229853ebf5d29d20d85113f0a5cf19c86b1cdbe321babc0229c87aa3f`
  - `src/esw/explain/reasons.py`: `1571df19118fcf9cba580d011cebf0620f99ec38690c1fc2bc00c024619defbe`
  - `src/esw/explain/tags.py`: `1a6595cb937ba8ba3f1bfff4e53241fae5f602dff4338dd42413172a41283069`
  - `src/esw/explain/analogues.py`: `506d512282332b0cc34502bb2ccb09a73c5cd109f35bc77dc656af3efe429cca`
  - `src/esw/explain/points.py`: `e46068337568a03d864ac4af38beae9cad7d3e79d6322ed3f5159b0962b07407`
  - `src/esw/explain/forecasts.py`: `ec91b06fdc8552da7a121aa0d42ab83d19d016397854d47541f34398dabb1f0d`
  - `src/esw/explain/money.py`: `ce706b92433cf7390ef047a80b0d3f905272a814330305827344f3c4102b4370`
  - `src/esw/explain/narratives.py`: `a5a852d6985d8c1f0aee5497e2ab028e38e9767c7674993fe8a107cbd727b947`
  - `src/esw/explain/validate.py`: `4f8aaf94149e65186bdbb9e79efd8eeaf7c95bdae38e701780805f3b74f1ce3c`
  - `src/esw/explain/build.py`: `95c41ef5115574d396dea1152b544deb29d3fa1fe199782057879d25d68826c7`

### E6. Approval
- User approval of this appendix, of the terms of H-SIMPLE and of the opening: given by the user in the project chat on 2026-12-23 ("yes looks good. go ahead with it."), after a plain-words explanation; the choice between one step and two was left to the agent, who chose two (D-061). Sign-off for the held-out years (MI-11) is separate and still open

**Final hash (D-P18-PREREG-EXPL):** recorded in `records/DECISIONS.md`.

## Sign-off (MI-11)

- The user, 2026-12-23, in the project chat: "MI-11: I have read the pre-registration (hash 135bb4c8a7b3) and authorise opening the held-out years: US, and India part 1 (January 2024 to June 2025)."
- India from 2025-07-01 on is not covered and stays closed until a separate written go-ahead (A3, D-061).
