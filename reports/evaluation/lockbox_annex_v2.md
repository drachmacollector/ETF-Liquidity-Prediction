# Annex: every table of the held-out years

*Model estimate for internal research. Not investment advice.* Built by `esw report lockbox` from the runs `20261223-084731_lockbox_us` (US) and `20261223-092953_lockbox_in_all` (India). Reading guide and results in plain words: `lockbox_report_v2.md`.

ROC-AUC: 0.5 = guessing, 1 = perfect order. PR-AUC: compare only with the same question. B1 to B3 are the simple methods of the pre-registration. `lo`, `hi`: 95% range.

## 1. Tests

| test               | market   | measured                                                  | compared with                              | cases   | events   | value   | reference   | difference (95% range)    | 98.3% range      | pass mark                                    | met   |
|:-------------------|:---------|:----------------------------------------------------------|:-------------------------------------------|:--------|:---------|:--------|:------------|:--------------------------|:-----------------|:---------------------------------------------|:------|
| H-BRK              | US       | PR-AUC, lasting breakdown starts in 5 days                | B2                                         | 70112   | 136      | 0.073   | 0.031       | +0.042 (-0.008 to 0.076)  | -0.016 to 0.103  | lower end above 0                            | no    |
| H-BASIS            | US       | ROC-AUC, futures mispricing closes in 1 day, comex        | B0                                         | 187     | 132      | 0.663   | 0.569       | +0.094 (0.006 to 0.205)   | -0.013 to 0.229  | lower end above 0, and above 0.50            | yes   |
| H-EXPL, one market | US       | cause tag equals the listed cause (chance by luck 0.64)   | always the most common cause               | 7       | 2        | 0.286   | 0.286       | +0.000                    |                  | none: judged on both markets together (E4)   | no    |
| H-CARRY            | India    | future with T-bills against a gold ETF, % a year          | reference: gain against GOLDBEES in prices | 16      |          | -1.53   | -1.36       | -1.53 (-6.64 to 3.58)     | -8.55 to 5.49    | lower end above 0 and gain in prices above 0 | no    |
| H-FUND             | India    | metal-or-future rule, % a year                            | holding metal                              | 34      |          | 0.88    |             | +0.88 (-0.14 to 2.09)     | -0.31 to 2.39    | lower end above 0                            | no    |
| H-TRADE            | India    | bps a trade after costs, Rs 1 lakh                        |                                            | 90      |          | 99      |             | +99 (-114 to 499)         | -133 to 594      | lower end above 0, at least 20 trades        | no    |
| H-SIMPLE           | India    | bps a trade after costs, Rs 1 lakh                        |                                            | 195     |          | 61      |             | +61 (21 to 81)            | 8 to 86          | lower end above 0                            | yes   |
| H-SELECT           | India    | bps a trade after costs, Rs 1 lakh                        |                                            | 90      |          | 38      |             | +38 (-175 to 423)         | -202 to 508      | lower end above 0                            | no    |
| H-REV              | India    | PR-AUC, gap closes in 5 days, gold and silver             | B2                                         | 1161    | 1082     | 0.956   | 0.951       | +0.005 (-0.006 to 0.016)  | -0.008 to 0.018  | lower end above 0                            | no    |
| H-DPREM            | India    | size of the error of the forecast change                  | B-AR                                       | 1165    | 1165     | 47.380  | 59.546      | +0.204 (0.144 to 0.326)   | 0.136 to 0.346   | lower end above 0                            | yes   |
| H-WHERE            | India    | ROC-AUC, gap closes in 5 days                             | other Indian funds                         | 2227    | 1911     | 0.616   | 0.943       | -0.327 (-0.423 to -0.187) | -0.439 to -0.151 | lower end above 0                            | no    |
| H-L1               | India    | ROC-AUC, Indian premium over import cost closes in 5 days | guessing (0.5)                             | 105     | 41       | 0.585   | 0.500       | +0.085 (-0.092 to 0.274)  | -0.127 to 0.308  | lower end above 0                            | no    |
| H-BRK              | India    | PR-AUC, lasting breakdown starts in 5 days                | B3                                         | 32921   | 315      | 0.077   | 0.042       | +0.035 (0.009 to 0.069)   | 0.007 to 0.076   | lower end above 0                            | yes   |
| H-BASIS            | India    | ROC-AUC, futures mispricing closes in 1 day, mcx          | B0                                         | 89      | 60       | 0.629   | 0.449       | +0.180 (0.035 to 0.324)   | 0.003 to 0.361   | lower end above 0, and above 0.50            | yes   |
| H-EXPL, one market | India    | cause tag equals the listed cause (chance by luck 0.69)   | always the most common cause               | 4       | 2        | 0.500   | 0.500       | +0.000                    |                  | none: judged on both markets together (E4)   | no    |
| H-EXPL             | both     | cause tag equals the listed cause (chance by luck 0.35)   | always the most common cause               | 11      | 4        | 0.364   | 0.273       | +0.091                    |                  | chance by luck below 0.05                    | no    |

![Forecast against what happened](figures/lockbox_calibration.png)

![Breakdowns warned](figures/lockbox_warnings.png)

## 1b. The two added rules, judged on part 2 alone (D-065)

| rule                                                        | cost        |   n |   value |      lo |      hi |   lo_975 |   hi_975 |   time_in_futures |   changes | test      | holds   |   months |   episodes |   without_best_episode | judged   | since      |
|:------------------------------------------------------------|:------------|----:|--------:|--------:|--------:|---------:|---------:|------------------:|----------:|:----------|:--------|---------:|-----------:|-----------------------:|:---------|:-----------|
| calm rule                                                   | metal 0.10% |  16 |    0.32 |   -0.26 |    0.93 |    -0.32 |     1.01 |              0.05 |      4.00 | H-FUND-2  | False   |       |         |                     | True     | 2025-07-01 |
| calm rule, without October 2025 and February 2026           | metal 0.10% |  14 |    0.16 |   -0.36 |    0.67 |    -0.47 |     0.69 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| calm rule, with the incomplete last month                   | metal 0.10% |  17 |    0.30 |   -0.30 |    0.88 |    -0.35 |     0.91 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| frozen rule                                                 | metal 0.10% |  16 |   -0.01 |   -0.34 |    0.31 |    -0.40 |     0.38 |              0.04 |      4.00 | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| frozen rule, without October 2025 and February 2026         | metal 0.10% |  14 |   -0.14 |   -0.41 |    0.03 |    -0.45 |     0.04 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| frozen rule, with the incomplete last month                 | metal 0.10% |  17 |   -0.01 |   -0.32 |    0.31 |    -0.37 |     0.35 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| always the future                                           | metal 0.10% |  16 |   -6.44 |  -10.22 |   -3.03 |   -10.74 |    -2.51 |              1.00 |      0.00 | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| always the future, without October 2025 and February 2026   | metal 0.10% |  14 |   -5.91 |   -9.94 |   -2.29 |   -10.58 |    -1.94 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| always the future, with the incomplete last month           | metal 0.10% |  17 |   -6.13 |   -9.67 |   -2.81 |   -10.14 |    -2.52 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| calm rule minus always the future                           | metal 0.10% |  16 |    6.76 |    2.93 |   10.77 |     2.42 |    11.30 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| calm rule                                                   | metal 0.28% |  16 |   -1.17 |   -2.83 |   -0.09 |    -3.08 |    -0.00 |              0.33 |      1.00 | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| calm rule, without October 2025 and February 2026           | metal 0.28% |  14 |   -0.97 |   -2.74 |    0.24 |    -2.87 |     0.35 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| calm rule, with the incomplete last month                   | metal 0.28% |  17 |   -1.10 |   -2.75 |   -0.09 |    -2.96 |     0.00 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| frozen rule                                                 | metal 0.28% |  16 |   -0.00 |   -0.01 |    0.00 |    -0.01 |     0.00 |              0.00 |      0.00 | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| frozen rule, without October 2025 and February 2026         | metal 0.28% |  14 |   -0.00 |   -0.01 |    0.00 |    -0.01 |     0.00 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| frozen rule, with the incomplete last month                 | metal 0.28% |  17 |   -0.00 |   -0.01 |    0.00 |    -0.01 |     0.00 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| always the future                                           | metal 0.28% |  16 |   -6.44 |  -10.22 |   -3.03 |   -10.74 |    -2.51 |              1.00 |      0.00 | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| always the future, without October 2025 and February 2026   | metal 0.28% |  14 |   -5.91 |   -9.94 |   -2.29 |   -10.58 |    -1.94 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| always the future, with the incomplete last month           | metal 0.28% |  17 |   -6.13 |   -9.67 |   -2.81 |   -10.14 |    -2.52 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| calm rule minus always the future                           | metal 0.28% |  16 |    5.27 |    1.42 |    9.53 |     0.98 |    10.02 |                |        | H-FUND-2  | False   |       |         |                     | False    | 2025-07-01 |
| dear ETF, gold only                                         | Rs 1 lakh   |  28 | -243.50 | -457.02 |  -70.11 |  -478.08 |   -49.79 |                |        | H-TRADE-2 | False   |     8.00 |       8.00 |                -254.20 | True     | 2025-07-01 |
| dear ETF, gold only, without October 2025 and February 2026 | Rs 1 lakh   |  27 | -254.20 | -502.38 | -103.76 |  -523.16 |   -84.10 |                |        | H-TRADE-2 | False   |     7.00 |       7.00 |                -264.20 | False    | 2025-07-01 |
| dear ETF, gold only                                         | Rs 10 lakh  |  18 |    4.47 | -615.43 |  109.16 |  -615.43 |   109.16 |                |        | H-TRADE-2 | False   |     3.00 |       3.00 |                -519.01 | False    | 2025-07-01 |

## 2. Gold through the future (% a year)

![Gold](figures/lockbox_gold.png)

| test           | case                                                                            |   n |   pct_a_year |     lo |     hi |   lo_983 |   hi_983 | years_ahead   |   time_in_futures |   changes_a_year |
|:---------------|:--------------------------------------------------------------------------------|----:|-------------:|-------:|-------:|---------:|---------:|:--------------|------------------:|-----------------:|
| H-CARRY        | main measure                                                                    |  16 |        -1.53 |  -6.64 |   3.58 |    -8.55 |     5.49 | 1/3           |                |               |
| H-CARRY        | main measure, without contracts held in October 2025 or February 2026           |  14 |        -1.16 |  -7.25 |   4.93 |    -9.85 |     7.53 | 1/3           |                |               |
| H-CARRY        | contract costs doubled                                                          |  16 |        -2.52 |  -7.63 |   2.58 |    -9.54 |     4.50 | 1/3           |                |               |
| H-CARRY        | 15 bps half-spread per leg                                                      |  16 |        -2.73 |  -7.84 |   2.37 |    -9.75 |     4.29 | 1/3           |                |               |
| H-CARRY        | 15% margin that earns nothing                                                   |  16 |        -1.99 |  -7.03 |   3.05 |    -8.92 |     4.94 | 1/3           |                |               |
| H-CARRY        | without the ETF's yearly cost                                                   |  16 |        -2.33 |  -7.44 |   2.78 |    -9.35 |     4.69 | 1/3           |                |               |
| H-CARRY prices | GOLDBEES price                                                                  |  34 |        -1.36 |  -4.74 |   1.71 |    -5.65 |     2.46 | 1/3           |                |               |
| H-CARRY prices | GOLDBEES price, part 1 (to June 2025)                                           |  18 |         2.67 |   0.64 |   4.66 |     0.21 |     5.08 | 2/2           |                |               |
| H-CARRY prices | GOLDBEES price, part 2 (from July 2025)                                         |  16 |        -5.88 | -10.19 |  -1.74 |   -10.97 |    -1.16 | 0/2           |                |               |
| H-CARRY prices | GOLDBEES price, without October 2025 and February 2026                          |  32 |        -1.06 |  -4.59 |   2.11 |    -5.57 |     2.70 | 1/3           |                |               |
| H-CARRY prices | GOLDBEES price, before the NAV change of 1 April 2026                           |  27 |         0.43 |  -2.66 |   3.16 |    -3.53 |     3.65 | 1/3           |                |               |
| H-CARRY prices | GOLDBEES price, after the NAV change of 1 April 2026                            |   7 |        -8.23 | -14.70 |  -3.81 |   -15.07 |    -3.27 | 0/1           |                |               |
| H-CARRY prices | GOLDBEES price, after the price-band change of 7 September 2026                 |   2 |        -3.88 |     |     |       |       | 0/1           |                |               |
| H-CARRY prices | GOLDBEES price, with the incomplete last month                                  |  35 |        -1.35 |  -4.64 |   1.67 |    -5.52 |     2.45 | 1/3           |                |               |
| H-CARRY prices | GOLDBEES price, cheaper route at each contract change                           |  34 |         0.87 |  -0.89 |   2.59 |    -1.41 |     2.94 | 2/3           |                |               |
| H-CARRY prices | average of GOLDBEES, HDFC, SBI and Kotak                                        |  34 |        -1.39 |  -4.76 |   1.72 |    -5.66 |     2.48 | 1/3           |                |               |
| H-CARRY prices | average of GOLDBEES, HDFC, SBI and Kotak, cheaper route at each contract change |  34 |         0.91 |  -0.79 |   2.60 |    -1.24 |     2.91 | 1/3           |                |               |
| H-CARRY prices | GOLDBEES NAV                                                                    |  34 |        -0.87 |  -4.16 |   2.03 |    -5.01 |     2.87 | 2/3           |                |               |
| H-CARRY prices | GOLDBEES NAV, cheaper route at each contract change                             |  34 |         1.01 |  -0.59 |   2.79 |    -1.02 |     3.28 | 1/3           |                |               |
| H-CARRY prices | silver, SILVERBEES price                                                        |  34 |        -3.87 |  -8.44 |   1.66 |    -9.33 |     3.20 | 0/3           |                |               |
| H-FUND         | main case, with the incomplete last month                                       |  35 |         0.86 |  -0.10 |   1.97 |    -0.26 |     2.28 | 1/3           |                |               |
| H-FUND         | main case                                                                       |  34 |         0.88 |  -0.14 |   2.09 |    -0.31 |     2.39 | 1/3           |              0.40 |             4.73 |
| H-FUND         | main case, part 1 (to June 2025)                                                |  18 |         1.67 |  -0.06 |   3.76 |    -0.45 |     4.30 | 1/2           |                |               |
| H-FUND         | main case, part 2 (from July 2025)                                              |  16 |        -0.01 |  -0.34 |   0.31 |    -0.41 |     0.39 | 1/2           |                |               |
| H-FUND         | main case, without October 2025 and February 2026                               |  32 |         0.88 |  -0.16 |   2.17 |    -0.35 |     2.47 | 1/3           |                |               |
| H-FUND         | main case, before the NAV change of 1 April 2026                                |  27 |         1.19 |  -0.03 |   2.61 |    -0.23 |     3.00 | 2/3           |                |               |
| H-FUND         | main case, after the NAV change of 1 April 2026                                 |   7 |        -0.31 |  -0.68 |   0.00 |    -0.77 |     0.00 | 0/1           |                |               |
| H-FUND         | main case, after the price-band change of 7 September 2026                      |   2 |        -0.41 |     |     |       |       | 0/1           |                |               |
| H-FUND         | cheaper trading: 3 bps a futures leg, 5 bps metal                               |  34 |         0.95 |  -0.51 |   2.64 |    -0.76 |     2.96 | 2/3           |              0.49 |             5.58 |
| H-FUND         | dearer trading: 10 bps a futures leg                                            |  34 |         0.49 |  -0.55 |   1.70 |    -0.75 |     1.98 | 2/3           |              0.38 |             4.02 |
| H-FUND         | dearer trading: 25 bps metal                                                    |  34 |        -0.62 |  -2.12 |   0.83 |    -2.39 |     1.17 | 0/3           |              0.31 |             4.16 |
| H-FUND         | both dearer: 10 and 25 bps                                                      |  34 |        -0.20 |  -1.32 |   1.04 |    -1.52 |     1.33 | 1/3           |              0.24 |             2.19 |
| H-FUND         | cash earns 0.5% a year less                                                     |  34 |         0.69 |  -0.28 |   1.84 |    -0.48 |     2.12 | 1/3           |              0.40 |             4.73 |
| H-FUND         | T-bills accepted as margin                                                      |  34 |         1.08 |  -0.01 |   2.35 |    -0.17 |     2.66 | 3/3           |              0.40 |             4.73 |
| H-FUND         | custody of 7 bps a year saved                                                   |  34 |         0.91 |  -0.12 |   2.13 |    -0.28 |     2.43 | 1/3           |              0.40 |             4.73 |
| H-FUND         | 2 bps a futures leg                                                             |  34 |         1.02 |  -0.33 |   2.53 |    -0.63 |     2.87 | 3/3           |              0.47 |             4.87 |
| H-FUND         | 15 bps a futures leg                                                            |  34 |        -0.56 |  -1.97 |   0.78 |    -2.19 |     1.04 | 0/3           |              0.33 |             4.59 |
| H-FUND         | always futures                                                                  |  34 |        -2.12 |  -5.33 |   0.82 |    -5.98 |     1.47 | 1/3           |              1.00 |             0.00 |
| H-FUND         | 15% margin that earns nothing                                                   |  34 |         0.66 |  -0.29 |   1.80 |    -0.51 |     2.08 | 1/3           |              0.40 |             4.73 |
| H-FUND         | holder of GOLDBEES                                                              |  34 |         0.03 |  -1.53 |   1.29 |    -1.82 |     1.62 | 1/3           |              0.35 |             4.59 |
| H-FUND         | holder of SBIGOLD                                                               |  34 |        -0.34 |  -2.30 |   1.16 |    -2.78 |     1.45 | 2/3           |              0.35 |             4.59 |
| H-FUND         | holder of HDFCGOLD                                                              |  34 |        -0.24 |  -2.08 |   1.21 |    -2.52 |     1.53 | 2/3           |              0.35 |             4.59 |
| H-FUND         | silver                                                                          |  34 |        -0.01 |  -4.15 |   4.03 |    -4.77 |     5.27 | 1/3           |              0.23 |             4.59 |

Contract by contract (shares of the money):

