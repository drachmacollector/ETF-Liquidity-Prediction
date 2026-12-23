# Annex: every table of the held-out years

*Model estimate for internal research. Not investment advice.* Built by `esw report lockbox` from the runs `20261223-084731_lockbox_us` (US) and `20261223-085302_lockbox_in_part1` (India). Reading guide and results in plain words: `lockbox_report_part1_interim.md`.

ROC-AUC: 0.5 = guessing, 1 = perfect order. PR-AUC: compare only with the same question. B1 to B3 are the simple methods of the pre-registration. `lo`, `hi`: 95% range.

## 1. Tests

| test               | market   | measured                                                  | compared with                              | cases   | events   | value   | reference   | difference (95% range)    | 98.3% range      | pass mark                                    | met   |
|:-------------------|:---------|:----------------------------------------------------------|:-------------------------------------------|:--------|:---------|:--------|:------------|:--------------------------|:-----------------|:---------------------------------------------|:------|
| H-BRK              | US       | PR-AUC, lasting breakdown starts in 5 days                | B2                                         | 70112   | 136      | 0.073   | 0.031       | +0.042 (-0.008 to 0.076)  | -0.016 to 0.103  | lower end above 0                            | no    |
| H-BASIS            | US       | ROC-AUC, futures mispricing closes in 1 day, comex        | B0                                         | 187     | 132      | 0.663   | 0.569       | +0.094 (0.006 to 0.205)   | -0.013 to 0.229  | lower end above 0, and above 0.50            | yes   |
| H-EXPL, one market | US       | cause tag equals the listed cause (chance by luck 0.64)   | always the most common cause               | 7       | 2        | 0.286   | 0.286       | +0.000                    |                  | none: judged on both markets together (E4)   | no    |
| H-CARRY            | India    | future with T-bills against a gold ETF, % a year          | reference: gain against GOLDBEES in prices | 8       |          | 2.48    | 2.67        | +2.48 (-2.54 to 7.49)     | -6.44 to 11.39   | lower end above 0 and gain in prices above 0 | no    |
| H-FUND             | India    | metal-or-future rule, % a year                            | holding metal                              | 18      |          | 1.67    |             | +1.67 (-0.06 to 3.76)     | -0.45 to 4.30    | lower end above 0                            | no    |
| H-TRADE            | India    | bps a trade after costs, Rs 1 lakh                        |                                            | 30      |          | 5       |             | +5 (-124 to 50)           | -153 to 57       | lower end above 0, at least 20 trades        | no    |
| H-SIMPLE           | India    | bps a trade after costs, Rs 1 lakh                        |                                            | 42      |          | 2       |             | +2 (-95 to 48)            | -120 to 57       | lower end above 0                            | no    |
| H-SELECT           | India    | bps a trade after costs, Rs 1 lakh                        |                                            | 30      |          | 3       |             | +3 (-78 to 41)            | -120 to 55       | lower end above 0                            | no    |
| H-REV              | India    | PR-AUC, gap closes in 5 days, gold and silver             | B2                                         | 430     | 400      | 0.952   | 0.942       | +0.010 (-0.013 to 0.024)  | -0.018 to 0.026  | lower end above 0                            | no    |
| H-DPREM            | India    | size of the error of the forecast change                  | B-AR                                       | 427     | 427      | 23.362  | 31.577      | +0.260 (0.212 to 0.375)   | 0.205 to 0.392   | lower end above 0                            | yes   |
| H-WHERE            | India    | ROC-AUC, gap closes in 5 days                             | other Indian funds                         | 882     | 718      | 0.585   | 0.926       | -0.341 (-0.450 to -0.161) | -0.476 to -0.125 | lower end above 0                            | no    |
| H-L1               | India    | ROC-AUC, Indian premium over import cost closes in 5 days | guessing (0.5)                             | 54      | 19       | 0.777   | 0.500       | +0.277 (-0.253 to 0.447)  | -0.326 to 0.473  | lower end above 0                            | no    |
| H-BRK              | India    | PR-AUC, lasting breakdown starts in 5 days                | B3                                         | 14424   | 123      | 0.044   | 0.016       | +0.028 (0.009 to 0.058)   | 0.006 to 0.063   | lower end above 0                            | yes   |
| H-BASIS            | India    | ROC-AUC, futures mispricing closes in 1 day, mcx          | B0                                         | 39      | 28       | 0.575   | 0.523       | +0.052 (-0.095 to 0.199)  | -0.127 to 0.240  | lower end above 0, and above 0.50            | no    |
| H-EXPL, one market | India    | cause tag equals the listed cause (chance by luck 1.00)   | always the most common cause               | 1       | 1        | 1.000   | 1.000       | +0.000                    |                  | none: judged on both markets together (E4)   | no    |
| H-EXPL             | both     | cause tag equals the listed cause (chance by luck 0.32)   | always the most common cause               | 8       | 3        | 0.375   | 0.250       | +0.125                    |                  | chance by luck below 0.05                    | no    |

![Forecast against what happened](figures/lockbox_part1_calibration.png)

![Breakdowns warned](figures/lockbox_part1_warnings.png)

## 2. Gold through the future (% a year)

![Gold](figures/lockbox_part1_gold.png)

| test           | case                                                                            |   n |   pct_a_year |    lo |    hi |   lo_983 |   hi_983 | years_ahead   |   time_in_futures |   changes_a_year |
|:---------------|:--------------------------------------------------------------------------------|----:|-------------:|------:|------:|---------:|---------:|:--------------|------------------:|-----------------:|
| H-CARRY        | main measure                                                                    |   8 |         2.48 | -2.54 |  7.49 |    -6.44 |    11.39 | 2/2           |                |               |
| H-CARRY        | contract costs doubled                                                          |   8 |         1.48 | -3.52 |  6.49 |    -7.42 |    10.39 | 2/2           |                |               |
| H-CARRY        | 15 bps half-spread per leg                                                      |   8 |         1.27 | -3.74 |  6.29 |    -7.64 |    10.19 | 1/2           |                |               |
| H-CARRY        | 15% margin that earns nothing                                                   |   8 |         1.95 | -3.03 |  6.93 |    -6.91 |    10.81 | 2/2           |                |               |
| H-CARRY        | without the ETF's yearly cost                                                   |   8 |         1.68 | -3.34 |  6.69 |    -7.24 |    10.60 | 2/2           |                |               |
| H-CARRY prices | GOLDBEES price                                                                  |  18 |         2.67 |  0.64 |  4.66 |     0.21 |     5.08 | 2/2           |                |               |
| H-CARRY prices | GOLDBEES price, cheaper route at each contract change                           |  18 |         1.56 | -1.71 |  4.52 |    -2.53 |     5.00 | 1/2           |                |               |
| H-CARRY prices | average of GOLDBEES, HDFC, SBI and Kotak                                        |  18 |         2.65 |  0.69 |  4.61 |     0.30 |     5.03 | 2/2           |                |               |
| H-CARRY prices | average of GOLDBEES, HDFC, SBI and Kotak, cheaper route at each contract change |  18 |         1.61 | -1.54 |  4.46 |    -2.30 |     4.88 | 1/2           |                |               |
| H-CARRY prices | GOLDBEES NAV                                                                    |  18 |         2.98 |  0.89 |  5.23 |     0.44 |     5.90 | 2/2           |                |               |
| H-CARRY prices | GOLDBEES NAV, cheaper route at each contract change                             |  18 |         1.91 | -1.09 |  4.91 |    -1.86 |     5.62 | 1/2           |                |               |
| H-CARRY prices | silver, SILVERBEES price                                                        |  18 |        -4.25 | -7.18 | -1.45 |    -8.01 |    -0.91 | 0/2           |                |               |
| H-FUND         | main case                                                                       |  18 |         1.67 | -0.06 |  3.76 |    -0.45 |     4.30 | 1/2           |              0.73 |             6.27 |
| H-FUND         | cheaper trading: 3 bps a futures leg, 5 bps metal                               |  18 |         1.87 | -0.49 |  4.50 |    -0.83 |     5.16 | 2/2           |              0.83 |             5.20 |
| H-FUND         | dearer trading: 10 bps a futures leg                                            |  18 |         0.87 | -1.08 |  3.17 |    -1.36 |     3.84 | 1/2           |              0.70 |             6.27 |
| H-FUND         | dearer trading: 25 bps metal                                                    |  18 |        -0.83 | -3.32 |  2.12 |    -3.75 |     2.88 | 0/2           |              0.57 |             6.80 |
| H-FUND         | both dearer: 10 and 25 bps                                                      |  18 |        -0.37 | -2.28 |  2.12 |    -2.56 |     2.72 | 1/2           |              0.46 |             4.13 |
| H-FUND         | cash earns 0.5% a year less                                                     |  18 |         1.32 | -0.36 |  3.43 |    -0.75 |     3.89 | 1/2           |              0.73 |             6.27 |
| H-FUND         | T-bills accepted as margin                                                      |  18 |         2.02 |  0.27 |  4.17 |    -0.14 |     4.72 | 2/2           |              0.73 |             6.27 |
| H-FUND         | custody of 7 bps a year saved                                                   |  18 |         1.72 | -0.01 |  3.82 |    -0.41 |     4.36 | 1/2           |              0.73 |             6.27 |
| H-FUND         | 2 bps a futures leg                                                             |  18 |         1.80 | -0.54 |  4.44 |    -0.93 |     5.04 | 2/2           |              0.82 |             5.20 |
| H-FUND         | 15 bps a futures leg                                                            |  18 |        -1.04 | -3.33 |  1.79 |    -3.69 |     2.31 | 0/2           |              0.62 |             7.33 |
| H-FUND         | always futures                                                                  |  18 |         1.72 | -0.62 |  4.19 |    -1.03 |     4.95 | 1/2           |              1.00 |             0.00 |
| H-FUND         | 15% margin that earns nothing                                                   |  18 |         1.27 | -0.41 |  3.37 |    -0.79 |     3.82 | 1/2           |              0.73 |             6.27 |
| H-FUND         | holder of GOLDBEES                                                              |  18 |         0.07 | -2.86 |  2.60 |    -3.46 |     3.08 | 1/2           |              0.64 |             7.33 |
| H-FUND         | holder of SBIGOLD                                                               |  18 |        -0.64 | -4.33 |  2.22 |    -4.93 |     2.75 | 1/2           |              0.64 |             7.33 |
| H-FUND         | holder of HDFCGOLD                                                              |  18 |        -0.50 | -3.87 |  2.39 |    -4.60 |     2.91 | 1/2           |              0.64 |             7.33 |
| H-FUND         | silver                                                                          |  18 |        -2.44 | -5.76 |  0.03 |    -6.85 |     0.36 | 0/2           |              0.15 |             5.73 |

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

After tax (illustration):

| investor                                      |   future_pct |   etf_pct |   difference |
|:----------------------------------------------|-------------:|----------:|-------------:|
| a fund that pays no tax itself                |        33.93 |     30.49 |         3.44 |
| a company taxed at 25% either way             |        25.22 |     23.23 |         1.99 |
| a person: 30% a year against 12.5% at the end |        23.49 |     26.89 |        -3.40 |
| a person: 30% a year against 20% at the end   |        23.49 |     24.70 |        -1.21 |

## 3. Trades on dear and cheap ETFs (bps a trade)

