# Baselines on the development years (P16)

*Model estimate for internal research. Not investment advice.* Run `20261222-165043_baselines_dev_v2`. US test years 2010 to 2019, Indian test years 2014 to 2023. Each year is predicted from earlier years of the same market only. Ranges are 95% intervals that resample whole months. No held-out row was read. These are the simple methods the models of P17 have to beat. Every target, horizon and measure: `baselines_dev_v2_all.md`.

## 1. The simple methods

| Name | What it does |
|---|---|
| B0 | Always says the average of past years |
| B1 | Looks only at how big today's gap is ("alert when the gap is already big") |
| B2 | Table of past results by size of the gap and by how many of the last 5 days were unusual |
| B3 | Small statistical model on 10 signals (4 for metals and futures) |
| B-RULE | Points for four signals, fixed before results were seen (`config/b_rule_annex.md`) |
| B-PERS, B-AR | For changes in bps: no change; or a fixed share of the gap closes |
| B-ALWAYS, B-BIG | Trade every unusual gap; trade gaps of 200 bps or more |
| B-EDGE | Expects a gain from the size of the gap, fitted on past trades; trades if it exceeds the known cost |

## 2. Trades, held up to 20 days

Basis points per trade, one trade at a time per fund, entry a day later, exit one close after half the gap has closed. `low` and `high` belong to `after costs`. US costs are the lowest plausible ones.

