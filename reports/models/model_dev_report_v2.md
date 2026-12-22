# Forecast models on the development years (P17)

*Model estimate for internal research. Not investment advice.* Development years only: US to 2019, India to 2023. Nothing here has been checked on the held-out years.
Run `20261222-193050_models_dev`, made by `esw models dev`; forecasts for every day in `runs/20261222-193050_models_dev/oof/`.

## 1. In plain words

**How a forecast is made.** For every year the model learned from earlier years only, then forecast that year. The settings
were chosen on the *tuning years* (India 2014 to 2020, US 2010 to 2016). The *confirmation years* (India 2021 to 2023, US
2017 to 2019) did not decide any choice, though their results were
visible while we worked. They are the more honest figure, but they hold few cases.

**Will the gap close? Indian gold and silver ETFs.** On an unusual day, the model says how likely it is that half of the gap
is gone within 1, 3 or 5 days. When it said 70% or more, the gap closed in 82% of 487 cases; when
it said below 30%, in 24% of 391.

| forecast    |   cases | average forecast   | closed   | closed, tuning years   | closed, confirmation years   |
|:------------|--------:|:-------------------|:---------|:-----------------------|:-----------------------------|
| below 30%   |     391 | 23%                | 24%      | 21% of 292             | 31% of 99                    |
| 30 to 50%   |     328 | 41%                | 42%      | 42% of 234             | 41% of 94                    |
| 50 to 70%   |     347 | 60%                | 53%      | 52% of 267             | 54% of 80                    |
| 70% or more |     487 | 84%                | 82%      | 85% of 350             | 76% of 137                   |

**Is that better than the simple method?** Score used: PR-AUC, where 1.0 is perfect and 0.52 is guessing.
Simple method 0.696, model 0.798. The gain is +0.136 (+0.078 to +0.192) in the
tuning years and +0.053 (-0.024 to +0.147) in the confirmation years; the brackets hold the 95% range. Clear in the tuning years; same direction in the confirmation years, but too few cases there to be sure.

**What drives it.** How stubborn the gap is. A gap that appeared today in a fund whose premium usually swings back and forth
closes quickly. A gap that has been there for days, while most other gold funds show the same gap, stays.

**By how much will the premium move?** The model gives a middle value and a range. Its error is 10% smaller
than that of the best simple method (tuning 12%, confirmation 3%,
range -7% to 21%).

**Is a lasting breakdown coming? India.** Two alert levels: HIGH may fire on at most one day per fund and quarter, WATCH on
one day a month. Breakdowns warned within the 5 days before they started, model against the simple method B3:

| level   | period             |   breakdowns |   warned by the model |   warned by B3 | difference (95% range)   |
|:--------|:-------------------|-------------:|----------------------:|---------------:|:-------------------------|
| HIGH    | all                |          141 |                    66 |             37 | +21% (+7% to +34%)       |
| HIGH    | confirmation years |           22 |                    15 |             15 | +0% (-55% to +18%)       |
| HIGH    | tuning years       |          119 |                    44 |             20 | +20% (+6% to +33%)       |
| WATCH   | all                |          141 |                   102 |             70 | +23% (+11% to +34%)      |
| WATCH   | confirmation years |           22 |                    20 |             19 | +5% (-14% to +33%)       |
| WATCH   | tuning years       |          119 |                    78 |             49 | +24% (+13% to +35%)      |

At HIGH the typical warning came 3 days ahead. PR-AUC gain: tuning +0.063 (+0.039 to +0.087), confirmation
-0.001 (-0.052 to +0.136). The confirmation years do not support a gain.
For gold and silver funds alone the confirmation years went against the model: PR-AUC
-0.225 (-0.296 to -0.000) on 75 warning days of a few breakdowns. (The table applies the alert limits within each period.)

**What it cannot tell**
- Whether a trade earns money. A gap can close because the NAV moves, and that pays nobody. Closing is not earning (F16).
- Anything useful for US commodity funds over 3 to 5 days: nearly every gap closes, so there is nothing to tell apart.
- Which of two gaps in the same calm or the same stressed market will close first, at least not well. Most of the gain comes
  from telling calm times from stressed ones: from year to year the share of gaps that close swings from 27% to
  98%. Inside a single year the ranking score (ROC-AUC, 0.5 = guessing) averages only 0.68, against
  0.65 for the simple method.

**Many attempts.** We tried 1374 configurations (list: `trials_forecasts.csv`), so the
tuning-year figures are flattering. Read the confirmation years first.

## 2. A scorecard you can fill in by hand

Add the points of the signals. 0 points mean a 19% / 50% / 65% chance (1 / 3 / 5
days); every 20 points double the odds. One card serves all three horizons, so a longer horizon never gets a lower chance.
The two days below are picked by a fixed rule (highest and lowest score of the largest fund), not by how they ended.

**GOLDBEES, 30 Aug 2021, its highest score in 2021 to 2023.** The price stood 100 bps above its usual level (Rs 1003 on Rs 1 lakh).

| signal                                                                                              | value   | group              | points   |
|:----------------------------------------------------------------------------------------------------|:--------|:-------------------|:---------|
| days in a row on which at least half of today's gap was already there                               | 0       | below 1            | +8       |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  | 0.737   | 0.5477 to 0.8121   | +10      |
| how often the premium crossed its normal level in 20 days                                           | 0.2     | 0.2 to 0.3         | +4       |
| share of the gap that appeared today                                                                | 1.13    | 0.8591 or more     | +17      |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  | 0.0333  | 0.01667 to 0.03571 | -1       |
| share of the other funds with an unusual gap on the same side                                       | 0.1     | below 0.1111       | +2       |
| usual size of the gaps in the group over 20 days, bps                                               | 42.3    | below 45.25        | +16      |
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing | -0.782  | below 0.2063       | +1       |

Total +56 points = 63% chance that half the gap closes in 1 day, 88% in 3 days, 93% in 5 days. What happened: it closed within 5 days.

**GOLDBEES, 17 Mar 2022, its lowest score in 2021 to 2023.** The price stood 193 bps below its usual level (Rs 1934 on Rs 1 lakh).

