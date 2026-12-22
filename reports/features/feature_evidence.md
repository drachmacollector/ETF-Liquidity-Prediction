# Which signals matter? First evidence (P15)

*Model estimate for internal research. Not investment advice.* Development data only (US to 2019, India to 2023). One feature at a time; the models of P17 combine them. Built by `esw report evidence`; all features: `feature_evidence.csv`.

**How to read it.** `auc`: 0.50 = no information, 0.60 = useful, 0.70 = strong. `corr`: rank correlation with the outcome, with a 95% range. `same_sign_years`: share of years in which the effect points the same way. `survives`: still clear after allowing for the number of signals tried, and stable over the years. Signals with a side (dear or cheap) are turned so that + means "in favour of the trade".

## Closes: India gold and silver

2,856 days, 54% closed. 98 signals tried, **11 survive**.

| feature               | meaning                                                                                     |   auc |   corr |   low |   high |   same_sign_years | survives   |
|:----------------------|:--------------------------------------------------------------------------------------------|------:|-------:|------:|-------:|------------------:|:-----------|
| f1_n_absz_gt2_5       | days with \|z\| > 2 in the last 5                                                           |  0.26 |  -0.43 | -0.52 |  -0.33 |              0.71 | True       |
| f1_z_mean5            | mean z over 5 days                                                                          |  0.26 |  -0.41 | -0.52 |  -0.31 |              0.79 | True       |
| f6_wf_spot_to_future  | near MCX future against the Indian spot price, 5-day median (gold and silver ETFs)          |  0.73 |   0.4  |  0.26 |   0.55 |              0.7  | True       |
| f1_n_absz_gt2_20      | days with \|z\| > 2 in the last 20                                                          |  0.27 |  -0.39 | -0.5  |  -0.28 |              0.86 | True       |
| f1_z_mean20           | mean z over 20 days                                                                         |  0.28 |  -0.38 | -0.5  |  -0.25 |              0.71 | True       |
| f6_lp_z               | f6_lp_med5 standardised vs own 250                                                          |  0.29 |  -0.37 | -0.51 |  -0.22 |              0.71 | True       |
| f1_sign_consistency5  | share of the last 5 days with sign(dev) equal to today's                                    |  0.34 |  -0.35 | -0.44 |  -0.26 |              0.79 | True       |
| f6_lp_med5            | Layer-1 local premium, 5-day median (India gold/silver; US gold: COMEX vs NAV-implied)      |  0.31 |  -0.33 | -0.5  |  -0.16 |              0.5  | False      |
| f1_rt_dd_count20      | real-time threshold crossings \|dev\| >= max(ABS_FLOOR, K*s) in the last 20 days (unfrozen) |  0.31 |  -0.33 | -0.48 |  -0.18 |              0.71 | True       |
| f6_lp_chg20           | change in f6_lp_med5 over 20 days                                                           |  0.31 |  -0.33 | -0.49 |  -0.16 |              0.64 | False      |
| f11_mispr_z           | future against fair value (spot + interest), in units of its own noise                      |  0.68 |   0.31 |  0.21 |   0.4  |              0.67 | False      |
| f1_prem_bps_abs_level | \|prem(t)\| in bps                                                                          |  0.32 |  -0.3  | -0.46 |  -0.15 |              0.57 | False      |

## Closes: US commodity

2,232 days, 99% closed. 101 signals tried, **0 survive**.