| market   | trade              | order       |   held up to | rule     |   trades |   months |   before costs |   costs |   after costs |    low |   high | won   |   costs doubled |
|:---------|:-------------------|:------------|-------------:|:---------|---------:|---------:|---------------:|--------:|--------------:|-------:|-------:|:------|----------------:|
| IN       | ETF against future | Rs 10 lakh  |           20 | B-ALWAYS |      245 |       65 |           77.4 |   121.2 |         -43.8 |  -71.1 |  -18.6 | 36%   |          -165.0 |
| IN       | ETF against future | Rs 10 lakh  |           20 | B-BIG    |      133 |       44 |          126.2 |   140.0 |         -13.8 |  -46.8 |   22.1 | 43%   |          -153.8 |
| IN       | ETF against future | Rs 10 lakh  |           20 | B-RULE   |      159 |       50 |           69.9 |   124.8 |         -54.9 |  -83.7 |  -26.2 | 33%   |          -179.8 |
| IN       | ETF against future | Rs 10 lakh  |           20 | B-EDGE   |      105 |       39 |          113.6 |    95.1 |          18.5 |  -15.9 |   52.3 | 47%   |           -76.7 |
| IN       | ETF against future | Rs 1 lakh   |           20 | B-ALWAYS |      245 |       65 |           77.4 |    74.9 |           2.6 |  -25.2 |   27.3 | 51%   |           -72.3 |
| IN       | ETF against future | Rs 1 lakh   |           20 | B-BIG    |      133 |       44 |          126.2 |    83.7 |          42.5 |   10.2 |   74.5 | 61%   |           -41.2 |
| IN       | ETF against future | Rs 1 lakh   |           20 | B-RULE   |      159 |       50 |           69.9 |    76.3 |          -6.5 |  -36.3 |   25.3 | 46%   |           -82.8 |
| IN       | ETF against future | Rs 1 lakh   |           20 | B-EDGE   |      193 |       60 |           87.8 |    68.3 |          19.5 |  -14.8 |   49.4 | 54%   |           -48.8 |
| IN       | pair of ETFs       | Rs 10 lakh  |           20 | B-ALWAYS |     2007 |      119 |           21.2 |   188.5 |        -167.4 | -184.1 | -150.5 | 4%    |          -355.9 |
| IN       | pair of ETFs       | Rs 10 lakh  |           20 | B-BIG    |      367 |       94 |           71.1 |   214.1 |        -143.0 | -181.7 | -105.1 | 17%   |          -357.1 |
| IN       | pair of ETFs       | Rs 10 lakh  |           20 | B-RULE   |     1534 |      117 |           22.4 |   184.6 |        -162.2 | -181.4 | -144.2 | 4%    |          -346.8 |
| IN       | pair of ETFs       | Rs 10 lakh  |           20 | B-EDGE   |       17 |       10 |          297.7 |   130.9 |         166.8 |   35.2 |  296.4 | 65%   |            35.9 |
| IN       | pair of ETFs       | Rs 1 lakh   |           20 | B-ALWAYS |     2007 |      119 |           21.2 |    91.9 |         -70.8 |  -79.1 |  -61.4 | 12%   |          -162.7 |
| IN       | pair of ETFs       | Rs 1 lakh   |           20 | B-BIG    |      367 |       94 |           71.1 |   100.9 |         -29.7 |  -58.5 |    0.4 | 33%   |          -130.6 |
| IN       | pair of ETFs       | Rs 1 lakh   |           20 | B-RULE   |     1534 |      117 |           22.4 |    90.4 |         -68.0 |  -78.5 |  -56.3 | 12%   |          -158.3 |
| IN       | pair of ETFs       | Rs 1 lakh   |           20 | B-EDGE   |       83 |       33 |          142.2 |    72.4 |          69.8 |   -2.8 |  142.0 | 51%   |            -2.6 |
| IN       | futures mispricing | Rs 10 lakh  |           20 | B-ALWAYS |      146 |       70 |           11.1 |    59.1 |         -48.1 |  -68.9 |  -27.4 | 32%   |          -107.2 |
| IN       | futures mispricing | Rs 10 lakh  |           20 | B-BIG    |       62 |       37 |           24.8 |    65.8 |         -41.0 |  -74.0 |   -7.2 | 40%   |          -106.7 |
| IN       | futures mispricing | Rs 10 lakh  |           20 | B-RULE   |       99 |       57 |           15.7 |    58.8 |         -43.1 |  -63.0 |  -22.8 | 34%   |          -102.0 |
| IN       | futures mispricing | Rs 10 lakh  |           20 | B-EDGE   |        2 |        2 |         -130.5 |    48.5 |        -179.0 | -197.6 | -160.5 | 0%    |          -227.5 |
| IN       | futures mispricing | Rs 1 lakh   |           20 | B-ALWAYS |      146 |       70 |           11.1 |    45.6 |         -34.5 |  -55.7 |  -13.8 | 34%   |           -80.1 |
| IN       | futures mispricing | Rs 1 lakh   |           20 | B-BIG    |       62 |       37 |           24.8 |    47.3 |         -22.5 |  -56.9 |   11.1 | 44%   |           -69.8 |
| IN       | futures mispricing | Rs 1 lakh   |           20 | B-RULE   |       99 |       57 |           15.7 |    45.7 |         -30.0 |  -50.4 |  -10.6 | 35%   |           -75.6 |
| IN       | futures mispricing | Rs 1 lakh   |           20 | B-EDGE   |        2 |        2 |         -130.5 |    40.8 |        -171.3 | -186.2 | -156.5 | 0%    |          -212.1 |
| US       | ETF against future | lowest cost |           20 | B-ALWAYS |     1274 |      119 |           -5.4 |     8.5 |         -13.9 |  -22.1 |   -5.5 | 42%   |           -22.4 |
| US       | ETF against future | lowest cost |           20 | B-BIG    |      229 |       82 |          -13.1 |     8.4 |         -21.5 |  -51.2 |    9.7 | 46%   |           -29.9 |
| US       | ETF against future | lowest cost |           20 | B-RULE   |      792 |      109 |           -4.9 |     8.5 |         -13.4 |  -24.2 |   -2.9 | 42%   |           -21.9 |
| US       | ETF against future | lowest cost |           20 | B-EDGE   |      147 |       70 |          -12.3 |     8.4 |         -20.8 |  -66.5 |   23.9 | 49%   |           -29.2 |

Read with care: the 200 bps limit and the 20 days were chosen on these same years (P12, P14), so B-BIG is not an independent test. B-EDGE and B-RULE are.

### Indian funds against the future, by metal and side (Rs 1 lakh)

