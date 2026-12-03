# Development-period baseline results (P11 T11.7)

Run `20261203-103713_baselines_dev`. US rows ≤ DEV_END (2019-12-31) only; rows whose label window reaches past DEV_END are purged. Walk-forward annual folds 2010–2019 (tuning 2010–2016, confirmation 2017–2019); training ends EMBARGO = 10 trading days before each test year. Month-block bootstrap, 2000 replicates, seed 20261117. Model estimate. Not investment advice.

Out-of-fold rows: 80,401; positives (y = 1): 91; onsets with a scored pre-onset row: 19; base rate 0.1132%.

## Folds

|   year | role         | train_end   |   train_rows |   train_pos |   test_rows |   test_pos |   test_onsets |
|-------:|:-------------|:------------|-------------:|------------:|------------:|-----------:|--------------:|
|   2010 | tuning       | 2009-12-17  |        23488 |         197 |        6705 |          5 |             1 |
|   2011 | tuning       | 2010-12-17  |        30175 |         202 |        7237 |         25 |             5 |
|   2012 | tuning       | 2011-12-16  |        37403 |         227 |        7479 |         16 |             4 |
|   2013 | tuning       | 2012-12-17  |        44864 |         243 |        7775 |         10 |             2 |
|   2014 | tuning       | 2013-12-17  |        52639 |         253 |        7812 |          0 |             0 |
|   2015 | tuning       | 2014-12-17  |        60451 |         253 |        7860 |         10 |             2 |
|   2016 | tuning       | 2015-12-17  |        68302 |         263 |        8007 |         15 |             3 |
|   2017 | confirmation | 2016-12-16  |        76309 |         278 |        9012 |          0 |             0 |
|   2018 | confirmation | 2017-12-15  |        85276 |         278 |        9288 |          5 |             1 |
|   2019 | confirmation | 2018-12-17  |        94555 |         283 |        9226 |          5 |             1 |