| order      | test     | case                                              |   trades |   before_costs |   cost |    net |     lo |    hi |   won |   worst_fall |
|:-----------|:---------|:--------------------------------------------------|---------:|---------------:|-------:|-------:|-------:|------:|------:|-------------:|
| Rs 1 lakh  | H-TRADE  | main rule                                         |       30 |           83.0 |   78.0 |    5.0 | -123.7 |  50.5 |   0.5 |       -852.1 |
| Rs 1 lakh  | H-TRADE  | main rule, gold                                   |       20 |          153.4 |   76.5 |   77.0 |   54.4 | 103.4 |   0.7 |       -168.5 |
| Rs 1 lakh  | H-TRADE  | main rule, silver                                 |       10 |          -58.0 |   81.0 | -138.9 | -232.6 | -60.3 |   0.2 |      -1389.4 |
| Rs 1 lakh  | H-TRADE  | main rule, 2024                                   |       25 |           73.8 |   76.0 |   -2.1 | -215.1 |  49.9 |   0.5 |       -959.9 |
| Rs 1 lakh  | H-TRADE  | main rule, 2025                                   |        5 |          128.7 |   88.0 |   40.7 |  -45.6 | 126.8 |   0.6 |        -91.2 |
| Rs 1 lakh  | H-TRADE  | costs doubled                                     |       30 |           83.0 |   78.0 |  -73.0 | -210.9 | -24.3 |   0.3 |      -2188.8 |
| Rs 1 lakh  | H-TRADE  | funds costing 10 bps or less                      |       12 |           65.0 |   64.7 |    0.3 | -135.2 |  76.1 |   0.6 |       -328.2 |
| Rs 1 lakh  | H-TRADE  | changes once and does not go back (half the cost) |       30 |           83.0 |   78.0 |   44.0 |  -78.9 |  89.3 |   0.7 |       -596.9 |
| Rs 1 lakh  | H-TRADE  | back after 5 days                                 |       34 |           74.5 |   71.1 |    3.4 |  -90.0 |  64.5 |   0.5 |       -852.0 |
| Rs 1 lakh  | H-TRADE  | back after 10 days                                |       31 |          104.4 |   71.4 |   33.0 |  -88.3 |  86.8 |   0.6 |       -922.9 |
| Rs 1 lakh  | H-SIMPLE | every gap of 2%, both sides                       |       42 |           82.2 |   80.2 |    2.0 |  -95.0 |  47.6 |   0.5 |      -1036.8 |
| Rs 1 lakh  | H-SIMPLE | dear side                                         |       30 |           83.0 |   78.0 |    5.0 | -123.7 |  50.5 |   0.5 |       -852.1 |
| Rs 1 lakh  | H-SIMPLE | cheap side                                        |       12 |           80.3 |   85.9 |   -5.6 | -122.9 |  95.2 |   0.6 |       -900.9 |
| Rs 1 lakh  | H-SELECT | main rule minus every gap                         |       30 |             |     |    3.0 |  -78.5 |  40.9 |    |           |
| Rs 10 lakh | H-TRADE  | main rule                                         |       14 |           76.2 |   78.7 |   -2.5 | -133.1 |  65.9 |   0.6 |       -377.4 |
| Rs 10 lakh | H-TRADE  | main rule, gold                                   |        9 |          152.8 |   78.7 |   74.1 |   45.1 | 242.4 |   0.9 |        -38.3 |
| Rs 10 lakh | H-TRADE  | main rule, silver                                 |        5 |          -61.7 |   78.6 | -140.3 | -225.8 | -43.9 |   0.0 |       -701.7 |
| Rs 10 lakh | H-TRADE  | main rule, 2024                                   |       12 |           64.6 |   81.1 |  -16.5 | -204.6 |  46.3 |   0.6 |       -377.4 |
| Rs 10 lakh | H-TRADE  | main rule, 2025                                   |        2 |          145.8 |   64.3 |   81.6 |  -79.3 | 242.4 |   0.5 |        -79.3 |
| Rs 10 lakh | H-TRADE  | costs doubled                                     |       14 |           76.2 |   78.7 |  -81.1 | -210.7 | -11.0 |   0.4 |      -1173.9 |
| Rs 10 lakh | H-TRADE  | funds costing 10 bps or less                      |        4 |          182.5 |   60.2 |  122.2 |   61.6 | 242.4 |   1.0 |          0.0 |
| Rs 10 lakh | H-TRADE  | changes once and does not go back (half the cost) |       14 |           76.2 |   78.7 |   36.9 |  -93.7 | 105.1 |   0.7 |       -264.3 |
| Rs 10 lakh | H-TRADE  | high cost case                                    |       14 |           76.2 |  138.9 |  -62.7 | -198.9 |  13.1 |   0.4 |       -989.5 |
| Rs 10 lakh | H-TRADE  | back after 5 days                                 |       16 |           92.4 |   75.6 |   16.9 |  -94.2 | 101.1 |   0.6 |       -376.4 |
| Rs 10 lakh | H-TRADE  | back after 10 days                                |       15 |           78.0 |   75.3 |    2.7 | -136.8 |  84.2 |   0.7 |       -581.5 |
| Rs 10 lakh | H-SIMPLE | every gap of 2%, both sides                       |       42 |           92.3 |  114.1 |  -21.8 | -128.4 |  29.0 |   0.5 |      -1426.8 |
| Rs 10 lakh | H-SIMPLE | dear side                                         |       30 |          105.3 |  111.3 |   -6.0 | -148.6 |  64.3 |   0.5 |      -1440.7 |
| Rs 10 lakh | H-SIMPLE | cheap side                                        |       12 |           59.8 |  121.0 |  -61.2 | -176.6 |  37.0 |   0.4 |      -1258.0 |
| Rs 10 lakh | H-SELECT | main rule minus every gap                         |       14 |             |     |   19.3 |  -62.3 |  95.5 |    |           |

On the terms of P16 (1 kg contract, no interest). `exit_exec_lag` 0 = exit as first planned:

| family             | size        |   hold_max |   exit_exec_lag | rule     |   trades |   gross_bps |   cost_bps |   net_bps |    low |   high |   net_2x_bps |
|:-------------------|:------------|-----------:|----------------:|:---------|---------:|------------:|-----------:|----------:|-------:|-------:|-------------:|
| ETF against future | central_10L |          1 |               0 | B-ALWAYS |      306 |         0.8 |       97.0 |     -96.3 | -123.2 |  -67.3 |       -193.3 |
| ETF against future | central_10L |          1 |               0 | B-BIG    |       57 |         2.2 |      103.4 |    -101.3 | -134.1 |  -56.4 |       -204.7 |
| ETF against future | central_10L |          1 |               0 | B-RULE   |      174 |         9.8 |       98.6 |     -88.8 | -111.6 |  -60.1 |       -187.5 |
| ETF against future | central_10L |          1 |               1 | B-ALWAYS |      306 |         0.8 |       97.0 |     -96.3 | -123.2 |  -67.3 |       -193.3 |
| ETF against future | central_10L |          1 |               1 | B-BIG    |       57 |         2.2 |      103.4 |    -101.3 | -134.1 |  -56.4 |       -204.7 |
| ETF against future | central_10L |          1 |               1 | B-RULE   |      174 |         9.8 |       98.6 |     -88.8 | -111.6 |  -60.1 |       -187.5 |
| ETF against future | central_10L |          3 |               0 | B-ALWAYS |      260 |        12.0 |       98.7 |     -86.7 | -105.6 |  -63.8 |       -185.3 |
| ETF against future | central_10L |          3 |               0 | B-BIG    |       44 |        24.9 |      107.9 |     -83.0 | -121.7 |  -58.8 |       -190.9 |
| ETF against future | central_10L |          3 |               0 | B-RULE   |      161 |        13.9 |       98.4 |     -84.5 | -105.9 |  -58.3 |       -182.8 |
| ETF against future | central_10L |          3 |               0 | B-EDGE   |        1 |       153.6 |       43.2 |     110.4 |  110.4 |  110.4 |         67.2 |
| ETF against future | central_10L |          3 |               1 | B-ALWAYS |      269 |         2.2 |       99.2 |     -97.1 | -116.2 |  -74.5 |       -196.3 |
| ETF against future | central_10L |          3 |               1 | B-BIG    |       46 |        39.8 |      109.8 |     -70.0 | -131.7 |  -38.0 |       -179.8 |
| ETF against future | central_10L |          3 |               1 | B-RULE   |      166 |        13.6 |       99.7 |     -86.1 | -110.2 |  -61.0 |       -185.8 |
| ETF against future | central_10L |          3 |               1 | B-EDGE   |        1 |       153.6 |       43.2 |     110.4 |  110.4 |  110.4 |         67.2 |
| ETF against future | central_10L |          5 |               0 | B-ALWAYS |      248 |        26.3 |      100.0 |     -73.7 |  -94.7 |  -51.2 |       -173.7 |
| ETF against future | central_10L |          5 |               0 | B-BIG    |       40 |        63.1 |      109.6 |     -46.5 | -117.2 |   -2.5 |       -156.1 |
| ETF against future | central_10L |          5 |               0 | B-RULE   |      159 |        29.8 |       99.2 |     -69.4 |  -96.8 |  -40.8 |       -168.6 |
| ETF against future | central_10L |          5 |               0 | B-EDGE   |        5 |       113.0 |       61.3 |      51.7 |   -6.2 |   66.1 |         -9.6 |
| ETF against future | central_10L |          5 |               1 | B-ALWAYS |      256 |        15.1 |      100.9 |     -85.8 | -109.3 |  -62.0 |       -186.7 |
| ETF against future | central_10L |          5 |               1 | B-BIG    |       42 |        75.5 |      112.6 |     -37.0 | -137.2 |   12.7 |       -149.6 |
| ETF against future | central_10L |          5 |               1 | B-RULE   |      164 |        28.3 |      100.5 |     -72.2 | -102.3 |  -41.4 |       -172.7 |
| ETF against future | central_10L |          5 |               1 | B-EDGE   |        6 |       264.8 |       78.8 |     186.1 |   -6.2 |  224.5 |        107.3 |
| ETF against future | central_10L |         10 |               0 | B-ALWAYS |      233 |        33.7 |      101.5 |     -67.7 |  -92.6 |  -40.4 |       -169.2 |
| ETF against future | central_10L |         10 |               0 | B-BIG    |       39 |        67.9 |      110.4 |     -42.4 | -114.0 |    1.0 |       -152.8 |
| ETF against future | central_10L |         10 |               0 | B-RULE   |      157 |        33.2 |       99.8 |     -66.6 |  -96.2 |  -35.0 |       -166.4 |
| ETF against future | central_10L |         10 |               0 | B-EDGE   |       15 |        68.7 |       70.8 |      -2.1 |  -69.2 |   24.2 |        -73.0 |
| ETF against future | central_10L |         10 |               1 | B-ALWAYS |      243 |        21.1 |      102.0 |     -80.9 | -104.7 |  -57.0 |       -182.9 |
| ETF against future | central_10L |         10 |               1 | B-BIG    |       41 |        79.4 |      113.4 |     -34.0 | -134.2 |   14.9 |       -147.4 |
| ETF against future | central_10L |         10 |               1 | B-RULE   |      162 |        29.9 |      101.0 |     -71.1 | -103.1 |  -37.6 |       -172.1 |
| ETF against future | central_10L |         10 |               1 | B-EDGE   |       14 |       157.2 |       78.2 |      79.0 |  -51.5 |  133.6 |          0.8 |
| ETF against future | central_10L |         20 |               0 | B-ALWAYS |      221 |        28.2 |      101.8 |     -73.6 |  -97.6 |  -47.8 |       -175.5 |
| ETF against future | central_10L |         20 |               0 | B-BIG    |       39 |        67.9 |      110.4 |     -42.4 | -114.0 |    1.0 |       -152.8 |
| ETF against future | central_10L |         20 |               0 | B-RULE   |      153 |        31.5 |       99.6 |     -68.2 |  -98.4 |  -36.9 |       -167.8 |
| ETF against future | central_10L |         20 |               0 | B-EDGE   |       49 |        32.8 |       68.4 |     -35.6 | -107.5 |    8.0 |       -104.1 |
| ETF against future | central_10L |         20 |               1 | B-ALWAYS |      231 |        22.6 |      102.3 |     -79.7 | -105.2 |  -54.6 |       -182.0 |
| ETF against future | central_10L |         20 |               1 | B-BIG    |       41 |        79.4 |      113.4 |     -34.0 | -134.2 |   14.9 |       -147.4 |
| ETF against future | central_10L |         20 |               1 | B-RULE   |      158 |        29.0 |      100.9 |     -71.9 | -105.0 |  -37.9 |       -172.8 |
| ETF against future | central_10L |         20 |               1 | B-EDGE   |       29 |        84.3 |       76.6 |       7.6 |  -99.6 |   80.5 |        -69.0 |
| ETF against future | small_1L    |          1 |               0 | B-ALWAYS |      306 |         0.8 |       59.3 |     -58.6 |  -84.6 |  -29.3 |       -117.9 |
| ETF against future | small_1L    |          1 |               0 | B-BIG    |       57 |         2.2 |       61.6 |     -59.4 |  -92.0 |  -11.9 |       -121.0 |
| ETF against future | small_1L    |          1 |               0 | B-RULE   |      174 |         9.8 |       60.1 |     -50.3 |  -73.6 |  -21.9 |       -110.4 |
| ETF against future | small_1L    |          1 |               1 | B-ALWAYS |      306 |         0.8 |       59.3 |     -58.6 |  -84.6 |  -29.3 |       -117.9 |
| ETF against future | small_1L    |          1 |               1 | B-BIG    |       57 |         2.2 |       61.6 |     -59.4 |  -92.0 |  -11.9 |       -121.0 |
| ETF against future | small_1L    |          1 |               1 | B-RULE   |      174 |         9.8 |       60.1 |     -50.3 |  -73.6 |  -21.9 |       -110.4 |
| ETF against future | small_1L    |          3 |               0 | B-ALWAYS |      260 |        12.0 |       60.8 |     -48.8 |  -66.8 |  -26.4 |       -109.6 |
| ETF against future | small_1L    |          3 |               0 | B-BIG    |       44 |        24.9 |       64.2 |     -39.3 |  -77.7 |  -12.6 |       -103.5 |
| ETF against future | small_1L    |          3 |               0 | B-RULE   |      161 |        13.9 |       60.8 |     -46.9 |  -69.3 |  -19.6 |       -107.8 |
| ETF against future | small_1L    |          3 |               0 | B-EDGE   |        5 |       107.4 |       48.0 |      59.4 |   59.4 |   59.4 |         11.4 |
| ETF against future | small_1L    |          3 |               1 | B-ALWAYS |      269 |         2.2 |       61.1 |     -58.9 |  -77.0 |  -36.5 |       -120.0 |
| ETF against future | small_1L    |          3 |               1 | B-BIG    |       46 |        39.8 |       65.2 |     -25.4 |  -86.7 |    9.6 |        -90.5 |
| ETF against future | small_1L    |          3 |               1 | B-RULE   |      166 |        13.6 |       61.5 |     -47.9 |  -73.1 |  -21.3 |       -109.5 |
| ETF against future | small_1L    |          3 |               1 | B-EDGE   |        5 |       211.6 |       54.6 |     157.0 |  157.0 |  157.0 |        102.5 |
| ETF against future | small_1L    |          5 |               0 | B-ALWAYS |      248 |        26.3 |       61.7 |     -35.4 |  -56.9 |  -12.7 |        -97.1 |
| ETF against future | small_1L    |          5 |               0 | B-BIG    |       40 |        63.1 |       66.0 |      -2.9 |  -71.9 |   40.9 |        -68.9 |
| ETF against future | small_1L    |          5 |               0 | B-RULE   |      159 |        29.8 |       61.5 |     -31.7 |  -60.9 |   -1.5 |        -93.1 |
| ETF against future | small_1L    |          5 |               0 | B-EDGE   |       12 |       140.8 |       55.0 |      85.7 |    0.5 |  102.8 |         30.7 |
| ETF against future | small_1L    |          5 |               1 | B-ALWAYS |      256 |        15.1 |       62.2 |     -47.1 |  -70.1 |  -23.1 |       -109.3 |
| ETF against future | small_1L    |          5 |               1 | B-BIG    |       42 |        75.5 |       67.9 |       7.6 |  -92.4 |   58.0 |        -60.4 |
| ETF against future | small_1L    |          5 |               1 | B-RULE   |      164 |        28.3 |       62.1 |     -33.8 |  -65.4 |   -0.2 |        -95.9 |
| ETF against future | small_1L    |          5 |               1 | B-EDGE   |       14 |       194.6 |       61.3 |     133.3 |  -23.1 |  197.2 |         72.0 |
| ETF against future | small_1L    |         10 |               0 | B-ALWAYS |      233 |        33.7 |       62.6 |     -28.8 |  -54.4 |   -0.0 |        -91.4 |
| ETF against future | small_1L    |         10 |               0 | B-BIG    |       39 |        67.9 |       66.7 |       1.2 |  -67.5 |   44.5 |        -65.5 |
| ETF against future | small_1L    |         10 |               0 | B-RULE   |      157 |        33.2 |       61.9 |     -28.7 |  -59.7 |    5.5 |        -90.6 |
| ETF against future | small_1L    |         10 |               0 | B-EDGE   |       38 |        32.2 |       56.8 |     -24.6 |  -90.9 |   10.1 |        -81.3 |
| ETF against future | small_1L    |         10 |               1 | B-ALWAYS |      243 |        21.1 |       62.9 |     -41.8 |  -66.3 |  -17.3 |       -104.8 |
| ETF against future | small_1L    |         10 |               1 | B-BIG    |       41 |        79.4 |       68.7 |      10.7 |  -88.7 |   60.1 |        -58.0 |
| ETF against future | small_1L    |         10 |               1 | B-RULE   |      162 |        29.9 |       62.5 |     -32.5 |  -66.3 |    4.5 |        -95.0 |
| ETF against future | small_1L    |         10 |               1 | B-EDGE   |       30 |        72.3 |       60.9 |      11.4 | -103.4 |   92.3 |        -49.5 |
| ETF against future | small_1L    |         20 |               0 | B-ALWAYS |      221 |        28.2 |       62.8 |     -34.6 |  -59.1 |   -8.4 |        -97.5 |
| ETF against future | small_1L    |         20 |               0 | B-BIG    |       39 |        67.9 |       66.7 |       1.2 |  -67.5 |   44.5 |        -65.5 |
| ETF against future | small_1L    |         20 |               0 | B-RULE   |      153 |        31.5 |       61.9 |     -30.4 |  -61.9 |    3.1 |        -92.3 |
| ETF against future | small_1L    |         20 |               0 | B-EDGE   |      108 |        32.1 |       55.6 |     -23.5 |  -70.0 |   15.1 |        -79.2 |
| ETF against future | small_1L    |         20 |               1 | B-ALWAYS |      231 |        22.6 |       63.2 |     -40.6 |  -65.9 |  -14.8 |       -103.8 |
| ETF against future | small_1L    |         20 |               1 | B-BIG    |       41 |        79.4 |       68.7 |      10.7 |  -88.7 |   60.1 |        -58.0 |
| ETF against future | small_1L    |         20 |               1 | B-RULE   |      158 |        29.0 |       62.5 |     -33.5 |  -67.1 |    2.7 |        -96.0 |
| ETF against future | small_1L    |         20 |               1 | B-EDGE   |       74 |        44.8 |       59.7 |     -14.9 |  -82.9 |   34.6 |        -74.5 |
| pair of ETFs       | central_10L |          1 |               0 | B-ALWAYS |     2950 |         2.8 |      169.9 |    -167.0 | -179.4 | -156.0 |       -336.9 |
| pair of ETFs       | central_10L |          1 |               0 | B-BIG    |      223 |        -7.0 |      186.4 |    -193.4 | -219.4 | -161.0 |       -379.9 |
| pair of ETFs       | central_10L |          1 |               0 | B-RULE   |     2228 |         4.6 |      168.2 |    -163.6 | -174.6 | -153.8 |       -331.8 |
| pair of ETFs       | central_10L |          1 |               1 | B-ALWAYS |     2950 |         2.8 |      169.9 |    -167.0 | -179.4 | -156.0 |       -336.9 |
| pair of ETFs       | central_10L |          1 |               1 | B-BIG    |      223 |        -7.0 |      186.4 |    -193.4 | -219.4 | -161.0 |       -379.9 |
| pair of ETFs       | central_10L |          1 |               1 | B-RULE   |     2228 |         4.6 |      168.2 |    -163.6 | -174.6 | -153.8 |       -331.8 |
| pair of ETFs       | central_10L |          3 |               0 | B-ALWAYS |     2047 |        11.6 |      171.1 |    -159.5 | -172.7 | -148.4 |       -330.5 |
| pair of ETFs       | central_10L |          3 |               0 | B-BIG    |      182 |        13.7 |      185.4 |    -171.7 | -186.2 | -153.3 |       -357.1 |
| pair of ETFs       | central_10L |          3 |               0 | B-RULE   |     1628 |        12.0 |      168.5 |    -156.5 | -168.3 | -146.7 |       -325.0 |
| pair of ETFs       | central_10L |          3 |               1 | B-ALWAYS |     2100 |         6.0 |      170.8 |    -164.8 | -178.6 | -152.9 |       -335.5 |
| pair of ETFs       | central_10L |          3 |               1 | B-BIG    |      181 |         5.1 |      185.0 |    -179.8 | -200.2 | -158.8 |       -364.8 |
| pair of ETFs       | central_10L |          3 |               1 | B-RULE   |     1649 |         7.7 |      168.6 |    -160.9 | -172.3 | -150.9 |       -329.5 |
| pair of ETFs       | central_10L |          5 |               0 | B-ALWAYS |     1791 |        13.8 |      173.4 |    -159.6 | -173.1 | -148.8 |       -332.9 |
| pair of ETFs       | central_10L |          5 |               0 | B-BIG    |      167 |        33.6 |      185.5 |    -151.9 | -170.3 | -132.9 |       -337.4 |
| pair of ETFs       | central_10L |          5 |               0 | B-RULE   |     1449 |        14.2 |      169.4 |    -155.2 | -167.3 | -145.4 |       -324.7 |
| pair of ETFs       | central_10L |          5 |               1 | B-ALWAYS |     1845 |         5.1 |      172.0 |    -166.9 | -180.9 | -155.4 |       -338.8 |
| pair of ETFs       | central_10L |          5 |               1 | B-BIG    |      165 |        13.3 |      185.6 |    -172.2 | -192.3 | -150.9 |       -357.8 |
| pair of ETFs       | central_10L |          5 |               1 | B-RULE   |     1485 |         6.9 |      169.2 |    -162.3 | -174.2 | -152.5 |       -331.6 |
| pair of ETFs       | central_10L |         10 |               0 | B-ALWAYS |     1572 |        15.7 |      174.1 |    -158.4 | -171.8 | -146.8 |       -332.6 |
| pair of ETFs       | central_10L |         10 |               0 | B-BIG    |      163 |        28.9 |      185.1 |    -156.2 | -179.9 | -132.3 |       -341.3 |
| pair of ETFs       | central_10L |         10 |               0 | B-RULE   |     1307 |        16.0 |      170.3 |    -154.3 | -166.7 | -143.3 |       -324.7 |
| pair of ETFs       | central_10L |         10 |               1 | B-ALWAYS |     1646 |         6.9 |      172.1 |    -165.1 | -179.9 | -152.9 |       -337.2 |
| pair of ETFs       | central_10L |         10 |               1 | B-BIG    |      159 |        13.2 |      185.4 |    -172.1 | -194.2 | -149.8 |       -357.5 |
| pair of ETFs       | central_10L |         10 |               1 | B-RULE   |     1333 |         9.1 |      169.9 |    -160.8 | -172.9 | -150.5 |       -330.6 |
| pair of ETFs       | central_10L |         20 |               0 | B-ALWAYS |     1444 |        17.1 |      175.4 |    -158.3 | -173.1 | -144.8 |       -333.7 |
| pair of ETFs       | central_10L |         20 |               0 | B-BIG    |      161 |        29.6 |      186.1 |    -156.5 | -181.6 | -131.1 |       -342.7 |
| pair of ETFs       | central_10L |         20 |               0 | B-RULE   |     1203 |        17.7 |      170.9 |    -153.2 | -166.5 | -140.7 |       -324.0 |
| pair of ETFs       | central_10L |         20 |               0 | B-EDGE   |        1 |       231.8 |      132.6 |      99.2 |   99.2 |   99.2 |        -33.5 |
| pair of ETFs       | central_10L |         20 |               1 | B-ALWAYS |     1518 |         7.0 |      172.9 |    -165.9 | -182.0 | -152.4 |       -338.8 |
| pair of ETFs       | central_10L |         20 |               1 | B-BIG    |      157 |        13.6 |      186.4 |    -172.9 | -196.3 | -149.7 |       -359.3 |
| pair of ETFs       | central_10L |         20 |               1 | B-RULE   |     1235 |         9.1 |      170.4 |    -161.2 | -173.9 | -150.2 |       -331.6 |
| pair of ETFs       | central_10L |         20 |               1 | B-EDGE   |        1 |       333.0 |      132.1 |     200.9 |  200.9 |  200.9 |         68.8 |
| pair of ETFs       | small_1L    |          1 |               0 | B-ALWAYS |     2950 |         2.8 |       87.0 |     -84.1 |  -90.2 |  -78.8 |       -171.1 |
| pair of ETFs       | small_1L    |          1 |               0 | B-BIG    |      223 |        -7.0 |       93.7 |    -100.7 | -122.7 |  -75.9 |       -194.3 |
| pair of ETFs       | small_1L    |          1 |               0 | B-RULE   |     2228 |         4.6 |       86.3 |     -81.7 |  -87.5 |  -76.7 |       -167.9 |
| pair of ETFs       | small_1L    |          1 |               1 | B-ALWAYS |     2950 |         2.8 |       87.0 |     -84.1 |  -90.2 |  -78.8 |       -171.1 |
| pair of ETFs       | small_1L    |          1 |               1 | B-BIG    |      223 |        -7.0 |       93.7 |    -100.7 | -122.7 |  -75.9 |       -194.3 |
| pair of ETFs       | small_1L    |          1 |               1 | B-RULE   |     2228 |         4.6 |       86.3 |     -81.7 |  -87.5 |  -76.7 |       -167.9 |
| pair of ETFs       | small_1L    |          3 |               0 | B-ALWAYS |     2047 |        11.6 |       87.5 |     -75.9 |  -82.7 |  -70.5 |       -163.4 |
| pair of ETFs       | small_1L    |          3 |               0 | B-BIG    |      182 |        13.7 |       93.2 |     -79.5 |  -90.6 |  -67.3 |       -172.8 |
| pair of ETFs       | small_1L    |          3 |               0 | B-RULE   |     1628 |        12.0 |       86.4 |     -74.4 |  -81.0 |  -69.2 |       -160.8 |
| pair of ETFs       | small_1L    |          3 |               1 | B-ALWAYS |     2100 |         6.0 |       87.4 |     -81.4 |  -88.8 |  -75.6 |       -168.7 |
| pair of ETFs       | small_1L    |          3 |               1 | B-BIG    |      181 |         5.1 |       93.0 |     -87.9 | -104.9 |  -73.2 |       -180.9 |
| pair of ETFs       | small_1L    |          3 |               1 | B-RULE   |     1649 |         7.7 |       86.4 |     -78.7 |  -85.0 |  -73.8 |       -165.2 |
| pair of ETFs       | small_1L    |          5 |               0 | B-ALWAYS |     1791 |        13.8 |       88.4 |     -74.6 |  -81.8 |  -68.3 |       -163.0 |
| pair of ETFs       | small_1L    |          5 |               0 | B-BIG    |      167 |        33.6 |       93.2 |     -59.6 |  -77.6 |  -40.9 |       -152.8 |
| pair of ETFs       | small_1L    |          5 |               0 | B-RULE   |     1449 |        14.2 |       86.8 |     -72.6 |  -79.5 |  -66.7 |       -159.4 |
| pair of ETFs       | small_1L    |          5 |               1 | B-ALWAYS |     1845 |         5.1 |       87.8 |     -82.7 |  -90.3 |  -76.7 |       -170.6 |
| pair of ETFs       | small_1L    |          5 |               1 | B-BIG    |      165 |        13.3 |       93.2 |     -79.9 |  -96.0 |  -62.9 |       -173.1 |
| pair of ETFs       | small_1L    |          5 |               1 | B-RULE   |     1485 |         6.9 |       86.7 |     -79.8 |  -86.6 |  -74.5 |       -166.5 |
| pair of ETFs       | small_1L    |         10 |               0 | B-ALWAYS |     1572 |        15.7 |       88.7 |     -73.0 |  -80.1 |  -66.1 |       -161.8 |
| pair of ETFs       | small_1L    |         10 |               0 | B-BIG    |      163 |        28.9 |       93.1 |     -64.1 |  -86.3 |  -41.2 |       -157.2 |
| pair of ETFs       | small_1L    |         10 |               0 | B-RULE   |     1307 |        16.0 |       87.2 |     -71.1 |  -78.6 |  -64.1 |       -158.3 |
| pair of ETFs       | small_1L    |         10 |               0 | B-EDGE   |        1 |       231.8 |       70.9 |     160.8 |  160.8 |  160.8 |         89.9 |
| pair of ETFs       | small_1L    |         10 |               1 | B-ALWAYS |     1646 |         6.9 |       87.9 |     -81.0 |  -89.2 |  -74.0 |       -168.9 |
| pair of ETFs       | small_1L    |         10 |               1 | B-BIG    |      159 |        13.2 |       93.2 |     -79.9 |  -97.7 |  -61.8 |       -173.1 |
| pair of ETFs       | small_1L    |         10 |               1 | B-RULE   |     1333 |         9.1 |       87.0 |     -77.9 |  -84.9 |  -72.0 |       -164.8 |
| pair of ETFs       | small_1L    |         10 |               1 | B-EDGE   |        2 |       356.9 |       73.7 |     283.2 |  283.2 |  283.2 |        209.5 |
| pair of ETFs       | small_1L    |         20 |               0 | B-ALWAYS |     1444 |        17.1 |       89.2 |     -72.1 |  -80.1 |  -63.8 |       -161.3 |
| pair of ETFs       | small_1L    |         20 |               0 | B-BIG    |      161 |        29.6 |       93.4 |     -63.8 |  -87.5 |  -38.7 |       -157.3 |
| pair of ETFs       | small_1L    |         20 |               0 | B-RULE   |     1203 |        17.7 |       87.4 |     -69.7 |  -77.7 |  -61.6 |       -157.1 |
| pair of ETFs       | small_1L    |         20 |               0 | B-EDGE   |       41 |        13.8 |       70.7 |     -56.9 |  -67.3 |  -21.7 |       -127.6 |
| pair of ETFs       | small_1L    |         20 |               1 | B-ALWAYS |     1518 |         7.0 |       88.3 |     -81.3 |  -89.9 |  -73.7 |       -169.5 |
| pair of ETFs       | small_1L    |         20 |               1 | B-BIG    |      157 |        13.6 |       93.5 |     -80.0 |  -99.0 |  -60.1 |       -173.5 |
| pair of ETFs       | small_1L    |         20 |               1 | B-RULE   |     1235 |         9.1 |       87.2 |     -78.0 |  -85.4 |  -71.5 |       -165.2 |
| pair of ETFs       | small_1L    |         20 |               1 | B-EDGE   |       28 |       -33.8 |       80.1 |    -113.9 | -140.6 |  -23.5 |       -194.1 |
| futures mispricing | central_10L |          1 |               0 | B-ALWAYS |       58 |        -7.7 |       44.2 |     -51.9 |  -92.6 |   -7.8 |        -96.0 |
| futures mispricing | central_10L |          1 |               0 | B-BIG    |       33 |       -23.5 |       44.8 |     -68.3 | -129.1 |   -2.7 |       -113.1 |
| futures mispricing | central_10L |          1 |               0 | B-RULE   |       41 |       -15.3 |       44.6 |     -59.9 | -104.1 |  -18.8 |       -104.5 |
| futures mispricing | central_10L |          1 |               1 | B-ALWAYS |       58 |        -7.7 |       44.2 |     -51.9 |  -92.6 |   -7.8 |        -96.0 |
| futures mispricing | central_10L |          1 |               1 | B-BIG    |       33 |       -23.5 |       44.8 |     -68.3 | -129.1 |   -2.7 |       -113.1 |
| futures mispricing | central_10L |          1 |               1 | B-RULE   |       41 |       -15.3 |       44.6 |     -59.9 | -104.1 |  -18.8 |       -104.5 |
| futures mispricing | central_10L |          3 |               0 | B-ALWAYS |       51 |        23.9 |       44.5 |     -20.5 |  -75.5 |   43.8 |        -65.0 |
| futures mispricing | central_10L |          3 |               0 | B-BIG    |       30 |        27.7 |       45.1 |     -17.3 | -100.2 |   74.7 |        -62.4 |
| futures mispricing | central_10L |          3 |               0 | B-RULE   |       38 |         5.0 |       45.0 |     -40.0 |  -92.2 |   13.3 |        -85.0 |
| futures mispricing | central_10L |          3 |               0 | B-EDGE   |        2 |        -6.2 |       44.9 |     -51.1 |  -66.0 |  -36.2 |        -96.0 |
| futures mispricing | central_10L |          3 |               1 | B-ALWAYS |       55 |       -12.5 |       44.7 |     -57.2 | -100.8 |    0.8 |       -101.9 |
| futures mispricing | central_10L |          3 |               1 | B-BIG    |       32 |       -21.5 |       45.1 |     -66.6 | -133.8 |   20.7 |       -111.7 |
| futures mispricing | central_10L |          3 |               1 | B-RULE   |       40 |       -31.7 |       45.2 |     -76.9 | -120.6 |  -29.5 |       -122.1 |
| futures mispricing | central_10L |          5 |               0 | B-ALWAYS |       49 |        49.7 |       44.6 |       5.1 |  -56.5 |   67.6 |        -39.4 |
| futures mispricing | central_10L |          5 |               0 | B-BIG    |       29 |        56.5 |       45.1 |      11.4 |  -78.8 |  101.4 |        -33.8 |
| futures mispricing | central_10L |          5 |               0 | B-RULE   |       36 |        39.0 |       45.2 |      -6.2 |  -64.4 |   49.0 |        -51.3 |
| futures mispricing | central_10L |          5 |               0 | B-EDGE   |       15 |       101.7 |       45.9 |      55.9 |  -26.5 |  124.2 |         10.0 |
| futures mispricing | central_10L |          5 |               1 | B-ALWAYS |       52 |         6.3 |       44.9 |     -38.6 |  -84.8 |   22.8 |        -83.5 |
| futures mispricing | central_10L |          5 |               1 | B-BIG    |       31 |        -4.4 |       45.1 |     -49.5 | -118.3 |   39.7 |        -94.7 |
| futures mispricing | central_10L |          5 |               1 | B-RULE   |       38 |       -11.7 |       45.4 |     -57.0 | -101.0 |  -17.8 |       -102.4 |
| futures mispricing | central_10L |         10 |               0 | B-ALWAYS |       49 |        49.7 |       44.6 |       5.1 |  -56.5 |   67.6 |        -39.4 |
| futures mispricing | central_10L |         10 |               0 | B-BIG    |       29 |        56.5 |       45.1 |      11.4 |  -78.8 |  101.4 |        -33.8 |
| futures mispricing | central_10L |         10 |               0 | B-RULE   |       36 |        39.0 |       45.2 |      -6.2 |  -64.4 |   49.0 |        -51.3 |
| futures mispricing | central_10L |         10 |               0 | B-EDGE   |       29 |        71.6 |       44.7 |      26.8 |  -65.5 |  105.3 |        -17.9 |
| futures mispricing | central_10L |         10 |               1 | B-ALWAYS |       52 |         7.4 |       44.9 |     -37.5 |  -83.6 |   22.9 |        -82.4 |
| futures mispricing | central_10L |         10 |               1 | B-BIG    |       31 |        -4.4 |       45.1 |     -49.5 | -118.3 |   39.7 |        -94.7 |
| futures mispricing | central_10L |         10 |               1 | B-RULE   |       38 |       -11.7 |       45.4 |     -57.0 | -101.0 |  -17.8 |       -102.4 |
| futures mispricing | central_10L |         20 |               0 | B-ALWAYS |       48 |        49.1 |       44.5 |       4.5 |  -52.6 |   68.8 |        -40.0 |
| futures mispricing | central_10L |         20 |               0 | B-BIG    |       28 |        55.7 |       45.1 |      10.6 |  -79.1 |  102.3 |        -34.5 |
| futures mispricing | central_10L |         20 |               0 | B-RULE   |       35 |        37.8 |       45.1 |      -7.3 |  -66.0 |   44.1 |        -52.4 |
| futures mispricing | central_10L |         20 |               0 | B-EDGE   |       19 |        66.6 |       45.2 |      21.4 |  -48.5 |   83.9 |        -23.9 |
| futures mispricing | central_10L |         20 |               1 | B-ALWAYS |       51 |         6.0 |       44.9 |     -38.9 |  -84.3 |   21.3 |        -83.8 |
| futures mispricing | central_10L |         20 |               1 | B-BIG    |       30 |        -7.2 |       45.1 |     -52.3 | -123.3 |   38.5 |        -97.5 |
| futures mispricing | central_10L |         20 |               1 | B-RULE   |       37 |       -14.2 |       45.3 |     -59.5 | -103.1 |  -18.3 |       -104.8 |
| futures mispricing | small_1L    |          1 |               0 | B-ALWAYS |       58 |        -7.7 |       42.0 |     -49.7 |  -90.2 |   -5.8 |        -91.7 |
| futures mispricing | small_1L    |          1 |               0 | B-BIG    |       33 |       -23.5 |       41.8 |     -65.3 | -126.1 |    0.2 |       -107.0 |
| futures mispricing | small_1L    |          1 |               0 | B-RULE   |       41 |       -15.3 |       42.4 |     -57.7 | -101.7 |  -17.0 |       -100.1 |
| futures mispricing | small_1L    |          1 |               1 | B-ALWAYS |       58 |        -7.7 |       42.0 |     -49.7 |  -90.2 |   -5.8 |        -91.7 |
| futures mispricing | small_1L    |          1 |               1 | B-BIG    |       33 |       -23.5 |       41.8 |     -65.3 | -126.1 |    0.2 |       -107.0 |
| futures mispricing | small_1L    |          1 |               1 | B-RULE   |       41 |       -15.3 |       42.4 |     -57.7 | -101.7 |  -17.0 |       -100.1 |
| futures mispricing | small_1L    |          3 |               0 | B-ALWAYS |       51 |        23.9 |       42.3 |     -18.3 |  -73.1 |   46.2 |        -60.6 |
| futures mispricing | small_1L    |          3 |               0 | B-BIG    |       30 |        27.7 |       42.1 |     -14.4 |  -97.5 |   77.7 |        -56.5 |
| futures mispricing | small_1L    |          3 |               0 | B-RULE   |       38 |         5.0 |       42.8 |     -37.8 |  -89.9 |   15.9 |        -80.6 |
| futures mispricing | small_1L    |          3 |               0 | B-EDGE   |        2 |        -6.2 |       40.6 |     -46.8 |  -62.1 |  -31.6 |        -87.5 |
| futures mispricing | small_1L    |          3 |               1 | B-ALWAYS |       55 |       -12.5 |       42.5 |     -55.0 |  -98.6 |    2.8 |        -97.5 |
| futures mispricing | small_1L    |          3 |               1 | B-BIG    |       32 |       -21.5 |       42.1 |     -63.6 | -131.1 |   23.8 |       -105.7 |
| futures mispricing | small_1L    |          3 |               1 | B-RULE   |       40 |       -31.7 |       42.9 |     -74.7 | -118.5 |  -27.0 |       -117.6 |
| futures mispricing | small_1L    |          5 |               0 | B-ALWAYS |       49 |        49.7 |       42.4 |       7.3 |  -54.2 |   69.8 |        -35.0 |
| futures mispricing | small_1L    |          5 |               0 | B-BIG    |       29 |        56.5 |       42.2 |      14.3 |  -76.0 |  104.7 |        -27.9 |
| futures mispricing | small_1L    |          5 |               0 | B-RULE   |       36 |        39.0 |       43.0 |      -4.0 |  -62.1 |   51.2 |        -47.0 |
| futures mispricing | small_1L    |          5 |               0 | B-EDGE   |       21 |        87.8 |       42.6 |      45.2 |  -74.1 |  147.9 |          2.6 |
| futures mispricing | small_1L    |          5 |               1 | B-ALWAYS |       52 |         6.3 |       42.7 |     -36.4 |  -82.6 |   25.1 |        -79.1 |
| futures mispricing | small_1L    |          5 |               1 | B-BIG    |       31 |        -4.4 |       42.2 |     -46.6 | -115.4 |   42.5 |        -88.7 |
| futures mispricing | small_1L    |          5 |               1 | B-RULE   |       38 |       -11.7 |       43.1 |     -54.8 |  -98.7 |  -15.7 |        -97.9 |
| futures mispricing | small_1L    |         10 |               0 | B-ALWAYS |       49 |        49.7 |       42.4 |       7.3 |  -54.2 |   69.8 |        -35.0 |
| futures mispricing | small_1L    |         10 |               0 | B-BIG    |       29 |        56.5 |       42.2 |      14.3 |  -76.0 |  104.7 |        -27.9 |
| futures mispricing | small_1L    |         10 |               0 | B-RULE   |       36 |        39.0 |       43.0 |      -4.0 |  -62.1 |   51.2 |        -47.0 |
| futures mispricing | small_1L    |         10 |               0 | B-EDGE   |       31 |        65.5 |       42.2 |      23.3 |  -60.3 |   95.5 |        -18.9 |
| futures mispricing | small_1L    |         10 |               1 | B-ALWAYS |       52 |         7.4 |       42.7 |     -35.3 |  -81.4 |   25.2 |        -78.0 |
| futures mispricing | small_1L    |         10 |               1 | B-BIG    |       31 |        -4.4 |       42.2 |     -46.6 | -115.4 |   42.5 |        -88.7 |
| futures mispricing | small_1L    |         10 |               1 | B-RULE   |       38 |       -11.7 |       43.1 |     -54.8 |  -98.7 |  -15.7 |        -97.9 |
| futures mispricing | small_1L    |         20 |               0 | B-ALWAYS |       48 |        49.1 |       42.4 |       6.7 |  -50.3 |   71.0 |        -35.7 |
| futures mispricing | small_1L    |         20 |               0 | B-BIG    |       28 |        55.7 |       42.2 |      13.5 |  -76.1 |  105.1 |        -28.8 |
| futures mispricing | small_1L    |         20 |               0 | B-RULE   |       35 |        37.8 |       43.0 |      -5.2 |  -63.8 |   46.2 |        -48.2 |
| futures mispricing | small_1L    |         20 |               0 | B-EDGE   |       21 |        58.1 |       42.3 |      15.7 |  -52.0 |   76.9 |        -26.6 |
| futures mispricing | small_1L    |         20 |               1 | B-ALWAYS |       51 |         6.0 |       42.7 |     -36.7 |  -82.2 |   23.3 |        -79.4 |
| futures mispricing | small_1L    |         20 |               1 | B-BIG    |       30 |        -7.2 |       42.2 |     -49.4 | -120.3 |   41.4 |        -91.6 |
| futures mispricing | small_1L    |         20 |               1 | B-RULE   |       37 |       -14.2 |       43.1 |     -57.3 | -100.7 |  -16.3 |       -100.4 |
| buyer waits        | any         |          1 |               0 | B-ALWAYS |      169 |         7.5 |        0.0 |       7.5 |   -7.1 |   33.6 |          7.5 |
| buyer waits        | any         |          1 |               0 | B-BIG    |       41 |        17.4 |        0.0 |      17.4 |    5.1 |   50.6 |         17.4 |
| buyer waits        | any         |          1 |               0 | B-RULE   |       97 |        12.1 |        0.0 |      12.1 |    3.4 |   23.4 |         12.1 |
| buyer waits        | any         |          1 |               0 | B-EDGE   |      169 |         7.5 |        0.0 |       7.5 |   -7.1 |   33.6 |          7.5 |
| buyer waits        | any         |          3 |               0 | B-ALWAYS |      135 |        12.9 |        0.0 |      12.9 |    4.3 |   23.2 |         12.9 |
| buyer waits        | any         |          3 |               0 | B-BIG    |       31 |        64.1 |        0.0 |      64.1 |   28.2 |  114.4 |         64.1 |
| buyer waits        | any         |          3 |               0 | B-RULE   |       88 |        26.0 |        0.0 |      26.0 |    8.3 |   38.6 |         26.0 |
| buyer waits        | any         |          3 |               0 | B-EDGE   |      135 |        12.9 |        0.0 |      12.9 |    4.3 |   23.2 |         12.9 |
| buyer waits        | any         |          5 |               0 | B-ALWAYS |      120 |        29.0 |        0.0 |      29.0 |   11.5 |   42.1 |         29.0 |
| buyer waits        | any         |          5 |               0 | B-BIG    |       27 |       140.3 |        0.0 |     140.3 |   32.7 |  202.9 |        140.3 |
| buyer waits        | any         |          5 |               0 | B-RULE   |       85 |        43.0 |        0.0 |      43.0 |   13.7 |   71.2 |         43.0 |
| buyer waits        | any         |          5 |               0 | B-EDGE   |      120 |        29.0 |        0.0 |      29.0 |   11.5 |   42.1 |         29.0 |
| buyer waits        | any         |         10 |               0 | B-ALWAYS |      103 |        49.1 |        0.0 |      49.1 |   37.1 |   58.5 |         49.1 |
| buyer waits        | any         |         10 |               0 | B-BIG    |       26 |       195.0 |        0.0 |     195.0 |  118.8 |  245.3 |        195.0 |
| buyer waits        | any         |         10 |               0 | B-RULE   |       76 |        57.6 |        0.0 |      57.6 |   23.7 |   84.9 |         57.6 |
| buyer waits        | any         |         10 |               0 | B-EDGE   |      103 |        49.1 |        0.0 |      49.1 |   37.1 |   58.5 |         49.1 |
| buyer waits        | any         |         20 |               0 | B-ALWAYS |       84 |        58.8 |        0.0 |      58.8 |   33.0 |   84.9 |         58.8 |
| buyer waits        | any         |         20 |               0 | B-BIG    |       26 |       200.6 |        0.0 |     200.6 |  128.9 |  241.2 |        200.6 |
| buyer waits        | any         |         20 |               0 | B-RULE   |       67 |        70.3 |        0.0 |      70.3 |   30.2 |  112.1 |         70.3 |
| buyer waits        | any         |         20 |               0 | B-EDGE   |       84 |        58.8 |        0.0 |      58.8 |   33.0 |   84.9 |         58.8 |