| signal                                                                                              | value   | group            | points   |
|:----------------------------------------------------------------------------------------------------|:--------|:-----------------|:---------|
| days in a row on which at least half of today's gap was already there                               | 9       | 5 to 10          | -7       |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  | 0.98    | 0.9072 to 1.004  | -12      |
| how often the premium crossed its normal level in 20 days                                           | 0       | below 0.05       | -13      |
| share of the gap that appeared today                                                                | 0.258   | 0.1808 to 0.3235 | -4       |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  | 0       | below 0.01667    | -3       |
| share of the other funds with an unusual gap on the same side                                       | 1       | 0.9 or more      | -2       |
| usual size of the gaps in the group over 20 days, bps                                               | 156     | 136.9 to 420.8   | -12      |
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing | 5.03    | 2.677 or more    | -2       |

Total -54 points = 4% chance that half the gap closes in 1 day, 14% in 3 days, 23% in 5 days. What happened: it did not close within 5 days.

**The whole card** (all development years):

| signal                                                                                              | group              |   points | share of days   | closed (average of 1, 3, 5 days)   |
|:----------------------------------------------------------------------------------------------------|:-------------------|---------:|:----------------|:-----------------------------------|
| days in a row on which at least half of today's gap was already there                               | below 1            |        9 | 29%             | 72%                                |
| days in a row on which at least half of today's gap was already there                               | 1 to 2             |        3 | 16%             | 53%                                |
| days in a row on which at least half of today's gap was already there                               | 2 to 3             |       -2 | 11%             | 38%                                |
| days in a row on which at least half of today's gap was already there                               | 3 to 5             |       -5 | 15%             | 29%                                |
| days in a row on which at least half of today's gap was already there                               | 5 to 11            |       -8 | 23%             | 22%                                |
| days in a row on which at least half of today's gap was already there                               | 11 or more         |      -12 | 5%              | 13%                                |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  | below 0.4291       |       23 | 12%             | 81%                                |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  | 0.4291 to 0.7335   |       13 | 17%             | 67%                                |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  | 0.7335 to 0.8209   |        6 | 10%             | 55%                                |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  | 0.8209 to 0.9323   |       -3 | 19%             | 38%                                |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  | 0.9323 to 1.004    |      -12 | 23%             | 25%                                |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  | 1.004 or more      |      -17 | 17%             | 18%                                |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  | missing            |       19 | 1%              | 81%                                |
| how often the premium crossed its normal level in 20 days                                           | below 0.05         |      -12 | 28%             | 18%                                |
| how often the premium crossed its normal level in 20 days                                           | 0.05 to 0.1        |       -5 | 8%              | 30%                                |
| how often the premium crossed its normal level in 20 days                                           | 0.1 to 0.2         |        0 | 21%             | 45%                                |
| how often the premium crossed its normal level in 20 days                                           | 0.2 to 0.3         |        4 | 18%             | 55%                                |
| how often the premium crossed its normal level in 20 days                                           | 0.3 to 0.4         |        7 | 14%             | 64%                                |
| how often the premium crossed its normal level in 20 days                                           | 0.4 or more        |       11 | 11%             | 74%                                |
| share of the gap that appeared today                                                                | below 0.1834       |       -7 | 45%             | 28%                                |
| share of the gap that appeared today                                                                | 0.1834 to 0.3248   |       -4 | 15%             | 34%                                |
| share of the gap that appeared today                                                                | 0.3248 to 0.4812   |        0 | 10%             | 45%                                |
| share of the gap that appeared today                                                                | 0.4812 to 0.6889   |        7 | 11%             | 61%                                |
| share of the gap that appeared today                                                                | 0.6889 to 0.8506   |        9 | 5%              | 69%                                |
| share of the gap that appeared today                                                                | 0.8506 or more     |       17 | 11%             | 83%                                |
| share of the gap that appeared today                                                                | missing            |       12 | 3%              | 74%                                |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  | below 0.01667      |       -1 | 23%             | 28%                                |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  | 0.01667 to 0.03448 |       -1 | 24%             | 37%                                |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  | 0.03448 to 0.05172 |        0 | 12%             | 41%                                |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  | 0.05172 to 0.08621 |        0 | 15%             | 48%                                |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  | 0.08621 to 0.1333  |        1 | 13%             | 58%                                |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  | 0.1333 or more     |        2 | 12%             | 69%                                |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  | missing            |        2 | 1%              | 76%                                |
| share of the other funds with an unusual gap on the same side                                       | below 0.1          |        3 | 26%             | 56%                                |
| share of the other funds with an unusual gap on the same side                                       | 0.1 to 0.2         |        2 | 7%              | 51%                                |
| share of the other funds with an unusual gap on the same side                                       | 0.2 to 0.3         |        1 | 7%              | 49%                                |
| share of the other funds with an unusual gap on the same side                                       | 0.3 to 0.5385      |        0 | 12%             | 46%                                |
| share of the other funds with an unusual gap on the same side                                       | 0.5385 to 0.9091   |       -1 | 27%             | 39%                                |
| share of the other funds with an unusual gap on the same side                                       | 0.9091 or more     |       -4 | 21%             | 29%                                |
| share of the other funds with an unusual gap on the same side                                       | missing            |        7 | 1%              | 81%                                |
| usual size of the gaps in the group over 20 days, bps                                               | below 31.31        |       13 | 7%              | 71%                                |
| usual size of the gaps in the group over 20 days, bps                                               | 31.31 to 43.16     |       12 | 14%             | 68%                                |
| usual size of the gaps in the group over 20 days, bps                                               | 43.16 to 50.27     |        8 | 6%              | 62%                                |
| usual size of the gaps in the group over 20 days, bps                                               | 50.27 to 125.5     |        2 | 37%             | 49%                                |
| usual size of the gaps in the group over 20 days, bps                                               | 125.5 to 339       |      -11 | 29%             | 24%                                |
| usual size of the gaps in the group over 20 days, bps                                               | 339 or more        |      -22 | 7%              | 10%                                |
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing | below 0.2844       |        2 | 33%             | 60%                                |
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing | 0.2844 to 0.8425   |        1 | 13%             | 53%                                |
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing | 0.8425 to 1.11     |        0 | 6%              | 44%                                |
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing | 1.11 to 1.732      |       -1 | 11%             | 39%                                |
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing | 1.732 to 2.871     |       -2 | 18%             | 33%                                |
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing | 2.871 or more      |       -4 | 17%             | 21%                                |
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing | missing            |        0 | 2%              | 46%                                |