| market   | trade                         | order     |   held up to | rule     |   trades |   months |   before costs |   costs |   after costs |    low |   high | won   |   costs doubled |
|:---------|:------------------------------|:----------|-------------:|:---------|---------:|---------:|---------------:|--------:|--------------:|-------:|-------:|:------|----------------:|
| IN       | ETF against future: IN_GOLD   | Rs 1 lakh |           20 | B-ALWAYS |      225 |       62 |           73.8 |    74.5 |          -0.8 |  -24.1 |   22.3 | 50%   |           -75.3 |
| IN       | ETF against future: IN_SILVER | Rs 1 lakh |           20 | B-ALWAYS |       20 |        6 |          118.7 |    78.4 |          40.3 | -136.9 |  181.8 | 55%   |           -38.2 |
| IN       | ETF against future: T-CHEAP   | Rs 1 lakh |           20 | B-ALWAYS |      109 |       30 |           69.3 |    91.1 |         -21.8 |  -63.9 |   17.8 | 43%   |          -112.8 |
| IN       | ETF against future: T-RICH    | Rs 1 lakh |           20 | B-ALWAYS |      136 |       42 |           83.9 |    61.8 |          22.1 |  -10.3 |   51.6 | 57%   |           -39.7 |
| IN       | ETF against future: IN_GOLD   | Rs 1 lakh |           20 | B-BIG    |      116 |       40 |          132.0 |    84.4 |          47.7 |   20.2 |   76.9 | 62%   |           -36.7 |
| IN       | ETF against future: IN_SILVER | Rs 1 lakh |           20 | B-BIG    |       17 |        4 |           86.8 |    79.5 |           7.4 | -178.9 |  137.8 | 53%   |           -72.1 |
| IN       | ETF against future: T-CHEAP   | Rs 1 lakh |           20 | B-BIG    |       63 |       18 |          113.5 |    98.2 |          15.3 |  -36.5 |   65.4 | 56%   |           -82.9 |
| IN       | ETF against future: T-RICH    | Rs 1 lakh |           20 | B-BIG    |       70 |       27 |          137.7 |    70.7 |          67.0 |   30.6 |   99.0 | 66%   |            -3.7 |
| IN       | ETF against future: IN_GOLD   | Rs 1 lakh |           20 | B-RULE   |      144 |       45 |           73.3 |    77.2 |          -3.9 |  -36.7 |   29.6 | 47%   |           -81.0 |
| IN       | ETF against future: IN_SILVER | Rs 1 lakh |           20 | B-RULE   |       15 |        6 |           37.1 |    68.4 |         -31.3 | -162.5 |   44.7 | 40%   |           -99.7 |
| IN       | ETF against future: T-CHEAP   | Rs 1 lakh |           20 | B-RULE   |       72 |       24 |           46.8 |    92.5 |         -45.8 |  -81.3 |  -15.4 | 33%   |          -138.3 |
| IN       | ETF against future: T-RICH    | Rs 1 lakh |           20 | B-RULE   |       87 |       32 |           89.0 |    62.9 |          26.1 |  -14.8 |   68.7 | 56%   |           -36.9 |
| IN       | ETF against future: IN_GOLD   | Rs 1 lakh |           20 | B-EDGE   |      174 |       57 |           84.3 |    67.0 |          17.3 |  -14.2 |   46.4 | 54%   |           -49.7 |
| IN       | ETF against future: IN_SILVER | Rs 1 lakh |           20 | B-EDGE   |       19 |        5 |          119.2 |    80.0 |          39.2 | -149.1 |  191.6 | 53%   |           -40.8 |
| IN       | ETF against future: T-CHEAP   | Rs 1 lakh |           20 | B-EDGE   |       87 |       28 |           58.0 |    82.4 |         -24.4 |  -74.9 |   24.2 | 41%   |          -106.8 |
| IN       | ETF against future: T-RICH    | Rs 1 lakh |           20 | B-EDGE   |      106 |       38 |          112.2 |    56.7 |          55.5 |   21.8 |   83.9 | 64%   |            -1.2 |

### By longest holding time (Rs 1 lakh)