## 4. Buyers (reported, not tested)

| case                                                                       |   days_offered |   days |   months |   saves (bps) | range      | helped   |   from 2021 |   Rs per lakh |
|:---------------------------------------------------------------------------|---------------:|-------:|---------:|--------------:|:-----------|:---------|------------:|--------------:|
| cheapest fund instead of GOLDBEES, at least 0 bps cheaper, held 20 days    |            0.9 |    299 |       17 |          -5.6 | -11 to -1  | 35%      |        -5.6 |         -56.2 |
| cheapest fund instead of GOLDBEES, at least 100 bps cheaper, held 20 days  |            0.1 |     37 |       10 |          -0.1 | -10 to 14  | 41%      |        -0.1 |          -0.7 |
| cheapest fund instead of GOLDBEES, at least 0 bps cheaper, held 60 days    |            0.8 |    260 |       15 |           3.0 | -5 to 10   | 52%      |         3.0 |          30.1 |
| cheapest fund instead of GOLDBEES, at least 100 bps cheaper, held 60 days  |            0.1 |     29 |        8 |          10.1 | -5 to 25   | 62%      |        10.1 |         101.5 |
| cheapest fund instead of GOLDBEES, at least 0 bps cheaper, held 250 days   |            0.8 |     98 |        6 |          32.8 | 22 to 42   | 84%      |        32.8 |         327.5 |
| cheapest fund instead of GOLDBEES, at least 100 bps cheaper, held 250 days |            0.1 |     12 |        3 |          53.4 | -23 to 64  | 92%      |        53.4 |         534.0 |
| wait 5 days when 100 bps dear                                              |             |    162 |       12 |          97.4 | 17 to 160  | 78%      |        97.4 |         974.1 |
| wait 20 days when 100 bps dear                                             |             |    162 |       12 |         112.6 | 19 to 180  | 87%      |       112.6 |        1125.7 |
| wait 5 days when 200 bps dear                                              |             |     46 |        5 |         204.8 | 33 to 233  | 89%      |       204.8 |        2047.9 |
| wait 20 days when 200 bps dear                                             |             |     46 |        5 |         220.8 | 35 to 251  | 98%      |       220.8 |        2207.7 |
| wait 5 days when 300 bps dear                                              |             |     24 |        1 |         254.1 | 254 to 254 | 100%     |       254.1 |        2541.2 |
| wait 20 days when 300 bps dear                                             |             |     24 |        1 |         261.9 | 262 to 262 | 100%     |       261.9 |        2618.9 |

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