| from       | until      |   days |   interest |   etf_cost |   premium |   roll_cost |   advantage |
|:-----------|:-----------|-------:|-----------:|-----------:|----------:|------------:|------------:|
| 2024-01-29 | 2024-03-28 |     59 |     0.0105 |     0.0013 |    0.0029 |      0.0017 |      0.0072 |
| 2024-03-28 | 2024-05-29 |     62 |     0.0109 |     0.0014 |    0.0004 |      0.0017 |      0.0103 |
| 2024-05-29 | 2024-07-29 |     61 |     0.0106 |     0.0013 |    0.0011 |      0.0017 |      0.0092 |
| 2024-07-29 | 2024-09-26 |     59 |     0.0100 |     0.0013 |    0.0052 |      0.0017 |      0.0044 |
| 2024-09-26 | 2024-11-28 |     63 |     0.0104 |     0.0014 |    0.0114 |      0.0017 |     -0.0013 |
| 2024-11-28 | 2025-01-30 |     63 |     0.0105 |     0.0014 |    0.0109 |      0.0016 |     -0.0007 |
| 2025-01-30 | 2025-03-27 |     56 |     0.0092 |     0.0012 |    0.0039 |      0.0016 |      0.0049 |
| 2025-03-27 | 2025-05-29 |     63 |     0.0096 |     0.0014 |    0.0104 |      0.0016 |     -0.0010 |
| 2025-05-29 | 2025-07-29 |     61 |     0.0084 |     0.0013 |    0.0112 |      0.0016 |     -0.0030 |
| 2025-07-29 | 2025-09-25 |     58 |     0.0081 |     0.0013 |    0.0087 |      0.0016 |     -0.0010 |
| 2025-09-25 | 2025-11-28 |     64 |     0.0088 |     0.0014 |    0.0110 |      0.0016 |     -0.0024 |
| 2025-11-28 | 2026-01-30 |     63 |     0.0085 |     0.0014 |    0.0204 |      0.0016 |     -0.0122 |
| 2026-01-30 | 2026-03-24 |     53 |     0.0071 |     0.0012 |    0.0178 |      0.0016 |     -0.0112 |
| 2026-03-24 | 2026-05-29 |     66 |     0.0088 |     0.0014 |    0.0234 |      0.0016 |     -0.0147 |
| 2026-05-29 | 2026-07-29 |     61 |     0.0082 |     0.0013 |    0.0337 |      0.0016 |     -0.0258 |
| 2026-07-29 | 2026-09-25 |     58 |     0.0077 |     0.0013 |    0.0105 |      0.0016 |     -0.0032 |

After tax (illustration):

| investor                                      |   future_pct |   etf_pct |   difference |
|:----------------------------------------------|-------------:|----------:|-------------:|
| a fund that pays no tax itself                |        28.71 |     30.96 |        -2.25 |
| a company taxed at 25% either way             |        21.61 |     24.50 |        -2.89 |
| a person: 30% a year against 12.5% at the end |        20.15 |     27.81 |        -7.65 |
| a person: 30% a year against 20% at the end   |        20.15 |     25.84 |        -5.69 |

## 3. Trades on dear and cheap ETFs (bps a trade)

| order      | test     | case                                                              |   trades |   before_costs |   cost |    net |     lo |     hi |   won |   worst_fall |
|:-----------|:---------|:------------------------------------------------------------------|---------:|---------------:|-------:|-------:|-------:|-------:|------:|-------------:|
| Rs 1 lakh  | H-TRADE  | main rule                                                         |       90 |          172.7 |   73.8 |   98.9 | -114.0 |  498.8 |   0.6 |     -11839.7 |
| Rs 1 lakh  | H-TRADE  | main rule, gold                                                   |       48 |          -29.7 |   80.2 | -110.0 | -242.9 |   51.6 |   0.5 |      -7457.0 |
| Rs 1 lakh  | H-TRADE  | main rule, silver                                                 |       42 |          404.0 |   66.4 |  337.7 |  -86.2 |  830.6 |   0.7 |      -4718.3 |
| Rs 1 lakh  | H-TRADE  | main rule, 2024                                                   |       25 |           73.8 |   76.0 |   -2.1 | -215.1 |   49.9 |   0.5 |       -959.9 |
| Rs 1 lakh  | H-TRADE  | main rule, 2025                                                   |       24 |          703.9 |   73.3 |  630.6 |   38.3 |  911.8 |   0.8 |      -1546.7 |
| Rs 1 lakh  | H-TRADE  | main rule, 2026                                                   |       41 |          -78.0 |   72.7 | -150.7 | -178.7 |  -24.0 |   0.5 |     -11839.7 |
| Rs 1 lakh  | H-TRADE  | main rule, part 1 (to June 2025)                                  |       30 |           83.0 |   78.0 |    5.0 | -123.7 |   50.5 |   0.5 |       -852.1 |
| Rs 1 lakh  | H-TRADE  | main rule, gold, part 1 (to June 2025)                            |       20 |          153.4 |   76.5 |   77.0 |   54.4 |  103.4 |   0.7 |       -168.5 |
| Rs 1 lakh  | H-TRADE  | main rule, part 2 (from July 2025)                                |       60 |          217.5 |   71.7 |  145.9 | -144.7 |  772.2 |   0.6 |     -11839.7 |
| Rs 1 lakh  | H-TRADE  | main rule, gold, part 2 (from July 2025)                          |       28 |         -160.6 |   82.9 | -243.5 | -457.0 |  -70.1 |   0.4 |      -7351.7 |
| Rs 1 lakh  | H-TRADE  | main rule, without October 2025 and February 2026                 |       78 |           40.6 |   74.6 |  -34.1 | -135.9 |  191.3 |   0.5 |     -11900.4 |
| Rs 1 lakh  | H-TRADE  | main rule, gold, without October 2025 and February 2026           |       47 |          -33.7 |   79.6 | -113.3 | -252.2 |   51.9 |   0.5 |      -7457.0 |
| Rs 1 lakh  | H-TRADE  | main rule, before the NAV change of 1 April 2026                  |       88 |          178.2 |   72.8 |  105.4 | -109.8 |  496.8 |   0.6 |     -11503.9 |
| Rs 1 lakh  | H-TRADE  | main rule, gold, before the NAV change of 1 April 2026            |       46 |          -28.0 |   78.6 | -106.7 | -243.7 |   67.3 |   0.5 |      -6888.1 |
| Rs 1 lakh  | H-TRADE  | main rule, after the NAV change of 1 April 2026                   |        2 |          -69.5 |  116.5 | -186.0 | -237.2 | -134.8 |   0.0 |       -371.9 |
| Rs 1 lakh  | H-TRADE  | main rule, gold, after the NAV change of 1 April 2026             |        2 |          -69.5 |  116.5 | -186.0 | -237.2 | -134.8 |   0.0 |       -371.9 |
| Rs 1 lakh  | H-TRADE  | main rule, after the price-band change of 7 September 2026        |        1 |          -26.2 |  108.5 | -134.8 | -134.8 | -134.8 |   0.0 |       -134.8 |
| Rs 1 lakh  | H-TRADE  | main rule, gold, after the price-band change of 7 September 2026  |        1 |          -26.2 |  108.5 | -134.8 | -134.8 | -134.8 |   0.0 |       -134.8 |
| Rs 1 lakh  | H-SIMPLE | every gap of 2%, part 1 (to June 2025)                            |       42 |           82.2 |   80.2 |    2.0 |  -95.0 |   47.6 |   0.5 |      -1036.8 |
| Rs 1 lakh  | H-SIMPLE | every gap of 2%, part 2 (from July 2025)                          |      153 |          158.1 |   81.2 |   76.9 |   45.1 |  102.2 |   0.6 |     -11657.2 |
| Rs 1 lakh  | H-SIMPLE | every gap of 2%, without October 2025 and February 2026           |      154 |          129.6 |   80.5 |   49.1 |  -11.8 |   71.4 |   0.6 |     -10151.2 |
| Rs 1 lakh  | H-SIMPLE | every gap of 2%, before the NAV change of 1 April 2026            |      192 |          144.1 |   80.4 |   63.7 |   25.8 |   84.5 |   0.6 |     -11657.2 |
| Rs 1 lakh  | H-SIMPLE | every gap of 2%, after the NAV change of 1 April 2026             |        3 |           -7.6 |  120.2 | -127.8 | -237.2 |  -11.5 |   0.0 |       -383.4 |
| Rs 1 lakh  | H-SIMPLE | every gap of 2%, after the price-band change of 7 September 2026  |        1 |          -26.2 |  108.5 | -134.8 | -134.8 | -134.8 |   0.0 |       -134.8 |
| Rs 1 lakh  | H-TRADE  | costs doubled                                                     |       90 |          172.7 |   73.8 |   25.2 | -187.6 |  424.8 |   0.4 |     -13420.7 |
| Rs 1 lakh  | H-TRADE  | funds costing 10 bps or less                                      |       43 |          197.7 |   63.6 |  134.1 |   -8.2 |  497.9 |   0.7 |      -4942.0 |
| Rs 1 lakh  | H-TRADE  | changes once and does not go back (half the cost)                 |       90 |          172.7 |   73.8 |  135.8 |  -77.6 |  536.3 |   0.6 |     -11077.5 |
| Rs 1 lakh  | H-TRADE  | back after 5 days                                                 |      118 |          362.4 |   69.2 |  293.3 |  -52.0 |  528.6 |   0.6 |      -6013.9 |
| Rs 1 lakh  | H-TRADE  | back after 10 days                                                |      107 |           39.6 |   71.5 |  -31.9 | -273.2 |  358.3 |   0.4 |     -16876.9 |
| Rs 1 lakh  | H-SIMPLE | every gap of 2%, both sides                                       |      195 |          141.7 |   81.0 |   60.8 |   20.9 |   81.0 |   0.6 |     -11657.2 |
| Rs 1 lakh  | H-SIMPLE | dear side                                                         |       95 |          179.2 |   78.3 |  100.9 |  -95.9 |  470.2 |   0.6 |     -10803.6 |
| Rs 1 lakh  | H-SIMPLE | cheap side                                                        |      100 |          106.2 |   83.5 |   22.6 | -267.1 |  263.0 |   0.6 |     -12672.5 |
| Rs 1 lakh  | H-SELECT | main rule minus every gap                                         |       90 |             |     |   38.2 | -175.3 |  422.8 |    |           |
| Rs 1 lakh  | H-SELECT | main rule minus every gap, without October 2025 and February 2026 |       78 |             |     |  -83.1 | -195.8 |  139.1 |    |           |
| Rs 10 lakh | H-TRADE  | main rule                                                         |       57 |          241.2 |   75.1 |  166.1 |    0.5 |  502.0 |   0.6 |      -6718.4 |
| Rs 10 lakh | H-TRADE  | main rule, gold                                                   |       27 |          106.4 |   78.7 |   27.7 | -297.2 |  104.9 |   0.6 |      -3192.4 |
| Rs 10 lakh | H-TRADE  | main rule, silver                                                 |       30 |          362.5 |   71.8 |  290.6 |  -48.2 |  771.3 |   0.7 |      -3526.0 |
| Rs 10 lakh | H-TRADE  | main rule, 2024                                                   |       12 |           64.6 |   81.1 |  -16.5 | -204.6 |   46.3 |   0.6 |       -377.4 |
| Rs 10 lakh | H-TRADE  | main rule, 2025                                                   |       15 |          630.3 |   71.8 |  558.6 |   24.7 |  915.1 |   0.7 |      -1230.9 |
| Rs 10 lakh | H-TRADE  | main rule, 2026                                                   |       30 |          117.2 |   74.4 |   42.9 |  -14.8 |   57.2 |   0.6 |      -6718.4 |
| Rs 10 lakh | H-TRADE  | main rule, part 1 (to June 2025)                                  |       14 |           76.2 |   78.7 |   -2.5 | -133.1 |   65.9 |   0.6 |       -377.4 |
| Rs 10 lakh | H-TRADE  | main rule, gold, part 1 (to June 2025)                            |        9 |          152.8 |   78.7 |   74.1 |   45.1 |  242.4 |   0.9 |        -38.3 |
| Rs 10 lakh | H-TRADE  | main rule, part 2 (from July 2025)                                |       43 |          294.9 |   73.9 |  221.0 |   31.6 |  751.7 |   0.7 |      -6718.4 |
| Rs 10 lakh | H-TRADE  | main rule, gold, part 2 (from July 2025)                          |       18 |           83.2 |   78.8 |    4.5 | -615.4 |  109.2 |   0.4 |      -3192.4 |
| Rs 10 lakh | H-TRADE  | main rule, without October 2025 and February 2026                 |       49 |          119.6 |   75.4 |   44.2 |  -23.7 |   99.0 |   0.6 |      -6775.6 |
| Rs 10 lakh | H-TRADE  | main rule, gold, without October 2025 and February 2026           |       27 |          106.4 |   78.7 |   27.7 | -297.2 |  104.9 |   0.6 |      -3192.4 |
| Rs 10 lakh | H-SIMPLE | every gap of 2%, part 1 (to June 2025)                            |       42 |           92.3 |  114.1 |  -21.8 | -128.4 |   29.0 |   0.5 |      -1426.8 |
| Rs 10 lakh | H-SIMPLE | every gap of 2%, part 2 (from July 2025)                          |      153 |          164.7 |  104.7 |   60.0 |   -8.3 |   96.0 |   0.5 |      -9228.7 |
| Rs 10 lakh | H-SIMPLE | every gap of 2%, without October 2025 and February 2026           |      154 |          148.5 |  105.3 |   43.2 |  -43.3 |   81.4 |   0.5 |      -8680.2 |
| Rs 10 lakh | H-SIMPLE | every gap of 2%, before the NAV change of 1 April 2026            |      192 |          151.3 |  105.7 |   45.6 |  -16.6 |   79.6 |   0.5 |      -9228.7 |
| Rs 10 lakh | H-SIMPLE | every gap of 2%, after the NAV change of 1 April 2026             |        3 |            6.9 |  171.7 | -164.8 | -256.5 |  -14.8 |   0.0 |       -494.3 |
| Rs 10 lakh | H-SIMPLE | every gap of 2%, after the price-band change of 7 September 2026  |        1 |          -74.5 |  148.6 | -223.0 | -223.0 | -223.0 |   0.0 |       -223.0 |
| Rs 10 lakh | H-TRADE  | costs doubled                                                     |       57 |          241.2 |   75.1 |   91.0 |  -78.9 |  429.0 |   0.5 |      -7647.0 |
| Rs 10 lakh | H-TRADE  | funds costing 10 bps or less                                      |       12 |          569.4 |   56.7 |  512.7 |  226.4 | 1134.0 |   0.9 |       -596.3 |
| Rs 10 lakh | H-TRADE  | changes once and does not go back (half the cost)                 |       57 |          241.2 |   75.1 |  203.6 |   40.1 |  539.2 |   0.7 |      -6322.8 |
| Rs 10 lakh | H-TRADE  | high cost case                                                    |       57 |          241.2 |  145.2 |   96.0 |  -73.8 |  427.4 |   0.5 |      -7725.3 |
| Rs 10 lakh | H-TRADE  | back after 5 days                                                 |       77 |          397.0 |   71.5 |  325.5 |  -49.9 |  552.7 |   0.7 |      -4894.7 |
| Rs 10 lakh | H-TRADE  | back after 10 days                                                |       69 |           51.4 |   75.2 |  -23.8 | -236.8 |  346.3 |   0.4 |      -8545.9 |
| Rs 10 lakh | H-SIMPLE | every gap of 2%, both sides                                       |      195 |          149.1 |  106.7 |   42.4 |  -19.6 |   77.6 |   0.5 |      -9228.7 |
| Rs 10 lakh | H-SIMPLE | dear side                                                         |       95 |          246.0 |  108.4 |  137.6 |  -39.5 |  450.8 |   0.6 |      -9494.3 |
| Rs 10 lakh | H-SIMPLE | cheap side                                                        |      100 |           57.1 |  105.1 |  -48.0 | -311.6 |  153.4 |   0.4 |     -13178.3 |
| Rs 10 lakh | H-SELECT | main rule minus every gap                                         |       57 |             |     |  123.7 |  -23.1 |  483.8 |    |           |
| Rs 10 lakh | H-SELECT | main rule minus every gap, without October 2025 and February 2026 |       49 |             |     |    1.0 |  -33.4 |   80.6 |    |           |

On the terms of P16 (1 kg contract, no interest). `exit_exec_lag` 0 = exit as first planned:

| family             | size        |   hold_max |   exit_exec_lag | rule     |   trades |   gross_bps |   cost_bps |   net_bps |    low |   high |   net_2x_bps |
|:-------------------|:------------|-----------:|----------------:|:---------|---------:|------------:|-----------:|----------:|-------:|-------:|-------------:|
| ETF against future | central_10L |          1 |               0 | B-ALWAYS |      857 |        29.4 |       94.9 |     -65.5 | -109.4 |   -0.5 |       -160.5 |
| ETF against future | central_10L |          1 |               0 | B-BIG    |      322 |       115.6 |       94.4 |      21.2 | -100.4 |  138.5 |        -73.2 |
| ETF against future | central_10L |          1 |               0 | B-RULE   |      519 |        36.4 |       96.5 |     -60.0 |  -94.0 |  -13.3 |       -156.5 |
| ETF against future | central_10L |          1 |               0 | B-EDGE   |        7 |      -112.3 |       64.4 |    -176.7 | -176.7 | -176.7 |       -241.1 |
| ETF against future | central_10L |          1 |               1 | B-ALWAYS |      857 |        29.4 |       94.9 |     -65.5 | -109.4 |   -0.5 |       -160.5 |
| ETF against future | central_10L |          1 |               1 | B-BIG    |      322 |       115.6 |       94.4 |      21.2 | -100.4 |  138.5 |        -73.2 |
| ETF against future | central_10L |          1 |               1 | B-RULE   |      519 |        36.4 |       96.5 |     -60.0 |  -94.0 |  -13.3 |       -156.5 |
| ETF against future | central_10L |          1 |               1 | B-EDGE   |        7 |      -112.3 |       64.4 |    -176.7 | -176.7 | -176.7 |       -241.1 |
| ETF against future | central_10L |          3 |               0 | B-ALWAYS |      692 |        81.0 |       97.3 |     -16.3 |  -74.7 |   43.2 |       -113.6 |
| ETF against future | central_10L |          3 |               0 | B-BIG    |      261 |       153.3 |       97.0 |      56.3 |  -72.9 |  172.2 |        -40.7 |
| ETF against future | central_10L |          3 |               0 | B-RULE   |      462 |        98.9 |       98.0 |       0.9 |  -75.6 |   77.6 |        -97.1 |
| ETF against future | central_10L |          3 |               0 | B-EDGE   |       49 |       -91.1 |       70.4 |    -161.5 | -228.8 |  136.9 |       -231.9 |
| ETF against future | central_10L |          3 |               1 | B-ALWAYS |      721 |        57.2 |       98.7 |     -41.5 | -101.1 |   26.6 |       -140.2 |
| ETF against future | central_10L |          3 |               1 | B-BIG    |      268 |       139.9 |       97.2 |      42.7 |  -91.9 |  160.7 |        -54.5 |
| ETF against future | central_10L |          3 |               1 | B-RULE   |      478 |        66.0 |       99.2 |     -33.3 | -117.4 |   54.2 |       -132.5 |
| ETF against future | central_10L |          3 |               1 | B-EDGE   |       51 |        88.3 |       70.9 |      17.4 |  -35.6 |  244.3 |        -53.5 |
| ETF against future | central_10L |          5 |               0 | B-ALWAYS |      653 |       105.5 |       97.9 |       7.6 |  -64.4 |   79.4 |        -90.3 |
| ETF against future | central_10L |          5 |               0 | B-BIG    |      241 |       199.8 |       97.2 |     102.7 |  -49.0 |  216.7 |          5.5 |
| ETF against future | central_10L |          5 |               0 | B-RULE   |      450 |       115.4 |       98.5 |      16.9 |  -68.2 |  110.4 |        -81.6 |
| ETF against future | central_10L |          5 |               0 | B-EDGE   |       91 |       130.5 |       71.8 |      58.7 |  -90.0 |  142.3 |        -13.1 |
| ETF against future | central_10L |          5 |               1 | B-ALWAYS |      686 |        74.2 |       99.3 |     -25.1 |  -97.3 |   47.1 |       -124.4 |
| ETF against future | central_10L |          5 |               1 | B-BIG    |      251 |       172.3 |       97.3 |      74.9 |  -78.8 |  190.8 |        -22.4 |
| ETF against future | central_10L |          5 |               1 | B-RULE   |      468 |        76.2 |       99.7 |     -23.6 | -114.5 |   68.2 |       -123.3 |
| ETF against future | central_10L |          5 |               1 | B-EDGE   |       83 |       124.8 |       74.9 |      49.9 |  -30.8 |   98.1 |        -25.0 |
| ETF against future | central_10L |         10 |               0 | B-ALWAYS |      626 |       110.2 |       99.4 |      10.8 |  -67.7 |   95.2 |        -88.6 |
| ETF against future | central_10L |         10 |               0 | B-BIG    |      230 |       202.0 |       98.5 |     103.5 |  -60.6 |  232.9 |          5.0 |
| ETF against future | central_10L |         10 |               0 | B-RULE   |      446 |       130.3 |       99.2 |      31.2 |  -65.4 |  138.1 |        -68.0 |
| ETF against future | central_10L |         10 |               0 | B-EDGE   |      148 |       151.8 |       74.0 |      77.7 |  -73.6 |  158.4 |          3.7 |
| ETF against future | central_10L |         10 |               1 | B-ALWAYS |      661 |        70.4 |      100.7 |     -30.3 | -104.5 |   49.5 |       -131.0 |
| ETF against future | central_10L |         10 |               1 | B-BIG    |      240 |       177.6 |       98.5 |      79.1 |  -73.3 |  196.3 |        -19.4 |
| ETF against future | central_10L |         10 |               1 | B-RULE   |      465 |        79.4 |      100.3 |     -20.9 | -115.0 |   75.8 |       -121.2 |
| ETF against future | central_10L |         10 |               1 | B-EDGE   |      139 |       116.1 |       76.5 |      39.6 |  -84.1 |  146.0 |        -36.9 |
| ETF against future | central_10L |         20 |               0 | B-ALWAYS |      621 |       110.7 |       99.6 |      11.1 |  -67.9 |   95.7 |        -88.5 |
| ETF against future | central_10L |         20 |               0 | B-BIG    |      229 |       207.7 |       98.6 |     109.1 |  -50.6 |  233.8 |         10.6 |
| ETF against future | central_10L |         20 |               0 | B-RULE   |      445 |       132.3 |       99.2 |      33.1 |  -64.5 |  139.8 |        -66.1 |
| ETF against future | central_10L |         20 |               0 | B-EDGE   |      233 |       147.9 |       72.4 |      75.4 |  -56.2 |  187.4 |          3.0 |
| ETF against future | central_10L |         20 |               1 | B-ALWAYS |      658 |        72.7 |      100.9 |     -28.1 | -104.4 |   52.0 |       -129.0 |
| ETF against future | central_10L |         20 |               1 | B-BIG    |      240 |       178.5 |       98.6 |      80.0 |  -73.3 |  197.8 |        -18.6 |
| ETF against future | central_10L |         20 |               1 | B-RULE   |      465 |        80.2 |      100.3 |     -20.2 | -114.5 |   76.3 |       -120.5 |
| ETF against future | central_10L |         20 |               1 | B-EDGE   |      194 |       140.8 |       75.9 |      64.9 |  -55.3 |  163.5 |        -10.9 |
| ETF against future | small_1L    |          1 |               0 | B-ALWAYS |      857 |        29.4 |       58.4 |     -29.0 |  -72.5 |   35.0 |        -87.4 |
| ETF against future | small_1L    |          1 |               0 | B-BIG    |      322 |       115.6 |       58.0 |      57.6 |  -60.0 |  172.0 |         -0.4 |
| ETF against future | small_1L    |          1 |               0 | B-RULE   |      519 |        36.4 |       59.1 |     -22.7 |  -56.9 |   24.9 |        -81.7 |
| ETF against future | small_1L    |          1 |               0 | B-EDGE   |       14 |      -138.7 |       48.2 |    -186.9 | -424.7 |  -56.3 |       -235.1 |
| ETF against future | small_1L    |          1 |               1 | B-ALWAYS |      857 |        29.4 |       58.4 |     -29.0 |  -72.5 |   35.0 |        -87.4 |
| ETF against future | small_1L    |          1 |               1 | B-BIG    |      322 |       115.6 |       58.0 |      57.6 |  -60.0 |  172.0 |         -0.4 |
| ETF against future | small_1L    |          1 |               1 | B-RULE   |      519 |        36.4 |       59.1 |     -22.7 |  -56.9 |   24.9 |        -81.7 |
| ETF against future | small_1L    |          1 |               1 | B-EDGE   |       14 |      -138.7 |       48.2 |    -186.9 | -424.7 |  -56.3 |       -235.1 |
| ETF against future | small_1L    |          3 |               0 | B-ALWAYS |      692 |        81.0 |       60.0 |      21.0 |  -36.2 |   79.3 |        -39.0 |
| ETF against future | small_1L    |          3 |               0 | B-BIG    |      261 |       153.3 |       59.6 |      93.7 |  -32.9 |  208.0 |         34.1 |
| ETF against future | small_1L    |          3 |               0 | B-RULE   |      462 |        98.9 |       60.2 |      38.7 |  -36.6 |  113.5 |        -21.6 |
| ETF against future | small_1L    |          3 |               0 | B-EDGE   |       88 |       -38.4 |       51.1 |     -89.6 | -170.8 |  115.0 |       -140.7 |
| ETF against future | small_1L    |          3 |               1 | B-ALWAYS |      721 |        57.2 |       60.6 |      -3.4 |  -61.0 |   61.0 |        -64.1 |
| ETF against future | small_1L    |          3 |               1 | B-BIG    |      268 |       139.9 |       59.8 |      80.1 |  -50.7 |  195.8 |         20.3 |
| ETF against future | small_1L    |          3 |               1 | B-RULE   |      478 |        66.0 |       60.8 |       5.1 |  -76.9 |   90.4 |        -55.7 |
| ETF against future | small_1L    |          3 |               1 | B-EDGE   |       82 |        93.7 |       52.0 |      41.6 |   -8.5 |   90.3 |        -10.4 |
| ETF against future | small_1L    |          5 |               0 | B-ALWAYS |      653 |       105.5 |       60.5 |      45.0 |  -26.0 |  115.1 |        -15.5 |
| ETF against future | small_1L    |          5 |               0 | B-BIG    |      241 |       199.8 |       60.0 |     139.8 |   -7.8 |  252.4 |         79.8 |
| ETF against future | small_1L    |          5 |               0 | B-RULE   |      450 |       115.4 |       60.6 |      54.8 |  -30.0 |  145.8 |         -5.8 |
| ETF against future | small_1L    |          5 |               0 | B-EDGE   |      146 |       138.3 |       54.0 |      84.3 |  -64.2 |  158.4 |         30.4 |
| ETF against future | small_1L    |          5 |               1 | B-ALWAYS |      686 |        74.2 |       61.2 |      13.1 |  -55.7 |   82.3 |        -48.1 |
| ETF against future | small_1L    |          5 |               1 | B-BIG    |      251 |       172.3 |       60.3 |     112.0 |  -37.9 |  227.1 |         51.8 |
| ETF against future | small_1L    |          5 |               1 | B-RULE   |      468 |        76.2 |       61.2 |      15.0 |  -74.2 |  103.5 |        -46.2 |
| ETF against future | small_1L    |          5 |               1 | B-EDGE   |      137 |       138.2 |       54.5 |      83.7 |  -36.2 |  164.0 |         29.2 |
| ETF against future | small_1L    |         10 |               0 | B-ALWAYS |      626 |       110.2 |       61.3 |      48.9 |  -29.1 |  131.9 |        -12.5 |
| ETF against future | small_1L    |         10 |               0 | B-BIG    |      230 |       202.0 |       60.8 |     141.3 |  -20.9 |  268.6 |         80.5 |
| ETF against future | small_1L    |         10 |               0 | B-RULE   |      446 |       130.3 |       61.0 |      69.3 |  -28.4 |  174.9 |          8.3 |
| ETF against future | small_1L    |         10 |               0 | B-EDGE   |      243 |       170.0 |       54.1 |     115.9 |  -38.6 |  251.2 |         61.8 |
| ETF against future | small_1L    |         10 |               1 | B-ALWAYS |      661 |        70.4 |       61.9 |       8.5 |  -62.2 |   86.0 |        -53.5 |
| ETF against future | small_1L    |         10 |               1 | B-BIG    |      240 |       177.6 |       61.0 |     116.6 |  -33.5 |  234.4 |         55.6 |
| ETF against future | small_1L    |         10 |               1 | B-RULE   |      465 |        79.4 |       61.5 |      17.9 |  -73.7 |  113.2 |        -43.6 |
| ETF against future | small_1L    |         10 |               1 | B-EDGE   |      204 |       162.7 |       55.3 |     107.4 |  -49.0 |  223.4 |         52.1 |
| ETF against future | small_1L    |         20 |               0 | B-ALWAYS |      621 |       110.7 |       61.4 |      49.3 |  -29.5 |  132.3 |        -12.1 |
| ETF against future | small_1L    |         20 |               0 | B-BIG    |      229 |       207.7 |       60.8 |     146.9 |  -10.2 |  270.2 |         86.1 |
| ETF against future | small_1L    |         20 |               0 | B-RULE   |      445 |       132.3 |       61.0 |      71.3 |  -26.6 |  176.5 |         10.2 |
| ETF against future | small_1L    |         20 |               0 | B-EDGE   |      394 |       144.2 |       55.0 |      89.2 |  -27.3 |  213.4 |         34.2 |
| ETF against future | small_1L    |         20 |               1 | B-ALWAYS |      658 |        72.7 |       62.0 |      10.7 |  -62.5 |   88.3 |        -51.3 |
| ETF against future | small_1L    |         20 |               1 | B-BIG    |      240 |       178.5 |       61.0 |     117.5 |  -32.4 |  235.9 |         56.5 |
| ETF against future | small_1L    |         20 |               1 | B-RULE   |      465 |        80.2 |       61.5 |      18.6 |  -73.4 |  113.2 |        -42.9 |
| ETF against future | small_1L    |         20 |               1 | B-EDGE   |      319 |       128.7 |       56.4 |      72.3 |  -54.2 |  187.1 |         15.8 |
| pair of ETFs       | central_10L |          1 |               0 | B-ALWAYS |     5864 |         2.9 |      167.8 |    -164.9 | -181.8 | -149.7 |       -332.8 |
| pair of ETFs       | central_10L |          1 |               0 | B-BIG    |      730 |        33.6 |      186.1 |    -152.5 | -216.9 |  -94.1 |       -338.6 |
| pair of ETFs       | central_10L |          1 |               0 | B-RULE   |     4254 |         4.9 |      162.6 |    -157.7 | -174.1 | -141.0 |       -320.3 |
| pair of ETFs       | central_10L |          1 |               1 | B-ALWAYS |     5864 |         2.9 |      167.8 |    -164.9 | -181.8 | -149.7 |       -332.8 |
| pair of ETFs       | central_10L |          1 |               1 | B-BIG    |      730 |        33.6 |      186.1 |    -152.5 | -216.9 |  -94.1 |       -338.6 |
| pair of ETFs       | central_10L |          1 |               1 | B-RULE   |     4254 |         4.9 |      162.6 |    -157.7 | -174.1 | -141.0 |       -320.3 |
| pair of ETFs       | central_10L |          3 |               0 | B-ALWAYS |     4222 |        14.5 |      170.5 |    -156.0 | -172.4 | -138.9 |       -326.5 |
| pair of ETFs       | central_10L |          3 |               0 | B-BIG    |      608 |        45.0 |      188.6 |    -143.7 | -191.3 |  -94.4 |       -332.3 |
| pair of ETFs       | central_10L |          3 |               0 | B-RULE   |     3179 |        16.2 |      165.7 |    -149.4 | -169.4 | -123.9 |       -315.1 |
| pair of ETFs       | central_10L |          3 |               0 | B-EDGE   |        2 |      -418.4 |       80.5 |    -498.9 | -498.9 | -498.9 |       -579.5 |
| pair of ETFs       | central_10L |          3 |               1 | B-ALWAYS |     4311 |         7.1 |      171.0 |    -163.8 | -177.4 | -150.4 |       -334.8 |
| pair of ETFs       | central_10L |          3 |               1 | B-BIG    |      599 |        45.4 |      188.9 |    -143.5 | -199.7 |  -79.9 |       -332.4 |
| pair of ETFs       | central_10L |          3 |               1 | B-RULE   |     3217 |        10.9 |      166.2 |    -155.3 | -174.1 | -130.8 |       -321.4 |
| pair of ETFs       | central_10L |          3 |               1 | B-EDGE   |        2 |      -418.4 |       80.5 |    -498.9 | -498.9 | -498.9 |       -579.5 |
| pair of ETFs       | central_10L |          5 |               0 | B-ALWAYS |     3767 |        21.1 |      172.7 |    -151.6 | -170.8 | -125.6 |       -324.3 |
| pair of ETFs       | central_10L |          5 |               0 | B-BIG    |      571 |        77.4 |      187.0 |    -109.6 | -174.0 |  -32.7 |       -296.6 |
| pair of ETFs       | central_10L |          5 |               0 | B-RULE   |     2843 |        18.9 |      167.8 |    -148.8 | -168.5 | -122.9 |       -316.6 |
| pair of ETFs       | central_10L |          5 |               0 | B-EDGE   |        8 |      -144.4 |       98.9 |    -243.3 | -243.3 | -243.3 |       -342.2 |
| pair of ETFs       | central_10L |          5 |               1 | B-ALWAYS |     3868 |         9.3 |      172.8 |    -163.5 | -179.1 | -143.7 |       -336.3 |
| pair of ETFs       | central_10L |          5 |               1 | B-BIG    |      555 |        66.1 |      186.7 |    -120.7 | -181.7 |  -41.0 |       -307.4 |
| pair of ETFs       | central_10L |          5 |               1 | B-RULE   |     2923 |        10.9 |      168.3 |    -157.4 | -175.9 | -132.5 |       -325.7 |
| pair of ETFs       | central_10L |          5 |               1 | B-EDGE   |        9 |       -80.8 |      101.7 |    -182.5 | -182.5 | -182.5 |       -284.1 |
| pair of ETFs       | central_10L |         10 |               0 | B-ALWAYS |     3401 |        25.5 |      174.3 |    -148.8 | -169.5 | -120.6 |       -323.1 |
| pair of ETFs       | central_10L |         10 |               0 | B-BIG    |      540 |        82.7 |      184.9 |    -102.2 | -168.2 |  -23.0 |       -287.1 |
| pair of ETFs       | central_10L |         10 |               0 | B-RULE   |     2615 |        24.7 |      169.5 |    -144.8 | -166.8 | -113.5 |       -314.3 |
| pair of ETFs       | central_10L |         10 |               0 | B-EDGE   |       19 |        23.9 |       99.0 |     -75.1 | -385.9 |   37.0 |       -174.1 |
| pair of ETFs       | central_10L |         10 |               1 | B-ALWAYS |     3480 |        14.1 |      174.2 |    -160.2 | -178.9 | -135.4 |       -334.4 |
| pair of ETFs       | central_10L |         10 |               1 | B-BIG    |      520 |        70.1 |      186.8 |    -116.6 | -176.3 |  -37.9 |       -303.4 |
| pair of ETFs       | central_10L |         10 |               1 | B-RULE   |     2654 |        14.1 |      170.3 |    -156.3 | -176.3 | -128.9 |       -326.6 |
| pair of ETFs       | central_10L |         10 |               1 | B-EDGE   |       22 |       138.6 |      105.5 |      33.0 |   -6.9 |   41.2 |        -72.5 |
| pair of ETFs       | central_10L |         20 |               0 | B-ALWAYS |     3259 |        27.9 |      175.1 |    -147.2 | -167.6 | -120.3 |       -322.4 |
| pair of ETFs       | central_10L |         20 |               0 | B-BIG    |      535 |        84.7 |      185.2 |    -100.5 | -164.1 |  -23.2 |       -285.7 |
| pair of ETFs       | central_10L |         20 |               0 | B-RULE   |     2502 |        27.0 |      170.3 |    -143.4 | -165.4 | -113.5 |       -313.7 |
| pair of ETFs       | central_10L |         20 |               0 | B-EDGE   |       59 |       191.0 |      104.0 |      87.0 |  -48.1 |  173.0 |        -16.9 |
| pair of ETFs       | central_10L |         20 |               1 | B-ALWAYS |     3342 |        14.9 |      175.2 |    -160.3 | -178.7 | -136.4 |       -335.5 |
| pair of ETFs       | central_10L |         20 |               1 | B-BIG    |      514 |        71.4 |      187.2 |    -115.8 | -176.5 |  -36.2 |       -302.9 |
| pair of ETFs       | central_10L |         20 |               1 | B-RULE   |     2555 |        16.1 |      170.8 |    -154.7 | -175.1 | -126.3 |       -325.5 |
| pair of ETFs       | central_10L |         20 |               1 | B-EDGE   |       55 |       222.7 |      104.8 |     117.8 |  -41.5 |  231.2 |         13.0 |
| pair of ETFs       | small_1L    |          1 |               0 | B-ALWAYS |     5864 |         2.9 |       86.2 |     -83.3 |  -91.6 |  -74.5 |       -169.5 |
| pair of ETFs       | small_1L    |          1 |               0 | B-BIG    |      730 |        33.6 |       93.5 |     -59.9 | -102.8 |  -22.4 |       -153.4 |
| pair of ETFs       | small_1L    |          1 |               0 | B-RULE   |     4254 |         4.9 |       84.1 |     -79.2 |  -88.8 |  -68.2 |       -163.3 |
| pair of ETFs       | small_1L    |          1 |               0 | B-EDGE   |        2 |      -418.4 |       52.8 |    -471.3 | -471.3 | -471.3 |       -524.1 |
| pair of ETFs       | small_1L    |          1 |               1 | B-ALWAYS |     5864 |         2.9 |       86.2 |     -83.3 |  -91.6 |  -74.5 |       -169.5 |
| pair of ETFs       | small_1L    |          1 |               1 | B-BIG    |      730 |        33.6 |       93.5 |     -59.9 | -102.8 |  -22.4 |       -153.4 |
| pair of ETFs       | small_1L    |          1 |               1 | B-RULE   |     4254 |         4.9 |       84.1 |     -79.2 |  -88.8 |  -68.2 |       -163.3 |
| pair of ETFs       | small_1L    |          1 |               1 | B-EDGE   |        2 |      -418.4 |       52.8 |    -471.3 | -471.3 | -471.3 |       -524.1 |
| pair of ETFs       | small_1L    |          3 |               0 | B-ALWAYS |     4222 |        14.5 |       87.3 |     -72.8 |  -82.3 |  -61.3 |       -160.1 |
| pair of ETFs       | small_1L    |          3 |               0 | B-BIG    |      608 |        45.0 |       94.5 |     -49.5 |  -80.1 |  -18.3 |       -144.1 |
| pair of ETFs       | small_1L    |          3 |               0 | B-RULE   |     3179 |        16.2 |       85.3 |     -69.1 |  -83.3 |  -48.7 |       -154.5 |
| pair of ETFs       | small_1L    |          3 |               0 | B-EDGE   |        9 |       -80.8 |       60.7 |    -141.5 | -141.5 | -141.5 |       -202.1 |
| pair of ETFs       | small_1L    |          3 |               1 | B-ALWAYS |     4311 |         7.1 |       87.5 |     -80.4 |  -88.0 |  -72.1 |       -167.8 |
| pair of ETFs       | small_1L    |          3 |               1 | B-BIG    |      599 |        45.4 |       94.6 |     -49.2 |  -88.6 |   -3.2 |       -143.9 |
| pair of ETFs       | small_1L    |          3 |               1 | B-RULE   |     3217 |        10.9 |       85.5 |     -74.7 |  -87.8 |  -54.6 |       -160.2 |
| pair of ETFs       | small_1L    |          3 |               1 | B-EDGE   |       11 |        20.5 |       61.2 |     -40.6 |  -44.2 |   -5.5 |       -101.8 |
| pair of ETFs       | small_1L    |          5 |               0 | B-ALWAYS |     3767 |        21.1 |       88.2 |     -67.1 |  -80.5 |  -46.3 |       -155.3 |
| pair of ETFs       | small_1L    |          5 |               0 | B-BIG    |      571 |        77.4 |       93.9 |     -16.5 |  -66.8 |   45.0 |       -110.4 |
| pair of ETFs       | small_1L    |          5 |               0 | B-RULE   |     2843 |        18.9 |       86.2 |     -67.3 |  -81.6 |  -45.8 |       -153.5 |
| pair of ETFs       | small_1L    |          5 |               0 | B-EDGE   |       22 |        35.2 |       59.5 |     -24.3 | -304.9 |  204.7 |        -83.8 |
| pair of ETFs       | small_1L    |          5 |               1 | B-ALWAYS |     3868 |         9.3 |       88.2 |     -78.9 |  -89.6 |  -63.2 |       -167.1 |
| pair of ETFs       | small_1L    |          5 |               1 | B-BIG    |      555 |        66.1 |       93.8 |     -27.7 |  -79.6 |   37.2 |       -121.5 |
| pair of ETFs       | small_1L    |          5 |               1 | B-RULE   |     2923 |        10.9 |       86.4 |     -75.5 |  -89.0 |  -54.7 |       -161.9 |
| pair of ETFs       | small_1L    |          5 |               1 | B-EDGE   |       23 |       151.6 |       62.1 |      89.5 |   40.5 |  108.3 |         27.4 |
| pair of ETFs       | small_1L    |         10 |               0 | B-ALWAYS |     3401 |        25.5 |       88.8 |     -63.3 |  -79.1 |  -39.5 |       -152.2 |
| pair of ETFs       | small_1L    |         10 |               0 | B-BIG    |      540 |        82.7 |       93.0 |     -10.3 |  -68.5 |   54.7 |       -103.4 |
| pair of ETFs       | small_1L    |         10 |               0 | B-RULE   |     2615 |        24.7 |       86.9 |     -62.2 |  -79.9 |  -35.0 |       -149.1 |
| pair of ETFs       | small_1L    |         10 |               0 | B-EDGE   |       64 |       180.4 |       59.8 |     120.6 |   -0.4 |  194.7 |         60.7 |
| pair of ETFs       | small_1L    |         10 |               1 | B-ALWAYS |     3480 |        14.1 |       88.8 |     -74.7 |  -89.1 |  -52.9 |       -163.5 |
| pair of ETFs       | small_1L    |         10 |               1 | B-BIG    |      520 |        70.1 |       93.8 |     -23.7 |  -77.6 |   41.9 |       -117.4 |
| pair of ETFs       | small_1L    |         10 |               1 | B-RULE   |     2654 |        14.1 |       87.2 |     -73.2 |  -89.0 |  -49.1 |       -160.4 |
| pair of ETFs       | small_1L    |         10 |               1 | B-EDGE   |       58 |       224.9 |       63.2 |     161.8 |   14.1 |  267.4 |         98.6 |
| pair of ETFs       | small_1L    |         20 |               0 | B-ALWAYS |     3259 |        27.9 |       89.2 |     -61.2 |  -77.4 |  -37.8 |       -150.4 |
| pair of ETFs       | small_1L    |         20 |               0 | B-BIG    |      535 |        84.7 |       93.1 |      -8.5 |  -64.7 |   54.3 |       -101.6 |
| pair of ETFs       | small_1L    |         20 |               0 | B-RULE   |     2502 |        27.0 |       87.2 |     -60.3 |  -78.3 |  -33.7 |       -147.5 |
| pair of ETFs       | small_1L    |         20 |               0 | B-EDGE   |      219 |       121.3 |       65.5 |      55.8 |  -42.0 |  139.2 |         -9.8 |
| pair of ETFs       | small_1L    |         20 |               1 | B-ALWAYS |     3342 |        14.9 |       89.2 |     -74.3 |  -88.5 |  -53.3 |       -163.5 |
| pair of ETFs       | small_1L    |         20 |               1 | B-BIG    |      514 |        71.4 |       93.9 |     -22.6 |  -77.6 |   44.1 |       -116.5 |
| pair of ETFs       | small_1L    |         20 |               1 | B-RULE   |     2555 |        16.1 |       87.4 |     -71.3 |  -87.7 |  -46.0 |       -158.7 |
| pair of ETFs       | small_1L    |         20 |               1 | B-EDGE   |      150 |       125.5 |       70.9 |      54.6 |  -73.8 |  131.9 |        -16.3 |
| futures mispricing | central_10L |          1 |               0 | B-ALWAYS |      136 |       -58.8 |       43.1 |    -101.9 | -147.2 |  -53.7 |       -145.1 |
| futures mispricing | central_10L |          1 |               0 | B-BIG    |       99 |       -64.7 |       43.2 |    -107.9 | -172.0 |  -25.9 |       -151.1 |
| futures mispricing | central_10L |          1 |               0 | B-RULE   |       91 |       -53.7 |       43.3 |     -97.0 | -149.8 |  -48.2 |       -140.3 |
| futures mispricing | central_10L |          1 |               1 | B-ALWAYS |      136 |       -58.8 |       43.1 |    -101.9 | -147.2 |  -53.7 |       -145.1 |
| futures mispricing | central_10L |          1 |               1 | B-BIG    |       99 |       -64.7 |       43.2 |    -107.9 | -172.0 |  -25.9 |       -151.1 |
| futures mispricing | central_10L |          1 |               1 | B-RULE   |       91 |       -53.7 |       43.3 |     -97.0 | -149.8 |  -48.2 |       -140.3 |
| futures mispricing | central_10L |          3 |               0 | B-ALWAYS |      113 |        28.1 |       43.7 |     -15.6 |  -53.9 |   32.6 |        -59.4 |
| futures mispricing | central_10L |          3 |               0 | B-BIG    |       84 |        53.6 |       43.6 |      10.0 |  -54.9 |   79.6 |        -33.6 |
| futures mispricing | central_10L |          3 |               0 | B-RULE   |       83 |        -5.1 |       44.2 |     -49.3 |  -97.6 |    0.3 |        -93.5 |
| futures mispricing | central_10L |          3 |               0 | B-EDGE   |       33 |       109.0 |       42.0 |      66.9 |  -82.0 |  220.0 |         24.9 |
| futures mispricing | central_10L |          3 |               1 | B-ALWAYS |      125 |       -59.9 |       43.6 |    -103.5 | -147.2 |  -49.8 |       -147.1 |
| futures mispricing | central_10L |          3 |               1 | B-BIG    |       90 |       -60.3 |       43.5 |    -103.8 | -162.6 |  -31.1 |       -147.4 |
| futures mispricing | central_10L |          3 |               1 | B-RULE   |       87 |       -68.8 |       43.8 |    -112.6 | -167.5 |  -59.6 |       -156.5 |
| futures mispricing | central_10L |          3 |               1 | B-EDGE   |        2 |        42.7 |       40.5 |       2.2 |    1.5 |    3.0 |        -38.2 |
| futures mispricing | central_10L |          5 |               0 | B-ALWAYS |      108 |        30.8 |       43.8 |     -13.0 |  -64.1 |   41.5 |        -56.9 |
| futures mispricing | central_10L |          5 |               0 | B-BIG    |       81 |        52.4 |       43.7 |       8.6 |  -65.0 |   84.6 |        -35.1 |
| futures mispricing | central_10L |          5 |               0 | B-RULE   |       81 |        15.6 |       44.3 |     -28.7 |  -80.5 |   20.3 |        -73.1 |
| futures mispricing | central_10L |          5 |               0 | B-EDGE   |       57 |       101.6 |       43.4 |      58.2 |  -35.1 |  144.1 |         14.9 |
| futures mispricing | central_10L |          5 |               1 | B-ALWAYS |      122 |       -65.7 |       43.7 |    -109.4 | -166.3 |  -45.6 |       -153.1 |
| futures mispricing | central_10L |          5 |               1 | B-BIG    |       89 |       -72.1 |       43.6 |    -115.7 | -181.0 |  -35.5 |       -159.3 |
| futures mispricing | central_10L |          5 |               1 | B-RULE   |       85 |       -63.7 |       44.0 |    -107.7 | -167.7 |  -51.8 |       -151.6 |
| futures mispricing | central_10L |          5 |               1 | B-EDGE   |        5 |       112.2 |       43.4 |      68.7 |  -49.4 |  198.3 |         25.3 |
| futures mispricing | central_10L |         10 |               0 | B-ALWAYS |      107 |        41.1 |       43.9 |      -2.7 |  -45.9 |   46.4 |        -46.6 |
| futures mispricing | central_10L |         10 |               0 | B-BIG    |       80 |        66.4 |       43.7 |      22.7 |  -45.0 |   90.7 |        -21.1 |
| futures mispricing | central_10L |         10 |               0 | B-RULE   |       80 |        31.8 |       44.3 |     -12.5 |  -55.2 |   28.2 |        -56.9 |
| futures mispricing | central_10L |         10 |               0 | B-EDGE   |       77 |        78.9 |       43.2 |      35.7 |  -36.7 |  101.7 |         -7.5 |
| futures mispricing | central_10L |         10 |               1 | B-ALWAYS |      120 |       -50.7 |       43.7 |     -94.4 | -139.8 |  -36.3 |       -138.1 |
| futures mispricing | central_10L |         10 |               1 | B-BIG    |       87 |       -52.2 |       43.6 |     -95.8 | -157.1 |  -21.9 |       -139.4 |
| futures mispricing | central_10L |         10 |               1 | B-RULE   |       84 |       -52.6 |       44.0 |     -96.5 | -152.6 |  -44.7 |       -140.5 |
| futures mispricing | central_10L |         10 |               1 | B-EDGE   |        5 |       112.2 |       43.4 |      68.7 |  -49.4 |  198.3 |         25.3 |
| futures mispricing | central_10L |         20 |               0 | B-ALWAYS |      105 |        42.1 |       43.9 |      -1.8 |  -45.9 |   47.6 |        -45.7 |
| futures mispricing | central_10L |         20 |               0 | B-BIG    |       78 |        68.4 |       43.8 |      24.5 |  -44.6 |   93.5 |        -19.3 |
| futures mispricing | central_10L |         20 |               0 | B-RULE   |       79 |        33.0 |       44.4 |     -11.3 |  -53.9 |   29.1 |        -55.7 |
| futures mispricing | central_10L |         20 |               0 | B-EDGE   |       58 |        85.3 |       43.4 |      41.8 |  -43.1 |  126.6 |         -1.6 |
| futures mispricing | central_10L |         20 |               1 | B-ALWAYS |      118 |       -51.4 |       43.8 |     -95.1 | -141.5 |  -35.6 |       -138.9 |
| futures mispricing | central_10L |         20 |               1 | B-BIG    |       85 |       -53.2 |       43.7 |     -96.9 | -159.0 |  -20.9 |       -140.6 |
| futures mispricing | central_10L |         20 |               1 | B-RULE   |       83 |       -52.4 |       44.0 |     -96.4 | -153.2 |  -43.4 |       -140.4 |
| futures mispricing | central_10L |         20 |               1 | B-EDGE   |        7 |       135.4 |       42.7 |      92.7 |  -19.1 |  183.6 |         50.1 |
| futures mispricing | small_1L    |          1 |               0 | B-ALWAYS |      136 |       -58.8 |       41.9 |    -100.7 | -145.8 |  -52.9 |       -142.5 |
| futures mispricing | small_1L    |          1 |               0 | B-BIG    |       99 |       -64.7 |       41.7 |    -106.5 | -170.8 |  -24.5 |       -148.2 |
| futures mispricing | small_1L    |          1 |               0 | B-RULE   |       91 |       -53.7 |       42.1 |     -95.8 | -148.5 |  -46.9 |       -137.8 |
| futures mispricing | small_1L    |          1 |               1 | B-ALWAYS |      136 |       -58.8 |       41.9 |    -100.7 | -145.8 |  -52.9 |       -142.5 |
| futures mispricing | small_1L    |          1 |               1 | B-BIG    |       99 |       -64.7 |       41.7 |    -106.5 | -170.8 |  -24.5 |       -148.2 |
| futures mispricing | small_1L    |          1 |               1 | B-RULE   |       91 |       -53.7 |       42.1 |     -95.8 | -148.5 |  -46.9 |       -137.8 |
| futures mispricing | small_1L    |          3 |               0 | B-ALWAYS |      113 |        28.1 |       42.4 |     -14.4 |  -52.6 |   33.5 |        -56.8 |
| futures mispricing | small_1L    |          3 |               0 | B-BIG    |       84 |        53.6 |       42.2 |      11.4 |  -53.3 |   80.8 |        -30.7 |
| futures mispricing | small_1L    |          3 |               0 | B-RULE   |       83 |        -5.1 |       42.9 |     -48.0 |  -96.2 |    1.5 |        -91.0 |
| futures mispricing | small_1L    |          3 |               0 | B-EDGE   |       33 |       109.0 |       41.5 |      67.5 |  -81.0 |  220.4 |         26.0 |
| futures mispricing | small_1L    |          3 |               1 | B-ALWAYS |      125 |       -59.9 |       42.3 |    -102.3 | -145.8 |  -48.5 |       -144.6 |
| futures mispricing | small_1L    |          3 |               1 | B-BIG    |       90 |       -60.3 |       42.1 |    -102.4 | -160.9 |  -29.6 |       -144.4 |
| futures mispricing | small_1L    |          3 |               1 | B-RULE   |       87 |       -68.8 |       42.6 |    -111.3 | -166.4 |  -58.4 |       -153.9 |
| futures mispricing | small_1L    |          3 |               1 | B-EDGE   |        2 |        42.7 |       40.2 |       2.5 |    2.0 |    3.0 |        -37.7 |
| futures mispricing | small_1L    |          5 |               0 | B-ALWAYS |      108 |        30.8 |       42.6 |     -11.7 |  -63.4 |   42.6 |        -54.3 |
| futures mispricing | small_1L    |          5 |               0 | B-BIG    |       81 |        52.4 |       42.3 |      10.0 |  -63.4 |   86.3 |        -32.3 |
| futures mispricing | small_1L    |          5 |               0 | B-RULE   |       81 |        15.6 |       43.1 |     -27.5 |  -79.2 |   21.4 |        -70.6 |
| futures mispricing | small_1L    |          5 |               0 | B-EDGE   |       64 |        73.4 |       42.3 |      31.1 |  -62.4 |  116.8 |        -11.1 |
| futures mispricing | small_1L    |          5 |               1 | B-ALWAYS |      122 |       -65.7 |       42.5 |    -108.1 | -165.1 |  -44.0 |       -150.6 |
| futures mispricing | small_1L    |          5 |               1 | B-BIG    |       89 |       -72.1 |       42.2 |    -114.2 | -179.6 |  -33.9 |       -156.4 |
| futures mispricing | small_1L    |          5 |               1 | B-RULE   |       85 |       -63.7 |       42.7 |    -106.4 | -166.6 |  -50.3 |       -149.1 |
| futures mispricing | small_1L    |          5 |               1 | B-EDGE   |        5 |       112.2 |       43.3 |      68.8 |  -49.1 |  198.3 |         25.5 |
| futures mispricing | small_1L    |         10 |               0 | B-ALWAYS |      107 |        41.1 |       42.6 |      -1.5 |  -44.8 |   47.2 |        -44.1 |
| futures mispricing | small_1L    |         10 |               0 | B-BIG    |       80 |        66.4 |       42.3 |      24.0 |  -43.6 |   91.8 |        -18.3 |
| futures mispricing | small_1L    |         10 |               0 | B-RULE   |       80 |        31.8 |       43.1 |     -11.3 |  -54.0 |   29.5 |        -54.4 |
| futures mispricing | small_1L    |         10 |               0 | B-EDGE   |       80 |        73.5 |       42.0 |      31.5 |  -39.4 |  100.9 |        -10.5 |
| futures mispricing | small_1L    |         10 |               1 | B-ALWAYS |      120 |       -50.7 |       42.5 |     -93.2 | -138.9 |  -34.9 |       -135.6 |
| futures mispricing | small_1L    |         10 |               1 | B-BIG    |       87 |       -52.2 |       42.2 |     -94.4 | -155.7 |  -20.3 |       -136.6 |
| futures mispricing | small_1L    |         10 |               1 | B-RULE   |       84 |       -52.6 |       42.7 |     -95.3 | -151.6 |  -43.6 |       -138.0 |
| futures mispricing | small_1L    |         10 |               1 | B-EDGE   |        5 |       112.2 |       43.3 |      68.8 |  -49.1 |  198.3 |         25.5 |
| futures mispricing | small_1L    |         20 |               0 | B-ALWAYS |      105 |        42.1 |       42.6 |      -0.5 |  -44.8 |   48.9 |        -43.2 |
| futures mispricing | small_1L    |         20 |               0 | B-BIG    |       78 |        68.4 |       42.4 |      26.0 |  -43.0 |   94.7 |        -16.4 |
| futures mispricing | small_1L    |         20 |               0 | B-RULE   |       79 |        33.0 |       43.1 |     -10.1 |  -52.7 |   30.3 |        -53.3 |
| futures mispricing | small_1L    |         20 |               0 | B-EDGE   |       62 |        78.0 |       42.1 |      35.9 |  -42.9 |  117.9 |         -6.3 |
| futures mispricing | small_1L    |         20 |               1 | B-ALWAYS |      118 |       -51.4 |       42.5 |     -93.9 | -140.2 |  -33.8 |       -136.4 |
| futures mispricing | small_1L    |         20 |               1 | B-BIG    |       85 |       -53.2 |       42.2 |     -95.4 | -157.8 |  -19.2 |       -137.6 |
| futures mispricing | small_1L    |         20 |               1 | B-RULE   |       83 |       -52.4 |       42.7 |     -95.1 | -152.0 |  -42.1 |       -137.9 |
| futures mispricing | small_1L    |         20 |               1 | B-EDGE   |        7 |       135.4 |       42.6 |      92.8 |  -18.7 |  183.6 |         50.2 |
| buyer waits        | any         |          1 |               0 | B-ALWAYS |      410 |        52.7 |        0.0 |      52.7 |   10.5 |   97.8 |         52.7 |
| buyer waits        | any         |          1 |               0 | B-BIG    |      140 |       161.8 |        0.0 |     161.8 |    8.2 |  246.9 |        161.8 |
| buyer waits        | any         |          1 |               0 | B-RULE   |      257 |        56.0 |        0.0 |      56.0 |   18.4 |   84.8 |         56.0 |
| buyer waits        | any         |          1 |               0 | B-EDGE   |      410 |        52.7 |        0.0 |      52.7 |   10.5 |   97.8 |         52.7 |
| buyer waits        | any         |          3 |               0 | B-ALWAYS |      323 |        51.9 |        0.0 |      51.9 |   15.6 |   82.1 |         51.9 |
| buyer waits        | any         |          3 |               0 | B-BIG    |      119 |       147.3 |        0.0 |     147.3 |   17.1 |  207.6 |        147.3 |
| buyer waits        | any         |          3 |               0 | B-RULE   |      223 |        51.0 |        0.0 |      51.0 |   18.1 |   75.0 |         51.0 |
| buyer waits        | any         |          3 |               0 | B-EDGE   |      323 |        51.9 |        0.0 |      51.9 |   15.6 |   82.1 |         51.9 |
| buyer waits        | any         |          5 |               0 | B-ALWAYS |      282 |        75.1 |        0.0 |      75.1 |   14.1 |  139.4 |         75.1 |
| buyer waits        | any         |          5 |               0 | B-BIG    |      104 |       233.6 |        0.0 |     233.6 |   19.6 |  329.7 |        233.6 |
| buyer waits        | any         |          5 |               0 | B-RULE   |      216 |        86.9 |        0.0 |      86.9 |   27.6 |  139.9 |         86.9 |
| buyer waits        | any         |          5 |               0 | B-EDGE   |      282 |        75.1 |        0.0 |      75.1 |   14.1 |  139.4 |         75.1 |
| buyer waits        | any         |         10 |               0 | B-ALWAYS |      235 |       104.5 |        0.0 |     104.5 |   31.8 |  181.6 |        104.5 |
| buyer waits        | any         |         10 |               0 | B-BIG    |       94 |       223.0 |        0.0 |     223.0 |   19.6 |  307.0 |        223.0 |
| buyer waits        | any         |         10 |               0 | B-RULE   |      183 |       135.0 |        0.0 |     135.0 |   30.4 |  235.2 |        135.0 |
| buyer waits        | any         |         10 |               0 | B-EDGE   |      235 |       104.5 |        0.0 |     104.5 |   31.8 |  181.6 |        104.5 |
| buyer waits        | any         |         20 |               0 | B-ALWAYS |      196 |        70.1 |        0.0 |      70.1 |    9.2 |  124.5 |         70.1 |
| buyer waits        | any         |         20 |               0 | B-BIG    |       84 |       235.5 |        0.0 |     235.5 |  133.0 |  284.6 |        235.5 |
| buyer waits        | any         |         20 |               0 | B-RULE   |      159 |        82.1 |        0.0 |      82.1 |  -10.0 |  151.6 |         82.1 |
| buyer waits        | any         |         20 |               0 | B-EDGE   |      196 |        70.1 |        0.0 |      70.1 |    9.2 |  124.5 |         70.1 |