| market   | trade              | order     |   held up to | rule     |   trades |   months |   before costs |   costs |   after costs |   low |   high | won   |   costs doubled |
|:---------|:-------------------|:----------|-------------:|:---------|---------:|---------:|---------------:|--------:|--------------:|------:|-------:|:------|----------------:|
| IN       | ETF against future | Rs 1 lakh |            1 | B-ALWAYS |      617 |       67 |           20.1 |    65.0 |         -44.9 | -62.3 |  -30.0 | 33%   |          -109.9 |
| IN       | ETF against future | Rs 1 lakh |            1 | B-BIG    |      357 |       45 |           29.2 |    69.0 |         -39.8 | -60.1 |  -24.9 | 37%   |          -108.8 |
| IN       | ETF against future | Rs 1 lakh |            1 | B-RULE   |      267 |       51 |           16.4 |    64.4 |         -48.0 | -78.3 |  -22.1 | 33%   |          -112.4 |
| IN       | ETF against future | Rs 1 lakh |            3 | B-ALWAYS |      418 |       67 |           42.7 |    67.6 |         -24.9 | -41.7 |   -8.0 | 41%   |           -92.5 |
| IN       | ETF against future | Rs 1 lakh |            3 | B-BIG    |      239 |       45 |           59.4 |    72.2 |         -12.8 | -30.0 |    9.0 | 44%   |           -85.0 |
| IN       | ETF against future | Rs 1 lakh |            3 | B-RULE   |      210 |       51 |           41.4 |    67.9 |         -26.6 | -46.3 |   -6.4 | 38%   |           -94.5 |
| IN       | ETF against future | Rs 1 lakh |            3 | B-EDGE   |       14 |        6 |          223.3 |    61.4 |         162.0 |  44.0 |  384.9 | 57%   |           100.6 |
| IN       | ETF against future | Rs 1 lakh |            5 | B-ALWAYS |      349 |       67 |           45.5 |    69.0 |         -23.5 | -40.1 |   -5.7 | 41%   |           -92.5 |
| IN       | ETF against future | Rs 1 lakh |            5 | B-BIG    |      196 |       45 |           76.0 |    73.6 |           2.4 | -16.5 |   23.4 | 47%   |           -71.3 |
| IN       | ETF against future | Rs 1 lakh |            5 | B-RULE   |      191 |       51 |           46.3 |    69.9 |         -23.6 | -47.2 |    0.3 | 42%   |           -93.6 |
| IN       | ETF against future | Rs 1 lakh |            5 | B-EDGE   |       63 |       22 |          110.3 |    61.3 |          49.0 |   1.3 |   89.7 | 57%   |           -12.3 |
| IN       | ETF against future | Rs 1 lakh |           10 | B-ALWAYS |      285 |       67 |           55.1 |    72.1 |         -17.1 | -43.6 |    7.7 | 42%   |           -89.2 |
| IN       | ETF against future | Rs 1 lakh |           10 | B-BIG    |      158 |       45 |           96.4 |    78.5 |          17.8 | -14.0 |   48.5 | 55%   |           -60.7 |
| IN       | ETF against future | Rs 1 lakh |           10 | B-RULE   |      176 |       51 |           57.6 |    73.1 |         -15.6 | -47.8 |   20.0 | 44%   |           -88.7 |
| IN       | ETF against future | Rs 1 lakh |           10 | B-EDGE   |      152 |       44 |          100.6 |    69.2 |          31.4 |  -9.4 |   75.1 | 55%   |           -37.8 |
| IN       | ETF against future | Rs 1 lakh |           20 | B-ALWAYS |      245 |       65 |           77.4 |    74.9 |           2.6 | -25.2 |   27.3 | 51%   |           -72.3 |
| IN       | ETF against future | Rs 1 lakh |           20 | B-BIG    |      133 |       44 |          126.2 |    83.7 |          42.5 |  10.2 |   74.5 | 61%   |           -41.2 |
| IN       | ETF against future | Rs 1 lakh |           20 | B-RULE   |      159 |       50 |           69.9 |    76.3 |          -6.5 | -36.3 |   25.3 | 46%   |           -82.8 |
| IN       | ETF against future | Rs 1 lakh |           20 | B-EDGE   |      193 |       60 |           87.8 |    68.3 |          19.5 | -14.8 |   49.4 | 54%   |           -48.8 |