Leakage detector (single-feature AP on each fold's training rows, limit 0.9): highest AP per fold — 2010: 0.124 (f1_rt_dd_count20); 2011: 0.118 (f1_rt_dd_count20); 2012: 0.103 (f1_rt_dd_count20); 2013: 0.097 (f1_rt_dd_count20); 2014: 0.091 (f1_rt_dd_count20); 2015: 0.090 (f1_rt_dd_count20); 2016: 0.085 (f1_rt_dd_count20); 2017: 0.080 (f1_rt_dd_count20); 2018: 0.080 (f1_rt_dd_count20); 2019: 0.078 (f1_rt_dd_count20).

B3 regularisation chosen on the tuning folds by inner time-ordered validation: C = 0.001 (mean validation log loss by C: 0.001: 0.02562, 0.01: 0.02575, 0.1: 0.02631, 1: 0.02642, 10: 0.02643).

## Probabilistic and ranking metrics (all development OOF rows)

| baseline   |   base_rate |   brier |   bss_vs_B0 |   cal_intercept |   cal_slope |   delta_pr_auc_vs_B0 |    ece |   log_loss |   mean_p |   pr_auc |   roc_auc |
|:-----------|------------:|--------:|------------:|----------------:|------------:|---------------------:|-------:|-----------:|---------:|---------:|----------:|
| B0         |      0.0011 |  0.0012 |      0.0000 |         -5.0515 |      0.3038 |             nan      | 0.0041 |     0.0112 |   0.0052 |   0.0015 |    0.5805 |
| B1         |      0.0011 |  0.0012 |     -0.0053 |         -2.4009 |      0.7902 |               0.0033 | 0.0033 |     0.0102 |   0.0044 |   0.0046 |    0.7174 |
| B2         |      0.0011 |  0.0012 |     -0.0590 |         -4.1757 |      0.4107 |               0.0055 | 0.0033 |     0.0105 |   0.0041 |   0.0059 |    0.7015 |
| B3         |      0.0011 |  0.0012 |      0.0059 |         -0.4709 |      1.1836 |               0.0049 | 0.0034 |     0.0101 |   0.0045 |   0.0057 |    0.7973 |

### 95% month-block bootstrap intervals

| baseline   | metric             |   value | 95% CI             |
|:-----------|:-------------------|--------:|:-------------------|
| B0         | pr_auc             |  0.0015 | [0.0009, 0.0025]   |
| B0         | brier              |  0.0012 | [0.0007, 0.0018]   |
| B0         | bss_vs_B0          |  0.0000 | [0.0000, 0.0000]   |
| B0         | log_loss           |  0.0112 | [0.0085, 0.0146]   |
| B1         | pr_auc             |  0.0046 | [0.0018, 0.0097]   |
| B1         | brier              |  0.0012 | [0.0007, 0.0018]   |
| B1         | bss_vs_B0          | -0.0053 | [-0.0224, 0.0061]  |
| B1         | log_loss           |  0.0102 | [0.0075, 0.0133]   |
| B2         | pr_auc             |  0.0059 | [0.0016, 0.0199]   |
| B2         | brier              |  0.0012 | [0.0007, 0.0018]   |
| B2         | bss_vs_B0          | -0.0590 | [-0.1253, -0.0231] |
| B2         | log_loss           |  0.0105 | [0.0075, 0.0140]   |
| B3         | pr_auc             |  0.0057 | [0.0020, 0.0152]   |
| B3         | brier              |  0.0012 | [0.0007, 0.0017]   |
| B3         | bss_vs_B0          |  0.0059 | [-0.0138, 0.0222]  |
| B3         | log_loss           |  0.0101 | [0.0075, 0.0131]   |
| B1         | delta_pr_auc_vs_B0 |  0.0033 | [0.0007, 0.0076]   |
| B2         | delta_pr_auc_vs_B0 |  0.0055 | [0.0005, 0.0176]   |
| B3         | delta_pr_auc_vs_B0 |  0.0049 | [0.0009, 0.0133]   |

![reliability](figures/reliability_baselines_dev.png)

## Event-level metrics at the alert budgets

Thresholds are set on the development OOF predictions so that alert days per eligible instrument-quarter (HIGH) or instrument-month (WATCH) stay within the budget (D-026). A baseline that is constant within an asset class can only alert a whole class at once, so at these budgets it may issue no alert at all.

| baseline   | setting                      |   threshold |   onsets |   warned |   event_recall |   median_lead |   false_chains_per_inst_month |   false_chains_per_inst_quarter |   chains_per_week |   sec_n |   sec_warned_share |   sebi_n |   sebi_warned_share |   op_event_n |   op_event_warned_share |   recall_ci_lo |   recall_ci_hi | level   |   cost_avoided_mean_bps |   cost_avoided_n |
|:-----------|:-----------------------------|------------:|---------:|---------:|---------------:|--------------:|------------------------------:|--------------------------------:|------------------:|--------:|-------------------:|---------:|--------------------:|-------------:|------------------------:|---------------:|---------------:|:--------|------------------------:|-----------------:|
| B0         | HIGH budget (1/inst-quarter) |       0.021 |       19 |        0 |          0.000 |       nan     |                         0.000 |                           0.000 |             0.000 |       2 |              0.000 |        3 |               0.000 |            1 |                   0.000 |          0.000 |          0.000 | HIGH    |                 nan     |            0.000 |
| B0         | WATCH budget (1/inst-month)  |       0.020 |       19 |        1 |          0.053 |         5.000 |                         0.004 |                           0.011 |             0.029 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |          0.000 |          0.177 | WATCH   |                 nan     |          nan     |
| B1         | HIGH budget (1/inst-quarter) |       0.032 |       19 |        5 |          0.263 |         3.000 |                         0.215 |                           0.641 |             1.608 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |          0.050 |          0.524 | HIGH    |                -597.697 |            5.000 |
| B1         | WATCH budget (1/inst-month)  |       0.019 |       19 |        9 |          0.474 |         3.000 |                         0.703 |                           2.100 |             5.257 |       2 |              0.000 |        3 |               1.000 |            1 |                   0.000 |          0.222 |          0.727 | WATCH   |                 nan     |          nan     |
| B2         | HIGH budget (1/inst-quarter) |       0.041 |       19 |        5 |          0.263 |         3.000 |                         0.144 |                           0.430 |             1.083 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |          0.053 |          0.524 | HIGH    |                -174.805 |            5.000 |
| B2         | WATCH budget (1/inst-month)  |       0.016 |       19 |        8 |          0.421 |         4.000 |                         0.371 |                           1.108 |             2.783 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |          0.176 |          0.684 | WATCH   |                 nan     |          nan     |
| B3         | HIGH budget (1/inst-quarter) |       0.019 |       19 |        5 |          0.263 |         5.000 |                         0.124 |                           0.371 |             0.938 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |          0.053 |          0.524 | HIGH    |                -117.934 |            6.000 |
| B3         | WATCH budget (1/inst-month)  |       0.011 |       19 |        7 |          0.368 |         3.000 |                         0.319 |                           0.952 |             2.389 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |          0.133 |          0.632 | WATCH   |                 nan     |          nan     |

## Event-level metrics on a grid of thresholds

| baseline   | setting                      |   threshold |   onsets |   warned |   event_recall |   median_lead |   false_chains_per_inst_month |   false_chains_per_inst_quarter |   chains_per_week |   sec_n |   sec_warned_share |   sebi_n |   sebi_warned_share |   op_event_n |   op_event_warned_share |
|:-----------|:-----------------------------|------------:|---------:|---------:|---------------:|--------------:|------------------------------:|--------------------------------:|------------------:|--------:|-------------------:|---------:|--------------------:|-------------:|------------------------:|
| B0         | 0.25 alert days/inst-quarter |       0.021 |       19 |        0 |          0.000 |       nan     |                         0.000 |                           0.000 |             0.000 |       2 |              0.000 |        3 |               0.000 |            1 |                   0.000 |
| B0         | 0.5 alert days/inst-quarter  |       0.021 |       19 |        0 |          0.000 |       nan     |                         0.000 |                           0.000 |             0.000 |       2 |              0.000 |        3 |               0.000 |            1 |                   0.000 |
| B0         | 1 alert days/inst-quarter    |       0.021 |       19 |        0 |          0.000 |       nan     |                         0.000 |                           0.000 |             0.000 |       2 |              0.000 |        3 |               0.000 |            1 |                   0.000 |
| B0         | 2 alert days/inst-quarter    |       0.021 |       19 |        0 |          0.000 |       nan     |                         0.002 |                           0.005 |             0.013 |       2 |              0.000 |        3 |               0.000 |            1 |                   0.000 |
| B0         | 4 alert days/inst-quarter    |       0.016 |       19 |        1 |          0.053 |         5.000 |                         0.004 |                           0.011 |             0.029 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B1         | 0.25 alert days/inst-quarter |       0.060 |       19 |        3 |          0.158 |         3.000 |                         0.057 |                           0.170 |             0.430 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B1         | 0.5 alert days/inst-quarter  |       0.049 |       19 |        5 |          0.263 |         3.000 |                         0.102 |                           0.306 |             0.772 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B1         | 1 alert days/inst-quarter    |       0.032 |       19 |        5 |          0.263 |         3.000 |                         0.215 |                           0.641 |             1.608 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B1         | 2 alert days/inst-quarter    |       0.026 |       19 |        5 |          0.263 |         3.000 |                         0.469 |                           1.402 |             3.506 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B1         | 4 alert days/inst-quarter    |       0.015 |       19 |       13 |          0.684 |         3.000 |                         1.003 |                           2.996 |             7.503 |       2 |              0.000 |        3 |               1.000 |            1 |                   0.000 |
| B2         | 0.25 alert days/inst-quarter |       0.103 |       19 |        3 |          0.158 |         3.000 |                         0.033 |                           0.100 |             0.254 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B2         | 0.5 alert days/inst-quarter  |       0.065 |       19 |        3 |          0.158 |         3.000 |                         0.067 |                           0.199 |             0.503 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B2         | 1 alert days/inst-quarter    |       0.041 |       19 |        5 |          0.263 |         3.000 |                         0.144 |                           0.430 |             1.083 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B2         | 2 alert days/inst-quarter    |       0.024 |       19 |        7 |          0.368 |         4.000 |                         0.275 |                           0.822 |             2.069 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B2         | 4 alert days/inst-quarter    |       0.011 |       19 |        9 |          0.474 |         5.000 |                         0.443 |                           1.324 |             3.319 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B3         | 0.25 alert days/inst-quarter |       0.035 |       19 |        1 |          0.053 |         4.000 |                         0.039 |                           0.116 |             0.291 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B3         | 0.5 alert days/inst-quarter  |       0.026 |       19 |        3 |          0.158 |         2.000 |                         0.066 |                           0.197 |             0.497 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B3         | 1 alert days/inst-quarter    |       0.019 |       19 |        5 |          0.263 |         5.000 |                         0.124 |                           0.371 |             0.938 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B3         | 2 alert days/inst-quarter    |       0.013 |       19 |        6 |          0.316 |         4.000 |                         0.225 |                           0.672 |             1.687 |       2 |              0.000 |        3 |               0.667 |            1 |                   0.000 |
| B3         | 4 alert days/inst-quarter    |       0.009 |       19 |        9 |          0.474 |         5.000 |                         0.394 |                           1.178 |             2.959 |       2 |              0.000 |        3 |               1.000 |            1 |                   0.000 |

## Per fold

|   year | role         | baseline   |   rows |   pos |   onsets |   pr_auc |   brier |
|-------:|:-------------|:-----------|-------:|------:|---------:|---------:|--------:|
|   2010 | tuning       | B0         |   6705 |     5 |        1 |   0.0016 |  0.0009 |
|   2010 | tuning       | B1         |   6705 |     5 |        1 |   0.0017 |  0.0009 |
|   2010 | tuning       | B2         |   6705 |     5 |        1 |   0.0019 |  0.0011 |
|   2010 | tuning       | B3         |   6705 |     5 |        1 |   0.0015 |  0.0008 |
|   2011 | tuning       | B0         |   7237 |    25 |        5 |   0.0032 |  0.0035 |
|   2011 | tuning       | B1         |   7237 |    25 |        5 |   0.0086 |  0.0035 |
|   2011 | tuning       | B2         |   7237 |    25 |        5 |   0.0062 |  0.0038 |
|   2011 | tuning       | B3         |   7237 |    25 |        5 |   0.0114 |  0.0035 |
|   2012 | tuning       | B0         |   7479 |    16 |        4 |   0.0030 |  0.0022 |
|   2012 | tuning       | B1         |   7479 |    16 |        4 |   0.0164 |  0.0021 |
|   2012 | tuning       | B2         |   7479 |    16 |        4 |   0.0846 |  0.0021 |
|   2012 | tuning       | B3         |   7479 |    16 |        4 |   0.0242 |  0.0022 |
|   2013 | tuning       | B0         |   7775 |    10 |        2 |   0.0023 |  0.0013 |
|   2013 | tuning       | B1         |   7775 |    10 |        2 |   0.0103 |  0.0013 |
|   2013 | tuning       | B2         |   7775 |    10 |        2 |   0.0455 |  0.0013 |
|   2013 | tuning       | B3         |   7775 |    10 |        2 |   0.0795 |  0.0013 |
|   2014 | tuning       | B0         |   7812 |     0 |        0 | nan      |  0.0000 |
|   2014 | tuning       | B1         |   7812 |     0 |        0 | nan      |  0.0001 |
|   2014 | tuning       | B2         |   7812 |     0 |        0 | nan      |  0.0001 |
|   2014 | tuning       | B3         |   7812 |     0 |        0 | nan      |  0.0000 |
|   2015 | tuning       | B0         |   7860 |    10 |        2 |   0.0026 |  0.0013 |
|   2015 | tuning       | B1         |   7860 |    10 |        2 |   0.0020 |  0.0013 |
|   2015 | tuning       | B2         |   7860 |    10 |        2 |   0.0020 |  0.0014 |
|   2015 | tuning       | B3         |   7860 |    10 |        2 |   0.0015 |  0.0013 |
|   2016 | tuning       | B0         |   8007 |    15 |        3 |   0.0038 |  0.0019 |
|   2016 | tuning       | B1         |   8007 |    15 |        3 |   0.0048 |  0.0019 |
|   2016 | tuning       | B2         |   8007 |    15 |        3 |   0.0056 |  0.0019 |
|   2016 | tuning       | B3         |   8007 |    15 |        3 |   0.0065 |  0.0019 |
|   2017 | confirmation | B0         |   9012 |     0 |        0 | nan      |  0.0000 |
|   2017 | confirmation | B1         |   9012 |     0 |        0 | nan      |  0.0000 |
|   2017 | confirmation | B2         |   9012 |     0 |        0 | nan      |  0.0000 |
|   2017 | confirmation | B3         |   9012 |     0 |        0 | nan      |  0.0000 |
|   2018 | confirmation | B0         |   9288 |     5 |        1 |   0.0012 |  0.0005 |
|   2018 | confirmation | B1         |   9288 |     5 |        1 |   0.0009 |  0.0006 |
|   2018 | confirmation | B2         |   9288 |     5 |        1 |   0.0059 |  0.0006 |
|   2018 | confirmation | B3         |   9288 |     5 |        1 |   0.0028 |  0.0006 |
|   2019 | confirmation | B0         |   9226 |     5 |        1 |   0.0010 |  0.0006 |
|   2019 | confirmation | B1         |   9226 |     5 |        1 |   0.0006 |  0.0006 |
|   2019 | confirmation | B2         |   9226 |     5 |        1 |   0.0014 |  0.0006 |
|   2019 | confirmation | B3         |   9226 |     5 |        1 |   0.0014 |  0.0005 |

## Best baseline per metric (fixed in the pre-registration, never re-chosen on the lockbox)

- pr_auc: **B2**
- brier: **B3**
- log_loss: **B3**
- event_recall_high_budget: **B3**

Notes: March 2020 lies in the lockbox, so the 'excluding March 2020' repetition applies from P14. Premium cost avoided is computed as written in P11 T11.3 (OQ-26).