## 3. Every question against the best simple method

Gain in PR-AUC, 95% range in brackets. `simple`: the method fixed in Part A, section A5. A range above 0 is a clear gain.

| target                                         | who                                  |   horizon |   rows | rate   | simple   |   reference |   value | tuning                    | confirmation              | all                       |
|:-----------------------------------------------|:-------------------------------------|----------:|-------:|:-------|:---------|------------:|--------:|:--------------------------|:--------------------------|:--------------------------|
| Unusual premium closes by half                 | India, gold, silver, commodity funds |         1 |   1555 | 19.8%  | B3       |       0.366 |   0.511 | +0.181 (+0.087 to +0.268) | +0.055 (-0.037 to +0.180) | +0.145 (+0.067 to +0.222) |
| Unusual premium closes by half                 | India, gold, silver, commodity funds |         3 |   1545 | 40.4%  | B2       |       0.599 |   0.715 | +0.161 (+0.099 to +0.221) | +0.050 (-0.054 to +0.134) | +0.116 (+0.056 to +0.170) |
| Unusual premium closes by half                 | India, gold, silver, commodity funds |         5 |   1553 | 52.4%  | B2       |       0.696 |   0.798 | +0.136 (+0.078 to +0.192) | +0.053 (-0.024 to +0.147) | +0.102 (+0.050 to +0.155) |
| Unusual premium closes by half                 | India, all other funds               |         1 |   1073 | 44.6%  | B2       |       0.622 |   0.717 | +0.080 (+0.030 to +0.125) | +0.164 (+0.078 to +0.235) | +0.095 (+0.052 to +0.135) |
| Unusual premium closes by half                 | India, all other funds               |         3 |   1070 | 69.4%  | B2       |       0.845 |   0.905 | +0.043 (-0.011 to +0.110) | +0.115 (+0.069 to +0.152) | +0.060 (+0.017 to +0.106) |
| Unusual premium closes by half                 | India, all other funds               |         5 |   1068 | 78.6%  | B2       |       0.916 |   0.948 | +0.023 (-0.015 to +0.068) | +0.082 (+0.048 to +0.108) | +0.033 (+0.004 to +0.065) |
| Unusual premium closes by half                 | US, gold, silver, commodity funds    |         1 |   1897 | 83.6%  | B2       |       0.865 |   0.869 | +0.010 (-0.021 to +0.038) | +0.001 (-0.025 to +0.032) | +0.005 (-0.016 to +0.025) |
| Unusual premium closes by half                 | US, gold, silver, commodity funds    |         3 |   1898 | 99.0%  | B0       |       0.995 |   0.995 | +0.002 (-0.001 to +0.007) | -0.003 (-0.012 to +0.000) | -0.000 (-0.004 to +0.002) |
| Unusual premium closes by half                 | US, gold, silver, commodity funds    |         5 |   1895 | 99.7%  | B3       |       1     |   1     | +0.001 (+0.000 to +0.003) | +0.000 (+0.000 to +0.000) | +0.000 (+0.000 to +0.001) |
| Unusual premium closes by half                 | US, all other funds                  |         1 |   1860 | 68.1%  | B2       |       0.774 |   0.801 | +0.002 (-0.030 to +0.032) | +0.046 (+0.007 to +0.077) | +0.027 (+0.000 to +0.052) |
| Unusual premium closes by half                 | US, all other funds                  |         3 |   1858 | 92.2%  | B2       |       0.965 |   0.978 | +0.016 (+0.003 to +0.033) | -0.003 (-0.009 to +0.002) | +0.012 (+0.002 to +0.024) |
| Unusual premium closes by half                 | US, all other funds                  |         5 |   1857 | 96.6%  | B3       |       0.993 |   0.997 | +0.005 (+0.001 to +0.011) | +0.003 (-0.000 to +0.011) | +0.004 (+0.001 to +0.009) |
| Lasting breakdown starts                       | India, all funds                     |         1 |  49262 | 0.3%   | B3       |       0.019 |   0.037 | +0.020 (+0.010 to +0.030) | +0.002 (-0.050 to +0.111) | +0.017 (+0.006 to +0.031) |
| Lasting breakdown starts                       | India, all funds                     |         3 |  47669 | 0.8%   | B3       |       0.046 |   0.084 | +0.043 (+0.025 to +0.060) | +0.005 (-0.060 to +0.141) | +0.038 (+0.017 to +0.064) |
| Lasting breakdown starts                       | India, all funds                     |         5 |  46212 | 1.4%   | B3       |       0.062 |   0.114 | +0.063 (+0.039 to +0.087) | -0.001 (-0.052 to +0.136) | +0.052 (+0.026 to +0.085) |
| Lasting breakdown starts                       | US, all funds                        |         1 |  86776 | 0.0%   | B3       |       0.002 |   0.003 | +0.001 (-0.008 to +0.022) | +0.000 (+0.000 to +0.002) | +0.001 (-0.005 to +0.009) |
| Lasting breakdown starts                       | US, all funds                        |         3 |  86684 | 0.1%   | B2       |       0.005 |   0.008 | +0.003 (-0.015 to +0.018) | +0.002 (+0.000 to +0.017) | +0.003 (-0.014 to +0.013) |
| Lasting breakdown starts                       | US, all funds                        |         5 |  86592 | 0.1%   | B2       |       0.006 |   0.012 | +0.007 (-0.012 to +0.027) | +0.003 (+0.001 to +0.012) | +0.006 (-0.010 to +0.023) |
| Indian premium over import cost closes by half | India, gold and silver               |         1 |    262 | 2.7%   | B0       |       0.034 |   0.033 | -0.004 (-0.019 to +0.008) | +0.085 (+0.000 to +0.357) | -0.001 (-0.016 to +0.013) |
| Indian premium over import cost closes by half | India, gold and silver               |         3 |    262 | 17.2%  | B0       |       0.17  |   0.217 | +0.067 (-0.035 to +0.219) | -0.089 (-0.281 to +0.117) | +0.047 (-0.029 to +0.149) |
| Indian premium over import cost closes by half | India, gold and silver               |         5 |    262 | 35.9%  | B2       |       0.389 |   0.458 | +0.093 (-0.026 to +0.208) | +0.021 (-0.109 to +0.148) | +0.069 (-0.025 to +0.164) |
| Futures mispricing closes by half              | India, MCX                           |         1 |    213 | 71.4%  | B0       |       0.793 |   0.805 | +0.017 (-0.077 to +0.092) | +0.016 (-0.046 to +0.090) | +0.012 (-0.061 to +0.077) |
| Futures mispricing closes by half              | India, MCX                           |         3 |    220 | 94.5%  | B3       |       0.963 |   0.968 | +0.012 (-0.002 to +0.032) | +0.003 (+0.000 to +0.012) | +0.006 (-0.010 to +0.023) |
| Futures mispricing closes by half              | India, MCX                           |         5 |    224 | 98.7%  | B1       |       0.987 |   0.993 | +0.009 (+0.000 to +0.024) | +0.000 (+0.000 to +0.000) | +0.007 (+0.000 to +0.017) |
| Futures mispricing closes by half              | US, COMEX                            |         1 |    229 | 87.8%  | B2       |       0.858 |   0.835 | -0.037 (-0.103 to +0.029) | +0.007 (-0.102 to +0.121) | -0.023 (-0.087 to +0.039) |
| Futures mispricing closes by half              | US, COMEX                            |         3 |    227 | 99.6%  | B3       |       1     |   0.995 | +0.000 (+0.000 to +0.000) | -0.001 (-0.005 to +0.000) | -0.005 (-0.015 to +0.000) |
| Futures mispricing closes by half              | US, COMEX                            |         5 |    227 | 100.0% | B0       |       1     |   1     | +0.000 (+0.000 to +0.000) | +0.000 (+0.000 to +0.000) | +0.000 (+0.000 to +0.000) |