## 4. Buyers (reported, not tested)

| case                                                                                                               |   days_offered |   days |   months |   saves (bps) | range     | helped   |   from 2021 |   Rs per lakh |
|:-------------------------------------------------------------------------------------------------------------------|---------------:|-------:|---------:|--------------:|:----------|:---------|------------:|--------------:|
| cheapest fund instead of GOLDBEES, at least 0 bps cheaper, held 20 days                                            |            0.9 |    601 |       34 |          -3.3 | -9 to 3   | 37%      |        -3.3 |         -33.3 |
| cheapest fund instead of GOLDBEES, at least 0 bps cheaper, held 20 days, without October 2025 and February 2026    |            0.9 |    560 |       32 |          -2.4 | -8 to 5   | 38%      |        -2.4 |         -23.8 |
| cheapest fund instead of GOLDBEES, at least 100 bps cheaper, held 20 days                                          |            0.1 |     85 |       20 |           7.3 | -11 to 23 | 40%      |         7.3 |          73.0 |
| cheapest fund instead of GOLDBEES, at least 100 bps cheaper, held 20 days, without October 2025 and February 2026  |            0.1 |     75 |       18 |          10.3 | -9 to 25  | 44%      |        10.3 |         102.8 |
| cheapest fund instead of GOLDBEES, at least 0 bps cheaper, held 60 days                                            |            0.9 |    564 |       32 |           1.5 | -3 to 7   | 49%      |         1.5 |          15.1 |
| cheapest fund instead of GOLDBEES, at least 0 bps cheaper, held 60 days, without October 2025 and February 2026    |            0.9 |    523 |       30 |           1.6 | -4 to 7   | 50%      |         1.6 |          16.2 |
| cheapest fund instead of GOLDBEES, at least 100 bps cheaper, held 60 days                                          |            0.1 |     85 |       20 |           3.6 | -8 to 16  | 45%      |         3.6 |          35.9 |
| cheapest fund instead of GOLDBEES, at least 100 bps cheaper, held 60 days, without October 2025 and February 2026  |            0.1 |     75 |       18 |           6.3 | -5 to 18  | 47%      |         6.3 |          63.4 |
| cheapest fund instead of GOLDBEES, at least 0 bps cheaper, held 250 days                                           |            0.9 |    397 |       23 |          34.2 | 27 to 42  | 78%      |        34.2 |         342.3 |
| cheapest fund instead of GOLDBEES, at least 0 bps cheaper, held 250 days, without October 2025 and February 2026   |            0.9 |    377 |       22 |          35.4 | 29 to 43  | 78%      |        35.4 |         353.6 |
| cheapest fund instead of GOLDBEES, at least 100 bps cheaper, held 250 days                                         |            0.1 |     48 |       14 |          44.5 | 19 to 64  | 75%      |        44.5 |         444.9 |
| cheapest fund instead of GOLDBEES, at least 100 bps cheaper, held 250 days, without October 2025 and February 2026 |            0.1 |     43 |       13 |          52.2 | 32 to 73  | 81%      |        52.2 |         522.1 |
| wait 5 days when 100 bps dear                                                                                      |             |    318 |       26 |         109.9 | 27 to 149 | 74%      |       109.9 |        1098.8 |
| wait 5 days when 100 bps dear, without October 2025 and February 2026                                              |             |    284 |       24 |         108.8 | 21 to 153 | 75%      |       108.8 |        1088.0 |
| wait 20 days when 100 bps dear                                                                                     |             |    318 |       26 |         116.9 | 39 to 161 | 82%      |       116.9 |        1168.5 |
| wait 20 days when 100 bps dear, without October 2025 and February 2026                                             |             |    284 |       24 |         118.5 | 34 to 164 | 82%      |       118.5 |        1185.4 |
| wait 5 days when 200 bps dear                                                                                      |             |    119 |       14 |         192.9 | 40 to 220 | 80%      |       192.9 |        1929.5 |
| wait 5 days when 200 bps dear, without October 2025 and February 2026                                              |             |    105 |       12 |         205.4 | 42 to 225 | 83%      |       205.4 |        2053.8 |
| wait 20 days when 200 bps dear                                                                                     |             |    119 |       14 |         170.0 | 46 to 220 | 87%      |       170.0 |        1699.5 |
| wait 20 days when 200 bps dear, without October 2025 and February 2026                                             |             |    105 |       12 |         180.4 | 47 to 229 | 88%      |       180.4 |        1804.0 |
| wait 5 days when 300 bps dear                                                                                      |             |     66 |        8 |         238.7 | 83 to 259 | 91%      |       238.7 |        2387.0 |
| wait 5 days when 300 bps dear, without October 2025 and February 2026                                              |             |     60 |        6 |         239.6 | 48 to 258 | 90%      |       239.6 |        2395.9 |
| wait 20 days when 300 bps dear                                                                                     |             |     66 |        8 |         185.1 | 63 to 246 | 94%      |       185.1 |        1850.7 |
| wait 20 days when 300 bps dear, without October 2025 and February 2026                                             |             |     60 |        6 |         184.4 | 41 to 248 | 93%      |       184.4 |        1844.3 |

