# Feature EDA (P10)

For interpretation in P12, not for selection. No label is used here.

## Medians by market and asset class

| feature                   | market   |       bond |   commodity_futures |   commodity_physical |   dom_equity |   intl_equity |
|:--------------------------|:---------|-----------:|--------------------:|---------------------:|-------------:|--------------:|
| f1_z                      | US       |  -0.034    |            0        |             0        |     0.00577  |     -0.000721 |
| f1_abs_z                  | US       |   0.631    |            0.685    |             0.694    |     0.448    |      0.658    |
| f1_excess_bps_rel         | US       |   0        |            0        |             0        |     0        |      0        |
| f1_z_mean5                | US       |  -0.0462   |           -0.00128  |             0.00447  |    -0.000616 |     -0.0191   |
| f1_z_mean20               | US       |  -0.0535   |            0.000718 |            -0.00701  |    -0.00631  |     -0.0287   |
| f1_absz_max5              | US       |   1.37     |            1.59     |             1.79     |     1.08     |      1.51     |
| f1_absz_max20             | US       |   2.14     |            2.56     |             2.96     |     1.7      |      2.37     |
| f1_n_absz_gt2_5           | US       |   0        |            0        |             0        |     0        |      0        |
| f1_n_absz_gt2_20          | US       |   1        |            1        |             2        |     0        |      1        |
| f1_sign_consistency5      | US       |   0.8      |            0.6      |             0.6      |     0.6      |      0.6      |
| f1_z_slope5               | US       |  -0.00419  |           -0.000909 |            -0.00478  |     0.00269  |     -0.00653  |
| f1_days_since_absz_gt3    | US       |  64        |           53        |            21        |   174        |     44        |
| f1_rt_dd_count20          | US       |   0        |            0        |             0        |     0        |      0        |
| f1_prem_std20_rel         | US       |   0.865    |            1.04     |             1.18     |     0.71     |      0.962    |
| f1_band_width_rel         | US       |   4.7      |            4.93     |             5.21     |     3.22     |      4.76     |
| f1_prem_bps_abs_level     | US       |  17.2      |           17.9      |            37        |     2.69     |     34        |
| f2_so_chg1                | US       |   0        |            0        |             0        |     0        |      0        |
| f2_so_chg5                | US       |   0.0031   |            0        |             5.86e-09 |     0.000962 |      0        |
| f2_so_chg20               | US       |   0.0151   |           -0.00412  |             0.00697  |     0.00438  |      0        |
| f2_so_chg20_z             | US       |  -0.124    |           -0.0374   |            -0.0984   |    -0.0623   |     -0.104    |
| f2_so_chg20_pctile        | US       |   0.369    |            0.457    |             0.392    |     0.487    |      0.435    |
| f2_prem_no_creation5      | US       |   0        |            0        |             0        |     0        |      0        |
| f2_disc_no_redemption5    | US       |   0        |            0        |             0        |     0        |      0        |
| f2_creation_on_prem20     | US       |   0        |            0        |             0        |     0        |      0        |
| f2_so_flat_days20         | US       |   5        |            8        |             6        |     1        |     15        |
| f3_reg_headroom_pct       | US       | nan        |          nan        |           nan        |   nan        |    nan        |
| f3_headroom_days          | US       | nan        |          nan        |           nan        |   nan        |    nan        |
| f3_constraint_active      | US       |   0        |            0        |             0        |     0        |      0        |
| f3_constraint_age         | US       | nan        |           19        |            30.5      |   nan        |    nan        |
| f3_peer_constraint_active | US       |   0        |            0        |             0        |     0        |      0        |
| f4_edge_spread21          | US       |  13.3      |           51.7      |            35.6      |    29.5      |     45.8      |
| f4_edge_spread21_z        | US       |  -0.254    |           -0.175    |            -0.0913   |    -0.206    |     -0.211    |
| f4_amihud20_log           | US       | -25.4      |          -20.1      |           -24.1      |   -26.8      |    -23.5      |
| f4_amihud20_z             | US       |  -0.491    |           -0.0284   |            -0.442    |    -0.296    |     -0.317    |
| f4_hl_range5_z            | US       |  -0.316    |           -0.253    |            -0.213    |    -0.285    |     -0.278    |
| f4_volume_z               | US       |   0.00756  |           -0.0451   |            -0.0654   |    -0.0668   |     -0.0105   |
| f4_zero_vol_days20        | US       |   0        |            0        |             0        |     0        |      0        |
| f4_stale_close_flag       | US       |   0        |            0        |             0        |     0        |      0        |
| f5_div_bps                | US       |  -0.151    |            0        |             0        |     0        |     -0.441    |
| f5_absdiv_mean5_z         | US       |  -0.288    |           -0.261    |            -0.193    |    -0.255    |     -0.286    |
| f5_nav_unchanged_run      | US       |   0        |            0        |             0        |     0        |      0        |
| f5_corr_px_nav20          | US       |   0.828    |            0.966    |             0.607    |     0.998    |      0.844    |
| f5_lead_corr60            | US       |   0.168    |            0.0147   |             0.372    |    -0.0514   |      0.169    |
| f5_home_closed_today      | US       |   0        |            0        |             0        |     0        |      0        |
| f5_home_closed_next       | US       |   0        |            0        |             0        |     0        |      0        |
| f5_unsched_closure_active | US       |   0        |            0        |             0        |     0        |      0        |
| f5_post_strike_move_abs   | US       | nan        |          nan        |            32        |   nan        |    nan        |
| f6_nav_rv5                | US       |   0.0367   |            0.211    |             0.155    |     0.131    |      0.176    |
| f6_nav_rv20               | US       |   0.0418   |            0.233    |             0.167    |     0.142    |      0.194    |
| f6_nav_rv_ratio           | US       |   0.806    |            0.869    |             0.869    |     0.868    |      0.86     |
| f6_nav_dd20               | US       |  -0.00598  |           -0.0302   |            -0.0225   |    -0.0114   |     -0.0234   |
| f6_nav_absret_max5        | US       |   0.00413  |            0.0224   |             0.017    |     0.0139   |      0.019    |
| f6_und_rv20_z             | US       | nan        |           -0.263    |            -0.18     |    -0.282    |     -0.262    |
| f6_und_ret5               | US       | nan        |            0.00212  |             0.00301  |     0.00374  |      0.0032   |
| f6_roll_yield             | US       | nan        |           -0.0592   |           nan        |   nan        |    nan        |
| f6_lp_med5                | US       | nan        |          nan        |             9.53     |   nan        |    nan        |
| f6_lp_chg20               | US       | nan        |          nan        |            -1.8      |   nan        |    nan        |
| f6_lp_z                   | US       | nan        |          nan        |            -0.0271   |   nan        |    nan        |
| f7_turnover_surge5        | US       |   1.08     |            1.12     |             1.07     |     1.04     |      1.06     |
| f7_volume_surge1          | US       |   1.03     |            1        |             1        |     0.991    |      1.01     |
| f7_ret_px5                | US       |   0.000431 |            0.00135  |             0.00281  |     0.00364  |      0.00235  |
| f7_ret_px20               | US       |   0.000858 |            0.00298  |             0.00593  |     0.0132   |      0.00719  |
| f7_flow_lastmonth_pct     | US       |   0.0161   |           -0.00578  |             0.00726  |     0.00504  |      0        |
| f7_peer_turnover_surge    | US       |   1.07     |            1.12     |             1.09     |     1.04     |      1.07     |
| f7_peer_z_median          | US       |  -0.0457   |            0.00252  |             0.0066   |     0.00391  |      0.00679  |
| f7_own_minus_peer_z       | US       |   0.00273  |           -0.000912 |             0.000933 |    -1.07e-05 |     -0.00254  |
| f7_peer_z_dispersion      | US       |   0.773    |            0.511    |             0.0796   |     0.406    |      0.648    |
| f7_peer_share_absz_gt2    | US       |   0        |            0        |             0        |     0        |      0        |
| f8_global_vix_z           | US       |  -0.366    |           -0.353    |            -0.329    |    -0.364    |     -0.359    |
| f8_global_vix_chg5        | US       |  -0.16     |           -0.16     |            -0.15     |    -0.14     |     -0.15     |
| f8_local_vol_z            | US       |  -0.366    |           -0.353    |            -0.329    |    -0.364    |     -0.359    |
| f8_us_credit_chg20        | US       |  -0.01     |           -0.01     |            -0.01     |    -0.01     |     -0.01     |
| f8_home_fx_ret5           | US       |  -9.69e-05 |           -0.000105 |            -3.99e-05 |    -5.98e-06 |     -6.45e-05 |
| f8_home_fx_rv20_z         | US       |  -0.269    |           -0.258    |            -0.28     |    -0.266    |     -0.281    |
| f8_local_equity_dd20      | US       |  -0.00907  |           -0.0087   |            -0.00881  |    -0.00911  |     -0.00874  |
| f8_breadth_absz_gt2       | US       |   0.0526   |            0.0526   |             0.0541   |     0.0541   |      0.0541   |
| f9_dow                    | US       |   2        |            2        |             2        |     2        |      2        |
| f9_month_end_window       | US       |   0        |            0        |             0        |     0        |      0        |
| f9_days_to_holiday        | US       |  10        |           10        |            10        |    10        |     10        |
| f9_post_long_break        | US       |   0        |            0        |             0        |     0        |      0        |
| f9_index_rebalance_window | US       |   0        |            0        |             0        |     0        |      0        |
| f10_physical              | US       |   0        |            0        |             1        |     0        |      0        |
| f10_age_log               | US       |   7.84     |            7.76     |             7.76     |     7.96     |      7.86     |
| f10_log_aum               | US       |  23.1      |           20.7      |            23.1      |    24.6      |     22.2      |
| f1_z                      | IN       |  -0.0174   |          nan        |             0.00242  |    -0.00082  |      0.0279   |
| f1_abs_z                  | IN       |   0.65     |          nan        |             0.629    |     0.651    |      0.605    |
| f1_excess_bps_rel         | IN       |   0        |          nan        |             0        |     0        |      0        |
| f1_z_mean5                | IN       |  -0.00765  |          nan        |             0.0149   |    -0.054    |      0.0393   |
| f1_z_mean20               | IN       |   0.0188   |          nan        |             0.0159   |    -0.0512   |      0.0433   |
| f1_absz_max5              | IN       |   1.37     |          nan        |             1.28     |     1.37     |      1.15     |
| f1_absz_max20             | IN       |   2.16     |          nan        |             2.13     |     2.1      |      1.76     |
| f1_n_absz_gt2_5           | IN       |   0        |          nan        |             0        |     0        |      0        |
| f1_n_absz_gt2_20          | IN       |   0        |          nan        |             0        |     0        |      0        |
| f1_sign_consistency5      | IN       |   0.6      |          nan        |             0.8      |     0.6      |      0.8      |
| f1_z_slope5               | IN       |   0.000239 |          nan        |             0.00296  |     0.00072  |      0.00197  |
| f1_days_since_absz_gt3    | IN       |  75        |          nan        |            75        |   250        |    205        |
| f1_rt_dd_count20          | IN       |   0        |          nan        |             0        |     0        |      0        |
| f1_prem_std20_rel         | IN       |   0.893    |          nan        |             0.772    |     0.879    |      0.629    |
| f1_band_width_rel         | IN       |   4.58     |          nan        |             5.15     |     4.15     |      4.27     |
| f1_prem_bps_abs_level     | IN       |  19.7      |          nan        |            43.6      |    15.1      |    284        |
| f3_constraint_active      | IN       |   0        |          nan        |             0        |     0        |      0        |
| f3_constraint_age         | IN       | nan        |          nan        |            11.5      |   nan        |    280        |
| f3_peer_constraint_active | IN       |   0        |          nan        |             0        |     0        |      0        |
| f4_edge_spread21          | IN       |  90.7      |          nan        |            83        |    82.2      |    148        |
| f4_edge_spread21_z        | IN       |  -0.244    |          nan        |            -0.259    |    -0.283    |     -0.167    |
| f4_amihud20_log           | IN       | -18.7      |          nan        |           -20.5      |   -21.3      |    -19.9      |
| f4_amihud20_z             | IN       |  -0.271    |          nan        |            -0.538    |    -0.701    |     -0.505    |
| f4_hl_range5_z            | IN       |  -0.209    |          nan        |            -0.286    |    -0.277    |     -0.3      |
| f4_volume_z               | IN       |   0.00759  |          nan        |            -0.0152   |    -0.0554   |     -0.0375   |
| f4_zero_vol_days20        | IN       |   0        |          nan        |             0        |     0        |      0        |
| f4_stale_close_flag       | IN       |   0        |          nan        |             0        |     0        |      0        |
| f4_ntrades_z              | IN       |  -0.00996  |          nan        |            -0.00496  |    -0.0359   |      0.038    |
| f5_div_bps                | IN       |  -0.45     |          nan        |             0.307    |    -0.134    |      1.88     |
| f5_absdiv_mean5_z         | IN       |  -0.236    |          nan        |            -0.292    |    -0.249    |     -0.222    |
| f5_nav_unchanged_run      | IN       |   0        |          nan        |             0        |     0        |      0        |
| f5_corr_px_nav20          | IN       |   0.239    |          nan        |             0.87     |     0.976    |      0.371    |
| f5_lead_corr60            | IN       |  -0.0158   |          nan        |             0.0407   |     0.0328   |      0.0268   |
| f5_home_closed_today      | IN       |   0        |          nan        |             0        |     0        |      0        |
| f5_home_closed_next       | IN       |   0        |          nan        |             0        |     0        |      0        |
| f5_unsched_closure_active | IN       |   0        |          nan        |             0        |     0        |      0        |
| f6_nav_rv5                | IN       |   0.0195   |          nan        |             0.13     |     0.114    |      0.177    |
| f6_nav_rv20               | IN       |   0.0229   |          nan        |             0.141    |     0.129    |      0.195    |
| f6_nav_rv_ratio           | IN       |   0.799    |          nan        |             0.851    |     0.837    |      0.873    |
| f6_nav_dd20               | IN       |  -0.00115  |          nan        |            -0.0175   |    -0.0131   |     -0.0197   |
| f6_nav_absret_max5        | IN       |   0.00214  |          nan        |             0.0141   |     0.0124   |      0.0188   |
| f6_und_rv20_z             | IN       |  -0.222    |          nan        |            -0.212    |    -0.264    |     -0.243    |
| f6_und_ret5               | IN       |   0.00236  |          nan        |             0.00315  |     0.00331  |      0.00351  |
| f6_lp_med5                | IN       | nan        |          nan        |             0.395    |   nan        |    nan        |
| f6_lp_chg20               | IN       | nan        |          nan        |             1.26     |   nan        |    nan        |
| f6_lp_z                   | IN       | nan        |          nan        |             0.23     |   nan        |    nan        |
| f7_turnover_surge5        | IN       |   1.48     |          nan        |             1.25     |     1.31     |      1.26     |
| f7_volume_surge1          | IN       |   1.02     |          nan        |             1.03     |     1.02     |      1.01     |
| f7_ret_px5                | IN       |   0.00116  |          nan        |             0.00248  |     0.00373  |      0.00267  |
| f7_ret_px20               | IN       |   0.00459  |          nan        |             0.00952  |     0.012    |      0.012    |
| f7_peer_turnover_surge    | IN       |   1.51     |          nan        |             1.21     |     1.27     |      1.19     |
| f7_peer_z_median          | IN       |  -0.0298   |          nan        |             0.0126   |    -0.00531  |      0.00193  |
| f7_own_minus_peer_z       | IN       |  -0.00626  |          nan        |             0.000693 |     0.000284 |     -0.019    |
| f7_peer_z_dispersion      | IN       |   0.84     |          nan        |             0.583    |     0.707    |      0.674    |
| f7_peer_share_absz_gt2    | IN       |   0        |          nan        |             0        |     0        |      0        |
| f8_global_vix_z           | IN       |  -0.326    |          nan        |            -0.347    |    -0.326    |     -0.359    |
| f8_global_vix_chg5        | IN       |  -0.16     |          nan        |            -0.15     |    -0.16     |     -0.15     |
| f8_local_vol_z            | IN       |  -0.274    |          nan        |            -0.282    |    -0.293    |     -0.287    |
| f8_us_credit_chg20        | IN       |  -0.02     |          nan        |            -0.01     |    -0.01     |     -0.01     |
| f8_home_fx_ret5           | IN       |   0.000629 |          nan        |             0.00071  |     0.000546 |      0.000749 |
| f8_home_fx_rv20_z         | IN       |  -0.0921   |          nan        |            -0.249    |    -0.31     |     -0.285    |
| f8_local_equity_dd20      | IN       |  -0.0135   |          nan        |            -0.014    |    -0.014    |     -0.014    |
| f8_breadth_absz_gt2       | IN       |   0.0667   |          nan        |             0.0588   |     0.0526   |      0.0656   |
| f9_dow                    | IN       |   2        |          nan        |             2        |     2        |      2        |
| f9_month_end_window       | IN       |   0        |          nan        |             0        |     0        |      0        |
| f9_days_to_holiday        | IN       |  10        |          nan        |            10        |    10        |     10        |
| f9_post_long_break        | IN       |   0        |          nan        |             0        |     0        |      0        |
| f9_india_festival_window  | IN       |   0        |          nan        |             0        |     0        |      0        |
| f9_india_budget_window    | IN       |   0        |          nan        |             0        |     0        |      0        |
| f10_physical              | IN       |   0        |          nan        |             1        |     0        |      0        |
| f10_age_log               | IN       |   6.54     |          nan        |             7.13     |     7.54     |      6.99     |