Gain in ROC-AUC (does not depend on how often gaps close):

| target                                         | who                                  |   horizon |   rows | rate   | simple   |   reference |   value | tuning                    | confirmation              | all                       |
|:-----------------------------------------------|:-------------------------------------|----------:|-------:|:-------|:---------|------------:|--------:|:--------------------------|:--------------------------|:--------------------------|
| Unusual premium closes by half                 | India, gold, silver, commodity funds |         1 |   1555 | 19.8%  | B3       |       0.73  |   0.798 | +0.089 (+0.038 to +0.139) | +0.008 (-0.039 to +0.055) | +0.068 (+0.026 to +0.109) |
| Unusual premium closes by half                 | India, gold, silver, commodity funds |         3 |   1545 | 40.4%  | B3       |       0.675 |   0.78  | +0.139 (+0.070 to +0.208) | +0.021 (-0.047 to +0.073) | +0.106 (+0.052 to +0.158) |
| Unusual premium closes by half                 | India, gold, silver, commodity funds |         5 |   1553 | 52.4%  | B2       |       0.647 |   0.768 | +0.151 (+0.067 to +0.218) | +0.052 (-0.047 to +0.202) | +0.121 (+0.042 to +0.187) |
| Unusual premium closes by half                 | India, all other funds               |         1 |   1073 | 44.6%  | B3       |       0.705 |   0.796 | +0.073 (+0.031 to +0.117) | +0.108 (+0.054 to +0.166) | +0.090 (+0.058 to +0.127) |
| Unusual premium closes by half                 | India, all other funds               |         3 |   1070 | 69.4%  | B3       |       0.748 |   0.845 | +0.094 (+0.041 to +0.154) | +0.098 (+0.038 to +0.166) | +0.096 (+0.057 to +0.142) |
| Unusual premium closes by half                 | India, all other funds               |         5 |   1068 | 78.6%  | B2       |       0.793 |   0.868 | +0.042 (-0.008 to +0.109) | +0.173 (+0.094 to +0.277) | +0.075 (+0.038 to +0.119) |
| Unusual premium closes by half                 | US, gold, silver, commodity funds    |         1 |   1897 | 83.6%  | B2       |       0.585 |   0.575 | -0.012 (-0.081 to +0.052) | -0.010 (-0.085 to +0.078) | -0.010 (-0.058 to +0.040) |
| Unusual premium closes by half                 | US, gold, silver, commodity funds    |         3 |   1898 | 99.0%  | B0       |       0.747 |   0.791 | +0.139 (-0.010 to +0.264) | -0.230 (-0.421 to -0.056) | +0.044 (-0.066 to +0.132) |
| Unusual premium closes by half                 | US, gold, silver, commodity funds    |         5 |   1895 | 99.7%  | B3       |       0.89  |   0.977 | +0.111 (+0.088 to +0.140) | -                         | +0.087 (+0.069 to +0.108) |
| Unusual premium closes by half                 | US, all other funds                  |         1 |   1860 | 68.1%  | B2       |       0.657 |   0.695 | +0.027 (-0.003 to +0.058) | +0.059 (-0.003 to +0.117) | +0.038 (+0.011 to +0.066) |
| Unusual premium closes by half                 | US, all other funds                  |         3 |   1858 | 92.2%  | B2       |       0.765 |   0.832 | +0.082 (+0.028 to +0.147) | -0.021 (-0.107 to +0.042) | +0.067 (+0.019 to +0.123) |
| Unusual premium closes by half                 | US, all other funds                  |         5 |   1857 | 96.6%  | B3       |       0.866 |   0.934 | +0.060 (+0.012 to +0.128) | +0.136 (-0.053 to +0.297) | +0.068 (+0.021 to +0.132) |
| Lasting breakdown starts                       | India, all funds                     |         1 |  49262 | 0.3%   | B3       |       0.824 |   0.903 | +0.095 (+0.058 to +0.138) | +0.043 (-0.001 to +0.155) | +0.079 (+0.047 to +0.115) |
| Lasting breakdown starts                       | India, all funds                     |         3 |  47669 | 0.8%   | B3       |       0.818 |   0.887 | +0.082 (+0.051 to +0.116) | +0.038 (+0.002 to +0.133) | +0.069 (+0.042 to +0.100) |
| Lasting breakdown starts                       | India, all funds                     |         5 |  46212 | 1.4%   | B3       |       0.797 |   0.869 | +0.099 (+0.060 to +0.143) | +0.028 (-0.003 to +0.097) | +0.072 (+0.038 to +0.110) |
| Lasting breakdown starts                       | US, all funds                        |         1 |  86776 | 0.0%   | B3       |       0.82  |   0.907 | +0.071 (+0.011 to +0.141) | +0.267 (+0.057 to +0.497) | +0.087 (+0.027 to +0.162) |
| Lasting breakdown starts                       | US, all funds                        |         3 |  86684 | 0.1%   | B3       |       0.808 |   0.906 | +0.096 (+0.029 to +0.166) | +0.157 (+0.013 to +0.324) | +0.098 (+0.038 to +0.164) |
| Lasting breakdown starts                       | US, all funds                        |         5 |  86592 | 0.1%   | B3       |       0.805 |   0.898 | +0.093 (+0.020 to +0.168) | +0.129 (+0.007 to +0.270) | +0.094 (+0.033 to +0.159) |
| Indian premium over import cost closes by half | India, gold and silver               |         1 |    262 | 2.7%   | B0       |       0.58  |   0.539 | -0.060 (-0.274 to +0.118) | +0.082 (-0.106 to +0.351) | -0.041 (-0.191 to +0.099) |
| Indian premium over import cost closes by half | India, gold and silver               |         3 |    262 | 17.2%  | B0       |       0.5   |   0.555 | +0.108 (-0.090 to +0.331) | -0.060 (-0.215 to +0.352) | +0.055 (-0.083 to +0.217) |
| Indian premium over import cost closes by half | India, gold and silver               |         5 |    262 | 35.9%  | B2       |       0.515 |   0.599 | +0.131 (+0.014 to +0.218) | -0.054 (-0.272 to +0.193) | +0.084 (-0.029 to +0.191) |
| Futures mispricing closes by half              | India, MCX                           |         1 |    213 | 71.4%  | B0       |       0.629 |   0.61  | -0.011 (-0.144 to +0.091) | +0.005 (-0.136 to +0.160) | -0.019 (-0.120 to +0.071) |
| Futures mispricing closes by half              | India, MCX                           |         3 |    220 | 94.5%  | B-RULE   |       0.619 |   0.605 | +0.065 (-0.113 to +0.277) | +0.189 (+0.065 to +0.307) | -0.014 (-0.170 to +0.162) |
| Futures mispricing closes by half              | India, MCX                           |         5 |    224 | 98.7%  | B1       |       0.492 |   0.609 | +0.167 (-0.048 to +0.375) | -                         | +0.116 (-0.030 to +0.265) |
| Futures mispricing closes by half              | US, COMEX                            |         1 |    229 | 87.8%  | B1       |       0.413 |   0.376 | -0.105 (-0.251 to +0.053) | +0.161 (-0.113 to +0.442) | -0.037 (-0.179 to +0.114) |
| Futures mispricing closes by half              | US, COMEX                            |         3 |    227 | 99.6%  | B3       |       0.978 |   0.312 | -                         | -0.092 (-0.182 to -0.007) | -0.666 (-0.759 to -0.548) |
| Futures mispricing closes by half              | US, COMEX                            |         5 |    227 | 100.0% | B0       |     nan     | nan     | -                         | -                         | -                         |