## 5. Forecasts, US

**gap closes by half, 5 days**

| funds           | part                                     |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-----------------------------------------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all                                      |   1974 |     1952 | 98.9%      | 98.4%              |          0.709 |        0.795 |         0.994 |       0.996 |
| commodity funds | fund group US_COMM_FUT                   |   1524 |     1502 | 98.6%      | 98.3%              |          0.686 |        0.734 |         0.992 |       0.992 |
| commodity funds | fund group US_COMM_PHYS                  |    450 |      450 | 100.0%     | 99.1%              |             |           |            |          |
| commodity funds | ETF dear                                 |   1012 |      999 | 98.7%      | 98.4%              |          0.551 |        0.688 |         0.989 |       0.993 |
| commodity funds | ETF cheap                                |    962 |      953 | 99.1%      | 98.5%              |          0.929 |        0.944 |         0.999 |       0.999 |
| commodity funds | year 2020                                |    419 |      405 | 96.7%      | 97.1%              |          0.690 |        0.759 |         0.980 |       0.985 |
| commodity funds | year 2021                                |    187 |      187 | 100.0%     | 98.5%              |             |           |            |          |
| commodity funds | year 2022                                |    350 |      345 | 98.6%      | 98.2%              |          0.645 |        0.709 |         0.992 |       0.993 |
| commodity funds | year 2023                                |    143 |      143 | 100.0%     | 99.2%              |             |           |            |          |
| commodity funds | year 2024                                |    306 |      306 | 100.0%     | 99.1%              |             |           |            |          |
| commodity funds | year 2025                                |    231 |      230 | 99.6%      | 99.0%              |          0.396 |        0.754 |         0.996 |       0.998 |
| commodity funds | year 2026                                |    338 |      336 | 99.4%      | 99.1%              |          0.228 |        0.442 |         0.991 |       0.994 |
| commodity funds | trades below $ 10 million a day          |    874 |      863 | 98.7%      | 98.3%              |          0.621 |        0.658 |         0.991 |       0.989 |
| commodity funds | trades $ 10 million to 100 million a day |    475 |      469 | 98.7%      | 98.4%              |          0.573 |        0.753 |         0.990 |       0.995 |
| commodity funds | trades $ 100 million or more a day       |    625 |      620 | 99.2%      | 98.7%              |          0.977 |        0.977 |         1.000 |       1.000 |
| commodity funds | without March 2020                       |   1829 |     1808 | 98.9%      | 98.6%              |          0.709 |        0.809 |         0.994 |       0.997 |
| other funds     | all                                      |   1369 |     1335 | 97.5%      | 95.9%              |          0.825 |        0.830 |         0.993 |       0.992 |
| other funds     | fund group US_BOND                       |    555 |      523 | 94.2%      | 92.8%              |          0.696 |        0.679 |         0.965 |       0.960 |
| other funds     | fund group US_CTRL                       |     27 |       27 | 100.0%     | 98.8%              |             |           |            |          |
| other funds     | fund group US_INTL                       |    787 |      785 | 99.7%      | 98.0%              |          0.792 |        0.245 |         0.999 |       0.994 |
| other funds     | ETF dear                                 |    658 |      645 | 98.0%      | 96.4%              |          0.756 |        0.834 |         0.991 |       0.995 |
| other funds     | ETF cheap                                |    711 |      690 | 97.0%      | 95.5%              |          0.865 |        0.828 |         0.995 |       0.990 |
| other funds     | year 2020                                |    417 |      390 | 93.5%      | 94.2%              |          0.786 |        0.770 |         0.981 |       0.975 |
| other funds     | year 2021                                |     71 |       71 | 100.0%     | 95.1%              |             |           |            |          |
| other funds     | year 2022                                |    335 |      331 | 98.8%      | 96.1%              |          0.755 |        0.648 |         0.996 |       0.994 |
| other funds     | year 2023                                |    100 |       99 | 99.0%      | 96.7%              |          0.657 |        0.116 |         0.996 |       0.978 |
| other funds     | year 2024                                |    134 |      133 | 99.3%      | 96.9%              |          0.962 |        0.880 |         1.000 |       0.999 |
| other funds     | year 2025                                |    159 |      158 | 99.4%      | 97.4%              |          0.563 |        0.282 |         0.996 |       0.992 |
| other funds     | year 2026                                |    153 |      153 | 100.0%     | 97.8%              |             |           |            |          |
| other funds     | trades below $ 10 million a day          |    153 |      152 | 99.3%      | 98.1%              |          0.691 |        0.467 |         0.998 |       0.995 |
| other funds     | trades $ 10 million to 100 million a day |    114 |      113 | 99.1%      | 97.5%              |          0.814 |        0.009 |         0.998 |       0.966 |
| other funds     | trades $ 100 million or more a day       |   1102 |     1070 | 97.1%      | 95.4%              |          0.819 |        0.842 |         0.992 |       0.993 |
| other funds     | without March 2020                       |   1140 |     1122 | 98.4%      | 96.5%              |          0.793 |        0.812 |         0.994 |       0.994 |

**gap closes by half, 3 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |   1974 |     1914 | 97.0%      | 97.2%              |          0.756 |        0.736 |         0.988 |       0.987 |
| other funds     | all    |   1369 |     1271 | 92.8%      | 91.5%              |          0.704 |        0.768 |         0.964 |       0.971 |

**gap closes by half, 1 day**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |   1974 |     1604 | 81.3%      | 81.1%              |          0.617 |        0.606 |         0.853 |       0.854 |
| other funds     | all    |   1371 |      897 | 65.4%      | 66.4%              |          0.655 |        0.646 |         0.768 |       0.745 |

**lasting breakdown starts, 5 days**

| funds     | part                                     |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------|:-----------------------------------------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| all funds | all                                      |  70112 |      136 | 0.2%       | 0.2%               |          0.894 |        0.847 |         0.073 |       0.031 |
| all funds | fund group US_BOND                       |  13672 |       35 | 0.3%       | 0.1%               |          0.904 |        0.935 |         0.115 |       0.071 |
| all funds | fund group US_COMM_FUT                   |  25664 |       38 | 0.1%       | 0.2%               |          0.932 |        0.854 |         0.112 |       0.018 |
| all funds | fund group US_COMM_PHYS                  |   6859 |       10 | 0.1%       | 0.5%               |          0.891 |        0.499 |         0.152 |       0.002 |
| all funds | fund group US_CTRL                       |   8595 |        0 | 0.0%       | 0.0%               |             |           |            |          |
| all funds | fund group US_INTL                       |  15322 |       53 | 0.3%       | 0.3%               |          0.872 |        0.718 |         0.058 |       0.014 |
| all funds | ETF dear                                 |  34825 |       64 | 0.2%       | 0.2%               |          0.890 |        0.825 |         0.057 |       0.014 |
| all funds | ETF cheap                                |  35136 |       72 | 0.2%       | 0.2%               |          0.897 |        0.866 |         0.093 |       0.064 |
| all funds | year 2020                                |  10082 |      111 | 1.1%       | 0.6%               |          0.846 |        0.837 |         0.082 |       0.075 |
| all funds | year 2021                                |  10324 |        5 | 0.0%       | 0.1%               |          0.987 |        0.952 |         0.021 |       0.012 |
| all funds | year 2022                                |  10241 |       15 | 0.1%       | 0.3%               |          0.792 |        0.648 |         0.171 |       0.007 |
| all funds | year 2023                                |  10232 |        5 | 0.0%       | 0.0%               |          0.639 |        0.797 |         0.007 |       0.005 |
| all funds | year 2024                                |  10332 |        0 | 0.0%       | 0.1%               |             |           |            |          |
| all funds | year 2025                                |  10250 |        0 | 0.0%       | 0.2%               |             |           |            |          |
| all funds | year 2026                                |   8651 |        0 | 0.0%       | 0.2%               |             |           |            |          |
| all funds | trades below $ 10 million a day          |  18999 |       50 | 0.3%       | 0.2%               |          0.918 |        0.839 |         0.085 |       0.026 |
| all funds | trades $ 10 million to 100 million a day |  10290 |        5 | 0.0%       | 0.2%               |          0.413 |        0.788 |         0.001 |       0.002 |
| all funds | trades $ 100 million or more a day       |  40823 |       81 | 0.2%       | 0.2%               |          0.913 |        0.864 |         0.083 |       0.041 |
| all funds | without March 2020                       |  69399 |       61 | 0.1%       | 0.2%               |          0.880 |        0.742 |         0.054 |       0.003 |
| all funds | without incidents with suspect timing    |  70077 |      101 | 0.1%       | 0.2%               |          0.875 |        0.870 |         0.058 |       0.028 |

**lasting breakdown starts, 3 days**

| funds     | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| all funds | all    |  70200 |       84 | 0.1%       | 0.1%               |          0.913 |        0.811 |         0.066 |       0.020 |

**lasting breakdown starts, 1 day**

| funds     | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| all funds | all    |  70288 |       29 | 0.0%       | 0.0%               |          0.937 |        0.701 |         0.013 |       0.006 |

**gap closes by half, without the clock effect, 5 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |    486 |      419 | 86.2%      | 94.4%              |          0.566 |        0.511 |         0.893 |       0.893 |

**gap closes by half, without the clock effect, 3 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |    486 |      374 | 77.0%      | 90.3%              |          0.532 |        0.524 |         0.780 |       0.802 |

**gap closes by half, without the clock effect, 1 day**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |    486 |      277 | 57.0%      | 72.1%              |          0.543 |        0.503 |         0.587 |       0.548 |

**futures mispricing closes, 5 days**

| funds   | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:--------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| COMEX   | all    |    180 |      174 | 96.7%      | 99.1%              |          0.500 |        0.615 |         0.968 |       0.976 |

**futures mispricing closes, 3 days**

| funds   | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:--------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| COMEX   | all    |    181 |      169 | 93.4%      | 97.7%              |          0.609 |        0.708 |         0.950 |       0.974 |

**futures mispricing closes, 1 day**

| funds   | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:--------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| COMEX   | all    |    187 |      132 | 70.6%      | 80.6%              |          0.663 |        0.568 |         0.804 |       0.755 |

**When the card said ..., how often did the gap close?**

| pool            |   horizon | part        |   rows |   forecast |   happened |
|:----------------|----------:|:------------|-------:|-----------:|-----------:|
| commodity funds |         1 | below 30%   |     28 |       0.22 |       0.43 |
| commodity funds |         1 | 30 to 50%   |     67 |       0.42 |       0.52 |
| commodity funds |         1 | 50 to 70%   |    160 |       0.63 |       0.65 |
| commodity funds |         1 | 70% or more |   1719 |       0.85 |       0.85 |
| commodity funds |         3 | 50 to 70%   |      9 |       0.63 |       0.78 |
| commodity funds |         3 | 70% or more |   1965 |       0.97 |       0.97 |
| commodity funds |         5 | 70% or more |   1974 |       0.98 |       0.99 |
| other funds     |         1 | below 30%   |     91 |       0.21 |       0.38 |
| other funds     |         1 | 30 to 50%   |    176 |       0.41 |       0.48 |
| other funds     |         1 | 50 to 70%   |    346 |       0.60 |       0.61 |
| other funds     |         1 | 70% or more |    758 |       0.81 |       0.75 |
| other funds     |         3 | 30 to 50%   |      5 |       0.48 |       1.00 |
| other funds     |         3 | 50 to 70%   |     58 |       0.62 |       0.78 |
| other funds     |         3 | 70% or more |   1306 |       0.93 |       0.93 |
| other funds     |         5 | 50 to 70%   |      5 |       0.68 |       1.00 |
| other funds     |         5 | 70% or more |   1364 |       0.96 |       0.98 |