| funds           | part                               |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-----------------------------------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all                                |    430 |      400 | 93.0%      | 83.4%              |          0.585 |        0.506 |         0.952 |       0.942 |
| commodity funds | fund group IN_GOLD                 |    300 |      277 | 92.3%      | 82.0%              |          0.475 |        0.402 |         0.928 |       0.919 |
| commodity funds | fund group IN_SILVER               |    130 |      123 | 94.6%      | 86.7%              |          0.861 |        0.796 |         0.991 |       0.986 |
| commodity funds | ETF dear                           |    252 |      231 | 91.7%      | 82.0%              |          0.505 |        0.425 |         0.935 |       0.919 |
| commodity funds | ETF cheap                          |    178 |      169 | 94.9%      | 85.3%              |          0.674 |        0.623 |         0.967 |       0.967 |
| commodity funds | year 2024                          |    292 |      266 | 91.1%      | 79.9%              |          0.518 |        0.454 |         0.930 |       0.914 |
| commodity funds | year 2025                          |    138 |      134 | 97.1%      | 90.8%              |          0.493 |        0.519 |         0.971 |       0.976 |
| commodity funds | trades below Rs 10 lakh a day      |     49 |       45 | 91.8%      | 83.9%              |          0.461 |        0.469 |         0.931 |       0.933 |
| commodity funds | trades Rs 10 lakh to 1 crore a day |    163 |      158 | 96.9%      | 82.9%              |          0.687 |        0.526 |         0.987 |       0.972 |
| commodity funds | trades Rs 1 crore or more a day    |    218 |      197 | 90.4%      | 83.6%              |          0.594 |        0.508 |         0.932 |       0.923 |
| other funds     | all                                |    452 |      318 | 70.4%      | 75.9%              |          0.926 |        0.918 |         0.966 |       0.960 |
| other funds     | fund group IN_CTRL                 |     69 |       68 | 98.6%      | 92.5%              |          0.809 |        0.669 |         0.997 |       0.993 |
| other funds     | fund group IN_DEBT                 |    201 |      198 | 98.5%      | 93.5%              |          0.837 |        0.343 |         0.997 |       0.983 |
| other funds     | fund group IN_INTL                 |    182 |       52 | 28.6%      | 50.2%              |          0.733 |        0.606 |         0.541 |       0.403 |
| other funds     | ETF dear                           |    309 |      187 | 60.5%      | 70.1%              |          0.902 |        0.893 |         0.935 |       0.937 |
| other funds     | ETF cheap                          |    143 |      131 | 91.6%      | 88.4%              |          0.976 |        0.858 |         0.998 |       0.975 |
| other funds     | year 2024                          |    376 |      251 | 66.8%      | 74.7%              |          0.920 |        0.912 |         0.958 |       0.952 |
| other funds     | year 2025                          |     76 |       67 | 88.2%      | 82.1%              |          0.970 |        0.886 |         0.996 |       0.973 |
| other funds     | trades below Rs 10 lakh a day      |    113 |      113 | 100.0%     | 94.4%              |             |           |            |          |
| other funds     | trades Rs 10 lakh to 1 crore a day |    103 |       78 | 75.7%      | 82.1%              |          0.867 |        0.882 |         0.953 |       0.956 |
| other funds     | trades Rs 1 crore or more a day    |    236 |      127 | 53.8%      | 64.3%              |          0.906 |        0.875 |         0.918 |       0.909 |