## Scale-free check for core features (T10.5 item 5; flag when |median US − median IN| > 0.5 × mean IQR)

| feature                   | asset_class        |   median_US |    iqr_US |   median_IN |     iqr_IN |   gap_over_iqr | transfer_risk   |
|:--------------------------|:-------------------|------------:|----------:|------------:|-----------:|---------------:|:----------------|
| f1_z                      | commodity_physical |    0        |   1.39    |    0.00242  |   1.26     |       0.00183  | False           |
| f1_z                      | bond               |   -0.034    |   1.26    |   -0.0174   |   1.3      |       0.013    | False           |
| f1_z                      | intl_equity        |   -0.000721 |   1.32    |    0.0279   |   1.23     |       0.0225   | False           |
| f1_z                      | dom_equity         |    0.00577  |   0.897   |   -0.00082  |   1.32     |       0.00594  | False           |
| f1_abs_z                  | commodity_physical |    0.694    |   1.01    |    0.629    |   0.975    |       0.065    | False           |
| f1_abs_z                  | bond               |    0.631    |   0.909   |    0.65     |   0.906    |       0.0208   | False           |
| f1_abs_z                  | intl_equity        |    0.658    |   0.909   |    0.605    |   0.99     |       0.056    | False           |
| f1_abs_z                  | dom_equity         |    0.448    |   0.637   |    0.651    |   0.853    |       0.273    | False           |
| f1_excess_bps_rel         | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f1_excess_bps_rel         | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f1_excess_bps_rel         | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f1_excess_bps_rel         | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f1_z_mean5                | commodity_physical |    0.00447  |   0.71    |    0.0149   |   1.01     |       0.0121   | False           |
| f1_z_mean5                | bond               |   -0.0462   |   0.85    |   -0.00765  |   0.887    |       0.0444   | False           |
| f1_z_mean5                | intl_equity        |   -0.0191   |   0.794   |    0.0393   |   1.04     |       0.0637   | False           |
| f1_z_mean5                | dom_equity         |   -0.000616 |   0.468   |   -0.054    |   0.894    |       0.0784   | False           |
| f1_z_mean20               | commodity_physical |   -0.00701  |   0.403   |    0.0159   |   0.795    |       0.0382   | False           |
| f1_z_mean20               | bond               |   -0.0535   |   0.567   |    0.0188   |   0.645    |       0.119    | False           |
| f1_z_mean20               | intl_equity        |   -0.0287   |   0.524   |    0.0433   |   0.872    |       0.103    | False           |
| f1_z_mean20               | dom_equity         |   -0.00631  |   0.28    |   -0.0512   |   0.633    |       0.0984   | False           |
| f1_absz_max5              | commodity_physical |    1.79     |   1.43    |    1.28     |   1.31     |       0.371    | False           |
| f1_absz_max5              | bond               |    1.37     |   1.2     |    1.37     |   1.21     |       0.00642  | False           |
| f1_absz_max5              | intl_equity        |    1.51     |   1.19    |    1.15     |   1.24     |       0.294    | False           |
| f1_absz_max5              | dom_equity         |    1.08     |   0.875   |    1.37     |   1.04     |       0.301    | False           |
| f1_absz_max20             | commodity_physical |    2.96     |   2.06    |    2.13     |   1.99     |       0.412    | False           |
| f1_absz_max20             | bond               |    2.14     |   1.7     |    2.16     |   1.66     |       0.014    | False           |
| f1_absz_max20             | intl_equity        |    2.37     |   1.67    |    1.76     |   1.61     |       0.375    | False           |
| f1_absz_max20             | dom_equity         |    1.7      |   1.16    |    2.1      |   1.46     |       0.304    | False           |
| f1_n_absz_gt2_5           | commodity_physical |    0        |   1       |    0        |   0        |       0        | False           |
| f1_n_absz_gt2_5           | bond               |    0        |   1       |    0        |   0        |       0        | False           |
| f1_n_absz_gt2_5           | intl_equity        |    0        |   1       |    0        |   0        |       0        | False           |
| f1_n_absz_gt2_5           | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f1_n_absz_gt2_20          | commodity_physical |    2        |   2       |    0        |   2        |       1        | True            |
| f1_n_absz_gt2_20          | bond               |    1        |   2       |    0        |   2        |       0.5      | False           |
| f1_n_absz_gt2_20          | intl_equity        |    1        |   3       |    0        |   1        |       0.5      | False           |
| f1_n_absz_gt2_20          | dom_equity         |    0        |   1       |    0        |   1        |       0        | False           |
| f1_sign_consistency5      | commodity_physical |    0.6      |   0.4     |    0.8      |   0.4      |       0.5      | True            |
| f1_sign_consistency5      | bond               |    0.8      |   0.6     |    0.6      |   0.4      |       0.4      | False           |
| f1_sign_consistency5      | intl_equity        |    0.6      |   0.4     |    0.8      |   0.4      |       0.5      | True            |
| f1_sign_consistency5      | dom_equity         |    0.6      |   0.4     |    0.6      |   0.4      |       0        | False           |
| f1_z_slope5               | commodity_physical |   -0.00478  |   0.492   |    0.00296  |   0.305    |       0.0194   | False           |
| f1_z_slope5               | bond               |   -0.00419  |   0.38    |    0.000239 |   0.372    |       0.0118   | False           |
| f1_z_slope5               | intl_equity        |   -0.00653  |   0.413   |    0.00197  |   0.252    |       0.0256   | False           |
| f1_z_slope5               | dom_equity         |    0.00269  |   0.296   |    0.00072  |   0.396    |       0.00569  | False           |
| f1_days_since_absz_gt3    | commodity_physical |   21        |  43       |   75        | 231        |       0.394    | False           |
| f1_days_since_absz_gt3    | bond               |   64        | 151       |   75        | 230        |       0.0577   | False           |
| f1_days_since_absz_gt3    | intl_equity        |   44        |  94       |  205        | 198        |       1.1      | True            |
| f1_days_since_absz_gt3    | dom_equity         |  174        | 205       |  250        | 208        |       0.368    | False           |
| f1_rt_dd_count20          | commodity_physical |    0        |   1       |    0        |   0        |       0        | False           |
| f1_rt_dd_count20          | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f1_rt_dd_count20          | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f1_rt_dd_count20          | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f1_prem_std20_rel         | commodity_physical |    1.18     |   0.559   |    0.772    |   0.624    |       0.688    | True            |
| f1_prem_std20_rel         | bond               |    0.865    |   0.571   |    0.893    |   0.595    |       0.0475   | False           |
| f1_prem_std20_rel         | intl_equity        |    0.962    |   0.552   |    0.629    |   0.572    |       0.593    | True            |
| f1_prem_std20_rel         | dom_equity         |    0.71     |   0.44    |    0.879    |   0.492    |       0.363    | False           |
| f1_band_width_rel         | commodity_physical |    5.21     |   1.13    |    5.15     |   2.14     |       0.0384   | False           |
| f1_band_width_rel         | bond               |    4.7      |   1.28    |    4.58     |   1.51     |       0.0852   | False           |
| f1_band_width_rel         | intl_equity        |    4.76     |   0.971   |    4.27     |   1.88     |       0.342    | False           |
| f1_band_width_rel         | dom_equity         |    3.22     |   1.94    |    4.15     |   1.95     |       0.476    | False           |
| f1_prem_bps_abs_level     | commodity_physical |   37        |  63.1     |   43.6      |  85.4      |       0.0889   | False           |
| f1_prem_bps_abs_level     | bond               |   17.2      |  29.9     |   19.7      |  33.9      |       0.0795   | False           |
| f1_prem_bps_abs_level     | intl_equity        |   34        |  55       |  284        |   1.05e+03 |       0.454    | False           |
| f1_prem_bps_abs_level     | dom_equity         |    2.69     |   4.39    |   15.1      |  14.6      |       1.31     | True            |
| f3_constraint_active      | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f3_constraint_active      | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f3_constraint_active      | intl_equity        |    0        |   0       |    0        |   1        |       0        | False           |
| f3_constraint_active      | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f3_constraint_age         | commodity_physical |   30.5      |  30.5     |   11.5      |  31.8      |       0.61     | True            |
| f3_constraint_age         | bond               |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f3_constraint_age         | intl_equity        |  nan        | nan       |  280        | 374        |     nan        | False           |
| f3_constraint_age         | dom_equity         |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f3_peer_constraint_active | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f3_peer_constraint_active | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f3_peer_constraint_active | intl_equity        |    0        |   0       |    0        |   1        |       0        | False           |
| f3_peer_constraint_active | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f4_edge_spread21          | commodity_physical |   35.6      |  30.3     |   83        |  93.6      |       0.765    | True            |
| f4_edge_spread21          | bond               |   13.3      |  14.2     |   90.7      | 104        |       1.31     | True            |
| f4_edge_spread21          | intl_equity        |   45.8      |  41.4     |  148        | 117        |       1.29     | True            |
| f4_edge_spread21          | dom_equity         |   29.5      |  26       |   82.2      | 107        |       0.795    | True            |
| f4_edge_spread21_z        | commodity_physical |   -0.0913   |   1.41    |   -0.259    |   1.29     |       0.124    | False           |
| f4_edge_spread21_z        | bond               |   -0.254    |   1.22    |   -0.244    |   1.34     |       0.00766  | False           |
| f4_edge_spread21_z        | intl_equity        |   -0.211    |   1.27    |   -0.167    |   1.36     |       0.0339   | False           |
| f4_edge_spread21_z        | dom_equity         |   -0.206    |   1.25    |   -0.283    |   1.25     |       0.0617   | False           |
| f4_amihud20_log           | commodity_physical |  -24.1      |   2.3     |  -20.5      |   3.57     |       1.22     | True            |
| f4_amihud20_log           | bond               |  -25.4      |   2.13    |  -18.7      |   6.67     |       1.53     | True            |
| f4_amihud20_log           | intl_equity        |  -23.5      |   3.11    |  -19.9      |   4.6      |       0.946    | True            |
| f4_amihud20_log           | dom_equity         |  -26.8      |   1.8     |  -21.3      |   4.05     |       1.88     | True            |
| f4_amihud20_z             | commodity_physical |   -0.442    |   1.69    |   -0.538    |   1.74     |       0.0558   | False           |
| f4_amihud20_z             | bond               |   -0.491    |   1.67    |   -0.271    |   1.79     |       0.128    | False           |
| f4_amihud20_z             | intl_equity        |   -0.317    |   1.83    |   -0.505    |   1.8      |       0.104    | False           |
| f4_amihud20_z             | dom_equity         |   -0.296    |   1.81    |   -0.701    |   1.41     |       0.252    | False           |
| f4_hl_range5_z            | commodity_physical |   -0.213    |   1.28    |   -0.286    |   1.05     |       0.0618   | False           |
| f4_hl_range5_z            | bond               |   -0.316    |   1.17    |   -0.209    |   1.13     |       0.0926   | False           |
| f4_hl_range5_z            | intl_equity        |   -0.278    |   1.17    |   -0.3      |   1.25     |       0.0182   | False           |
| f4_hl_range5_z            | dom_equity         |   -0.285    |   1.19    |   -0.277    |   1.09     |       0.00699  | False           |
| f4_volume_z               | commodity_physical |   -0.0654   |   1.43    |   -0.0152   |   1.41     |       0.0352   | False           |
| f4_volume_z               | bond               |    0.00756  |   1.37    |    0.00759  |   1.33     |       2.36e-05 | False           |
| f4_volume_z               | intl_equity        |   -0.0105   |   1.41    |   -0.0375   |   1.4      |       0.0192   | False           |
| f4_volume_z               | dom_equity         |   -0.0668   |   1.4     |   -0.0554   |   1.35     |       0.00827  | False           |
| f4_zero_vol_days20        | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f4_zero_vol_days20        | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f4_zero_vol_days20        | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f4_zero_vol_days20        | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f4_stale_close_flag       | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f4_stale_close_flag       | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f4_stale_close_flag       | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f4_stale_close_flag       | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_div_bps                | commodity_physical |    0        | 111       |    0.307    |  55.4      |       0.00368  | False           |
| f5_div_bps                | bond               |   -0.151    |  20.2     |   -0.45     |  32.3      |       0.0114   | False           |
| f5_div_bps                | intl_equity        |   -0.441    |  81.1     |    1.88     | 177        |       0.018    | False           |
| f5_div_bps                | dom_equity         |    0        |   7.4     |   -0.134    |  23.2      |       0.00878  | False           |
| f5_absdiv_mean5_z         | commodity_physical |   -0.193    |   1.23    |   -0.292    |   0.924    |       0.0924   | False           |
| f5_absdiv_mean5_z         | bond               |   -0.288    |   1.05    |   -0.236    |   1.04     |       0.0497   | False           |
| f5_absdiv_mean5_z         | intl_equity        |   -0.286    |   1.13    |   -0.222    |   1.17     |       0.0555   | False           |
| f5_absdiv_mean5_z         | dom_equity         |   -0.255    |   1.11    |   -0.249    |   0.846    |       0.00557  | False           |
| f5_nav_unchanged_run      | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_nav_unchanged_run      | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_nav_unchanged_run      | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_nav_unchanged_run      | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_corr_px_nav20          | commodity_physical |    0.607    |   0.365   |    0.87     |   0.237    |       0.872    | True            |
| f5_corr_px_nav20          | bond               |    0.828    |   0.262   |    0.239    |   0.449    |       1.66     | True            |
| f5_corr_px_nav20          | intl_equity        |    0.844    |   0.272   |    0.371    |   0.603    |       1.08     | True            |
| f5_corr_px_nav20          | dom_equity         |    0.998    |   0.00458 |    0.976    |   0.0501   |       0.822    | True            |
| f5_lead_corr60            | commodity_physical |    0.372    |   0.293   |    0.0407   |   0.188    |       1.38     | True            |
| f5_lead_corr60            | bond               |    0.168    |   0.335   |   -0.0158   |   0.204    |       0.681    | True            |
| f5_lead_corr60            | intl_equity        |    0.169    |   0.253   |    0.0268   |   0.206    |       0.619    | True            |
| f5_lead_corr60            | dom_equity         |   -0.0514   |   0.172   |    0.0328   |   0.176    |       0.484    | False           |
| f5_home_closed_today      | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_home_closed_today      | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_home_closed_today      | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_home_closed_today      | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_home_closed_next       | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_home_closed_next       | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_home_closed_next       | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_home_closed_next       | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_unsched_closure_active | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_unsched_closure_active | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_unsched_closure_active | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f5_unsched_closure_active | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f6_nav_rv5                | commodity_physical |    0.155    |   0.135   |    0.13     |   0.114    |       0.205    | False           |
| f6_nav_rv5                | bond               |    0.0367   |   0.0444  |    0.0195   |   0.0184   |       0.547    | True            |
| f6_nav_rv5                | intl_equity        |    0.176    |   0.137   |    0.177    |   0.146    |       0.00962  | False           |
| f6_nav_rv5                | dom_equity         |    0.131    |   0.114   |    0.114    |   0.0865   |       0.161    | False           |
| f6_nav_rv20               | commodity_physical |    0.167    |   0.122   |    0.141    |   0.103    |       0.235    | False           |
| f6_nav_rv20               | bond               |    0.0418   |   0.0431  |    0.0229   |   0.0165   |       0.634    | True            |
| f6_nav_rv20               | intl_equity        |    0.194    |   0.117   |    0.195    |   0.125    |       0.0104   | False           |
| f6_nav_rv20               | dom_equity         |    0.142    |   0.0993  |    0.129    |   0.0724   |       0.157    | False           |
| f6_nav_rv_ratio           | commodity_physical |    0.869    |   0.494   |    0.851    |   0.535    |       0.0365   | False           |
| f6_nav_rv_ratio           | bond               |    0.806    |   0.591   |    0.799    |   0.618    |       0.0119   | False           |
| f6_nav_rv_ratio           | intl_equity        |    0.86     |   0.513   |    0.873    |   0.53     |       0.0245   | False           |
| f6_nav_rv_ratio           | dom_equity         |    0.868    |   0.556   |    0.837    |   0.553    |       0.055    | False           |
| f6_nav_dd20               | commodity_physical |   -0.0225   |   0.041   |   -0.0175   |   0.0355   |       0.131    | False           |
| f6_nav_dd20               | bond               |   -0.00598  |   0.0141  |   -0.00115  |   0.00426  |       0.527    | True            |
| f6_nav_dd20               | intl_equity        |   -0.0234   |   0.0486  |   -0.0197   |   0.0459   |       0.0772   | False           |
| f6_nav_dd20               | dom_equity         |   -0.0114   |   0.0307  |   -0.0131   |   0.0301   |       0.0555   | False           |
| f6_nav_absret_max5        | commodity_physical |    0.017    |   0.0149  |    0.0141   |   0.0123   |       0.215    | False           |
| f6_nav_absret_max5        | bond               |    0.00413  |   0.00488 |    0.00214  |   0.00204  |       0.576    | True            |
| f6_nav_absret_max5        | intl_equity        |    0.019    |   0.0146  |    0.0188   |   0.0141   |       0.0128   | False           |
| f6_nav_absret_max5        | dom_equity         |    0.0139   |   0.0118  |    0.0124   |   0.00899  |       0.148    | False           |
| f6_und_rv20_z             | commodity_physical |   -0.18     |   1.41    |   -0.212    |   1.35     |       0.0232   | False           |
| f6_und_rv20_z             | bond               |  nan        | nan       |   -0.222    |   1.33     |     nan        | False           |
| f6_und_rv20_z             | intl_equity        |   -0.262    |   1.36    |   -0.243    |   1.34     |       0.0144   | False           |
| f6_und_rv20_z             | dom_equity         |   -0.282    |   1.44    |   -0.264    |   1.32     |       0.0132   | False           |
| f6_und_ret5               | commodity_physical |    0.00301  |   0.0335  |    0.00315  |   0.0327   |       0.00433  | False           |
| f6_und_ret5               | bond               |  nan        | nan       |    0.00236  |   0.024    |     nan        | False           |
| f6_und_ret5               | intl_equity        |    0.0032   |   0.0334  |    0.00351  |   0.0347   |       0.00896  | False           |
| f6_und_ret5               | dom_equity         |    0.00374  |   0.0243  |    0.00331  |   0.0275   |       0.0164   | False           |
| f6_lp_med5                | commodity_physical |    9.53     |  42       |    0.395    | 145        |       0.0976   | False           |
| f6_lp_med5                | bond               |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f6_lp_med5                | intl_equity        |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f6_lp_med5                | dom_equity         |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f6_lp_chg20               | commodity_physical |   -1.8      |  53.1     |    1.26     | 152        |       0.0299   | False           |
| f6_lp_chg20               | bond               |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f6_lp_chg20               | intl_equity        |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f6_lp_chg20               | dom_equity         |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f6_lp_z                   | commodity_physical |   -0.0271   |   1.25    |    0.23     |   1.1      |       0.219    | False           |
| f6_lp_z                   | bond               |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f6_lp_z                   | intl_equity        |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f6_lp_z                   | dom_equity         |  nan        | nan       |  nan        | nan        |     nan        | False           |
| f7_turnover_surge5        | commodity_physical |    1.07     |   0.527   |    1.25     |   1.09     |       0.223    | False           |
| f7_turnover_surge5        | bond               |    1.08     |   0.443   |    1.48     |   1.91     |       0.335    | False           |
| f7_turnover_surge5        | intl_equity        |    1.06     |   0.448   |    1.26     |   1.12     |       0.246    | False           |
| f7_turnover_surge5        | dom_equity         |    1.04     |   0.357   |    1.31     |   1.28     |       0.332    | False           |
| f7_volume_surge1          | commodity_physical |    1        |   0.664   |    1.03     |   1.21     |       0.0252   | False           |
| f7_volume_surge1          | bond               |    1.03     |   0.614   |    1.02     |   1.7      |       0.0108   | False           |
| f7_volume_surge1          | intl_equity        |    1.01     |   0.618   |    1.01     |   1.25     |       0.000348 | False           |
| f7_volume_surge1          | dom_equity         |    0.991    |   0.5     |    1.02     |   1.24     |       0.0356   | False           |
| f7_ret_px5                | commodity_physical |    0.00281  |   0.0327  |    0.00248  |   0.0266   |       0.0113   | False           |
| f7_ret_px5                | bond               |    0.000431 |   0.00975 |    0.00116  |   0.00601  |       0.0927   | False           |
| f7_ret_px5                | intl_equity        |    0.00235  |   0.0407  |    0.00267  |   0.0345   |       0.00873  | False           |
| f7_ret_px5                | dom_equity         |    0.00364  |   0.0261  |    0.00373  |   0.0298   |       0.00349  | False           |
| f7_ret_px20               | commodity_physical |    0.00593  |   0.0707  |    0.00952  |   0.0582   |       0.0557   | False           |
| f7_ret_px20               | bond               |    0.000858 |   0.0198  |    0.00459  |   0.0122   |       0.234    | False           |
| f7_ret_px20               | intl_equity        |    0.00719  |   0.0821  |    0.012    |   0.0736   |       0.0622   | False           |
| f7_ret_px20               | dom_equity         |    0.0132   |   0.0522  |    0.012    |   0.063    |       0.0197   | False           |
| f7_peer_turnover_surge    | commodity_physical |    1.09     |   0.481   |    1.21     |   0.68     |       0.211    | False           |
| f7_peer_turnover_surge    | bond               |    1.07     |   0.305   |    1.51     |   0.98     |       0.688    | True            |
| f7_peer_turnover_surge    | intl_equity        |    1.07     |   0.322   |    1.19     |   0.59     |       0.256    | False           |
| f7_peer_turnover_surge    | dom_equity         |    1.04     |   0.317   |    1.27     |   0.662    |       0.466    | False           |
| f7_peer_z_median          | commodity_physical |    0.0066   |   1.29    |    0.0126   |   1.03     |       0.00518  | False           |
| f7_peer_z_median          | bond               |   -0.0457   |   0.857   |   -0.0298   |   0.789    |       0.0193   | False           |
| f7_peer_z_median          | intl_equity        |    0.00679  |   0.974   |    0.00193  |   1        |       0.00492  | False           |
| f7_peer_z_median          | dom_equity         |    0.00391  |   0.72    |   -0.00531  |   0.942    |       0.0111   | False           |
| f7_own_minus_peer_z       | commodity_physical |    0.000933 |   0.5     |    0.000693 |   0.737    |       0.000388 | False           |
| f7_own_minus_peer_z       | bond               |    0.00273  |   1.17    |   -0.00626  |   1.32     |       0.00721  | False           |
| f7_own_minus_peer_z       | intl_equity        |   -0.00254  |   1.16    |   -0.019    |   1.45     |       0.0126   | False           |
| f7_own_minus_peer_z       | dom_equity         |   -1.07e-05 |   0.71    |    0.000284 |   1.19     |       0.00031  | False           |
| f7_peer_z_dispersion      | commodity_physical |    0.0796   |   0.267   |    0.583    |   0.56     |       1.22     | True            |
| f7_peer_z_dispersion      | bond               |    0.773    |   0.714   |    0.84     |   0.795    |       0.089    | False           |
| f7_peer_z_dispersion      | intl_equity        |    0.648    |   0.659   |    0.674    |   0.88     |       0.0338   | False           |
| f7_peer_z_dispersion      | dom_equity         |    0.406    |   0.382   |    0.707    |   0.666    |       0.575    | True            |
| f7_peer_share_absz_gt2    | commodity_physical |    0        |   0       |    0        |   0.125    |       0        | False           |
| f7_peer_share_absz_gt2    | bond               |    0        |   0.143   |    0        |   0.167    |       0        | False           |
| f7_peer_share_absz_gt2    | intl_equity        |    0        |   0.125   |    0        |   0.333    |       0        | False           |
| f7_peer_share_absz_gt2    | dom_equity         |    0        |   0       |    0        |   0.2      |       0        | False           |
| f8_global_vix_z           | commodity_physical |   -0.329    |   1.41    |   -0.347    |   1.27     |       0.0132   | False           |
| f8_global_vix_z           | bond               |   -0.366    |   1.35    |   -0.326    |   1.24     |       0.0308   | False           |
| f8_global_vix_z           | intl_equity        |   -0.359    |   1.37    |   -0.359    |   1.29     |       0.000489 | False           |
| f8_global_vix_z           | dom_equity         |   -0.364    |   1.38    |   -0.326    |   1.37     |       0.0276   | False           |
| f8_global_vix_chg5        | commodity_physical |   -0.15     |   2.74    |   -0.15     |   2.73     |       6.49e-16 | False           |
| f8_global_vix_chg5        | bond               |   -0.16     |   2.77    |   -0.16     |   2.74     |       0        | False           |
| f8_global_vix_chg5        | intl_equity        |   -0.15     |   2.66    |   -0.15     |   2.75     |       6.57e-16 | False           |
| f8_global_vix_chg5        | dom_equity         |   -0.14     |   2.61    |   -0.16     |   2.84     |       0.00734  | False           |
| f8_local_vol_z            | commodity_physical |   -0.329    |   1.41    |   -0.282    |   1.36     |       0.0337   | False           |
| f8_local_vol_z            | bond               |   -0.366    |   1.35    |   -0.274    |   1.36     |       0.0677   | False           |
| f8_local_vol_z            | intl_equity        |   -0.359    |   1.37    |   -0.287    |   1.39     |       0.0526   | False           |
| f8_local_vol_z            | dom_equity         |   -0.364    |   1.38    |   -0.293    |   1.35     |       0.0521   | False           |
| f8_us_credit_chg20        | commodity_physical |   -0.01     |   0.17    |   -0.01     |   0.15     |       1.39e-15 | False           |
| f8_us_credit_chg20        | bond               |   -0.01     |   0.17    |   -0.02     |   0.15     |       0.0625   | False           |
| f8_us_credit_chg20        | intl_equity        |   -0.01     |   0.17    |   -0.01     |   0.16     |       1.35e-15 | False           |
| f8_us_credit_chg20        | dom_equity         |   -0.01     |   0.17    |   -0.01     |   0.17     |       1.31e-15 | False           |
| f8_home_fx_ret5           | commodity_physical |   -3.99e-05 |   0.00917 |    0.00071  |   0.00817  |       0.0865   | False           |
| f8_home_fx_ret5           | bond               |   -9.69e-05 |   0.0093  |    0.000629 |   0.00689  |       0.0897   | False           |
| f8_home_fx_ret5           | intl_equity        |   -6.45e-05 |   0.00866 |    0.000749 |   0.00772  |       0.0993   | False           |
| f8_home_fx_ret5           | dom_equity         |   -5.98e-06 |   0.00921 |    0.000546 |   0.00879  |       0.0613   | False           |
| f8_home_fx_rv20_z         | commodity_physical |   -0.28     |   1.54    |   -0.249    |   1.52     |       0.0206   | False           |
| f8_home_fx_rv20_z         | bond               |   -0.269    |   1.54    |   -0.0921   |   1.62     |       0.112    | False           |
| f8_home_fx_rv20_z         | intl_equity        |   -0.281    |   1.46    |   -0.285    |   1.52     |       0.00283  | False           |
| f8_home_fx_rv20_z         | dom_equity         |   -0.266    |   1.58    |   -0.31     |   1.47     |       0.0284   | False           |
| f8_local_equity_dd20      | commodity_physical |   -0.00881  |   0.027   |   -0.014    |   0.0303   |       0.183    | False           |
| f8_local_equity_dd20      | bond               |   -0.00907  |   0.0268  |   -0.0135   |   0.0279   |       0.162    | False           |
| f8_local_equity_dd20      | intl_equity        |   -0.00874  |   0.0257  |   -0.014    |   0.03     |       0.187    | False           |
| f8_local_equity_dd20      | dom_equity         |   -0.00911  |   0.0264  |   -0.014    |   0.0319   |       0.169    | False           |
| f8_breadth_absz_gt2       | commodity_physical |    0.0541   |   0.105   |    0.0588   |   0.146    |       0.0379   | False           |
| f8_breadth_absz_gt2       | bond               |    0.0526   |   0.105   |    0.0667   |   0.11     |       0.13     | False           |
| f8_breadth_absz_gt2       | intl_equity        |    0.0541   |   0.103   |    0.0656   |   0.154    |       0.0898   | False           |
| f8_breadth_absz_gt2       | dom_equity         |    0.0541   |   0.132   |    0.0526   |   0.143    |       0.0104   | False           |
| f9_dow                    | commodity_physical |    2        |   2       |    2        |   2        |       0        | False           |
| f9_dow                    | bond               |    2        |   2       |    2        |   2        |       0        | False           |
| f9_dow                    | intl_equity        |    2        |   2       |    2        |   2        |       0        | False           |
| f9_dow                    | dom_equity         |    2        |   2       |    2        |   2        |       0        | False           |
| f9_month_end_window       | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f9_month_end_window       | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f9_month_end_window       | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f9_month_end_window       | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f9_days_to_holiday        | commodity_physical |   10        |   2       |   10        |   5        |       0        | False           |
| f9_days_to_holiday        | bond               |   10        |   2       |   10        |   5        |       0        | False           |
| f9_days_to_holiday        | intl_equity        |   10        |   2       |   10        |   5        |       0        | False           |
| f9_days_to_holiday        | dom_equity         |   10        |   2       |   10        |   4.5      |       0        | False           |
| f9_post_long_break        | commodity_physical |    0        |   0       |    0        |   0        |     nan        | False           |
| f9_post_long_break        | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f9_post_long_break        | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f9_post_long_break        | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f10_physical              | commodity_physical |    1        |   0       |    1        |   0        |     nan        | False           |
| f10_physical              | bond               |    0        |   0       |    0        |   0        |     nan        | False           |
| f10_physical              | intl_equity        |    0        |   0       |    0        |   0        |     nan        | False           |
| f10_physical              | dom_equity         |    0        |   0       |    0        |   0        |     nan        | False           |
| f10_age_log               | commodity_physical |    7.76     |   1.22    |    7.13     |   1.81     |       0.419    | False           |
| f10_age_log               | bond               |    7.84     |   1.1     |    6.54     |   1.32     |       1.07     | True            |
| f10_age_log               | intl_equity        |    7.86     |   1.11    |    6.99     |   1.47     |       0.67     | True            |
| f10_age_log               | dom_equity         |    7.96     |   1.1     |    7.54     |   1.17     |       0.375    | False           |

Flagged (transfer risks): 32 of 272 feature × asset-class cells.

## Highly correlated pairs (|Spearman| ≥ 0.9, sample of 40,000 rows per market)

| market   | a               | b                  |   spearman |
|:---------|:----------------|:-------------------|-----------:|
| US       | f1_absz_max20   | f1_prem_std20_rel  |      0.922 |
| US       | f4_volume_z     | f7_volume_surge1   |      0.972 |
| US       | f6_nav_rv5      | f6_nav_absret_max5 |      0.960 |
| US       | f8_global_vix_z | f8_local_vol_z     |      1.000 |
| IN       | f4_volume_z     | f7_volume_surge1   |      0.964 |
| IN       | f6_nav_rv5      | f6_nav_absret_max5 |      0.959 |