**Warnings at the frozen levels**

| market   |   horizon | method   | level   |   threshold |   breakdowns |   warned |   share_warned |    lo |    hi |   days_ahead |   alert_days |   alert_days_per_quarter |   false_alert_chains_per_period |   followed |   all_days |   alert_days_per_month |
|:---------|----------:|:---------|:--------|------------:|-------------:|---------:|---------------:|------:|------:|-------------:|-------------:|-------------------------:|--------------------------------:|-----------:|-----------:|-----------------------:|
| US       |         1 | final    | HIGH    |       0.009 |           29 |       10 |          0.345 | 0.000 | 0.484 |            1 |          711 |                    0.619 |                           0.265 |      0.014 |      0.000 |                     |
| US       |         1 | final    | WATCH   |       0.003 |           29 |       16 |          0.552 | 0.167 | 0.692 |            1 |         2157 |                       |                           0.212 |      0.007 |      0.000 |                  0.634 |
| US       |         3 | final    | HIGH    |       0.026 |           29 |       15 |          0.517 | 0.083 | 0.656 |            3 |          703 |                    0.612 |                           0.257 |      0.043 |      0.001 |                     |
| US       |         3 | final    | WATCH   |       0.010 |           29 |       20 |          0.690 | 0.267 | 0.828 |            3 |         2143 |                       |                           0.210 |      0.021 |      0.001 |                  0.630 |
| US       |         5 | final    | HIGH    |       0.042 |           29 |       15 |          0.517 | 0.083 | 0.656 |            4 |          688 |                    0.599 |                           0.252 |      0.067 |      0.002 |                     |
| US       |         5 | final    | WATCH   |       0.016 |           29 |       20 |          0.690 | 0.267 | 0.828 |            5 |         2132 |                       |                           0.210 |      0.031 |      0.002 |                  0.627 |
| US       |         5 | B2       | HIGH    |       0.038 |           29 |        6 |          0.207 | 0.000 | 0.300 |            5 |          477 |                    0.416 |                           0.199 |      0.052 |      0.002 |                     |
| US       |         5 | B2       | WATCH   |       0.016 |           29 |       17 |          0.586 | 0.000 | 0.792 |            4 |         2155 |                       |                           0.221 |      0.025 |      0.002 |                  0.633 |

**Other measures of the card**

| market   | target   | pool   |   horizon |   rows | simple   |   brier_skill |   brier |   log_loss |   ece |   cal_slope |   log_loss_simple |
|:---------|:---------|:-------|----------:|-------:|:---------|--------------:|--------:|-----------:|------:|------------:|------------------:|
| US       | rev      | core   |         1 |   1974 | B3       |         0.026 |   0.146 |      0.465 | 0.033 |       0.680 |             0.474 |
| US       | rev      | core   |         3 |   1974 | B3       |         0.142 |   0.028 |      0.121 | 0.008 |       1.004 |             0.148 |
| US       | rev      | core   |         5 |   1974 | B3       |         0.163 |   0.011 |      0.057 | 0.006 |       0.893 |             0.080 |
| US       | rev      | other  |         1 |   1371 | B2       |        -0.000 |   0.217 |      0.627 | 0.071 |       0.585 |             0.624 |
| US       | rev      | other  |         3 |   1369 | B3       |         0.067 |   0.065 |      0.243 | 0.028 |       0.734 |             0.305 |
| US       | rev      | other  |         5 |   1369 | B3       |         0.070 |   0.024 |      0.104 | 0.017 |       1.118 |             0.151 |
| US       | y        | all    |         1 |  70288 | B0       |         0.007 |   0.000 |      0.003 | 0.000 |       1.028 |             0.004 |
| US       | y        | all    |         3 |  70200 | B0       |         0.025 |   0.001 |      0.007 | 0.000 |       0.947 |             0.009 |
| US       | y        | all    |         5 |  70112 | B0       |         0.032 |   0.002 |      0.011 | 0.001 |       0.876 |             0.014 |
| US       | bas_rev  | comex  |         1 |    187 | B3       |         0.100 |   0.203 |      0.599 | 0.115 |       1.218 |             0.664 |
| US       | bas_rev  | comex  |         3 |    181 | B3       |         0.013 |   0.063 |      0.277 | 0.054 |       0.432 |             0.314 |
| US       | bas_rev  | comex  |         5 |    180 | B0       |        -0.006 |   0.033 |      0.234 | 0.037 |          |             0.224 |

**Change of the gap (H-DPREM and beside it)**: `diff` = how much smaller the error is than that of the simple method

| market   | pool   |   horizon | slice                   |   rows |   value |   reference |   diff |     lo |    hi |   inside_range |
|:---------|:-------|----------:|:------------------------|-------:|--------:|------------:|-------:|-------:|------:|---------------:|
| US       | core   |         1 | all                     |   1974 |  21.026 |      22.541 |  0.067 |  0.035 | 0.103 |          0.788 |
| US       | core   |         1 | fund group US_COMM_FUT  |   1524 |  18.583 |      20.459 |  0.092 |  0.048 | 0.159 |          0.792 |
| US       | core   |         1 | fund group US_COMM_PHYS |    450 |  29.300 |      29.591 |  0.010 | -0.025 | 0.044 |          0.773 |
| US       | core   |         1 | year 2020               |    419 |  35.902 |      36.956 |  0.029 | -0.051 | 0.066 |          0.721 |
| US       | core   |         1 | year 2021               |    187 |  12.878 |      14.841 |  0.132 |  0.047 | 0.211 |          0.797 |
| US       | core   |         1 | year 2022               |    350 |  19.779 |      21.442 |  0.078 |  0.033 | 0.176 |          0.809 |
| US       | core   |         1 | year 2023               |    143 |  12.230 |      13.830 |  0.116 |  0.027 | 0.201 |          0.867 |
| US       | core   |         1 | year 2024               |    306 |  12.496 |      13.058 |  0.043 |  0.011 | 0.082 |          0.797 |
| US       | core   |         1 | year 2025               |    231 |  16.357 |      18.068 |  0.095 |  0.038 | 0.188 |          0.840 |
| US       | core   |         1 | year 2026               |    338 |  23.022 |      25.397 |  0.094 | -0.024 | 0.181 |          0.766 |
| US       | core   |         3 | all                     |   1973 |  19.752 |      20.407 |  0.032 | -0.004 | 0.063 |          0.759 |
| US       | core   |         3 | fund group US_COMM_FUT  |   1523 |  17.484 |      18.438 |  0.052 |  0.009 | 0.087 |          0.746 |
| US       | core   |         3 | fund group US_COMM_PHYS |    450 |  27.425 |      27.072 | -0.013 | -0.056 | 0.030 |          0.804 |
| US       | core   |         3 | year 2020               |    418 |  30.157 |      31.279 |  0.036 | -0.083 | 0.087 |          0.691 |
| US       | core   |         3 | year 2021               |    187 |  11.804 |      12.657 |  0.067 | -0.008 | 0.147 |          0.802 |
| US       | core   |         3 | year 2022               |    350 |  19.249 |      19.508 |  0.013 | -0.011 | 0.063 |          0.774 |
| US       | core   |         3 | year 2023               |    143 |  10.294 |      11.505 |  0.105 |  0.033 | 0.194 |          0.888 |
| US       | core   |         3 | year 2024               |    306 |  12.175 |      12.685 |  0.040 |  0.004 | 0.082 |          0.755 |
| US       | core   |         3 | year 2025               |    231 |  15.518 |      16.045 |  0.033 | -0.031 | 0.131 |          0.784 |
| US       | core   |         3 | year 2026               |    338 |  25.555 |      25.922 |  0.014 | -0.078 | 0.108 |          0.737 |
| US       | core   |         5 | all                     |   1974 |  19.966 |      20.229 |  0.013 | -0.029 | 0.052 |          0.773 |
| US       | core   |         5 | fund group US_COMM_FUT  |   1524 |  16.781 |      17.159 |  0.022 | -0.046 | 0.082 |          0.773 |
| US       | core   |         5 | fund group US_COMM_PHYS |    450 |  30.753 |      30.628 | -0.004 | -0.023 | 0.019 |          0.773 |
| US       | core   |         5 | year 2020               |    419 |  32.986 |      34.520 |  0.044 | -0.079 | 0.101 |          0.654 |
| US       | core   |         5 | year 2021               |    187 |  12.922 |      12.528 | -0.031 | -0.111 | 0.053 |          0.797 |
| US       | core   |         5 | year 2022               |    350 |  20.761 |      20.609 | -0.007 | -0.035 | 0.059 |          0.760 |
| US       | core   |         5 | year 2023               |    143 |  11.088 |      11.667 |  0.050 |  0.006 | 0.105 |          0.860 |
| US       | core   |         5 | year 2024               |    306 |  11.477 |      11.790 |  0.026 | -0.015 | 0.089 |          0.850 |
| US       | core   |         5 | year 2025               |    231 |  14.093 |      14.037 | -0.004 | -0.030 | 0.024 |          0.797 |
| US       | core   |         5 | year 2026               |    338 |  22.354 |      21.876 | -0.022 | -0.069 | 0.041 |          0.799 |
| US       | other  |         1 | all                     |   1371 |  20.870 |      21.643 |  0.036 |  0.014 | 0.072 |          0.792 |
| US       | other  |         1 | fund group US_BOND      |    557 |  19.178 |      20.318 |  0.056 | -0.024 | 0.109 |          0.759 |
| US       | other  |         1 | fund group US_CTRL      |     27 |   9.160 |      11.039 |  0.170 | -0.518 | 0.198 |          0.815 |
| US       | other  |         1 | fund group US_INTL      |    787 |  22.470 |      22.945 |  0.021 | -0.011 | 0.076 |          0.814 |
| US       | other  |         1 | year 2020               |    416 |  39.010 |      40.055 |  0.026 | -0.023 | 0.118 |          0.692 |
| US       | other  |         1 | year 2021               |     71 |  16.956 |      18.539 |  0.085 |  0.028 | 0.119 |          0.887 |
| US       | other  |         1 | year 2022               |    335 |  13.135 |      13.498 |  0.027 | -0.049 | 0.122 |          0.845 |
| US       | other  |         1 | year 2023               |    100 |  13.378 |      14.596 |  0.083 | -0.007 | 0.198 |          0.890 |
| US       | other  |         1 | year 2024               |    134 |   7.897 |       8.541 |  0.075 |  0.030 | 0.115 |          0.888 |
| US       | other  |         1 | year 2025               |    159 |  14.829 |      15.707 |  0.056 |  0.047 | 0.104 |          0.742 |
| US       | other  |         1 | year 2026               |    156 |  12.992 |      13.273 |  0.021 | -0.019 | 0.104 |          0.808 |
| US       | other  |         3 | all                     |   1368 |  21.045 |      22.010 |  0.044 |  0.015 | 0.057 |          0.779 |
| US       | other  |         3 | fund group US_BOND      |    555 |  21.738 |      23.555 |  0.077 |  0.003 | 0.102 |          0.732 |
| US       | other  |         3 | fund group US_CTRL      |     27 |   7.866 |       7.897 |  0.004 | -0.021 | 0.250 |          0.778 |
| US       | other  |         3 | fund group US_INTL      |    786 |  21.009 |      21.404 |  0.018 |  0.005 | 0.046 |          0.812 |
| US       | other  |         3 | year 2020               |    416 |  43.186 |      45.191 |  0.044 | -0.007 | 0.057 |          0.649 |
| US       | other  |         3 | year 2021               |     71 |  14.153 |      14.889 |  0.049 | -0.004 | 0.118 |          0.859 |
| US       | other  |         3 | year 2022               |    335 |  11.643 |      12.341 |  0.057 |  0.006 | 0.095 |          0.836 |
| US       | other  |         3 | year 2023               |    100 |  11.363 |      11.664 |  0.026 | -0.068 | 0.131 |          0.910 |
| US       | other  |         3 | year 2024               |    134 |   7.556 |       8.062 |  0.063 |  0.024 | 0.115 |          0.873 |
| US       | other  |         3 | year 2025               |    159 |  12.676 |      13.174 |  0.038 |  0.014 | 0.129 |          0.780 |
| US       | other  |         3 | year 2026               |    153 |  11.470 |      11.620 |  0.013 | -0.015 | 0.083 |          0.797 |
| US       | other  |         5 | all                     |   1368 |  19.818 |      20.975 |  0.055 |  0.019 | 0.070 |          0.782 |
| US       | other  |         5 | fund group US_BOND      |    554 |  19.843 |      21.875 |  0.093 | -0.010 | 0.124 |          0.717 |
| US       | other  |         5 | fund group US_CTRL      |     27 |   5.314 |       5.187 | -0.025 | -0.894 | 0.031 |          0.852 |
| US       | other  |         5 | fund group US_INTL      |    787 |  20.297 |      20.883 |  0.028 |  0.011 | 0.064 |          0.826 |
| US       | other  |         5 | year 2020               |    416 |  41.402 |      44.008 |  0.059 | -0.034 | 0.074 |          0.661 |
| US       | other  |         5 | year 2021               |     71 |  13.686 |      14.615 |  0.064 |  0.027 | 0.136 |          0.845 |
| US       | other  |         5 | year 2022               |    335 |  11.713 |      12.193 |  0.039 |  0.010 | 0.078 |          0.800 |
| US       | other  |         5 | year 2023               |    100 |  10.132 |      10.937 |  0.074 |  0.011 | 0.138 |          0.920 |
| US       | other  |         5 | year 2024               |    134 |   6.525 |       7.006 |  0.069 | -0.006 | 0.118 |          0.888 |
| US       | other  |         5 | year 2025               |    159 |   8.809 |       9.313 |  0.054 |  0.032 | 0.111 |          0.874 |
| US       | other  |         5 | year 2026               |    153 |  11.135 |      11.443 |  0.027 |  0.007 | 0.060 |          0.765 |

**Breakdown, or new units stopped**

| market   |   horizon |   rows |   events |   value |   reference |   diff |      lo |     hi |   lo_983 |   hi_983 |
|:---------|----------:|-------:|---------:|--------:|------------:|-------:|--------:|-------:|---------:|---------:|
| US       |         1 |  70288 |       29 |  0.0127 |      0.0061 | 0.0066 | -0.0010 | 0.0163 |  -0.0027 |   0.0195 |
| US       |         3 |  70200 |       84 |  0.0664 |      0.0200 | 0.0464 |  0.0002 | 0.0921 |  -0.0047 |   0.1343 |
| US       |         5 |  70112 |      136 |  0.0730 |      0.0308 | 0.0421 | -0.0076 | 0.0764 |  -0.0161 |   0.1034 |

**27 versions of the breakdown label (5 days, refitted)**

| market   | version           |   breakdown_days |   rows |   events |   value |   reference |    diff |      lo |     hi |   roc_auc |   roc_auc_simple |
|:---------|:------------------|-----------------:|-------:|---------:|--------:|------------:|--------:|--------:|-------:|----------:|-----------------:|
| US       | floor100_k2.5_pm2 |              856 |  68542 |      856 |  0.0914 |      0.0430 |  0.0484 |  0.0176 | 0.0892 |    0.8767 |           0.7946 |
| US       | floor100_k2.5_pm3 |              289 |  69639 |      289 |  0.0544 |      0.0225 |  0.0319 |  0.0045 | 0.0464 |    0.8597 |           0.7945 |
| US       | floor100_k2.5_pm5 |               99 |  69984 |       99 |  0.0296 |      0.0245 |  0.0051 | -0.0533 | 0.1243 |    0.7975 |           0.8661 |
| US       | floor100_k3_pm2   |              618 |  69045 |      618 |  0.0747 |      0.0362 |  0.0385 |  0.0096 | 0.0700 |    0.8709 |           0.7947 |
| US       | floor100_k3_pm3   |              223 |  69775 |      223 |  0.0345 |      0.0215 |  0.0130 | -0.0019 | 0.0206 |    0.8642 |           0.8093 |
| US       | floor100_k3_pm5   |               99 |  70005 |       99 |  0.0300 |      0.0237 |  0.0063 | -0.0470 | 0.1099 |    0.8057 |           0.8869 |
| US       | floor100_k4_pm2   |              350 |  69595 |      350 |  0.0736 |      0.0368 |  0.0369 |  0.0018 | 0.0788 |    0.8816 |           0.8165 |
| US       | floor100_k4_pm3   |              164 |  69935 |      164 |  0.0639 |      0.0259 |  0.0380 |  0.0009 | 0.0565 |    0.9188 |           0.7974 |
| US       | floor100_k4_pm5   |               79 |  70053 |       79 |  0.0378 |      0.0226 |  0.0151 | -0.0673 | 0.0838 |    0.7864 |           0.8074 |
| US       | floor200_k2.5_pm2 |              297 |  69808 |      297 |  0.0901 |      0.0289 |  0.0612 |  0.0100 | 0.0965 |    0.9134 |           0.8539 |
| US       | floor200_k2.5_pm3 |              141 |  70102 |      141 |  0.0729 |      0.0298 |  0.0431 | -0.0070 | 0.0791 |    0.8994 |           0.8187 |
| US       | floor200_k2.5_pm5 |               48 |  70177 |       48 |  0.0153 |      0.0094 |  0.0058 | -0.0119 | 0.0507 |    0.8231 |           0.8650 |
| US       | floor200_k3_pm2   |              254 |  69909 |      254 |  0.0986 |      0.0285 |  0.0701 |  0.0080 | 0.1087 |    0.9134 |           0.8439 |
| US       | floor200_k3_pm3   |              136 |  70112 |      136 |  0.0730 |      0.0308 |  0.0421 | -0.0076 | 0.0764 |    0.8940 |           0.8470 |
| US       | floor200_k3_pm5   |               48 |  70177 |       48 |  0.0154 |      0.0094 |  0.0059 | -0.0120 | 0.0529 |    0.8207 |           0.8726 |
| US       | floor200_k4_pm2   |              177 |  70036 |      177 |  0.0939 |      0.0336 |  0.0603 |  0.0019 | 0.1069 |    0.9131 |           0.8690 |
| US       | floor200_k4_pm3   |              111 |  70156 |      111 |  0.0799 |      0.0300 |  0.0499 | -0.0015 | 0.0958 |    0.9016 |           0.7816 |
| US       | floor200_k4_pm5   |               43 |  70188 |       43 |  0.0075 |      0.0089 | -0.0014 | -0.0190 | 0.0463 |    0.8140 |           0.8023 |
| US       | floor300_k2.5_pm2 |              209 |  70075 |      209 |  0.1124 |      0.0205 |  0.0919 |  0.0087 | 0.1350 |    0.9203 |           0.8572 |
| US       | floor300_k2.5_pm3 |               50 |  70310 |       50 |  0.0787 |      0.0053 |  0.0734 |  0.0030 | 0.1079 |    0.9288 |           0.8695 |
| US       | floor300_k2.5_pm5 |               15 |  70280 |       15 |  0.0061 |      0.0015 |  0.0046 | -0.0009 | 0.0464 |    0.5891 |           0.7566 |
| US       | floor300_k3_pm2   |              174 |  70145 |      174 |  0.1256 |      0.0224 |  0.1033 |  0.0065 | 0.1393 |    0.9220 |           0.8487 |
| US       | floor300_k3_pm3   |               45 |  70320 |       45 |  0.0852 |      0.0055 |  0.0797 |  0.0381 | 0.1583 |    0.9187 |           0.8967 |
| US       | floor300_k3_pm5   |               15 |  70280 |       15 |  0.0055 |      0.0016 |  0.0039 | -0.0012 | 0.0442 |    0.5901 |           0.8379 |
| US       | floor300_k4_pm2   |              144 |  70191 |      144 |  0.1384 |      0.0245 |  0.1139 |  0.0015 | 0.1489 |    0.9000 |           0.8684 |
| US       | floor300_k4_pm3   |               45 |  70320 |       45 |  0.0861 |      0.0036 |  0.0825 |  0.0368 | 0.1668 |    0.9314 |           0.7194 |
| US       | floor300_k4_pm5   |               15 |  70280 |       15 |  0.0052 |      0.0019 |  0.0033 | -0.0016 | 0.0383 |    0.5624 |           0.8625 |