**gap closes by half, 3 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |    430 |      350 | 81.4%      | 74.4%              |          0.638 |        0.573 |         0.889 |       0.858 |
| other funds     | all    |    458 |      282 | 61.6%      | 66.4%              |          0.899 |        0.879 |         0.922 |       0.906 |

**gap closes by half, 1 day**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |    429 |      222 | 51.7%      | 48.4%              |          0.692 |        0.653 |         0.706 |       0.655 |
| other funds     | all    |    456 |      190 | 41.7%      | 42.1%              |          0.842 |        0.742 |         0.732 |       0.632 |

**lasting breakdown starts, 5 days**

| funds     | part                                  |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------|:--------------------------------------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| all funds | all                                   |  14424 |      123 | 0.9%       | 1.2%               |          0.832 |        0.657 |         0.044 |       0.016 |
| all funds | fund group IN_CTRL                    |   1998 |        0 | 0.0%       | 0.3%               |             |           |            |          |
| all funds | fund group IN_DEBT                    |   3122 |        0 | 0.0%       | 0.6%               |             |           |            |          |
| all funds | fund group IN_GOLD                    |   4896 |       33 | 0.7%       | 1.3%               |          0.721 |        0.647 |         0.032 |       0.030 |
| all funds | fund group IN_INTL                    |   1043 |       85 | 8.1%       | 3.1%               |          0.673 |        0.624 |         0.136 |       0.128 |
| all funds | fund group IN_SILVER                  |   3365 |        5 | 0.1%       | 1.4%               |          0.853 |        0.884 |         0.008 |       0.007 |
| all funds | ETF dear                              |   7270 |       68 | 0.9%       | 1.2%               |          0.793 |        0.599 |         0.029 |       0.011 |
| all funds | ETF cheap                             |   7154 |       55 | 0.8%       | 1.1%               |          0.881 |        0.738 |         0.096 |       0.030 |
| all funds | year 2024                             |   9145 |      118 | 1.3%       | 1.3%               |          0.825 |        0.682 |         0.062 |       0.026 |
| all funds | year 2025                             |   5279 |        5 | 0.1%       | 1.0%               |          0.758 |        0.699 |         0.003 |       0.002 |
| all funds | trades below Rs 10 lakh a day         |   2017 |        5 | 0.2%       | 1.3%               |          0.865 |        0.801 |         0.015 |       0.007 |
| all funds | trades Rs 10 lakh to 1 crore a day    |   4897 |       38 | 0.8%       | 1.1%               |          0.863 |        0.647 |         0.053 |       0.023 |
| all funds | trades Rs 1 crore or more a day       |   7510 |       80 | 1.1%       | 1.2%               |          0.821 |        0.651 |         0.053 |       0.019 |
| all funds | without incidents with suspect timing |  14420 |      119 | 0.8%       | 1.2%               |          0.840 |        0.668 |         0.044 |       0.016 |