### Change of the premium in bps, unusual days

`gain`: how much smaller the error (pinball loss) is than that of B-AR.

| who                                  |   horizon |   rows |   error B-AR |   error model | tuning              | confirmation        | gain, all           | inside the range (80% wanted)   |
|:-------------------------------------|----------:|-------:|-------------:|--------------:|:--------------------|:--------------------|:--------------------|:--------------------------------|
| India, gold, silver, commodity funds |         1 |   1555 |       30.493 |        26.522 | +13% (+8% to +20%)  | +11% (+3% to +27%)  | +13% (+8% to +19%)  | 79%                             |
| India, gold, silver, commodity funds |         3 |   1559 |       38.484 |        33.832 | +13% (+9% to +18%)  | +6% (-3% to +27%)   | +12% (+7% to +17%)  | 80%                             |
| India, gold, silver, commodity funds |         5 |   1564 |       41.266 |        36.982 | +12% (+8% to +17%)  | +3% (-7% to +21%)   | +10% (+5% to +15%)  | 81%                             |
| India, all other funds               |         1 |   1073 |       51.709 |        38.222 | +28% (+21% to +35%) | +22% (+15% to +28%) | +26% (+21% to +32%) | 80%                             |
| India, all other funds               |         3 |   1076 |       60.156 |        45.113 | +29% (+20% to +36%) | +17% (+13% to +22%) | +25% (+19% to +32%) | 76%                             |
| India, all other funds               |         5 |   1071 |       65.341 |        50.011 | +28% (+17% to +38%) | +15% (+10% to +19%) | +23% (+16% to +31%) | 73%                             |
| US, gold, silver, commodity funds    |         1 |   1897 |       20.181 |        17.604 | +15% (+10% to +20%) | +5% (+2% to +11%)   | +13% (+9% to +17%)  | 80%                             |
| US, gold, silver, commodity funds    |         3 |   1898 |       20.257 |        16.55  | +21% (+17% to +26%) | +9% (+5% to +13%)   | +18% (+15% to +22%) | 79%                             |
| US, gold, silver, commodity funds    |         5 |   1894 |       20.894 |        16.667 | +24% (+20% to +29%) | +8% (+5% to +12%)   | +20% (+16% to +24%) | 81%                             |
| US, all other funds                  |         1 |   1860 |       22.554 |        21.765 | +4% (+1% to +8%)    | +1% (-2% to +6%)    | +3% (+1% to +7%)    | 81%                             |
| US, all other funds                  |         3 |   1858 |       21.466 |        20.866 | +2% (-1% to +5%)    | +6% (+4% to +9%)    | +3% (+0% to +6%)    | 80%                             |
| US, all other funds                  |         5 |   1857 |       19.746 |        19.074 | +3% (+1% to +6%)    | +3% (-1% to +7%)    | +3% (+1% to +6%)    | 84%                             |

## 4. Warnings of lasting breakdowns

Levels are set on all development forecasts so that the alert limits hold (HIGH one alert day per fund and quarter, WATCH one a
month):