| feature              | meaning                                                                                     |   auc |   corr |   low |   high |   same_sign_years | survives   |
|:---------------------|:--------------------------------------------------------------------------------------------|------:|-------:|------:|-------:|------------------:|:-----------|
| f6_roll_yield        | (front - second)/front x 12 for futures funds (EIA curve; null after 2024-04-05, D-017)     |  0.99 |   0.3  |  0.04 |   0.56 |              1    | False      |
| f11_curve_carry      | term slope minus the T-bill yield: below 0 = futures cheap to hold                          |  0.01 |  -0.25 | -0.48 |  -0.03 |              1    | False      |
| f11_slope            | next contract against near contract; no COMEX (front month only)                            |  0.01 |  -0.25 | -0.48 |  -0.03 |              1    | False      |
| f3_constraint_active | an active creation/subscription constraint applies to the instrument (known by τ(t))        |  0.42 |  -0.23 | -0.46 |  -0.01 |              0    | False      |
| f11_basis_vol20      | standard deviation of daily changes of the mispricing over 20 days                          |  0.02 |  -0.19 | -0.36 |  -0.02 |              1    | False      |
| f1_sign_consistency5 | share of the last 5 days with sign(dev) equal to today's                                    |  0.1  |  -0.17 | -0.28 |  -0.06 |              1    | False      |
| f11_mispr_med5       | future against fair value, 5-day median                                                     |  0.08 |  -0.17 | -0.37 |   0.03 |              1    | False      |
| f11_carry_spr        | yield implied by future and spot minus the T-bill yield, 5-day median                       |  0.08 |  -0.17 | -0.38 |   0.05 |              1    | False      |
| f1_z_mean20          | mean z over 20 days                                                                         |  0.09 |  -0.16 | -0.3  |  -0.03 |              1    | False      |
| f1_z_mean5           | mean z over 5 days                                                                          |  0.1  |  -0.16 | -0.29 |  -0.04 |              1    | False      |
| f1_rt_dd_count20     | real-time threshold crossings \|dev\| >= max(ABS_FLOOR, K*s) in the last 20 days (unfrozen) |  0.19 |  -0.16 | -0.36 |   0.04 |              0.67 | False      |
| f8_us_credit_chg20   | 20-day change in Baa-10y spread                                                             |  0.86 |   0.15 | -0.01 |   0.31 |              0.67 | False      |

## Earns: Indian gold and silver against the MCX future

1,318 signal days (overlapping trades). 97 signals tried, **2 survive**.

| feature               | meaning                                                                                          |   corr |   low |   high |   same_sign_years | survives   |
|:----------------------|:-------------------------------------------------------------------------------------------------|-------:|------:|-------:|------------------:|:-----------|
| f1_prem_bps_abs_level | \|prem(t)\| in bps                                                                               |   0.28 |  0.14 |   0.42 |              0.78 | True       |
| f6_duty_change_recent | change of the import duty during the last 20 trading days (in force = already announced), else 0 |   0.27 |  0.04 |   0.49 |              0.5  | False      |
| f8_breadth_absz_gt2   | share of eligible instruments in the market with \|z\| > 2 today                                 |   0.25 |  0.08 |   0.42 |              0.44 | False      |
| f12_policy_spread     | US 3-month minus Indian 91-day T-bill yield                                                      |  -0.24 | -0.41 |  -0.06 |              0.33 | False      |
| f1_local_gap_bps      | ETF price against Indian metal at the same hour, relative to its median over the 60 days before  |   0.23 |  0.12 |   0.35 |              0.78 | True       |
| f1_z_mean5            | mean z over 5 days                                                                               |   0.23 |  0.07 |   0.38 |              0.67 | False      |
| f1_absz_max5          | max \|z\| over 5 days                                                                            |   0.21 |  0.04 |   0.38 |              0.67 | False      |
| f6_nav_rv20           | realised volatility of NAV returns over 20 days (annualised)                                     |   0.21 |  0.04 |   0.38 |              0.56 | False      |
| f7_peer_z_dispersion  | interquartile range of peers' z                                                                  |   0.21 |  0.04 |   0.37 |              0.33 | False      |
| f5_corr_px_nav20      | rolling 20-day correlation of price and NAV returns                                              |  -0.2  | -0.34 |  -0.06 |              0.78 | False      |
| f12_us_bill           | US 3-month T-bill yield                                                                          |  -0.2  | -0.36 |  -0.04 |              0.56 | False      |
| f1_absz_max20         | max \|z\| over 20 days                                                                           |   0.2  |  0.02 |   0.38 |              0.56 | False      |

## In plain words

- **India, does the gap close?** A new gap usually closes, an old one usually stays. The days the gap has already lasted say more than its size. A gap that comes from Indian gold itself being dear or cheap against import cost also tends to stay.
- **India, does the trade earn?** Closing and earning are different things. Two signals hold up for earnings: the size of the premium, and how far the ETF is from Indian metal (not from its NAV). Few signals, small sample: a lead for P17, not a result.
- **US:** almost every unusual gap closes within 5 days, so there is nothing left to predict, and nothing to earn a day later.
- Trades overlap and features overlap, so the counts overstate how much separate evidence there is.