**lasting breakdown starts, 3 days**

| funds     | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| all funds | all    |  15164 |       74 | 0.5%       | 0.7%               |          0.838 |        0.734 |         0.029 |       0.011 |

**lasting breakdown starts, 1 day**

| funds     | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| all funds | all    |  15938 |       25 | 0.2%       | 0.2%               |          0.833 |        0.730 |         0.009 |       0.005 |

**gap closes by half, without the clock effect, 5 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |    366 |      349 | 95.4%      | 83.0%              |          0.560 |        0.490 |         0.964 |       0.957 |

**gap closes by half, without the clock effect, 3 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |    360 |      295 | 81.9%      | 72.8%              |          0.607 |        0.548 |         0.859 |       0.853 |

**gap closes by half, without the clock effect, 1 day**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B2 |   PR-AUC card |   PR-AUC B2 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| commodity funds | all    |    352 |      166 | 47.2%      | 45.1%              |          0.640 |        0.567 |         0.611 |       0.552 |

**Indian premium over import cost closes, 5 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| gold and silver | all    |     54 |       19 | 35.2%      | 40.5%              |          0.777 |        0.774 |         0.539 |       0.634 |

**Indian premium over import cost closes, 3 days**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| gold and silver | all    |     54 |        9 | 16.7%      | 23.1%              |          0.709 |        0.644 |         0.275 |       0.262 |

**Indian premium over import cost closes, 1 day**

| funds           | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:----------------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| gold and silver | all    |     54 |        1 | 1.9%       | 5.1%               |          0.660 |        1.000 |         0.053 |       1.000 |

**futures mispricing closes, 5 days**

| funds   | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:--------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| MCX     | all    |     45 |       45 | 100.0%     | 98.8%              |             |           |            |          |

**futures mispricing closes, 3 days**

| funds   | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:--------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| MCX     | all    |     44 |       41 | 93.2%      | 94.9%              |          0.667 |        0.577 |         0.965 |       0.952 |

**futures mispricing closes, 1 day**

| funds   | part   |   rows |   events | happened   | average forecast   |   ROC-AUC card |   ROC-AUC B3 |   PR-AUC card |   PR-AUC B3 |
|:--------|:-------|-------:|---------:|:-----------|:-------------------|---------------:|-------------:|--------------:|------------:|
| MCX     | all    |     39 |       28 | 71.8%      | 72.2%              |          0.575 |        0.614 |         0.752 |       0.849 |

**When the card said ..., how often did the gap close?**

| pool            |   horizon | part        |   rows |   forecast |   happened |
|:----------------|----------:|:------------|-------:|-----------:|-----------:|
| commodity funds |         1 | below 30%   |    111 |       0.19 |       0.32 |
| commodity funds |         1 | 30 to 50%   |    109 |       0.40 |       0.41 |
| commodity funds |         1 | 50 to 70%   |    106 |       0.62 |       0.60 |
| commodity funds |         1 | 70% or more |    103 |       0.76 |       0.75 |
| commodity funds |         3 | below 30%   |      3 |       0.27 |       1.00 |
| commodity funds |         3 | 30 to 50%   |     56 |       0.41 |       0.82 |
| commodity funds |         3 | 50 to 70%   |     88 |       0.61 |       0.66 |
| commodity funds |         3 | 70% or more |    283 |       0.86 |       0.86 |
| commodity funds |         5 | 30 to 50%   |     13 |       0.47 |       1.00 |
| commodity funds |         5 | 50 to 70%   |     65 |       0.61 |       0.91 |
| commodity funds |         5 | 70% or more |    352 |       0.89 |       0.93 |
| other funds     |         1 | below 30%   |    185 |       0.10 |       0.10 |
| other funds     |         1 | 30 to 50%   |     60 |       0.41 |       0.38 |
| other funds     |         1 | 50 to 70%   |     91 |       0.61 |       0.66 |
| other funds     |         1 | 70% or more |    120 |       0.78 |       0.74 |
| other funds     |         3 | below 30%   |     98 |       0.16 |       0.08 |
| other funds     |         3 | 30 to 50%   |     41 |       0.40 |       0.17 |
| other funds     |         3 | 50 to 70%   |     42 |       0.62 |       0.60 |
| other funds     |         3 | 70% or more |    277 |       0.89 |       0.87 |
| other funds     |         5 | below 30%   |     47 |       0.18 |       0.11 |
| other funds     |         5 | 30 to 50%   |     51 |       0.39 |       0.24 |
| other funds     |         5 | 50 to 70%   |     37 |       0.59 |       0.27 |
| other funds     |         5 | 70% or more |    317 |       0.92 |       0.92 |

**Warnings at the frozen levels**

| market   |   horizon | method   | level   |   threshold |   breakdowns |   warned |   share_warned |    lo |    hi |   days_ahead |   alert_days |   alert_days_per_quarter |   false_alert_chains_per_period |   followed |   all_days |   alert_days_per_month |
|:---------|----------:|:---------|:--------|------------:|-------------:|---------:|---------------:|------:|------:|-------------:|-------------:|-------------------------:|--------------------------------:|-----------:|-----------:|-----------------------:|
| IN       |         1 | final    | HIGH    |       0.032 |           25 |        0 |          0.000 | 0.000 | 0.000 |           |           87 |                    0.275 |                           0.174 |      0.000 |      0.002 |                     |
| IN       |         1 | final    | WATCH   |       0.011 |           25 |        9 |          0.360 | 0.125 | 0.579 |        1.000 |          639 |                       |                           0.289 |      0.014 |      0.002 |                  0.693 |
| IN       |         3 | final    | HIGH    |       0.089 |           26 |        3 |          0.115 | 0.000 | 0.185 |        3.000 |          103 |                    0.326 |                           0.187 |      0.058 |      0.005 |                     |
| IN       |         3 | final    | WATCH   |       0.033 |           26 |       12 |          0.462 | 0.267 | 0.714 |        3.000 |          663 |                       |                           0.294 |      0.041 |      0.005 |                  0.723 |
| IN       |         5 | final    | HIGH    |       0.147 |           26 |        4 |          0.154 | 0.000 | 0.243 |        3.000 |          101 |                    0.320 |                           0.180 |      0.069 |      0.009 |                     |
| IN       |         5 | final    | WATCH   |       0.056 |           26 |       13 |          0.500 | 0.333 | 0.750 |        4.000 |          672 |                       |                           0.291 |      0.061 |      0.009 |                  0.737 |
| IN       |         5 | B3       | HIGH    |       0.076 |           26 |        5 |          0.192 | 0.000 | 0.314 |        4.000 |          329 |                    1.041 |                           0.462 |      0.030 |      0.009 |                     |
| IN       |         5 | B3       | WATCH   |       0.040 |           26 |        5 |          0.192 | 0.000 | 0.314 |        4.000 |          989 |                       |                           0.398 |      0.016 |      0.009 |                  1.084 |

**Other measures of the card**

| market   | target   | pool   |   horizon |   rows | simple   |   brier_skill |   brier |   log_loss |   ece |   cal_slope |   log_loss_simple |
|:---------|:---------|:-------|----------:|-------:|:---------|--------------:|--------:|-----------:|------:|------------:|------------------:|
| IN       | rev      | core   |         1 |    429 | B3       |         0.188 |   0.226 |      0.654 | 0.072 |       0.666 |             0.775 |
| IN       | rev      | core   |         3 |    430 | B2       |         0.309 |   0.170 |      0.508 | 0.083 |       0.415 |             0.687 |
| IN       | rev      | core   |         5 |    430 | B2       |         0.479 |   0.090 |      0.317 | 0.101 |       0.242 |             0.516 |
| IN       | rev      | other  |         1 |    456 | B3       |         0.355 |   0.156 |      0.468 | 0.058 |       1.026 |             0.674 |
| IN       | rev      | other  |         3 |    458 | B2       |         0.254 |   0.120 |      0.390 | 0.067 |       1.207 |             0.492 |
| IN       | rev      | other  |         5 |    452 | B2       |         0.260 |   0.105 |      0.333 | 0.068 |       1.303 |             0.423 |
| IN       | y        | all    |         1 |  15938 | B1       |         0.004 |   0.002 |      0.011 | 0.001 |       0.804 |             0.011 |
| IN       | y        | all    |         3 |  15164 | B1       |         0.012 |   0.005 |      0.027 | 0.002 |       0.828 |             0.031 |
| IN       | y        | all    |         5 |  14424 | B3       |         0.042 |   0.009 |      0.043 | 0.004 |       0.795 |             0.052 |
| IN       | lp_rev   | metals |         1 |     54 | B0       |        -0.028 |   0.019 |      0.101 | 0.056 |       1.511 |             0.100 |
| IN       | lp_rev   | metals |         3 |     54 | B-RULE   |         0.078 |   0.132 |      0.419 | 0.187 |       1.358 |             0.463 |
| IN       | lp_rev   | metals |         5 |     54 | B0       |         0.080 |   0.187 |      0.557 | 0.216 |       1.581 |             0.598 |
| IN       | bas_rev  | mcx    |         1 |     39 | B0       |         0.059 |   0.200 |      0.593 | 0.135 |       0.548 |             0.623 |
| IN       | bas_rev  | mcx    |         3 |     44 | B-RULE   |        -0.074 |   0.063 |      0.240 | 0.076 |       1.261 |             0.219 |
| IN       | bas_rev  | mcx    |         5 |     45 | B-RULE   |         0.149 |   0.000 |      0.012 | 0.012 |          |             0.014 |

**Change of the gap (H-DPREM and beside it)**: `diff` = how much smaller the error is than that of the simple method