| who              |   horizon |   WATCH |   HIGH |
|:-----------------|----------:|--------:|-------:|
| India, all funds |         1 |  0.0111 | 0.0316 |
| India, all funds |         3 |  0.0335 | 0.089  |
| India, all funds |         5 |  0.056  | 0.1468 |
| US, all funds    |         1 |  0.0033 | 0.0088 |
| US, all funds    |         3 |  0.0097 | 0.0258 |
| US, all funds    |         5 |  0.0161 | 0.0422 |

| who              |   horizon | level   | B2             | B3             | model: warned, days ahead   | model, share (95% range)   |
|:-----------------|----------:|:--------|:---------------|:---------------|:----------------------------|:---------------------------|
| India, all funds |         1 | HIGH    | 23 of 136, 1 d | 29 of 136, 1 d | 51 of 136, 1 d              | 38% (25% to 49%)           |
| India, all funds |         1 | WATCH   | 59 of 136, 1 d | 52 of 136, 1 d | 85 of 136, 1 d              | 62% (50% to 74%)           |
| India, all funds |         3 | HIGH    | 22 of 141, 2 d | 33 of 141, 3 d | 62 of 141, 3 d              | 44% (30% to 58%)           |
| India, all funds |         3 | WATCH   | 73 of 141, 3 d | 65 of 141, 3 d | 96 of 141, 3 d              | 68% (54% to 79%)           |
| India, all funds |         5 | HIGH    | 34 of 141, 3 d | 37 of 141, 4 d | 66 of 141, 3 d              | 47% (33% to 60%)           |
| India, all funds |         5 | WATCH   | 76 of 141, 4 d | 70 of 141, 4 d | 102 of 141, 4 d             | 72% (59% to 83%)           |
| US, all funds    |         1 | HIGH    | 3 of 19, 1 d   | 4 of 19, 1 d   | 2 of 19, 1 d                | 11% (0% to 30%)            |
| US, all funds    |         1 | WATCH   | 6 of 19, 1 d   | 5 of 19, 1 d   | 8 of 19, 1 d                | 42% (17% to 65%)           |
| US, all funds    |         3 | HIGH    | 6 of 19, 3 d   | 5 of 19, 2 d   | 3 of 19, 3 d                | 16% (0% to 39%)            |
| US, all funds    |         3 | WATCH   | 8 of 19, 2 d   | 7 of 19, 3 d   | 12 of 19, 3 d               | 63% (39% to 83%)           |
| US, all funds    |         5 | HIGH    | 5 of 19, 3 d   | 6 of 19, 4 d   | 3 of 19, 5 d                | 16% (0% to 39%)            |
| US, all funds    |         5 | WATCH   | 8 of 19, 4 d   | 7 of 19, 5 d   | 12 of 19, 3 d               | 63% (39% to 83%)           |

Indian gold and silver funds alone, gain over B3:

| measure   |   horizon |   reference |   value | tuning                    | confirmation              | all                       |
|:----------|----------:|------------:|--------:|:--------------------------|:--------------------------|:--------------------------|
| PR-AUC    |         1 |       0.03  |   0.043 | +0.020 (+0.007 to +0.032) | -0.252 (-0.253 to +0.002) | +0.012 (-0.037 to +0.029) |
| PR-AUC    |         3 |       0.067 |   0.095 | +0.040 (+0.019 to +0.062) | -0.250 (-0.310 to +0.008) | +0.028 (-0.014 to +0.058) |
| PR-AUC    |         5 |       0.096 |   0.126 | +0.056 (+0.028 to +0.088) | -0.225 (-0.296 to -0.000) | +0.030 (-0.030 to +0.074) |
| ROC-AUC   |         1 |       0.823 |   0.884 | +0.079 (+0.035 to +0.124) | +0.010 (-0.039 to +0.073) | +0.061 (+0.025 to +0.100) |
| ROC-AUC   |         3 |       0.814 |   0.861 | +0.062 (+0.030 to +0.095) | +0.008 (-0.032 to +0.066) | +0.047 (+0.018 to +0.080) |
| ROC-AUC   |         5 |       0.782 |   0.835 | +0.087 (+0.044 to +0.135) | -0.019 (-0.078 to +0.002) | +0.053 (+0.012 to +0.095) |

## 5. Scorecard or gradient-boosted trees?

The trees replace the scorecard only if they are clearly better on the tuning years, not worse on the confirmation years and
well calibrated. Gain of the trees over the scorecard in PR-AUC:

| target                         | who                                  |   horizon | tuning years              |   confirmation years |   slope | used   |
|:-------------------------------|:-------------------------------------|----------:|:--------------------------|---------------------:|--------:|:-------|
| Lasting breakdown starts       | India, all funds                     |         1 | -0.003 (-0.013 to +0.007) |               -0.012 |   1.135 | card   |
| Lasting breakdown starts       | India, all funds                     |         3 | -0.009 (-0.023 to +0.004) |                0.012 |   1.084 | card   |
| Lasting breakdown starts       | India, all funds                     |         5 | -0.013 (-0.032 to +0.002) |                0.018 |   1.028 | card   |
| Lasting breakdown starts       | US, all funds                        |         1 | +0.001 (-0.000 to +0.018) |                0     |   0.89  | card   |
| Lasting breakdown starts       | US, all funds                        |         3 | +0.004 (-0.000 to +0.022) |                0     |   0.88  | card   |
| Lasting breakdown starts       | US, all funds                        |         5 | +0.008 (-0.000 to +0.028) |                0     |   0.848 | card   |
| Unusual premium closes by half | India, gold, silver, commodity funds |         1 | -0.007 (-0.031 to +0.015) |               -0.001 |   1     | card   |
| Unusual premium closes by half | India, gold, silver, commodity funds |         3 | +0.002 (-0.008 to +0.012) |                0.007 |   0.951 | card   |
| Unusual premium closes by half | India, gold, silver, commodity funds |         5 | +0.002 (-0.007 to +0.010) |                0.006 |   0.926 | card   |
| Unusual premium closes by half | India, all other funds               |         1 | -0.013 (-0.036 to +0.012) |               -0.006 |   1.174 | card   |
| Unusual premium closes by half | India, all other funds               |         3 | +0.003 (-0.010 to +0.018) |               -0.005 |   1.34  | card   |
| Unusual premium closes by half | India, all other funds               |         5 | +0.005 (-0.004 to +0.015) |                0.003 |   1.452 | card   |
| Unusual premium closes by half | US, gold, silver, commodity funds    |         1 | -0.018 (-0.039 to +0.007) |               -0.006 |   0.505 | card   |
| Unusual premium closes by half | US, gold, silver, commodity funds    |         3 | +0.001 (-0.001 to +0.003) |                0.002 |   1.26  | card   |
| Unusual premium closes by half | US, gold, silver, commodity funds    |         5 | -0.000 (-0.000 to +0.000) |               -0     |   2.007 | card   |
| Unusual premium closes by half | US, all other funds                  |         1 | -0.002 (-0.022 to +0.022) |               -0.013 |   0.775 | card   |
| Unusual premium closes by half | US, all other funds                  |         3 | -0.005 (-0.010 to -0.001) |               -0.002 |   1.212 | card   |
| Unusual premium closes by half | US, all other funds                  |         5 | -0.001 (-0.001 to +0.000) |               -0.001 |   1.72  | card   |