### What the exit rule changes (D-040)

Average after costs in bps. The planned rule sells at a close whose NAV is published only that night.

| market   | size        | rule     |   sell at the close that shows the target (planned rule) |   sell one close later (proposed rule) |
|:---------|:------------|:---------|---------------------------------------------------------:|---------------------------------------:|
| IN       | Rs 10 lakh  | B-ALWAYS |                                                    -55.1 |                                  -43.8 |
| IN       | Rs 10 lakh  | B-BIG    |                                                    -26.5 |                                  -13.8 |
| IN       | Rs 1 lakh   | B-ALWAYS |                                                     -8.5 |                                    2.6 |
| IN       | Rs 1 lakh   | B-BIG    |                                                     30.9 |                                   42.5 |
| US       | lowest cost | B-ALWAYS |                                                      1.4 |                                  -13.9 |
| US       | lowest cost | B-BIG    |                                                      7.2 |                                  -21.5 |

### A buyer who waits when the ETF is dear

Premium avoided in bps, compared with buying at once; the metal's own move while waiting is not counted.

| market   | trade       | order   |   held up to | rule     |   trades |   months |   before costs |   costs |   after costs |   low |   high | won   |   costs doubled |
|:---------|:------------|:--------|-------------:|:---------|---------:|---------:|---------------:|--------:|--------------:|------:|-------:|:------|----------------:|
| IN       | buyer waits | any     |            5 | B-ALWAYS |      155 |       47 |           52.0 |     0.0 |          52.0 |  11.0 |   82.4 | 68%   |            52.0 |
| IN       | buyer waits | any     |            5 | B-BIG    |       85 |       32 |           68.2 |     0.0 |          68.2 | -19.6 |  126.6 | 65%   |            68.2 |
| IN       | buyer waits | any     |            5 | B-RULE   |       98 |       35 |           74.5 |     0.0 |          74.5 |  28.7 |  117.1 | 74%   |            74.5 |
| IN       | buyer waits | any     |            5 | B-EDGE   |      155 |       47 |           52.0 |     0.0 |          52.0 |  11.0 |   82.4 | 68%   |            52.0 |
| IN       | buyer waits | any     |           20 | B-ALWAYS |      108 |       43 |          101.0 |     0.0 |         101.0 |  27.3 |  157.6 | 75%   |           101.0 |
| IN       | buyer waits | any     |           20 | B-BIG    |       55 |       29 |          142.9 |     0.0 |         142.9 |  28.3 |  230.4 | 76%   |           142.9 |
| IN       | buyer waits | any     |           20 | B-RULE   |       75 |       33 |           98.7 |     0.0 |          98.7 |  27.5 |  160.0 | 77%   |            98.7 |
| IN       | buyer waits | any     |           20 | B-EDGE   |      108 |       43 |          100.0 |     0.0 |         100.0 |  27.0 |  156.9 | 75%   |           100.0 |
| US       | buyer waits | any     |            5 | B-ALWAYS |      532 |      106 |           -1.4 |     0.0 |          -1.4 | -12.6 |   10.3 | 51%   |            -1.4 |
| US       | buyer waits | any     |            5 | B-BIG    |      116 |       57 |           -3.8 |     0.0 |          -3.8 | -33.5 |   26.0 | 55%   |            -3.8 |
| US       | buyer waits | any     |            5 | B-RULE   |      352 |       94 |            0.7 |     0.0 |           0.7 | -13.1 |   15.2 | 52%   |             0.7 |
| US       | buyer waits | any     |           20 | B-ALWAYS |      350 |      101 |            1.7 |     0.0 |           1.7 |  -9.4 |   12.4 | 50%   |             1.7 |
| US       | buyer waits | any     |           20 | B-BIG    |       95 |       51 |           13.2 |     0.0 |          13.2 | -19.2 |   46.2 | 57%   |            13.2 |
| US       | buyer waits | any     |           20 | B-RULE   |      255 |       89 |            3.4 |     0.0 |           3.4 | -11.0 |   18.2 | 49%   |             3.4 |
| US       | buyer waits | any     |           20 | B-EDGE   |       93 |       54 |           23.1 |     0.0 |          23.1 | -10.5 |   56.6 | 61%   |            23.1 |