| market   | pool   |   horizon | slice                |   rows |   value |   reference |   diff |     lo |     hi |   inside_range |
|:---------|:-------|----------:|:---------------------|-------:|--------:|------------:|-------:|-------:|-------:|---------------:|
| IN       | core   |         1 | all                  |    429 |  21.424 |      26.797 |  0.201 |  0.105 |  0.386 |          0.741 |
| IN       | core   |         1 | fund group IN_GOLD   |    300 |  22.946 |      26.409 |  0.131 |  0.050 |  0.338 |          0.727 |
| IN       | core   |         1 | fund group IN_SILVER |    129 |  17.883 |      27.699 |  0.354 |  0.228 |  0.474 |          0.775 |
| IN       | core   |         1 | year 2024            |    291 |  25.595 |      29.819 |  0.142 |  0.062 |  0.375 |          0.698 |
| IN       | core   |         1 | year 2025            |    138 |  12.627 |      20.425 |  0.382 |  0.330 |  0.442 |          0.833 |
| IN       | core   |         3 | all                  |    428 |  23.241 |      29.028 |  0.199 |  0.130 |  0.343 |          0.764 |
| IN       | core   |         3 | fund group IN_GOLD   |    299 |  25.841 |      30.668 |  0.157 |  0.104 |  0.318 |          0.712 |
| IN       | core   |         3 | fund group IN_SILVER |    129 |  17.215 |      25.227 |  0.318 |  0.228 |  0.406 |          0.884 |
| IN       | core   |         3 | year 2024            |    289 |  28.807 |      34.560 |  0.166 |  0.109 |  0.345 |          0.737 |
| IN       | core   |         3 | year 2025            |    139 |  11.668 |      17.526 |  0.334 |  0.308 |  0.365 |          0.820 |
| IN       | core   |         5 | all                  |    427 |  23.362 |      31.577 |  0.260 |  0.212 |  0.375 |          0.763 |
| IN       | core   |         5 | fund group IN_GOLD   |    297 |  25.140 |      32.548 |  0.228 |  0.193 |  0.358 |          0.758 |
| IN       | core   |         5 | fund group IN_SILVER |    130 |  19.302 |      29.358 |  0.343 |  0.270 |  0.427 |          0.777 |
| IN       | core   |         5 | year 2024            |    289 |  28.349 |      36.929 |  0.232 |  0.196 |  0.373 |          0.744 |
| IN       | core   |         5 | year 2025            |    138 |  12.919 |      20.368 |  0.366 |  0.306 |  0.429 |          0.804 |
| IN       | other  |         1 | all                  |    456 |  38.692 |      48.223 |  0.198 |  0.089 |  0.296 |          0.783 |
| IN       | other  |         1 | fund group IN_CTRL   |     69 |   9.352 |      11.196 |  0.165 | -0.036 |  0.264 |          0.855 |
| IN       | other  |         1 | fund group IN_DEBT   |    188 |  10.901 |      12.064 |  0.096 |  0.047 |  0.149 |          0.745 |
| IN       | other  |         1 | fund group IN_INTL   |    199 |  75.121 |      95.221 |  0.211 |  0.083 |  0.317 |          0.794 |
| IN       | other  |         1 | year 2024            |    383 |  41.695 |      51.775 |  0.195 |  0.076 |  0.299 |          0.775 |
| IN       | other  |         1 | year 2025            |     73 |  22.936 |      29.585 |  0.225 |  0.084 |  0.275 |          0.822 |
| IN       | other  |         3 | all                  |    464 |  60.601 |      64.719 |  0.064 | -0.065 |  0.189 |          0.780 |
| IN       | other  |         3 | fund group IN_CTRL   |     70 |  16.788 |      16.090 | -0.043 | -0.324 |  0.006 |          0.814 |
| IN       | other  |         3 | fund group IN_DEBT   |    193 |  12.365 |      12.135 | -0.019 | -0.047 |  0.017 |          0.813 |
| IN       | other  |         3 | fund group IN_INTL   |    201 | 122.176 |     132.145 |  0.075 | -0.070 |  0.212 |          0.736 |
| IN       | other  |         3 | year 2024            |    385 |  65.299 |      69.439 |  0.060 | -0.088 |  0.194 |          0.774 |
| IN       | other  |         3 | year 2025            |     79 |  37.708 |      41.714 |  0.096 | -0.051 |  0.142 |          0.810 |
| IN       | other  |         5 | all                  |    464 |  70.034 |      73.847 |  0.052 | -0.099 |  0.196 |          0.754 |
| IN       | other  |         5 | fund group IN_CTRL   |     69 |   9.093 |       8.260 | -0.101 | -0.242 | -0.010 |          0.812 |
| IN       | other  |         5 | fund group IN_DEBT   |    192 |  11.252 |      10.730 | -0.049 | -0.093 |  0.005 |          0.792 |
| IN       | other  |         5 | fund group IN_INTL   |    203 | 146.344 |     155.838 |  0.061 | -0.105 |  0.214 |          0.700 |
| IN       | other  |         5 | year 2024            |    384 |  78.400 |      82.252 |  0.047 | -0.121 |  0.192 |          0.740 |
| IN       | other  |         5 | year 2025            |     80 |  29.873 |      33.507 |  0.108 | -0.067 |  0.139 |          0.825 |

**Breakdown, or new units stopped**

| market   |   horizon |   rows |   events |   value |   reference |   diff |     lo |     hi |   lo_983 |   hi_983 |
|:---------|----------:|-------:|---------:|--------:|------------:|-------:|-------:|-------:|---------:|---------:|
| IN       |         1 |  15938 |       28 |  0.0099 |      0.0046 | 0.0054 | 0.0011 | 0.0135 |   0.0007 |   0.0163 |
| IN       |         3 |  15164 |       81 |  0.0285 |      0.0112 | 0.0172 | 0.0056 | 0.0366 |   0.0039 |   0.0425 |
| IN       |         5 |  14424 |      134 |  0.0424 |      0.0152 | 0.0272 | 0.0087 | 0.0560 |   0.0064 |   0.0618 |

**27 versions of the breakdown label (5 days, refitted)**

| market   | version           |   breakdown_days |   rows |   events |   value |   reference |   diff |      lo |     hi |   roc_auc |   roc_auc_simple |
|:---------|:------------------|-----------------:|-------:|---------:|--------:|------------:|-------:|--------:|-------:|----------:|-----------------:|
| IN       | floor100_k2.5_pm2 |              296 |  14293 |      296 |  0.0620 |      0.0333 | 0.0287 |  0.0017 | 0.0788 |    0.7791 |           0.6144 |
| IN       | floor100_k2.5_pm3 |              205 |  14110 |      205 |  0.0415 |      0.0209 | 0.0206 |  0.0087 | 0.0482 |    0.7874 |           0.6085 |
| IN       | floor100_k2.5_pm5 |              148 |  13554 |      148 |  0.0347 |      0.0161 | 0.0187 |  0.0079 | 0.0389 |    0.7932 |           0.6118 |
| IN       | floor100_k3_pm2   |              212 |  14599 |      212 |  0.0424 |      0.0298 | 0.0125 | -0.0115 | 0.0433 |    0.7841 |           0.6406 |
| IN       | floor100_k3_pm3   |              166 |  14328 |      166 |  0.0339 |      0.0174 | 0.0165 |  0.0061 | 0.0361 |    0.7694 |           0.6163 |
| IN       | floor100_k3_pm5   |              124 |  13692 |      124 |  0.0311 |      0.0130 | 0.0180 |  0.0040 | 0.0510 |    0.7739 |           0.6033 |
| IN       | floor100_k4_pm2   |              154 |  14830 |      154 |  0.0403 |      0.0279 | 0.0123 | -0.0152 | 0.0577 |    0.8186 |           0.6931 |
| IN       | floor100_k4_pm3   |              124 |  14500 |      124 |  0.0443 |      0.0194 | 0.0249 |  0.0105 | 0.0583 |    0.8378 |           0.7164 |
| IN       | floor100_k4_pm5   |               81 |  13871 |       81 |  0.0462 |      0.0160 | 0.0302 |  0.0072 | 0.0834 |    0.8520 |           0.7288 |
| IN       | floor200_k2.5_pm2 |              167 |  14543 |      167 |  0.0686 |      0.0197 | 0.0490 |  0.0182 | 0.1033 |    0.8130 |           0.6250 |
| IN       | floor200_k2.5_pm3 |              129 |  14274 |      129 |  0.0525 |      0.0177 | 0.0348 |  0.0149 | 0.0594 |    0.8405 |           0.6467 |
| IN       | floor200_k2.5_pm5 |              102 |  13663 |      102 |  0.0586 |      0.0162 | 0.0425 |  0.0155 | 0.0829 |    0.8665 |           0.6833 |
| IN       | floor200_k3_pm2   |              144 |  14740 |      144 |  0.0487 |      0.0195 | 0.0292 |  0.0101 | 0.0570 |    0.8413 |           0.6821 |
| IN       | floor200_k3_pm3   |              123 |  14424 |      123 |  0.0437 |      0.0155 | 0.0282 |  0.0086 | 0.0579 |    0.8316 |           0.6570 |
| IN       | floor200_k3_pm5   |               86 |  13781 |       86 |  0.0486 |      0.0133 | 0.0353 |  0.0076 | 0.0816 |    0.8800 |           0.6787 |
| IN       | floor200_k4_pm2   |              116 |  14912 |      116 |  0.0571 |      0.0197 | 0.0374 |  0.0163 | 0.0719 |    0.8732 |           0.7294 |
| IN       | floor200_k4_pm3   |               96 |  14560 |       96 |  0.0497 |      0.0155 | 0.0342 |  0.0158 | 0.0670 |    0.8812 |           0.7275 |
| IN       | floor200_k4_pm5   |               67 |  13903 |       67 |  0.0563 |      0.0147 | 0.0416 |  0.0133 | 0.0933 |    0.9303 |           0.7351 |
| IN       | floor300_k2.5_pm2 |              135 |  14687 |      135 |  0.0786 |      0.0214 | 0.0572 |  0.0200 | 0.0911 |    0.8628 |           0.7164 |
| IN       | floor300_k2.5_pm3 |              108 |  14377 |      108 |  0.0578 |      0.0157 | 0.0421 |  0.0187 | 0.0734 |    0.8674 |           0.7169 |
| IN       | floor300_k2.5_pm5 |               88 |  13748 |       88 |  0.0457 |      0.0127 | 0.0330 |  0.0101 | 0.0595 |    0.8678 |           0.7018 |
| IN       | floor300_k3_pm2   |              126 |  14781 |      126 |  0.0567 |      0.0176 | 0.0392 |  0.0112 | 0.0750 |    0.8658 |           0.6916 |
| IN       | floor300_k3_pm3   |              103 |  14463 |      103 |  0.0489 |      0.0131 | 0.0358 |  0.0113 | 0.0688 |    0.8491 |           0.6751 |
| IN       | floor300_k3_pm5   |               76 |  13801 |       76 |  0.0454 |      0.0097 | 0.0357 |  0.0097 | 0.0660 |    0.8892 |           0.6784 |
| IN       | floor300_k4_pm2   |              106 |  14936 |      106 |  0.0722 |      0.0191 | 0.0531 |  0.0221 | 0.0911 |    0.8867 |           0.7581 |
| IN       | floor300_k4_pm3   |               81 |  14590 |       81 |  0.0552 |      0.0137 | 0.0414 |  0.0200 | 0.0831 |    0.9130 |           0.7621 |
| IN       | floor300_k4_pm5   |               57 |  13923 |       57 |  0.0597 |      0.0107 | 0.0490 |  0.0193 | 0.1122 |    0.9415 |           0.7435 |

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
| INC-IN-2024-INTL         | Overseas-ETF inflow stop from 1 Apr 2024                 | IN       | CRE     | CRE   | NONE     | LIQ           | CRE                  |    6.00 |  30.00 | before   |

| window   | rule                |   incidents |   agree |   share |   always the most common |   chance of this by luck |
|:---------|:--------------------|------------:|--------:|--------:|-------------------------:|-------------------------:|
| start    | tag                 |           8 |       3 |    0.38 |                     0.25 |                     0.32 |
| start    | points_rule         |           8 |       0 |    0.00 |                     0.25 |                     1.00 |
| start    | largest_swing_rule  |           8 |       3 |    0.38 |                     0.25 |                     0.32 |
| start    | tag or second cause |           8 |       4 |    0.50 |                       |                       |
| before   | tag                 |           8 |       2 |    0.25 |                     0.25 |                     0.63 |
| before   | points_rule         |           8 |       0 |    0.00 |                     0.25 |                     1.00 |
| before   | largest_swing_rule  |           8 |       1 |    0.12 |                     0.25 |                     0.90 |
| before   | tag or second cause |           8 |       3 |    0.38 |                       |                       |