## 6. Can the percentages be taken at face value?

`ece`: average distance between forecast and outcome. `slope`: 1 is ideal; below 1 the forecasts are too extreme.

| target                                         | who                                  |   horizon |   ece, tuning years |   slope, tuning years |   ece, confirmation years |   slope, confirmation years |   ece, all |   slope, all |
|:-----------------------------------------------|:-------------------------------------|----------:|--------------------:|----------------------:|--------------------------:|----------------------------:|-----------:|-------------:|
| Futures mispricing closes by half              | India, MCX                           |         1 |               0.079 |                 0.918 |                     0.128 |                       0.943 |      0.071 |        0.822 |
| Futures mispricing closes by half              | India, MCX                           |         3 |               0.068 |               nan     |                     0.047 |                       9.831 |      0.05  |      nan     |
| Futures mispricing closes by half              | India, MCX                           |         5 |               0.019 |               nan     |                     0.014 |                     nan     |      0.017 |      nan     |
| Futures mispricing closes by half              | US, COMEX                            |         1 |               0.114 |                -4.805 |                     0.126 |                       4.835 |      0.07  |       -3.17  |
| Futures mispricing closes by half              | US, COMEX                            |         3 |               0.008 |               nan     |                     0.017 |                     nan     |      0.01  |       -2.451 |
| Futures mispricing closes by half              | US, COMEX                            |         5 |               0     |               nan     |                     0     |                     nan     |      0     |      nan     |
| Indian premium over import cost closes by half | India, gold and silver               |         1 |               0.05  |                -0.405 |                     0.057 |                       5.598 |      0.034 |        0.286 |
| Indian premium over import cost closes by half | India, gold and silver               |         3 |               0.12  |                 0.355 |                     0.139 |                       1.55  |      0.13  |        0.417 |
| Indian premium over import cost closes by half | India, gold and silver               |         5 |               0.124 |                 0.777 |                     0.156 |                       1.015 |      0.113 |        0.636 |
| Unusual premium closes by half                 | India, gold, silver, commodity funds |         1 |               0.018 |                 0.958 |                     0.055 |                       0.891 |      0.023 |        0.93  |
| Unusual premium closes by half                 | India, gold, silver, commodity funds |         3 |               0.033 |                 1.059 |                     0.1   |                       0.654 |      0.034 |        0.92  |
| Unusual premium closes by half                 | India, gold, silver, commodity funds |         5 |               0.044 |                 1.024 |                     0.076 |                       0.658 |      0.047 |        0.909 |
| Unusual premium closes by half                 | India, all other funds               |         1 |               0.059 |                 0.821 |                     0.067 |                       1.234 |      0.053 |        0.964 |
| Unusual premium closes by half                 | India, all other funds               |         3 |               0.05  |                 0.993 |                     0.108 |                       1.325 |      0.059 |        1.101 |
| Unusual premium closes by half                 | India, all other funds               |         5 |               0.041 |                 1.187 |                     0.111 |                       1.261 |      0.065 |        1.197 |
| Unusual premium closes by half                 | US, gold, silver, commodity funds    |         1 |               0.058 |                 0.425 |                     0.04  |                       0.311 |      0.051 |        0.392 |
| Unusual premium closes by half                 | US, gold, silver, commodity funds    |         3 |               0.033 |                 1.253 |                     0.018 |                      -1.369 |      0.027 |        1.177 |
| Unusual premium closes by half                 | US, gold, silver, commodity funds    |         5 |               0.022 |                 1.802 |                     0.012 |                     nan     |      0.018 |        1.875 |
| Unusual premium closes by half                 | US, all other funds                  |         1 |               0.062 |                 0.676 |                     0.054 |                       0.934 |      0.049 |        0.725 |
| Unusual premium closes by half                 | US, all other funds                  |         3 |               0.026 |                 1.109 |                     0.027 |                       1.228 |      0.017 |        1.127 |
| Unusual premium closes by half                 | US, all other funds                  |         5 |               0.022 |                 1.682 |                     0.02  |                       0.999 |      0.019 |        1.598 |
| Lasting breakdown starts                       | India, all funds                     |         1 |               0.001 |                 0.867 |                     0.001 |                       1.255 |      0     |        0.946 |
| Lasting breakdown starts                       | India, all funds                     |         3 |               0.002 |                 0.819 |                     0.003 |                       1.192 |      0.001 |        0.897 |
| Lasting breakdown starts                       | India, all funds                     |         5 |               0.004 |                 0.783 |                     0.006 |                       1.03  |      0.002 |        0.844 |
| Lasting breakdown starts                       | US, all funds                        |         1 |               0.001 |                 0.776 |                     0     |                       0.638 |      0.001 |        0.778 |
| Lasting breakdown starts                       | US, all funds                        |         3 |               0.002 |                 0.761 |                     0.001 |                       0.718 |      0.002 |        0.774 |
| Lasting breakdown starts                       | US, all funds                        |         5 |               0.003 |                 0.705 |                     0.001 |                       0.842 |      0.002 |        0.74  |

## 7. What each group of signals adds

Loss in ROC-AUC when a group is left out (above 0 = the group helps; signals overlap, so losses are small).