## 3. Yes or no questions, 5 days ahead: how well are the days ranked?

ROC-AUC: 0.50 is a coin toss, 1.00 is perfect. It does not depend on how common the event is. Below 0.50 means that the method ranks the wrong way round in new years.

| target                                         | market   | pool                          |   horizon |   rows |   events | rate   | B0                  | B1                  | B2                  | B3                  | B-RULE              |
|:-----------------------------------------------|:---------|:------------------------------|----------:|-------:|---------:|:-------|:--------------------|:--------------------|:--------------------|:--------------------|:--------------------|
| Unusual premium closes by half                 | IN       | gold, silver, commodity funds |         5 |   1553 |      814 | 52.4%  | 0.32 (0.24 to 0.40) | 0.32 (0.25 to 0.41) | 0.65 (0.59 to 0.71) | 0.63 (0.56 to 0.70) | 0.58 (0.52 to 0.64) |
| Unusual premium closes by half                 | IN       | all other funds               |         5 |   1068 |      839 | 78.6%  | 0.74 (0.68 to 0.80) | 0.48 (0.40 to 0.57) | 0.79 (0.73 to 0.85) | 0.76 (0.70 to 0.81) | 0.57 (0.50 to 0.64) |
| Unusual premium closes by half                 | US       | gold, silver, commodity funds |         5 |   1895 |     1889 | 99.7%  | 0.83 (0.77 to 0.89) | 0.71 (0.62 to 0.79) | 0.69 (0.64 to 0.74) | 0.89 (0.87 to 0.91) | 0.69 (0.61 to 0.77) |
| Unusual premium closes by half                 | US       | all other funds               |         5 |   1857 |     1793 | 96.6%  | 0.81 (0.69 to 0.90) | 0.62 (0.50 to 0.76) | 0.83 (0.71 to 0.91) | 0.87 (0.77 to 0.94) | 0.69 (0.61 to 0.78) |
| Same, without the clock effect                 | IN       | gold, silver, commodity funds |         5 |   1349 |      696 | 51.6%  | 0.32 (0.24 to 0.41) | 0.33 (0.25 to 0.41) | 0.68 (0.63 to 0.74) | 0.61 (0.55 to 0.67) | 0.55 (0.51 to 0.61) |
| Same, without the clock effect                 | US       | gold, silver, commodity funds |         5 |    403 |      395 | 98.0%  | 0.38 (0.11 to 0.64) | 0.49 (0.34 to 0.73) | 0.49 (0.17 to 0.74) | 0.77 (0.47 to 0.99) | 0.42 (0.16 to 0.66) |
| Lasting breakdown starts                       | IN       | all funds                     |         5 |  46212 |      632 | 1.4%   | 0.53 (0.47 to 0.59) | 0.74 (0.68 to 0.80) | 0.73 (0.66 to 0.80) | 0.80 (0.73 to 0.85) | 0.63 (0.57 to 0.68) |
| Lasting breakdown starts                       | US       | all funds                     |         5 |  86592 |       91 | 0.1%   | 0.61 (0.53 to 0.70) | 0.72 (0.61 to 0.81) | 0.71 (0.58 to 0.82) | 0.80 (0.71 to 0.89) | 0.70 (0.60 to 0.79) |
| Indian premium over import cost closes by half | IN       | gold and silver               |         5 |    262 |       94 | 35.9%  | 0.47 (0.36 to 0.60) | 0.42 (0.31 to 0.55) | 0.52 (0.39 to 0.64) | 0.41 (0.29 to 0.56) | 0.39 (0.29 to 0.51) |
| Futures mispricing closes by half              | IN       | MCX                           |         5 |    224 |      221 | 98.7%  | 0.34 (0.29 to 0.39) | 0.49 (0.31 to 0.81) | 0.34 (0.29 to 0.39) | 0.46 (0.23 to 0.84) | 0.47 (0.28 to 0.79) |
| Futures mispricing closes by half              | US       | COMEX                         |         5 |    227 |      227 | 100.0% | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    |