## 6. Forecasts, India

**gap closes by half, 5 days**

| funds           | part                                            |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:------------------------------------------------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all                                             |   1161 |     1082 | 93.2%      | 83.2%              |          0.616 |        0.551 |         0.956 |       0.951 |
| commodity funds | fund group IN_GOLD                              |    672 |      641 | 95.4%      | 84.5%              |          0.519 |        0.449 |         0.960 |       0.957 |
| commodity funds | fund group IN_SILVER                            |    489 |      441 | 90.2%      | 81.3%              |          0.664 |        0.574 |         0.948 |       0.936 |
| commodity funds | ETF dear                                        |    585 |      539 | 92.1%      | 82.3%              |          0.578 |        0.524 |         0.943 |       0.940 |
| commodity funds | ETF cheap                                       |    576 |      543 | 94.3%      | 84.0%              |          0.659 |        0.599 |         0.968 |       0.963 |
| commodity funds | year 2024                                       |    292 |      266 | 91.1%      | 79.9%              |          0.518 |        0.454 |         0.930 |       0.914 |
| commodity funds | year 2025                                       |    487 |      454 | 93.2%      | 84.6%              |          0.706 |        0.606 |         0.965 |       0.956 |
| commodity funds | year 2026                                       |    382 |      362 | 94.8%      | 83.9%              |          0.539 |        0.596 |         0.960 |       0.962 |
| commodity funds | trades below Rs 10 lakh a day                   |     56 |       52 | 92.9%      | 85.3%              |          0.514 |        0.531 |         0.949 |       0.951 |
| commodity funds | trades Rs 10 lakh to 1 crore a day              |    210 |      202 | 96.2%      | 85.1%              |          0.632 |        0.563 |         0.979 |       0.965 |
| commodity funds | trades Rs 1 crore or more a day                 |    895 |      828 | 92.5%      | 82.6%              |          0.616 |        0.537 |         0.950 |       0.946 |
| commodity funds | part 1 (to June 2025)                           |    430 |      400 | 93.0%      | 83.4%              |          0.585 |        0.506 |         0.952 |       0.942 |
| commodity funds | part 2 (from July 2025)                         |    731 |      682 | 93.3%      | 83.0%              |          0.637 |        0.590 |         0.959 |       0.955 |
| commodity funds | without October 2025 and February 2026          |    857 |      789 | 92.1%      | 84.1%              |          0.610 |        0.581 |         0.949 |       0.946 |
| commodity funds | before the NAV change of 1 April 2026           |   1139 |     1060 | 93.1%      | 83.0%              |          0.610 |        0.545 |         0.954 |       0.949 |
| commodity funds | after the NAV change of 1 April 2026            |     22 |       22 | 100.0%     | 93.9%              |             |           |            |          |
| commodity funds | after the price-band change of 7 September 2026 |      2 |        2 | 100.0%     | 91.7%              |             |           |            |          |
| other funds     | all                                             |   1066 |      829 | 77.8%      | 79.5%              |          0.943 |        0.935 |         0.976 |       0.976 |
| other funds     | fund group IN_CTRL                              |    178 |      176 | 98.9%      | 94.0%              |          0.784 |        0.476 |         0.997 |       0.991 |
| other funds     | fund group IN_DEBT                              |    575 |      567 | 98.6%      | 94.4%              |          0.497 |        0.331 |         0.985 |       0.982 |
| other funds     | fund group IN_INTL                              |    313 |       86 | 27.5%      | 44.1%              |          0.794 |        0.624 |         0.546 |       0.425 |
| other funds     | ETF dear                                        |    656 |      432 | 65.9%      | 71.3%              |          0.927 |        0.911 |         0.949 |       0.951 |
| other funds     | ETF cheap                                       |    410 |      397 | 96.8%      | 92.7%              |          0.945 |        0.846 |         0.997 |       0.991 |
| other funds     | year 2024                                       |    376 |      251 | 66.8%      | 74.7%              |          0.920 |        0.912 |         0.958 |       0.952 |
| other funds     | year 2025                                       |    170 |      147 | 86.5%      | 80.9%              |          0.988 |        0.937 |         0.998 |       0.983 |
| other funds     | year 2026                                       |    520 |      431 | 82.9%      | 82.6%              |          0.939 |        0.938 |         0.978 |       0.980 |
| other funds     | trades below Rs 10 lakh a day                   |    343 |      339 | 98.8%      | 94.9%              |          0.379 |        0.207 |         0.987 |       0.980 |
| other funds     | trades Rs 10 lakh to 1 crore a day              |    231 |      194 | 84.0%      | 86.2%              |          0.879 |        0.912 |         0.963 |       0.980 |
| other funds     | trades Rs 1 crore or more a day                 |    492 |      296 | 60.2%      | 65.7%              |          0.946 |        0.912 |         0.961 |       0.948 |
| other funds     | part 1 (to June 2025)                           |    453 |      319 | 70.4%      | 75.9%              |          0.926 |        0.918 |         0.966 |       0.960 |
| other funds     | part 2 (from July 2025)                         |    613 |      510 | 83.2%      | 82.2%              |          0.945 |        0.939 |         0.980 |       0.981 |
| other funds     | without October 2025 and February 2026          |   1002 |      769 | 76.7%      | 79.1%              |          0.942 |        0.937 |         0.975 |       0.975 |
| other funds     | before the NAV change of 1 April 2026           |    647 |      497 | 76.8%      | 79.5%              |          0.938 |        0.926 |         0.978 |       0.969 |
| other funds     | after the NAV change of 1 April 2026            |    419 |      332 | 79.2%      | 79.7%              |          0.944 |        0.949 |         0.973 |       0.983 |
| other funds     | after the price-band change of 7 September 2026 |    170 |      108 | 63.5%      | 67.7%              |          0.960 |        0.934 |         0.976 |       0.967 |

**gap closes by half, 3 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |   1155 |      957 | 82.9%      | 73.9%              |          0.628 |        0.587 |         0.893 |       0.876 |
| other funds     | all    |   1078 |      769 | 71.3%      | 71.3%              |          0.908 |        0.907 |         0.944 |       0.950 |

**gap closes by half, 1 day**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |   1176 |      610 | 51.9%      | 46.4%              |          0.624 |        0.587 |         0.660 |       0.593 |
| other funds     | all    |   1066 |      505 | 47.4%      | 48.7%              |          0.801 |        0.752 |         0.725 |       0.665 |

**lasting breakdown starts, 5 days**

| funds     | part                                            |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------|:------------------------------------------------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| all funds | all                                             |  32921 |      315 | 1.0%       | 1.4%               |          0.857 |        0.767 |         0.077 |       0.042 |
| all funds | fund group IN_CTRL                              |   3954 |        0 | 0.0%       | 0.2%               |             |           |            |          |
| all funds | fund group IN_DEBT                              |   6989 |        0 | 0.0%       | 0.4%               |             |           |            |          |
| all funds | fund group IN_GOLD                              |  11662 |       73 | 0.6%       | 1.6%               |          0.791 |        0.794 |         0.033 |       0.025 |
| all funds | fund group IN_INTL                              |   2372 |      107 | 4.5%       | 1.9%               |          0.749 |        0.663 |         0.118 |       0.099 |
| all funds | fund group IN_SILVER                            |   7944 |      135 | 1.7%       | 2.2%               |          0.855 |        0.852 |         0.151 |       0.150 |
| all funds | ETF dear                                        |  16530 |      195 | 1.2%       | 1.3%               |          0.849 |        0.772 |         0.088 |       0.046 |
| all funds | ETF cheap                                       |  16391 |      120 | 0.7%       | 1.4%               |          0.873 |        0.767 |         0.071 |       0.042 |
| all funds | year 2024                                       |   9145 |      118 | 1.3%       | 1.3%               |          0.825 |        0.682 |         0.062 |       0.026 |
| all funds | year 2025                                       |  12212 |       85 | 0.7%       | 1.0%               |          0.856 |        0.827 |         0.114 |       0.057 |
| all funds | year 2026                                       |  11564 |      112 | 1.0%       | 1.7%               |          0.878 |        0.799 |         0.086 |       0.061 |
| all funds | trades below Rs 10 lakh a day                   |   4157 |        5 | 0.1%       | 0.9%               |          0.909 |        0.860 |         0.012 |       0.005 |
| all funds | trades Rs 10 lakh to 1 crore a day              |   8051 |       57 | 0.7%       | 0.9%               |          0.784 |        0.645 |         0.034 |       0.022 |
| all funds | trades Rs 1 crore or more a day                 |  20713 |      253 | 1.2%       | 1.6%               |          0.869 |        0.792 |         0.093 |       0.056 |
| all funds | part 1 (to June 2025)                           |  14904 |      123 | 0.8%       | 1.1%               |          0.835 |        0.662 |         0.044 |       0.015 |
| all funds | part 2 (from July 2025)                         |  18017 |      192 | 1.1%       | 1.5%               |          0.870 |        0.825 |         0.101 |       0.076 |
| all funds | without October 2025 and February 2026          |  31339 |      254 | 0.8%       | 1.2%               |          0.868 |        0.744 |         0.071 |       0.033 |
| all funds | before the NAV change of 1 April 2026           |  24246 |      293 | 1.2%       | 1.6%               |          0.852 |        0.760 |         0.082 |       0.046 |
| all funds | after the NAV change of 1 April 2026            |   8675 |       22 | 0.3%       | 0.6%               |          0.746 |        0.534 |         0.025 |       0.005 |
| all funds | after the price-band change of 7 September 2026 |   2021 |        5 | 0.2%       | 0.2%               |          0.997 |        0.839 |         0.348 |       0.010 |
| all funds | without incidents with suspect timing           |  32882 |      276 | 0.8%       | 1.3%               |          0.860 |        0.759 |         0.066 |       0.036 |

**lasting breakdown starts, 3 days**

| funds     | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| all funds | all    |  34072 |      188 | 0.6%       | 0.8%               |          0.874 |        0.809 |         0.058 |       0.030 |

**lasting breakdown starts, 1 day**

| funds     | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| all funds | all    |  35294 |       62 | 0.2%       | 0.3%               |          0.892 |        0.842 |         0.026 |       0.011 |

**gap closes by half, without the clock effect, 5 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |   1039 |      976 | 93.9%      | 83.5%              |          0.616 |        0.605 |         0.960 |       0.961 |

**gap closes by half, without the clock effect, 3 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |   1021 |      861 | 84.3%      | 73.2%              |          0.619 |        0.623 |         0.890 |       0.899 |

**gap closes by half, without the clock effect, 1 day**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |   1000 |      491 | 49.1%      | 43.8%              |          0.629 |        0.593 |         0.628 |       0.571 |

**Indian premium over import cost closes, 5 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| gold and silver | all    |    105 |       41 | 39.0%      | 38.7%              |          0.585 |        0.629 |         0.514 |       0.527 |

**Indian premium over import cost closes, 3 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| gold and silver | all    |    103 |       18 | 17.5%      | 21.9%              |          0.578 |        0.571 |         0.243 |       0.217 |

**Indian premium over import cost closes, 1 day**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| gold and silver | all    |    105 |        4 | 3.8%       | 4.7%               |          0.405 |        0.587 |         0.042 |       0.137 |

**futures mispricing closes, 5 days**

| funds   | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:--------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| MCX     | all    |     96 |       95 | 99.0%      | 98.7%              |          0.205 |        0.000 |         0.984 |       0.956 |

**futures mispricing closes, 3 days**

| funds   | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:--------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| MCX     | all    |     94 |       87 | 92.6%      | 93.9%              |          0.574 |        0.346 |         0.948 |       0.872 |

**futures mispricing closes, 1 day**

| funds   | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:--------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| MCX     | all    |     89 |       60 | 67.4%      | 68.3%              |          0.629 |        0.536 |         0.757 |       0.667 |

**When the card said ..., how often did the gap close?**

| pool            |   horizon | part        |   rows |   forecast |   happened |
|:----------------|----------:|:------------|-------:|-----------:|-----------:|
| commodity funds |         1 | below 30%   |    306 |       0.20 |       0.43 |
| commodity funds |         1 | 30 to 50%   |    342 |       0.39 |       0.43 |
| commodity funds |         1 | 50 to 70%   |    345 |       0.61 |       0.56 |
| commodity funds |         1 | 70% or more |    183 |       0.75 |       0.75 |
| commodity funds |         3 | below 30%   |     11 |       0.25 |       0.91 |
| commodity funds |         3 | 30 to 50%   |    123 |       0.42 |       0.78 |
| commodity funds |         3 | 50 to 70%   |    277 |       0.61 |       0.73 |
| commodity funds |         3 | 70% or more |    744 |       0.85 |       0.87 |
| commodity funds |         5 | 30 to 50%   |     26 |       0.44 |       0.85 |
| commodity funds |         5 | 50 to 70%   |    171 |       0.63 |       0.91 |
| commodity funds |         5 | 70% or more |    964 |       0.88 |       0.94 |
| other funds     |         1 | below 30%   |    327 |       0.08 |       0.09 |
| other funds     |         1 | 30 to 50%   |    141 |       0.41 |       0.50 |
| other funds     |         1 | 50 to 70%   |    211 |       0.60 |       0.63 |
| other funds     |         1 | 70% or more |    387 |       0.79 |       0.71 |
| other funds     |         3 | below 30%   |    198 |       0.14 |       0.07 |
| other funds     |         3 | 30 to 50%   |     60 |       0.39 |       0.28 |
| other funds     |         3 | 50 to 70%   |     65 |       0.62 |       0.71 |
| other funds     |         3 | 70% or more |    755 |       0.90 |       0.92 |
| other funds     |         5 | below 30%   |    110 |       0.16 |       0.06 |
| other funds     |         5 | 30 to 50%   |     83 |       0.38 |       0.22 |
| other funds     |         5 | 50 to 70%   |     56 |       0.59 |       0.43 |
| other funds     |         5 | 70% or more |    817 |       0.94 |       0.95 |

**Warnings at the frozen levels**

| market   |   horizon | method   | level   |   threshold |   breakdowns |   warned |   share_warned |    lo |    hi |   days_ahead |   alert_days |   alert_days_per_quarter |   false_alert_chains_per_period |   followed |   all_days |   alert_days_per_month |
|:---------|----------:|:---------|:--------|------------:|-------------:|---------:|---------------:|------:|------:|-------------:|-------------:|-------------------------:|--------------------------------:|-----------:|-----------:|-----------------------:|
| IN       |         1 | final    | HIGH    |       0.032 |           62 |       14 |          0.226 | 0.000 | 0.369 |            1 |          486 |                    0.685 |                           0.386 |      0.029 |      0.002 |                     |
| IN       |         1 | final    | WATCH   |       0.011 |           62 |       35 |          0.565 | 0.348 | 0.680 |            1 |         1860 |                       |                           0.368 |      0.019 |      0.002 |                  0.953 |
| IN       |         3 | final    | HIGH    |       0.089 |           65 |       23 |          0.354 | 0.074 | 0.492 |            3 |          526 |                    0.744 |                           0.390 |      0.082 |      0.006 |                     |
| IN       |         3 | final    | WATCH   |       0.033 |           65 |       44 |          0.677 | 0.417 | 0.829 |            3 |         1901 |                       |                           0.367 |      0.055 |      0.006 |                  0.979 |
| IN       |         5 | final    | HIGH    |       0.147 |           65 |       26 |          0.400 | 0.083 | 0.544 |            4 |          520 |                    0.738 |                           0.373 |      0.121 |      0.010 |                     |
| IN       |         5 | final    | WATCH   |       0.056 |           65 |       45 |          0.692 | 0.455 | 0.836 |            4 |         1913 |                       |                           0.361 |      0.080 |      0.010 |                  0.991 |
| IN       |         5 | B3       | HIGH    |       0.076 |           65 |       23 |          0.354 | 0.038 | 0.463 |            4 |          668 |                    0.948 |                           0.413 |      0.085 |      0.010 |                     |
| IN       |         5 | B3       | WATCH   |       0.040 |           65 |       30 |          0.462 | 0.087 | 0.620 |            4 |         1889 |                       |                           0.350 |      0.052 |      0.010 |                  0.978 |

**Other measures of the card**

| market   | target   | pool   |   horizon |   rows | simple   |   brier_skill |   brier |   log_loss |   ece |   cal_slope |   log_loss_simple |
|:---------|:---------|:-------|----------:|-------:|:---------|--------------:|--------:|-----------:|------:|------------:|------------------:|
| IN       | rev      | core   |         1 |   1176 | B3       |         0.153 |   0.251 |      0.708 | 0.088 |       0.444 |             0.827 |
| IN       | rev      | core   |         3 |   1155 | B2       |         0.378 |   0.161 |      0.490 | 0.094 |       0.440 |             0.711 |
| IN       | rev      | core   |         5 |   1161 | B2       |         0.540 |   0.084 |      0.302 | 0.100 |       0.414 |             0.532 |
| IN       | rev      | other  |         1 |   1066 | B3       |         0.195 |   0.175 |      0.513 | 0.060 |       0.877 |             0.624 |
| IN       | rev      | other  |         3 |   1078 | B2       |         0.225 |   0.089 |      0.310 | 0.039 |       1.233 |             0.382 |
| IN       | rev      | other  |         5 |   1066 | B2       |         0.268 |   0.067 |      0.239 | 0.044 |       1.389 |             0.301 |
| IN       | y        | all    |         1 |  35294 | B1       |         0.010 |   0.002 |      0.011 | 0.001 |       0.981 |             0.012 |
| IN       | y        | all    |         3 |  34072 | B1       |         0.018 |   0.005 |      0.028 | 0.003 |       0.918 |             0.032 |
| IN       | y        | all    |         5 |  32921 | B3       |         0.035 |   0.009 |      0.045 | 0.004 |       0.845 |             0.052 |
| IN       | lp_rev   | metals |         1 |    105 | B0       |        -0.019 |   0.038 |      0.174 | 0.051 |      -0.136 |             0.166 |
| IN       | lp_rev   | metals |         3 |    103 | B-RULE   |         0.010 |   0.146 |      0.466 | 0.097 |       0.551 |             0.472 |
| IN       | lp_rev   | metals |         5 |    105 | B0       |        -0.037 |   0.231 |      0.660 | 0.125 |       0.570 |             0.638 |
| IN       | bas_rev  | mcx    |         1 |     89 | B0       |         0.153 |   0.212 |      0.614 | 0.155 |       0.824 |             0.710 |
| IN       | bas_rev  | mcx    |         3 |     94 | B-RULE   |        -0.005 |   0.069 |      0.265 | 0.058 |       0.607 |             0.259 |
| IN       | bas_rev  | mcx    |         5 |     96 | B-RULE   |        -0.016 |   0.010 |      0.064 | 0.022 |      -2.308 |             0.057 |

