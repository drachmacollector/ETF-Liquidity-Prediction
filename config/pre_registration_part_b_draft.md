# DRAFT: Part B and the changes to Part A (waiting for the user's approval)

*Model estimate for internal research. Not investment advice.*

## Changes to Part A

| ID | Claim | Measured on the held-out years | Pass |
|---|---|---|---|
| H-TRADE | Selling an Indian gold or silver ETF that is dear, and buying the future instead, earns money after costs (rule in B3) | Average bps per trade after costs, against keeping the ETF; Rs 1 lakh, contract that fits the order; Rs 10 lakh beside it | Lower end above 0, with at least 20 trades |
| H-FUND | A gold fund saves money by the daily metal-or-future rule (B2) | % a year on the money that may switch, against metal at the Indian spot price (month averages, base Dec 2023); costs of B2; range from blocks of three months | Lower end above 0 |
| H-SELECT | The rule of B3 picks better trades than the size of the gap alone | Average bps per trade after costs of H-TRADE minus that of B-BIG, both with the costs, contracts and interest of B3 | Lower end of the difference above 0 |

- **How the trade signal was set (P17):** the planned method (a model predicts the gain, the known cost is subtracted) was tried in 244 versions and dropped, because its results fell apart under small changes (F33). The signal is the fixed rule of B3.
- H-FUND: development figure of the new rule 2.2% a year from 2015 (1.3 to 3.2) and 1.5% from 2021 (0.4 to 2.7); careful figures 1.8% and 1.0%. If the true gain is 2% a year, the held-out months confirm it in about 70 of 100 cases; at 1%, in about 20.
- H-TRADE: development figure +73 bps at Rs 1 lakh (gold and silver, 71 trades; 21 to 117), only +18 on the 23 trades from 2021. A true gain of 80 bps would pass in about half of all cases. H-SIMPLE: as before, about 1 of 3 cases at 40 bps.

## Part B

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