| target                         | who                                  | without                     |   tuning |   confirmation |    all |
|:-------------------------------|:-------------------------------------|:----------------------------|---------:|---------------:|-------:|
| Unusual premium closes by half | India, gold, silver, commodity funds | how long the gap has lasted |    0.047 |          0.035 |  0.043 |
| Unusual premium closes by half | India, gold, silver, commodity funds | other funds                 |   -0.007 |         -0.009 | -0.009 |
| Unusual premium closes by half | India, gold, silver, commodity funds | price of the metal in India |    0.003 |         -0.003 |  0.001 |
| Unusual premium closes by half | India, gold, silver, commodity funds | what happened today         |   -0     |         -0.007 | -0.001 |
| Unusual premium closes by half | India, all other funds               | how long the gap has lasted |    0.01  |          0.034 |  0.027 |
| Unusual premium closes by half | India, all other funds               | other funds                 |    0.039 |         -0.003 |  0.014 |
| Unusual premium closes by half | India, all other funds               | what happened today         |   -0.004 |          0.006 |  0.002 |
| Unusual premium closes by half | US, gold, silver, commodity funds    | how long the gap has lasted |    0.097 |        nan     |  0.073 |
| Unusual premium closes by half | US, gold, silver, commodity funds    | other funds                 |   -0.002 |        nan     | -0.002 |
| Unusual premium closes by half | US, gold, silver, commodity funds    | price of the metal in India |    0     |        nan     |  0     |
| Unusual premium closes by half | US, gold, silver, commodity funds    | what happened today         |   -0.002 |        nan     | -0.002 |
| Unusual premium closes by half | US, all other funds                  | how long the gap has lasted |    0.083 |          0.109 |  0.079 |
| Unusual premium closes by half | US, all other funds                  | other funds                 |   -0     |         -0.001 | -0     |
| Unusual premium closes by half | US, all other funds                  | price of the metal in India |    0     |          0     |  0     |
| Unusual premium closes by half | US, all other funds                  | what happened today         |   -0     |          0.006 |  0     |
| Lasting breakdown starts       | India, all funds                     | how near the limit          |    0.138 |          0.086 |  0.114 |
| Lasting breakdown starts       | India, all funds                     | last days                   |    0.002 |          0     |  0.001 |
| Lasting breakdown starts       | India, all funds                     | price of the metal in India |    0.002 |          0.006 |  0.002 |
| Lasting breakdown starts       | India, all funds                     | stress in world markets     |    0.003 |          0.017 |  0.006 |
| Lasting breakdown starts       | India, all funds                     | trading costs of the fund   |    0.004 |          0.001 |  0.006 |
| Lasting breakdown starts       | US, all funds                        | how near the limit          |    0.092 |         -0.033 |  0.058 |
| Lasting breakdown starts       | US, all funds                        | last days                   |    0     |          0     |  0     |
| Lasting breakdown starts       | US, all funds                        | stress in world markets     |   -0.003 |          0.011 |  0.002 |

## 8. Year by year: Indian gold and silver, 5 days

|   year |   rows |   rate |   forecast |   roc_auc |   roc_auc_simple |
|-------:|-------:|-------:|-----------:|----------:|-----------------:|
|   2014 |      5 |   0.4  |       0.21 |      0    |             0.67 |
|   2015 |    152 |   0.49 |       0.65 |      0.72 |             0.67 |
|   2016 |    259 |   0.27 |       0.34 |      0.75 |             0.73 |
|   2017 |     42 |   0.88 |       0.77 |      0.57 |             0.59 |
|   2018 |    120 |   0.98 |       0.83 |      0.6  |             0.53 |
|   2019 |    393 |   0.44 |       0.48 |      0.7  |             0.7  |
|   2020 |    172 |   0.71 |       0.62 |      0.61 |             0.58 |
|   2021 |     43 |   0.53 |       0.65 |      1    |             0.89 |
|   2022 |    292 |   0.48 |       0.51 |      0.68 |             0.64 |
|   2023 |     75 |   0.73 |       0.67 |      0.42 |             0.43 |

Points between the best and the worst group of each signal, by the year the card was made for (a steady card has similar rows):

| signal                                                                                              |   2014 |   2015 |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |
|:----------------------------------------------------------------------------------------------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| Indian metal dear against import cost (or cheap, if the fund is cheap), in units of its usual swing |      0 |      2 |      4 |      8 |      9 |      6 |      6 |      4 |      4 |      9 |
| days in a row on which at least half of today's gap was already there                               |      7 |     10 |     11 |     13 |     13 |     20 |     18 |     17 |     19 |     20 |
| how much of a gap was still there the next day, average of 20 days (1 = all of it)                  |     48 |     54 |     47 |     53 |     52 |     46 |     48 |     46 |     47 |     44 |
| how often the premium crossed its normal level in 20 days                                           |     18 |      8 |     29 |     26 |     29 |     27 |     22 |     23 |     26 |     21 |
| share of the gap that appeared today                                                                |     26 |     23 |     24 |     25 |     26 |     21 |     21 |     23 |     24 |     24 |
| usual size of the gaps in the group over 20 days, bps                                               |     71 |     59 |     46 |     28 |     25 |     35 |     35 |     45 |     40 |     34 |
| share of the other funds with an unusual gap on the same side                                       |      0 |      1 |      6 |     12 |     11 |      9 |     10 |      6 |      6 |      9 |
| how often in the last 60 days the premium moved by half of today's gap towards normal within 1 day  |      2 |      0 |      0 |      2 |      4 |      3 |      5 |      4 |      6 |      4 |

## 9. Attempts per question

| family   | market   | pool   |   configurations tried |
|:---------|:---------|:-------|-----------------------:|
| bas_rev  | IN       | mcx    |                      1 |
| bas_rev  | US       | comex  |                      1 |
| dprem_e  | IN       | core   |                     19 |
| dprem_e  | IN       | other  |                      1 |
| dprem_e  | US       | core   |                      1 |
| dprem_e  | US       | other  |                      1 |
| lp_rev   | IN       | metals |                      1 |
| rev      | IN       | core   |                    429 |
| rev      | IN       | other  |                      6 |
| rev      | US       | core   |                      6 |
| rev      | US       | other  |                      6 |
| y        | IN       | all    |                    892 |
| y        | US       | all    |                     10 |

*Model estimate for internal research. Not investment advice.*