Where nearly every case has the same outcome (US funds, futures mispricing) there are only a few exceptions to rank, so these figures say little.

## 4. By how much does an unusual gap change in 5 days?

Skill is the share of the forecast error removed, compared with expecting no change. `coverage` should be 80%.

| target                              | market   | pool                          |   horizon |   rows | skill of B-AR over no change   | coverage   | direction   |   error B-PERS (bps) |   error B-AR (bps) |
|:------------------------------------|:---------|:------------------------------|----------:|-------:|:-------------------------------|:-----------|:------------|---------------------:|-------------------:|
| Change of the premium, unusual days | IN       | gold, silver, commodity funds |         5 |   1564 | 0.17 (0.11 to 0.23)            | 84%        | 72%         |                49.70 |              41.27 |
| Change of the premium, unusual days | IN       | all other funds               |         5 |   1071 | 0.15 (0.03 to 0.27)            | 71%        | 83%         |                76.92 |              65.34 |
| Change of the premium, unusual days | US       | gold, silver, commodity funds |         5 |   1894 | 0.49 (0.46 to 0.53)            | 77%        | 97%         |                41.36 |              20.89 |
| Change of the premium, unusual days | US       | all other funds               |         5 |   1857 | 0.56 (0.53 to 0.59)            | 86%        | 95%         |                44.94 |              19.75 |

## 5. Warnings of lasting breakdowns (5 days ahead) at the allowed number of alerts

| market   | level   | model   |   onsets |   warned |   recall |   low |   high |   median_lead |
|:---------|:--------|:--------|---------:|---------:|---------:|------:|-------:|--------------:|
| IN       | HIGH    | B0      |      141 |        4 |     0.03 |  0.01 |   0.06 |          5.00 |
| IN       | WATCH   | B0      |      141 |       16 |     0.11 |  0.06 |   0.18 |          5.00 |
| IN       | HIGH    | B1      |      141 |       29 |     0.21 |  0.11 |   0.30 |          3.00 |
| IN       | WATCH   | B1      |      141 |       81 |     0.57 |  0.47 |   0.68 |          4.00 |
| IN       | HIGH    | B2      |      141 |       34 |     0.24 |  0.14 |   0.35 |          3.00 |
| IN       | WATCH   | B2      |      141 |       76 |     0.54 |  0.42 |   0.66 |          4.00 |
| IN       | HIGH    | B3      |      141 |       37 |     0.26 |  0.15 |   0.38 |          4.00 |
| IN       | WATCH   | B3      |      141 |       70 |     0.50 |  0.37 |   0.62 |          4.00 |
| IN       | HIGH    | B-RULE  |      141 |       26 |     0.18 |  0.11 |   0.27 |          3.00 |
| IN       | WATCH   | B-RULE  |      141 |       59 |     0.42 |  0.31 |   0.53 |          4.00 |
| US       | HIGH    | B0      |       19 |        0 |     0.00 |  0.00 |   0.00 |        nan    |
| US       | WATCH   | B0      |       19 |        1 |     0.05 |  0.00 |   0.17 |          5.00 |
| US       | HIGH    | B1      |       19 |        5 |     0.26 |  0.06 |   0.50 |          3.00 |
| US       | WATCH   | B1      |       19 |        9 |     0.47 |  0.22 |   0.72 |          3.00 |
| US       | HIGH    | B2      |       19 |        5 |     0.26 |  0.05 |   0.50 |          3.00 |
| US       | WATCH   | B2      |       19 |        8 |     0.42 |  0.17 |   0.67 |          4.00 |
| US       | HIGH    | B3      |       19 |        6 |     0.32 |  0.10 |   0.55 |          4.00 |
| US       | WATCH   | B3      |       19 |        7 |     0.37 |  0.14 |   0.61 |          5.00 |
| US       | HIGH    | B-RULE  |       19 |        5 |     0.26 |  0.10 |   0.47 |          3.00 |
| US       | WATCH   | B-RULE  |       19 |        5 |     0.26 |  0.10 |   0.47 |          3.00 |

Per tier and per horizon: `alerts.csv` in the run folder.