**Change of the gap (H-DPREM and beside it)**: `diff` = how much smaller the error is than that of the simple method

| market   | pool   |   horizon | slice                |   rows |   value |   reference |   diff |     lo |     hi |   inside_range |
|:---------|:-------|----------:|:---------------------|-------:|--------:|------------:|-------:|-------:|-------:|---------------:|
| IN       | core   |         1 | all                  |   1176 |  49.172 |      60.596 |  0.189 |  0.127 |  0.343 |          0.668 |
| IN       | core   |         1 | fund group IN_GOLD   |    673 |  41.747 |      51.265 |  0.186 |  0.107 |  0.351 |          0.679 |
| IN       | core   |         1 | fund group IN_SILVER |    503 |  59.105 |      73.079 |  0.191 |  0.116 |  0.379 |          0.654 |
| IN       | core   |         1 | year 2024            |    291 |  25.595 |      29.819 |  0.142 |  0.062 |  0.375 |          0.698 |
| IN       | core   |         1 | year 2025            |    501 |  31.150 |      38.848 |  0.198 |  0.139 |  0.384 |          0.733 |
| IN       | core   |         1 | year 2026            |    384 |  90.552 |     112.292 |  0.194 |  0.109 |  0.531 |          0.562 |
| IN       | core   |         3 | all                  |   1176 |  49.292 |      62.436 |  0.211 |  0.141 |  0.367 |          0.695 |
| IN       | core   |         3 | fund group IN_GOLD   |    672 |  32.769 |      43.630 |  0.249 |  0.165 |  0.374 |          0.725 |
| IN       | core   |         3 | fund group IN_SILVER |    504 |  71.323 |      87.511 |  0.185 |  0.111 |  0.393 |          0.655 |
| IN       | core   |         3 | year 2024            |    289 |  28.807 |      34.560 |  0.166 |  0.109 |  0.345 |          0.737 |
| IN       | core   |         3 | year 2025            |    503 |  35.416 |      42.501 |  0.167 |  0.127 |  0.349 |          0.720 |
| IN       | core   |         3 | year 2026            |    384 |  82.885 |     109.529 |  0.243 |  0.133 |  0.459 |          0.630 |
| IN       | core   |         5 | all                  |   1165 |  47.380 |      59.546 |  0.204 |  0.144 |  0.326 |          0.716 |
| IN       | core   |         5 | fund group IN_GOLD   |    663 |  26.313 |      35.960 |  0.268 |  0.183 |  0.385 |          0.781 |
| IN       | core   |         5 | fund group IN_SILVER |    502 |  75.205 |      90.696 |  0.171 |  0.120 |  0.330 |          0.629 |
| IN       | core   |         5 | year 2024            |    289 |  28.349 |      36.929 |  0.232 |  0.196 |  0.373 |          0.744 |
| IN       | core   |         5 | year 2025            |    493 |  38.077 |      47.435 |  0.197 |  0.171 |  0.356 |          0.748 |
| IN       | core   |         5 | year 2026            |    383 |  73.716 |      92.201 |  0.200 |  0.106 |  0.381 |          0.653 |
| IN       | other  |         1 | all                  |   1066 |  47.860 |      55.353 |  0.135 |  0.082 |  0.234 |          0.783 |
| IN       | other  |         1 | fund group IN_CTRL   |    182 |   6.710 |       7.515 |  0.107 | -0.016 |  0.205 |          0.868 |
| IN       | other  |         1 | fund group IN_DEBT   |    540 |  11.021 |      11.517 |  0.043 |  0.012 |  0.075 |          0.746 |
| IN       | other  |         1 | fund group IN_INTL   |    344 | 127.460 |     149.476 |  0.147 |  0.086 |  0.271 |          0.797 |
| IN       | other  |         1 | year 2024            |    383 |  41.695 |      51.775 |  0.195 |  0.076 |  0.299 |          0.775 |
| IN       | other  |         1 | year 2025            |    168 |  22.405 |      30.657 |  0.269 |  0.118 |  0.333 |          0.827 |
| IN       | other  |         1 | year 2026            |    515 |  60.748 |      66.070 |  0.081 |  0.058 |  0.183 |          0.775 |
| IN       | other  |         3 | all                  |   1082 |  76.425 |      83.229 |  0.082 | -0.000 |  0.143 |          0.778 |
| IN       | other  |         3 | fund group IN_CTRL   |    186 |  10.489 |      10.182 | -0.030 | -0.139 |  0.030 |          0.790 |
| IN       | other  |         3 | fund group IN_DEBT   |    552 |  11.530 |      11.511 | -0.002 | -0.025 |  0.023 |          0.784 |
| IN       | other  |         3 | fund group IN_INTL   |    344 | 216.210 |     237.807 |  0.091 |  0.001 |  0.165 |          0.762 |
| IN       | other  |         3 | year 2024            |    385 |  65.299 |      69.439 |  0.060 | -0.088 |  0.194 |          0.774 |
| IN       | other  |         3 | year 2025            |    176 |  32.238 |      38.848 |  0.170 |  0.051 |  0.268 |          0.852 |
| IN       | other  |         3 | year 2026            |    521 |  99.574 |     108.411 |  0.082 | -0.016 |  0.142 |          0.756 |
| IN       | other  |         5 | all                  |   1061 |  90.363 |      97.982 |  0.078 | -0.037 |  0.144 |          0.779 |
| IN       | other  |         5 | fund group IN_CTRL   |    173 |   7.211 |       6.635 | -0.087 | -0.178 | -0.008 |          0.832 |
| IN       | other  |         5 | fund group IN_DEBT   |    546 |  11.198 |      10.963 | -0.021 | -0.048 |  0.003 |          0.793 |
| IN       | other  |         5 | fund group IN_INTL   |    342 | 258.811 |     283.114 |  0.086 | -0.038 |  0.162 |          0.731 |
| IN       | other  |         5 | year 2024            |    384 |  78.400 |      82.252 |  0.047 | -0.121 |  0.192 |          0.740 |
| IN       | other  |         5 | year 2025            |    173 |  30.287 |      37.024 |  0.182 |  0.068 |  0.265 |          0.867 |
| IN       | other  |         5 | year 2026            |    504 | 120.099 |     130.891 |  0.082 | -0.076 |  0.153 |          0.780 |

**Breakdown, or new units stopped**

| market   |   horizon |   rows |   events |   value |   reference |   diff |     lo |     hi |   lo_983 |   hi_983 |
|:---------|----------:|-------:|---------:|--------:|------------:|-------:|-------:|-------:|---------:|---------:|
| IN       |         1 |  35294 |       67 |  0.0259 |      0.0116 | 0.0143 | 0.0015 | 0.0320 |   0.0005 |   0.0358 |
| IN       |         3 |  34072 |      198 |  0.0578 |      0.0291 | 0.0287 | 0.0057 | 0.0582 |   0.0042 |   0.0694 |
| IN       |         5 |  32921 |      329 |  0.0750 |      0.0408 | 0.0342 | 0.0089 | 0.0667 |   0.0067 |   0.0732 |

**27 versions of the breakdown label (5 days, refitted)**

| market   | version           |   breakdown_days |   rows |   events |   value |   reference |    diff |      lo |     hi |   roc_auc |   roc_auc_simple |
|:---------|:------------------|-----------------:|-------:|---------:|--------:|------------:|--------:|--------:|-------:|----------:|-----------------:|
| IN       | floor100_k2.5_pm2 |              840 |  32037 |      840 |  0.0946 |      0.0451 |  0.0494 |  0.0185 | 0.0961 |    0.8194 |           0.6681 |
| IN       | floor100_k2.5_pm3 |              553 |  32089 |      553 |  0.0744 |      0.0400 |  0.0344 |  0.0096 | 0.0727 |    0.8204 |           0.7041 |
| IN       | floor100_k2.5_pm5 |              334 |  31608 |      334 |  0.0862 |      0.0523 |  0.0339 |  0.0047 | 0.0793 |    0.8353 |           0.7490 |
| IN       | floor100_k3_pm2   |              697 |  32574 |      697 |  0.0746 |      0.0429 |  0.0317 |  0.0082 | 0.0714 |    0.8189 |           0.6907 |
| IN       | floor100_k3_pm3   |              453 |  32517 |      453 |  0.0548 |      0.0375 |  0.0172 |  0.0022 | 0.0385 |    0.8064 |           0.7095 |
| IN       | floor100_k3_pm5   |              291 |  31817 |      291 |  0.0733 |      0.0480 |  0.0253 |  0.0023 | 0.0440 |    0.8124 |           0.7455 |
| IN       | floor100_k4_pm2   |              520 |  33110 |      520 |  0.0542 |      0.0379 |  0.0162 | -0.0031 | 0.0530 |    0.8082 |           0.7131 |
| IN       | floor100_k4_pm3   |              372 |  32879 |      372 |  0.0589 |      0.0479 |  0.0110 | -0.0116 | 0.0346 |    0.8377 |           0.7501 |
| IN       | floor100_k4_pm5   |              214 |  32113 |      214 |  0.0824 |      0.0634 |  0.0191 | -0.0099 | 0.0495 |    0.8583 |           0.8001 |
| IN       | floor200_k2.5_pm2 |              470 |  32910 |      470 |  0.0801 |      0.0379 |  0.0422 |  0.0109 | 0.0961 |    0.8222 |           0.6961 |
| IN       | floor200_k2.5_pm3 |              334 |  32681 |      334 |  0.0757 |      0.0422 |  0.0335 |  0.0091 | 0.0679 |    0.8469 |           0.7490 |
| IN       | floor200_k2.5_pm5 |              214 |  31888 |      214 |  0.0891 |      0.0496 |  0.0395 |  0.0065 | 0.0741 |    0.8733 |           0.7816 |
| IN       | floor200_k3_pm2   |              434 |  33200 |      434 |  0.0814 |      0.0391 |  0.0423 |  0.0110 | 0.0903 |    0.8462 |           0.7261 |
| IN       | floor200_k3_pm3   |              315 |  32921 |      315 |  0.0769 |      0.0417 |  0.0352 |  0.0090 | 0.0691 |    0.8567 |           0.7668 |
| IN       | floor200_k3_pm5   |              198 |  32026 |      198 |  0.0812 |      0.0614 |  0.0198 | -0.0022 | 0.0673 |    0.8831 |           0.7964 |
| IN       | floor200_k4_pm2   |              411 |  33439 |      411 |  0.0927 |      0.0468 |  0.0460 |  0.0129 | 0.0995 |    0.8533 |           0.7574 |
| IN       | floor200_k4_pm3   |              284 |  33148 |      284 |  0.0846 |      0.0604 |  0.0243 |  0.0013 | 0.0546 |    0.8810 |           0.8087 |
| IN       | floor200_k4_pm5   |              170 |  32213 |      170 |  0.1038 |      0.0715 |  0.0323 |  0.0026 | 0.0706 |    0.9097 |           0.8212 |
| IN       | floor300_k2.5_pm2 |              380 |  33291 |      380 |  0.1178 |      0.0829 |  0.0348 | -0.0286 | 0.1134 |    0.8658 |           0.7836 |
| IN       | floor300_k2.5_pm3 |              258 |  32998 |      258 |  0.0761 |      0.0702 |  0.0059 | -0.0686 | 0.0553 |    0.8685 |           0.8050 |
| IN       | floor300_k2.5_pm5 |              145 |  32070 |      145 |  0.0213 |      0.0226 | -0.0013 | -0.0430 | 0.0218 |    0.8160 |           0.7332 |
| IN       | floor300_k3_pm2   |              358 |  33463 |      358 |  0.1115 |      0.0828 |  0.0287 | -0.0436 | 0.1058 |    0.8779 |           0.7888 |
| IN       | floor300_k3_pm3   |              250 |  33085 |      250 |  0.0875 |      0.0689 |  0.0186 | -0.0665 | 0.0761 |    0.8691 |           0.7976 |
| IN       | floor300_k3_pm5   |              123 |  32159 |      123 |  0.0199 |      0.0229 | -0.0030 | -0.0521 | 0.0229 |    0.8450 |           0.7341 |
| IN       | floor300_k4_pm2   |              338 |  33669 |      338 |  0.1281 |      0.0866 |  0.0415 | -0.0446 | 0.1201 |    0.8829 |           0.8101 |
| IN       | floor300_k4_pm3   |              224 |  33279 |      224 |  0.0983 |      0.0808 |  0.0175 | -0.0799 | 0.0725 |    0.9035 |           0.8341 |
| IN       | floor300_k4_pm5   |               95 |  32344 |       95 |  0.0258 |      0.0189 |  0.0068 | -0.0634 | 0.0300 |    0.8943 |           0.7582 |

## 7. Cause tags against the incident list

| incident_id              | name                                                     | market   | cause   | tag   | second   | points_rule   | largest_swing_rule   |   funds |   rows | window   |
|:-------------------------|:---------------------------------------------------------|:---------|:--------|:------|:---------|:--------------|:---------------------|--------:|-------:|:---------|
| INC-US-2020-BOND         | March 2020 bond-ETF discounts                            | US       | STL     | LIQ   | STL      | MKT           | STL                  |    7.00 |  35.00 | start    |
| INC-US-2020-GOLD-EFP     | COMEX-London gold dislocation                            | US       | BAS     | UND   | MKT      | MKT           | UND                  |    3.00 |  15.00 | start    |
| INC-US-2020-USO          | USO creation suspension                                  | US       | CRE     | CRE   | STL      | NONE          | CRE                  |    1.00 |   5.00 | start    |
| INC-US-2021-SLV          | Silver squeeze                                           | US       | DEM     | DEM   | NONE     | NONE          | CRE                  |    1.00 |   5.00 | start    |
| INC-US-2025-SILVER       | October 2025 London silver squeeze                       | US       | UND     | NONE  | NONE     | MAC           | DEM                  |    1.00 |   5.00 | start    |
| INC-US-2026-METALS       | Jan-Feb 2026 precious-metals crash                       | US       | MKT     | DEM   | UND      | MAC           | UND                  |    4.00 |  20.00 | start    |
| INC-US-2020-WTI-NEGATIVE | Negative WTI settlement and extreme front-curve contango | US       | BAS     | DEM   | STL      | MAC           | CRE                  |    3.00 |  15.00 | start    |
| INC-US-2020-BOND         | March 2020 bond-ETF discounts                            | US       | STL     | MKT   | STL      | MKT           | MKT                  |    7.00 |  35.00 | before   |
| INC-US-2020-GOLD-EFP     | COMEX-London gold dislocation                            | US       | BAS     | MKT   | UND      | MKT           | MKT                  |    3.00 |  15.00 | before   |
| INC-US-2020-USO          | USO creation suspension                                  | US       | CRE     | LIQ   | BAS      | MKT           | LIQ                  |    1.00 |   5.00 | before   |
| INC-US-2021-SLV          | Silver squeeze                                           | US       | DEM     | NONE  | NONE     | MKT           | UND                  |    1.00 |   5.00 | before   |
| INC-US-2025-SILVER       | October 2025 London silver squeeze                       | US       | UND     | NONE  | NONE     | MAC           | DEM                  |    1.00 |   5.00 | before   |
| INC-US-2026-METALS       | Jan-Feb 2026 precious-metals crash                       | US       | MKT     | DEM   | NONE     | MAC           | DEM                  |    4.00 |  20.00 | before   |
| INC-US-2020-WTI-NEGATIVE | Negative WTI settlement and extreme front-curve contango | US       | BAS     | BAS   | LIQ      | MKT           | LIQ                  |    3.00 |  15.00 | before   |
| INC-IN-2024-INTL         | Overseas-ETF inflow stop from 1 Apr 2024                 | IN       | CRE     | CRE   | NONE     | MAC           | CRE                  |    6.00 |  30.00 | start    |
| INC-IN-2025-SILVER       | Silver ETF premiums and FoF suspensions                  | IN       | UND     | BAS   | UND      | MAC           | STL                  |   16.00 |  80.00 | start    |
| INC-IN-2026-CRASH        | Gold/silver ETF crash and band lock-ups                  | IN       | MKT     | STL   | UND      | MAC           | STL                  |   39.00 | 195.00 | start    |
| INC-IN-2026-INTL         | International ETF premiums ~20-33%, 2025-2026            | IN       | CRE     | CRE   | NONE     | MAC           | CRE                  |    6.00 |  30.00 | start    |
| INC-IN-2024-INTL         | Overseas-ETF inflow stop from 1 Apr 2024                 | IN       | CRE     | CRE   | NONE     | LIQ           | CRE                  |    6.00 |  30.00 | before   |
| INC-IN-2025-SILVER       | Silver ETF premiums and FoF suspensions                  | IN       | UND     | NONE  | NONE     | UND           | DEM                  |   16.00 |  80.00 | before   |
| INC-IN-2026-CRASH        | Gold/silver ETF crash and band lock-ups                  | IN       | MKT     | NONE  | NONE     | UND           | UND                  |   39.00 | 195.00 | before   |
| INC-IN-2026-INTL         | International ETF premiums ~20-33%, 2025-2026            | IN       | CRE     | CRE   | LIQ      | MAC           | CRE                  |    6.00 |  30.00 | before   |

| window   | rule                |   incidents |   agree |   share |   always the most common |   chance of this by luck |
|:---------|:--------------------|------------:|--------:|--------:|-------------------------:|-------------------------:|
| start    | tag                 |          11 |       4 |    0.36 |                     0.27 |                     0.35 |
| start    | points_rule         |          11 |       0 |    0.00 |                     0.27 |                     1.00 |
| start    | largest_swing_rule  |          11 |       4 |    0.36 |                     0.27 |                     0.35 |
| start    | tag or second cause |          11 |       6 |    0.55 |                       |                       |
| before   | tag                 |          11 |       3 |    0.27 |                     0.27 |                     0.61 |
| before   | points_rule         |          11 |       1 |    0.09 |                     0.27 |                     0.97 |
| before   | largest_swing_rule  |          11 |       2 |    0.18 |                     0.27 |                     0.85 |
| before   | tag or second cause |          11 |       4 |    0.36 |                       |                       |
