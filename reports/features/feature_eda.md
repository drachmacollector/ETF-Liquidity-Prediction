# Feature EDA (P10)

For interpretation in P12, not for selection. No label is used here.

## Medians by market and asset class

| feature                    | market   |       bond |   commodity_futures |   commodity_physical |   dom_equity |   intl_equity |
|:---------------------------|:---------|-----------:|--------------------:|---------------------:|-------------:|--------------:|
| f1_z                       | US       |  -0.034    |            0        |             0        |     0.00577  |     -0.000721 |
| f1_abs_z                   | US       |   0.631    |            0.679    |             0.694    |     0.448    |      0.658    |
| f1_excess_bps_rel          | US       |   0        |            0        |             0        |     0        |      0        |
| f1_z_mean5                 | US       |  -0.0462   |           -0.00293  |             0.00447  |    -0.000616 |     -0.0191   |
| f1_z_mean20                | US       |  -0.0535   |           -0.000885 |            -0.00701  |    -0.00631  |     -0.0287   |
| f1_absz_max5               | US       |   1.37     |            1.56     |             1.79     |     1.08     |      1.51     |
| f1_absz_max20              | US       |   2.14     |            2.42     |             2.96     |     1.7      |      2.37     |
| f1_n_absz_gt2_5            | US       |   0        |            0        |             0        |     0        |      0        |
| f1_n_absz_gt2_20           | US       |   1        |            1        |             2        |     0        |      1        |
| f1_sign_consistency5       | US       |   0.8      |            0.6      |             0.6      |     0.6      |      0.6      |
| f1_z_slope5                | US       |  -0.00419  |            0.000286 |            -0.00478  |     0.00269  |     -0.00653  |
| f1_days_since_absz_gt3     | US       |  64        |           60        |            21        |   174        |     44        |
| f1_rt_dd_count20           | US       |   0        |            0        |             0        |     0        |      0        |
| f1_prem_std20_rel          | US       |   0.865    |            1.01     |             1.18     |     0.71     |      0.962    |
| f1_band_width_rel          | US       |   4.7      |            4.78     |             5.21     |     3.22     |      4.76     |
| f1_prem_bps_abs_level      | US       |  17.2      |           16.8      |            37        |     2.69     |     34        |
| f1_prem_adj_z              | US       | nan        |          nan        |             0.00142  |     0.00577  |    nan        |
| f2_so_chg1                 | US       |   0        |            0        |             0        |     0        |      0        |
| f2_so_chg5                 | US       |   0.0031   |            0        |             5.86e-09 |     0.000962 |      0        |
| f2_so_chg20                | US       |   0.0151   |           -0.00412  |             0.00697  |     0.00438  |      0        |
| f2_so_chg20_z              | US       |  -0.124    |           -0.0374   |            -0.0984   |    -0.0623   |     -0.104    |
| f2_so_chg20_pctile         | US       |   0.369    |            0.457    |             0.392    |     0.487    |      0.435    |
| f2_prem_no_creation5       | US       |   0        |            0        |             0        |     0        |      0        |
| f2_disc_no_redemption5     | US       |   0        |            0        |             0        |     0        |      0        |
| f2_creation_on_prem20      | US       |   0        |            0        |             0        |     0        |      0        |
| f2_so_flat_days20          | US       |   5        |            8        |             6        |     1        |     15        |
| f3_reg_headroom_pct        | US       | nan        |          nan        |           nan        |   nan        |    nan        |
| f3_headroom_days           | US       | nan        |          nan        |           nan        |   nan        |    nan        |
| f3_constraint_active       | US       |   0        |            0        |             0        |     0        |      0        |
| f3_constraint_age          | US       | nan        |           18.5      |            30.5      |   nan        |    nan        |
| f3_peer_constraint_active  | US       |   0        |            0        |             0        |     0        |      0        |
| f4_edge_spread21           | US       |  13.3      |           49.7      |            35.6      |    29.5      |     45.8      |
| f4_edge_spread21_z         | US       |  -0.254    |           -0.179    |            -0.0913   |    -0.206    |     -0.211    |
| f4_amihud20_log            | US       | -25.4      |          -19.7      |           -24.1      |   -26.8      |    -23.5      |
| f4_amihud20_z              | US       |  -0.491    |           -0.0479   |            -0.442    |    -0.296    |     -0.317    |
| f4_hl_range5_z             | US       |  -0.316    |           -0.247    |            -0.213    |    -0.285    |     -0.278    |
| f4_volume_z                | US       |   0.00756  |           -0.0385   |            -0.0654   |    -0.0668   |     -0.0105   |
| f4_zero_vol_days20         | US       |   0        |            0        |             0        |     0        |      0        |
| f4_stale_close_flag        | US       |   0        |            0        |             0        |     0        |      0        |
| f5_div_bps                 | US       |  -0.151    |            0        |             0        |     0        |     -0.441    |
| f5_absdiv_mean5_z          | US       |  -0.288    |           -0.262    |            -0.193    |    -0.255    |     -0.286    |
| f5_nav_unchanged_run       | US       |   0        |            0        |             0        |     0        |      0        |
| f5_corr_px_nav20           | US       |   0.828    |            0.969    |             0.607    |     0.998    |      0.844    |
| f5_lead_corr60             | US       |   0.168    |            0.0122   |             0.372    |    -0.0514   |      0.169    |
| f5_home_closed_today       | US       |   0        |            0        |             0        |     0        |      0        |
| f5_home_closed_next        | US       |   0        |            0        |             0        |     0        |      0        |
| f5_unsched_closure_active  | US       |   0        |            0        |             0        |     0        |      0        |
| f5_post_strike_move_abs    | US       | nan        |          nan        |            32        |   nan        |    nan        |
| f6_nav_rv5                 | US       |   0.0367   |            0.198    |             0.155    |     0.131    |      0.176    |
| f6_nav_rv20                | US       |   0.0418   |            0.22     |             0.167    |     0.142    |      0.194    |
| f6_nav_rv_ratio            | US       |   0.806    |            0.87     |             0.869    |     0.868    |      0.86     |
| f6_nav_dd20                | US       |  -0.00598  |           -0.0298   |            -0.0225   |    -0.0114   |     -0.0234   |
| f6_nav_absret_max5         | US       |   0.00413  |            0.021    |             0.017    |     0.0139   |      0.019    |
| f6_und_rv20_z              | US       | nan        |           -0.265    |            -0.18     |    -0.282    |     -0.262    |
| f6_und_ret5                | US       | nan        |            0.00214  |             0.00301  |     0.00374  |      0.0032   |
| f6_roll_yield              | US       | nan        |           -0.0592   |           nan        |   nan        |    nan        |
| f6_lp_med5                 | US       | nan        |          nan        |             9.53     |   nan        |    nan        |
| f6_lp_chg20                | US       | nan        |          nan        |            -1.8      |   nan        |    nan        |
| f6_lp_z                    | US       | nan        |          nan        |            -0.0271   |   nan        |    nan        |
| f7_turnover_surge5         | US       |   1.08     |            1.12     |             1.07     |     1.04     |      1.06     |
| f7_volume_surge1           | US       |   1.03     |            1        |             1        |     0.991    |      1.01     |
| f7_ret_px5                 | US       |   0.000431 |            0.000881 |             0.00281  |     0.00364  |      0.00235  |
| f7_ret_px20                | US       |   0.000858 |            0.00167  |             0.00593  |     0.0132   |      0.00719  |
| f7_flow_lastmonth_pct      | US       |   0.0161   |           -0.00578  |             0.00726  |     0.00504  |      0        |
| f7_peer_turnover_surge     | US       |   1.07     |            1.12     |             1.09     |     1.04     |      1.07     |
| f7_peer_z_median           | US       |  -0.0457   |            0.00356  |             0.0066   |     0.00391  |      0.00679  |
| f7_own_minus_peer_z        | US       |   0.00273  |           -0.0018   |             0.000933 |    -1.07e-05 |     -0.00254  |
| f7_peer_z_dispersion       | US       |   0.773    |            0.541    |             0.0796   |     0.406    |      0.648    |
| f7_peer_share_absz_gt2     | US       |   0        |            0        |             0        |     0        |      0        |
| f7_prem_peer_bps           | US       | nan        |            0.00203  |            -0.0206   |   nan        |    nan        |
| f8_global_vix_z            | US       |  -0.366    |           -0.361    |            -0.329    |    -0.364    |     -0.359    |
| f8_global_vix_chg5         | US       |  -0.16     |           -0.16     |            -0.15     |    -0.14     |     -0.15     |
| f8_local_vol_z             | US       |  -0.366    |           -0.361    |            -0.329    |    -0.364    |     -0.359    |
| f8_us_credit_chg20         | US       |  -0.01     |           -0.01     |            -0.01     |    -0.01     |     -0.01     |
| f8_home_fx_ret5            | US       |  -9.69e-05 |           -0.000134 |            -3.99e-05 |    -5.98e-06 |     -6.45e-05 |
| f8_home_fx_rv20_z          | US       |  -0.269    |           -0.268    |            -0.28     |    -0.266    |     -0.281    |
| f8_local_equity_dd20       | US       |  -0.00907  |           -0.00856  |            -0.00881  |    -0.00911  |     -0.00874  |
| f8_breadth_absz_gt2        | US       |   0.0571   |            0.0526   |             0.0571   |     0.0588   |      0.0571   |
| f9_dow                     | US       |   2        |            2        |             2        |     2        |      2        |
| f9_month_end_window        | US       |   0        |            0        |             0        |     0        |      0        |
| f9_days_to_holiday         | US       |  10        |           10        |            10        |    10        |     10        |
| f9_post_long_break         | US       |   0        |            0        |             0        |     0        |      0        |
| f9_index_rebalance_window  | US       |   0        |            0        |             0        |     0        |      0        |
| f10_physical               | US       |   0        |            0        |             1        |     0        |      0        |
| f10_age_log                | US       |   7.84     |            7.73     |             7.76     |     7.96     |      7.86     |
| f10_log_aum                | US       |  23.1      |           20.7      |            23.1      |    24.6      |     22.2      |
| f11_mispr_z                | US       | nan        |           -0.00159  |            -0.0113   |   nan        |    nan        |
| f11_mispr_med5             | US       | nan        |           -0.515    |             2.19     |   nan        |    nan        |
| f11_carry_spr              | US       | nan        |           -0.13     |             0.597    |   nan        |    nan        |
| f11_carry_spr_z            | US       | nan        |           -0.0147   |             0.00237  |   nan        |    nan        |
| f11_slope                  | US       | nan        |            5.45     |           nan        |   nan        |    nan        |
| f11_curve_carry            | US       | nan        |            4.98     |           nan        |   nan        |    nan        |
| f11_backw_run              | US       | nan        |            1        |             0        |   nan        |    nan        |
| f11_days_to_expiry         | US       | nan        |           15        |            15        |   nan        |    nan        |
| f11_basis_vol20            | US       | nan        |           28.7      |            84.4      |   nan        |    nan        |
| f12_real_yield_chg20       | US       |  -0.01     |           -0.01     |            -0.01     |    -0.01     |     -0.01     |
| f12_breakeven_chg20        | US       |   0.01     |            0.01     |             0        |     0        |      0        |
| f12_usd_ret20              | US       |  -4.46e-06 |            0.000146 |            -0.000257 |    -0.000308 |     -3.49e-05 |
| f12_policy_spread          | US       |  -4.05     |           -4.32     |            -3.55     |    -3.6      |     -3.8      |
| f12_us_bill                | US       |   0.52     |            0.37     |             1.1      |     1.01     |      0.93     |
| f12_in_bill                | US       |   6.47     |            6.52     |             6.44     |     6.42     |      6.44     |
| f12_gvz_z                  | US       |  -0.283    |           -0.272    |            -0.251    |    -0.293    |     -0.276    |
| f12_ovx_z                  | US       |  -0.303    |           -0.306    |            -0.262    |    -0.285    |     -0.292    |
| f12_gold_silver_ratio_z    | US       |   0.459    |            0.523    |             0.384    |     0.348    |      0.418    |
| f12_copper_gold_ratio_z    | US       |  -0.347    |           -0.441    |            -0.39     |    -0.196    |     -0.283    |
| f13_cot_mm_net_z           | US       | nan        |           -0.0611   |            -0.0116   |   nan        |    nan        |
| f13_cot_mm_net_chg         | US       | nan        |           -0.0877   |            -0.0787   |   nan        |    nan        |
| f13_etf_flow_agg20         | US       | nan        |          nan        |             0.333    |   nan        |    nan        |
| f1_z                       | IN       |  -0.0174   |          nan        |             0.00165  |     0.00304  |      0.0146   |
| f1_abs_z                   | IN       |   0.65     |          nan        |             0.633    |     0.644    |      0.629    |
| f1_excess_bps_rel          | IN       |   0        |          nan        |             0        |     0        |      0        |
| f1_z_mean5                 | IN       |  -0.00765  |          nan        |             0.0129   |    -0.0266   |      0.0334   |
| f1_z_mean20                | IN       |   0.0188   |          nan        |             0.0149   |    -0.0188   |      0.0431   |
| f1_absz_max5               | IN       |   1.37     |          nan        |             1.29     |     1.33     |      1.17     |
| f1_absz_max20              | IN       |   2.16     |          nan        |             2.13     |     2.01     |      1.74     |
| f1_n_absz_gt2_5            | IN       |   0        |          nan        |             0        |     0        |      0        |
| f1_n_absz_gt2_20           | IN       |   0        |          nan        |             0        |     0        |      0        |
| f1_sign_consistency5       | IN       |   0.6      |          nan        |             0.8      |     0.6      |      0.8      |
| f1_z_slope5                | IN       |   0.000239 |          nan        |             0.00299  |    -0.000129 |      0.000927 |
| f1_days_since_absz_gt3     | IN       |  75        |          nan        |            62        |    78        |    136        |
| f1_rt_dd_count20           | IN       |   0        |          nan        |             0        |     0        |      0        |
| f1_prem_std20_rel          | IN       |   0.893    |          nan        |             0.771    |     0.846    |      0.617    |
| f1_band_width_rel          | IN       |   4.58     |          nan        |             5.12     |     4        |      4.26     |
| f1_prem_bps_abs_level      | IN       |  19.7      |          nan        |            46.9      |    18.5      |    276        |
| f1_prem_adj_z              | IN       |  -0.0183   |          nan        |             0.00495  |     0.00314  |    nan        |
| f1_local_gap_bps           | IN       | nan        |          nan        |           -11.8      |   nan        |    nan        |
| f3_constraint_active       | IN       |   0        |          nan        |             0        |     0        |      0        |
| f3_constraint_age          | IN       | nan        |          nan        |            11.5      |   nan        |    280        |
| f3_peer_constraint_active  | IN       |   0        |          nan        |             0        |     0        |      0        |
| f4_edge_spread21           | IN       |  90.7      |          nan        |            82.2      |    82.2      |    148        |
| f4_edge_spread21_z         | IN       |  -0.244    |          nan        |            -0.262    |    -0.283    |     -0.167    |
| f4_amihud20_log            | IN       | -18.7      |          nan        |           -20.5      |   -21.3      |    -19.9      |
| f4_amihud20_z              | IN       |  -0.271    |          nan        |            -0.505    |    -0.701    |     -0.505    |
| f4_hl_range5_z             | IN       |  -0.209    |          nan        |            -0.287    |    -0.277    |     -0.3      |
| f4_volume_z                | IN       |   0.00759  |          nan        |            -0.0202   |    -0.0554   |     -0.0375   |
| f4_zero_vol_days20         | IN       |   0        |          nan        |             0        |     0        |      0        |
| f4_stale_close_flag        | IN       |   0        |          nan        |             0        |     0        |      0        |
| f4_ntrades_z               | IN       |  -0.00996  |          nan        |            -0.0128   |    -0.0359   |      0.038    |
| f5_div_bps                 | IN       |  -0.45     |          nan        |             0.303    |    -0.104    |      1.41     |
| f5_absdiv_mean5_z          | IN       |  -0.236    |          nan        |            -0.287    |    -0.266    |     -0.191    |
| f5_nav_unchanged_run       | IN       |   0        |          nan        |             0        |     0        |      0        |
| f5_corr_px_nav20           | IN       |   0.239    |          nan        |             0.856    |     0.964    |      0.349    |
| f5_lead_corr60             | IN       |  -0.0158   |          nan        |             0.0362   |     0.0474   |      0.0246   |
| f5_home_closed_today       | IN       |   0        |          nan        |             0        |     0        |      0        |
| f5_home_closed_next        | IN       |   0        |          nan        |             0        |     0        |      0        |
| f5_unsched_closure_active  | IN       |   0        |          nan        |             0        |     0        |      0        |
| f6_nav_rv5                 | IN       |   0.0195   |          nan        |             0.127    |     0.131    |      0.17     |
| f6_nav_rv20                | IN       |   0.0229   |          nan        |             0.138    |     0.148    |      0.184    |
| f6_nav_rv_ratio            | IN       |   0.799    |          nan        |             0.851    |     0.84     |      0.877    |
| f6_nav_dd20                | IN       |  -0.00115  |          nan        |            -0.0175   |    -0.0152   |     -0.0195   |
| f6_nav_absret_max5         | IN       |   0.00214  |          nan        |             0.0138   |     0.0144   |      0.018    |
| f6_und_rv20_z              | IN       |  -0.222    |          nan        |            -0.221    |    -0.264    |     -0.243    |
| f6_und_ret5                | IN       |   0.00236  |          nan        |             0.00296  |     0.00331  |      0.00351  |
| f6_lp_med5                 | IN       | nan        |          nan        |            22.7      |   nan        |    nan        |
| f6_lp_chg20                | IN       | nan        |          nan        |            -0.401    |   nan        |    nan        |
| f6_lp_z                    | IN       | nan        |          nan        |            -0.0101   |   nan        |    nan        |
| f6_wf_spot_to_future       | IN       | nan        |          nan        |            37.6      |   nan        |    nan        |
| f6_street_gap              | IN       | nan        |          nan        |             6.19     |   nan        |    nan        |
| f6_duty_change_recent      | IN       | nan        |          nan        |             0        |   nan        |    nan        |
| f7_turnover_surge5         | IN       |   1.48     |          nan        |             1.26     |     1.31     |      1.26     |
| f7_volume_surge1           | IN       |   1.02     |          nan        |             1.03     |     1.02     |      1.01     |
| f7_ret_px5                 | IN       |   0.00116  |          nan        |             0.00236  |     0.00373  |      0.00267  |
| f7_ret_px20                | IN       |   0.00459  |          nan        |             0.00917  |     0.012    |      0.012    |
| f7_peer_turnover_surge     | IN       |   1.51     |          nan        |             1.21     |     1.33     |      1.19     |
| f7_peer_z_median           | IN       |  -0.0298   |          nan        |             0.012    |    -0.00524  |      0.00193  |
| f7_own_minus_peer_z        | IN       |  -0.00626  |          nan        |             0.000153 |     0.00167  |     -0.019    |
| f7_peer_z_dispersion       | IN       |   0.84     |          nan        |             0.603    |     0.597    |      0.674    |
| f7_peer_share_absz_gt2     | IN       |   0        |          nan        |             0        |     0        |      0        |
| f7_peer_gap_bps            | IN       | nan        |          nan        |            50        |   nan        |    nan        |
| f7_prem_peer_bps           | IN       | nan        |          nan        |             0.043    |   nan        |    nan        |
| f8_global_vix_z            | IN       |  -0.326    |          nan        |            -0.354    |    -0.326    |     -0.359    |
| f8_global_vix_chg5         | IN       |  -0.16     |          nan        |            -0.15     |    -0.16     |     -0.15     |
| f8_local_vol_z             | IN       |  -0.274    |          nan        |            -0.288    |    -0.293    |     -0.287    |
| f8_us_credit_chg20         | IN       |  -0.02     |          nan        |            -0.01     |    -0.01     |     -0.01     |
| f8_home_fx_ret5            | IN       |   0.000629 |          nan        |             0.000754 |     0.000546 |      0.000749 |
| f8_home_fx_rv20_z          | IN       |  -0.0921   |          nan        |            -0.259    |    -0.31     |     -0.285    |
| f8_local_equity_dd20       | IN       |  -0.0135   |          nan        |            -0.0142   |    -0.014    |     -0.014    |
| f8_breadth_absz_gt2        | IN       |   0.0645   |          nan        |             0.0606   |     0.0556   |      0.0645   |
| f9_dow                     | IN       |   2        |          nan        |             2        |     2        |      2        |
| f9_month_end_window        | IN       |   0        |          nan        |             0        |     0        |      0        |
| f9_days_to_holiday         | IN       |  10        |          nan        |            10        |    10        |     10        |
| f9_post_long_break         | IN       |   0        |          nan        |             0        |     0        |      0        |
| f9_india_festival_window   | IN       |   0        |          nan        |             0        |     0        |      0        |
| f9_india_budget_window     | IN       |   0        |          nan        |             0        |     0        |      0        |
| f9_india_days_to_akshaya   | IN       |  30        |          nan        |            30        |    30        |     30        |
| f9_india_days_to_dhanteras | IN       |  30        |          nan        |            30        |    30        |     30        |
| f9_india_wedding_season    | IN       |   0        |          nan        |             0        |     0        |      0        |
| f9_india_days_to_budget    | IN       |  30        |          nan        |            30        |    30        |     30        |
| f9_india_days_since_budget | IN       |  30        |          nan        |            30        |    30        |     30        |
| f10_physical               | IN       |   0        |          nan        |             1        |     0        |      0        |
| f10_age_log                | IN       |   6.54     |          nan        |             7.07     |     7.54     |      6.99     |
| f11_mispr_z                | IN       | nan        |          nan        |             0.0433   |   nan        |    nan        |
| f11_mispr_med5             | IN       | nan        |          nan        |           -23.4      |   nan        |    nan        |
| f11_carry_spr              | IN       | nan        |          nan        |            -2.29     |   nan        |    nan        |
| f11_carry_spr_z            | IN       | nan        |          nan        |             0.0387   |   nan        |    nan        |
| f11_slope                  | IN       | nan        |          nan        |             4.78     |   nan        |    nan        |
| f11_curve_carry            | IN       | nan        |          nan        |            -1.25     |   nan        |    nan        |
| f11_backw_run              | IN       | nan        |          nan        |             0        |   nan        |    nan        |
| f11_days_to_expiry         | IN       | nan        |          nan        |            40        |   nan        |    nan        |
| f11_gap_in_us              | IN       | nan        |          nan        |           -30.8      |   nan        |    nan        |
| f11_basis_vol20            | IN       | nan        |          nan        |            90.3      |   nan        |    nan        |
| f12_real_yield_chg20       | IN       |   0.01     |          nan        |             0        |    -0.01     |      0.01     |
| f12_breakeven_chg20        | IN       |   0.01     |          nan        |             0        |     0.01     |      0        |
| f12_usd_ret20              | IN       |  -0.000323 |          nan        |             4.73e-05 |    -0.000251 |      0.000435 |
| f12_policy_spread          | IN       |  -1.9      |          nan        |            -3.31     |    -3.58     |     -3.05     |
| f12_us_bill                | IN       |   3.8      |          nan        |             1.89     |     1.06     |      2.38     |
| f12_in_bill                | IN       |   5.88     |          nan        |             6.45     |     6.4      |      6.43     |
| f12_gvz_z                  | IN       |   0.0396   |          nan        |            -0.11     |    -0.23     |     -0.0777   |
| f12_ovx_z                  | IN       |  -0.158    |          nan        |            -0.244    |    -0.26     |     -0.242    |
| f12_gold_silver_ratio_z    | IN       |   0.192    |          nan        |             0.374    |     0.496    |      0.434    |
| f12_copper_gold_ratio_z    | IN       |  -0.8      |          nan        |            -0.587    |    -0.534    |     -0.734    |
| f12_inr_ret20              | IN       |   0.00214  |          nan        |             0.00229  |     0.00164  |      0.00241  |
| f13_cot_mm_net_z           | IN       | nan        |          nan        |            -0.117    |   nan        |    nan        |
| f13_cot_mm_net_chg         | IN       | nan        |          nan        |            -0.155    |   nan        |    nan        |
| f13_etf_flow_agg20         | IN       | nan        |          nan        |             0.152    |   nan        |    nan        |

## Scale-free check for core features (T10.5 item 5; flag when |median US − median IN| > 0.5 × mean IQR)

| feature                   | asset_class        |   median_US |    iqr_US |   median_IN |    iqr_IN |   gap_over_iqr | transfer_risk   |
|:--------------------------|:-------------------|------------:|----------:|------------:|----------:|---------------:|:----------------|
| f1_z                      | commodity_physical |    0        |   1.39    |    0.00165  |   1.27    |       0.00125  | False           |
| f1_z                      | bond               |   -0.034    |   1.26    |   -0.0174   |   1.3     |       0.013    | False           |
| f1_z                      | intl_equity        |   -0.000721 |   1.32    |    0.0146   |   1.27    |       0.0119   | False           |
| f1_z                      | dom_equity         |    0.00577  |   0.897   |    0.00304  |   1.29    |       0.0025   | False           |
| f1_abs_z                  | commodity_physical |    0.694    |   1.01    |    0.633    |   0.99    |       0.0606   | False           |
| f1_abs_z                  | bond               |    0.631    |   0.909   |    0.65     |   0.906   |       0.0208   | False           |
| f1_abs_z                  | intl_equity        |    0.658    |   0.909   |    0.629    |   1.01    |       0.0307   | False           |
| f1_abs_z                  | dom_equity         |    0.448    |   0.637   |    0.644    |   0.822   |       0.268    | False           |
| f1_excess_bps_rel         | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f1_excess_bps_rel         | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f1_excess_bps_rel         | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f1_excess_bps_rel         | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f1_z_mean5                | commodity_physical |    0.00447  |   0.71    |    0.0129   |   1.02    |       0.00978  | False           |
| f1_z_mean5                | bond               |   -0.0462   |   0.85    |   -0.00765  |   0.887   |       0.0444   | False           |
| f1_z_mean5                | intl_equity        |   -0.0191   |   0.794   |    0.0334   |   1.09    |       0.0558   | False           |
| f1_z_mean5                | dom_equity         |   -0.000616 |   0.468   |   -0.0266   |   0.878   |       0.0387   | False           |
| f1_z_mean20               | commodity_physical |   -0.00701  |   0.403   |    0.0149   |   0.806   |       0.0362   | False           |
| f1_z_mean20               | bond               |   -0.0535   |   0.567   |    0.0188   |   0.645   |       0.119    | False           |
| f1_z_mean20               | intl_equity        |   -0.0287   |   0.524   |    0.0431   |   0.923   |       0.0992   | False           |
| f1_z_mean20               | dom_equity         |   -0.00631  |   0.28    |   -0.0188   |   0.639   |       0.0272   | False           |
| f1_absz_max5              | commodity_physical |    1.79     |   1.43    |    1.29     |   1.33    |       0.365    | False           |
| f1_absz_max5              | bond               |    1.37     |   1.2     |    1.37     |   1.21    |       0.00642  | False           |
| f1_absz_max5              | intl_equity        |    1.51     |   1.19    |    1.17     |   1.29    |       0.277    | False           |
| f1_absz_max5              | dom_equity         |    1.08     |   0.875   |    1.33     |   0.968   |       0.265    | False           |
| f1_absz_max20             | commodity_physical |    2.96     |   2.06    |    2.13     |   2       |       0.411    | False           |
| f1_absz_max20             | bond               |    2.14     |   1.7     |    2.16     |   1.66    |       0.014    | False           |
| f1_absz_max20             | intl_equity        |    2.37     |   1.67    |    1.74     |   1.66    |       0.379    | False           |
| f1_absz_max20             | dom_equity         |    1.7      |   1.16    |    2.01     |   1.42    |       0.236    | False           |
| f1_n_absz_gt2_5           | commodity_physical |    0        |   1       |    0        |   1       |       0        | False           |
| f1_n_absz_gt2_5           | bond               |    0        |   1       |    0        |   0       |       0        | False           |
| f1_n_absz_gt2_5           | intl_equity        |    0        |   1       |    0        |   0       |       0        | False           |
| f1_n_absz_gt2_5           | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f1_n_absz_gt2_20          | commodity_physical |    2        |   2       |    0        |   3       |       0.8      | True            |
| f1_n_absz_gt2_20          | bond               |    1        |   2       |    0        |   2       |       0.5      | False           |
| f1_n_absz_gt2_20          | intl_equity        |    1        |   3       |    0        |   2       |       0.4      | False           |
| f1_n_absz_gt2_20          | dom_equity         |    0        |   1       |    0        |   2       |       0        | False           |
| f1_sign_consistency5      | commodity_physical |    0.6      |   0.4     |    0.8      |   0.4     |       0.5      | True            |
| f1_sign_consistency5      | bond               |    0.8      |   0.6     |    0.6      |   0.4     |       0.4      | False           |
| f1_sign_consistency5      | intl_equity        |    0.6      |   0.4     |    0.8      |   0.4     |       0.5      | True            |
| f1_sign_consistency5      | dom_equity         |    0.6      |   0.4     |    0.6      |   0.4     |       0        | False           |
| f1_z_slope5               | commodity_physical |   -0.00478  |   0.492   |    0.00299  |   0.302   |       0.0196   | False           |
| f1_z_slope5               | bond               |   -0.00419  |   0.38    |    0.000239 |   0.372   |       0.0118   | False           |
| f1_z_slope5               | intl_equity        |   -0.00653  |   0.413   |    0.000927 |   0.251   |       0.0225   | False           |
| f1_z_slope5               | dom_equity         |    0.00269  |   0.296   |   -0.000129 |   0.375   |       0.00839  | False           |
| f1_days_since_absz_gt3    | commodity_physical |   21        |  43       |   62        | 162       |       0.4      | False           |
| f1_days_since_absz_gt3    | bond               |   64        | 151       |   75        | 230       |       0.0577   | False           |
| f1_days_since_absz_gt3    | intl_equity        |   44        |  94       |  136        | 220       |       0.586    | True            |
| f1_days_since_absz_gt3    | dom_equity         |  174        | 205       |   78        | 212       |       0.46     | False           |
| f1_rt_dd_count20          | commodity_physical |    0        |   1       |    0        |   0       |       0        | False           |
| f1_rt_dd_count20          | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f1_rt_dd_count20          | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f1_rt_dd_count20          | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f1_prem_std20_rel         | commodity_physical |    1.18     |   0.559   |    0.771    |   0.636   |       0.683    | True            |
| f1_prem_std20_rel         | bond               |    0.865    |   0.571   |    0.893    |   0.595   |       0.0475   | False           |
| f1_prem_std20_rel         | intl_equity        |    0.962    |   0.552   |    0.617    |   0.597   |       0.6      | True            |
| f1_prem_std20_rel         | dom_equity         |    0.71     |   0.44    |    0.846    |   0.451   |       0.305    | False           |
| f1_band_width_rel         | commodity_physical |    5.21     |   1.13    |    5.12     |   2.19    |       0.0512   | False           |
| f1_band_width_rel         | bond               |    4.7      |   1.28    |    4.58     |   1.51    |       0.0852   | False           |
| f1_band_width_rel         | intl_equity        |    4.76     |   0.971   |    4.26     |   1.86    |       0.353    | False           |
| f1_band_width_rel         | dom_equity         |    3.22     |   1.94    |    4        |   1.64    |       0.431    | False           |
| f1_prem_bps_abs_level     | commodity_physical |   37        |  63.1     |   46.9      |  98.5     |       0.123    | False           |
| f1_prem_bps_abs_level     | bond               |   17.2      |  29.9     |   19.7      |  33.9     |       0.0795   | False           |
| f1_prem_bps_abs_level     | intl_equity        |   34        |  55       |  276        | 931       |       0.491    | False           |
| f1_prem_bps_abs_level     | dom_equity         |    2.69     |   4.39    |   18.5      |  24.5     |       1.1      | True            |
| f3_constraint_active      | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f3_constraint_active      | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f3_constraint_active      | intl_equity        |    0        |   0       |    0        |   1       |       0        | False           |
| f3_constraint_active      | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f3_constraint_age         | commodity_physical |   30.5      |  30.5     |   11.5      |  31.8     |       0.61     | True            |
| f3_constraint_age         | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f3_constraint_age         | intl_equity        |  nan        | nan       |  280        | 374       |     nan        | False           |
| f3_constraint_age         | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f3_peer_constraint_active | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f3_peer_constraint_active | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f3_peer_constraint_active | intl_equity        |    0        |   0       |    0        |   1       |       0        | False           |
| f3_peer_constraint_active | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f4_edge_spread21          | commodity_physical |   35.6      |  30.3     |   82.2      |  93.3     |       0.755    | True            |
| f4_edge_spread21          | bond               |   13.3      |  14.2     |   90.7      | 104       |       1.31     | True            |
| f4_edge_spread21          | intl_equity        |   45.8      |  41.4     |  148        | 117       |       1.29     | True            |
| f4_edge_spread21          | dom_equity         |   29.5      |  26       |   82.2      | 107       |       0.795    | True            |
| f4_edge_spread21_z        | commodity_physical |   -0.0913   |   1.41    |   -0.262    |   1.28    |       0.127    | False           |
| f4_edge_spread21_z        | bond               |   -0.254    |   1.22    |   -0.244    |   1.34    |       0.00766  | False           |
| f4_edge_spread21_z        | intl_equity        |   -0.211    |   1.27    |   -0.167    |   1.36    |       0.0339   | False           |
| f4_edge_spread21_z        | dom_equity         |   -0.206    |   1.25    |   -0.283    |   1.25    |       0.0617   | False           |
| f4_amihud20_log           | commodity_physical |  -24.1      |   2.3     |  -20.5      |   3.49    |       1.25     | True            |
| f4_amihud20_log           | bond               |  -25.4      |   2.13    |  -18.7      |   6.67    |       1.53     | True            |
| f4_amihud20_log           | intl_equity        |  -23.5      |   3.11    |  -19.9      |   4.6     |       0.946    | True            |
| f4_amihud20_log           | dom_equity         |  -26.8      |   1.8     |  -21.3      |   4.05    |       1.88     | True            |
| f4_amihud20_z             | commodity_physical |   -0.442    |   1.69    |   -0.505    |   1.76    |       0.0365   | False           |
| f4_amihud20_z             | bond               |   -0.491    |   1.67    |   -0.271    |   1.79    |       0.128    | False           |
| f4_amihud20_z             | intl_equity        |   -0.317    |   1.83    |   -0.505    |   1.8     |       0.104    | False           |
| f4_amihud20_z             | dom_equity         |   -0.296    |   1.81    |   -0.701    |   1.41    |       0.252    | False           |
| f4_hl_range5_z            | commodity_physical |   -0.213    |   1.28    |   -0.287    |   1.05    |       0.0628   | False           |
| f4_hl_range5_z            | bond               |   -0.316    |   1.17    |   -0.209    |   1.13    |       0.0926   | False           |
| f4_hl_range5_z            | intl_equity        |   -0.278    |   1.17    |   -0.3      |   1.25    |       0.0182   | False           |
| f4_hl_range5_z            | dom_equity         |   -0.285    |   1.19    |   -0.277    |   1.09    |       0.00699  | False           |
| f4_volume_z               | commodity_physical |   -0.0654   |   1.43    |   -0.0202   |   1.42    |       0.0317   | False           |
| f4_volume_z               | bond               |    0.00756  |   1.37    |    0.00759  |   1.33    |       2.36e-05 | False           |
| f4_volume_z               | intl_equity        |   -0.0105   |   1.41    |   -0.0375   |   1.4     |       0.0192   | False           |
| f4_volume_z               | dom_equity         |   -0.0668   |   1.4     |   -0.0554   |   1.35    |       0.00827  | False           |
| f4_zero_vol_days20        | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f4_zero_vol_days20        | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f4_zero_vol_days20        | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f4_zero_vol_days20        | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f4_stale_close_flag       | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f4_stale_close_flag       | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f4_stale_close_flag       | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f4_stale_close_flag       | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_div_bps                | commodity_physical |    0        | 111       |    0.303    |  57.7     |       0.00359  | False           |
| f5_div_bps                | bond               |   -0.151    |  20.2     |   -0.45     |  32.3     |       0.0114   | False           |
| f5_div_bps                | intl_equity        |   -0.441    |  81.1     |    1.41     | 180       |       0.0142   | False           |
| f5_div_bps                | dom_equity         |    0        |   7.4     |   -0.104    |  30.8     |       0.00547  | False           |
| f5_absdiv_mean5_z         | commodity_physical |   -0.193    |   1.23    |   -0.287    |   0.954   |       0.0863   | False           |
| f5_absdiv_mean5_z         | bond               |   -0.288    |   1.05    |   -0.236    |   1.04    |       0.0497   | False           |
| f5_absdiv_mean5_z         | intl_equity        |   -0.286    |   1.13    |   -0.191    |   1.21    |       0.0814   | False           |
| f5_absdiv_mean5_z         | dom_equity         |   -0.255    |   1.11    |   -0.266    |   0.94    |       0.0107   | False           |
| f5_nav_unchanged_run      | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_nav_unchanged_run      | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_nav_unchanged_run      | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_nav_unchanged_run      | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_corr_px_nav20          | commodity_physical |    0.607    |   0.365   |    0.856    |   0.258   |       0.798    | True            |
| f5_corr_px_nav20          | bond               |    0.828    |   0.262   |    0.239    |   0.449   |       1.66     | True            |
| f5_corr_px_nav20          | intl_equity        |    0.844    |   0.272   |    0.349    |   0.58    |       1.16     | True            |
| f5_corr_px_nav20          | dom_equity         |    0.998    |   0.00458 |    0.964    |   0.0851  |       0.763    | True            |
| f5_lead_corr60            | commodity_physical |    0.372    |   0.293   |    0.0362   |   0.188   |       1.4      | True            |
| f5_lead_corr60            | bond               |    0.168    |   0.335   |   -0.0158   |   0.204   |       0.681    | True            |
| f5_lead_corr60            | intl_equity        |    0.169    |   0.253   |    0.0246   |   0.217   |       0.614    | True            |
| f5_lead_corr60            | dom_equity         |   -0.0514   |   0.172   |    0.0474   |   0.172   |       0.573    | True            |
| f5_home_closed_today      | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_home_closed_today      | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_home_closed_today      | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_home_closed_today      | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_home_closed_next       | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_home_closed_next       | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_home_closed_next       | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_home_closed_next       | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_unsched_closure_active | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_unsched_closure_active | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_unsched_closure_active | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f5_unsched_closure_active | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f6_nav_rv5                | commodity_physical |    0.155    |   0.135   |    0.127    |   0.11    |       0.228    | False           |
| f6_nav_rv5                | bond               |    0.0367   |   0.0444  |    0.0195   |   0.0184  |       0.547    | True            |
| f6_nav_rv5                | intl_equity        |    0.176    |   0.137   |    0.17     |   0.135   |       0.0471   | False           |
| f6_nav_rv5                | dom_equity         |    0.131    |   0.114   |    0.131    |   0.109   |       0.00229  | False           |
| f6_nav_rv20               | commodity_physical |    0.167    |   0.122   |    0.138    |   0.0991  |       0.268    | False           |
| f6_nav_rv20               | bond               |    0.0418   |   0.0431  |    0.0229   |   0.0165  |       0.634    | True            |
| f6_nav_rv20               | intl_equity        |    0.194    |   0.117   |    0.184    |   0.117   |       0.0834   | False           |
| f6_nav_rv20               | dom_equity         |    0.142    |   0.0993  |    0.148    |   0.0949  |       0.0587   | False           |
| f6_nav_rv_ratio           | commodity_physical |    0.869    |   0.494   |    0.851    |   0.534   |       0.0359   | False           |
| f6_nav_rv_ratio           | bond               |    0.806    |   0.591   |    0.799    |   0.618   |       0.0119   | False           |
| f6_nav_rv_ratio           | intl_equity        |    0.86     |   0.513   |    0.877    |   0.524   |       0.0329   | False           |
| f6_nav_rv_ratio           | dom_equity         |    0.868    |   0.556   |    0.84     |   0.543   |       0.0511   | False           |
| f6_nav_dd20               | commodity_physical |   -0.0225   |   0.041   |   -0.0175   |   0.0347  |       0.133    | False           |
| f6_nav_dd20               | bond               |   -0.00598  |   0.0141  |   -0.00115  |   0.00426 |       0.527    | True            |
| f6_nav_dd20               | intl_equity        |   -0.0234   |   0.0486  |   -0.0195   |   0.0425  |       0.085    | False           |
| f6_nav_dd20               | dom_equity         |   -0.0114   |   0.0307  |   -0.0152   |   0.0359  |       0.115    | False           |
| f6_nav_absret_max5        | commodity_physical |    0.017    |   0.0149  |    0.0138   |   0.012   |       0.239    | False           |
| f6_nav_absret_max5        | bond               |    0.00413  |   0.00488 |    0.00214  |   0.00204 |       0.576    | True            |
| f6_nav_absret_max5        | intl_equity        |    0.019    |   0.0146  |    0.018    |   0.0134  |       0.0669   | False           |
| f6_nav_absret_max5        | dom_equity         |    0.0139   |   0.0118  |    0.0144   |   0.0116  |       0.0396   | False           |
| f6_und_rv20_z             | commodity_physical |   -0.18     |   1.41    |   -0.221    |   1.36    |       0.0291   | False           |
| f6_und_rv20_z             | bond               |  nan        | nan       |   -0.222    |   1.33    |     nan        | False           |
| f6_und_rv20_z             | intl_equity        |   -0.262    |   1.36    |   -0.243    |   1.34    |       0.0144   | False           |
| f6_und_rv20_z             | dom_equity         |   -0.282    |   1.44    |   -0.264    |   1.32    |       0.0132   | False           |
| f6_und_ret5               | commodity_physical |    0.00301  |   0.0335  |    0.00296  |   0.0325  |       0.00137  | False           |
| f6_und_ret5               | bond               |  nan        | nan       |    0.00236  |   0.024   |     nan        | False           |
| f6_und_ret5               | intl_equity        |    0.0032   |   0.0334  |    0.00351  |   0.0347  |       0.00896  | False           |
| f6_und_ret5               | dom_equity         |    0.00374  |   0.0243  |    0.00331  |   0.0275  |       0.0164   | False           |
| f6_lp_med5                | commodity_physical |    9.53     |  42       |   22.7      | 127       |       0.156    | False           |
| f6_lp_med5                | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f6_lp_med5                | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f6_lp_med5                | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f6_lp_chg20               | commodity_physical |   -1.8      |  53.1     |   -0.401    | 133       |       0.015    | False           |
| f6_lp_chg20               | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f6_lp_chg20               | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f6_lp_chg20               | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f6_lp_z                   | commodity_physical |   -0.0271   |   1.25    |   -0.0101   |   1.45    |       0.0126   | False           |
| f6_lp_z                   | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f6_lp_z                   | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f6_lp_z                   | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f7_turnover_surge5        | commodity_physical |    1.07     |   0.527   |    1.26     |   1.13    |       0.228    | False           |
| f7_turnover_surge5        | bond               |    1.08     |   0.443   |    1.48     |   1.91    |       0.335    | False           |
| f7_turnover_surge5        | intl_equity        |    1.06     |   0.448   |    1.26     |   1.12    |       0.246    | False           |
| f7_turnover_surge5        | dom_equity         |    1.04     |   0.357   |    1.31     |   1.28    |       0.332    | False           |
| f7_volume_surge1          | commodity_physical |    1        |   0.664   |    1.03     |   1.23    |       0.0238   | False           |
| f7_volume_surge1          | bond               |    1.03     |   0.614   |    1.02     |   1.7     |       0.0108   | False           |
| f7_volume_surge1          | intl_equity        |    1.01     |   0.618   |    1.01     |   1.25    |       0.000348 | False           |
| f7_volume_surge1          | dom_equity         |    0.991    |   0.5     |    1.02     |   1.24    |       0.0356   | False           |
| f7_ret_px5                | commodity_physical |    0.00281  |   0.0327  |    0.00236  |   0.0264  |       0.0153   | False           |
| f7_ret_px5                | bond               |    0.000431 |   0.00975 |    0.00116  |   0.00601 |       0.0927   | False           |
| f7_ret_px5                | intl_equity        |    0.00235  |   0.0407  |    0.00267  |   0.0345  |       0.00873  | False           |
| f7_ret_px5                | dom_equity         |    0.00364  |   0.0261  |    0.00373  |   0.0298  |       0.00349  | False           |
| f7_ret_px20               | commodity_physical |    0.00593  |   0.0707  |    0.00917  |   0.0577  |       0.0504   | False           |
| f7_ret_px20               | bond               |    0.000858 |   0.0198  |    0.00459  |   0.0122  |       0.234    | False           |
| f7_ret_px20               | intl_equity        |    0.00719  |   0.0821  |    0.012    |   0.0736  |       0.0622   | False           |
| f7_ret_px20               | dom_equity         |    0.0132   |   0.0522  |    0.012    |   0.063   |       0.0197   | False           |
| f7_peer_turnover_surge    | commodity_physical |    1.09     |   0.481   |    1.21     |   0.663   |       0.221    | False           |
| f7_peer_turnover_surge    | bond               |    1.07     |   0.305   |    1.51     |   0.98    |       0.688    | True            |
| f7_peer_turnover_surge    | intl_equity        |    1.07     |   0.322   |    1.19     |   0.59    |       0.256    | False           |
| f7_peer_turnover_surge    | dom_equity         |    1.04     |   0.317   |    1.33     |   0.896   |       0.474    | False           |
| f7_peer_z_median          | commodity_physical |    0.0066   |   1.29    |    0.012    |   1.03    |       0.00464  | False           |
| f7_peer_z_median          | bond               |   -0.0457   |   0.857   |   -0.0298   |   0.789   |       0.0193   | False           |
| f7_peer_z_median          | intl_equity        |    0.00679  |   0.974   |    0.00193  |   1       |       0.00492  | False           |
| f7_peer_z_median          | dom_equity         |    0.00391  |   0.72    |   -0.00524  |   0.958   |       0.0109   | False           |
| f7_own_minus_peer_z       | commodity_physical |    0.000933 |   0.5     |    0.000153 |   0.74    |       0.00126  | False           |
| f7_own_minus_peer_z       | bond               |    0.00273  |   1.17    |   -0.00626  |   1.32    |       0.00721  | False           |
| f7_own_minus_peer_z       | intl_equity        |   -0.00254  |   1.16    |   -0.019    |   1.45    |       0.0126   | False           |
| f7_own_minus_peer_z       | dom_equity         |   -1.07e-05 |   0.71    |    0.00167  |   1.24    |       0.00172  | False           |
| f7_peer_z_dispersion      | commodity_physical |    0.0796   |   0.267   |    0.603    |   0.561   |       1.27     | True            |
| f7_peer_z_dispersion      | bond               |    0.773    |   0.714   |    0.84     |   0.795   |       0.089    | False           |
| f7_peer_z_dispersion      | intl_equity        |    0.648    |   0.659   |    0.674    |   0.88    |       0.0338   | False           |
| f7_peer_z_dispersion      | dom_equity         |    0.406    |   0.382   |    0.597    |   0.638   |       0.374    | False           |
| f7_peer_share_absz_gt2    | commodity_physical |    0        |   0       |    0        |   0.125   |       0        | False           |
| f7_peer_share_absz_gt2    | bond               |    0        |   0.143   |    0        |   0.167   |       0        | False           |
| f7_peer_share_absz_gt2    | intl_equity        |    0        |   0.125   |    0        |   0.333   |       0        | False           |
| f7_peer_share_absz_gt2    | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f8_global_vix_z           | commodity_physical |   -0.329    |   1.41    |   -0.354    |   1.27    |       0.0187   | False           |
| f8_global_vix_z           | bond               |   -0.366    |   1.35    |   -0.326    |   1.24    |       0.0308   | False           |
| f8_global_vix_z           | intl_equity        |   -0.359    |   1.37    |   -0.359    |   1.29    |       0.000489 | False           |
| f8_global_vix_z           | dom_equity         |   -0.364    |   1.38    |   -0.326    |   1.37    |       0.0276   | False           |
| f8_global_vix_chg5        | commodity_physical |   -0.15     |   2.74    |   -0.15     |   2.73    |       6.49e-16 | False           |
| f8_global_vix_chg5        | bond               |   -0.16     |   2.77    |   -0.16     |   2.74    |       0        | False           |
| f8_global_vix_chg5        | intl_equity        |   -0.15     |   2.66    |   -0.15     |   2.75    |       6.57e-16 | False           |
| f8_global_vix_chg5        | dom_equity         |   -0.14     |   2.61    |   -0.16     |   2.84    |       0.00734  | False           |
| f8_local_vol_z            | commodity_physical |   -0.329    |   1.41    |   -0.288    |   1.36    |       0.0295   | False           |
| f8_local_vol_z            | bond               |   -0.366    |   1.35    |   -0.274    |   1.36    |       0.0677   | False           |
| f8_local_vol_z            | intl_equity        |   -0.359    |   1.37    |   -0.287    |   1.39    |       0.0526   | False           |
| f8_local_vol_z            | dom_equity         |   -0.364    |   1.38    |   -0.293    |   1.35    |       0.0521   | False           |
| f8_us_credit_chg20        | commodity_physical |   -0.01     |   0.17    |   -0.01     |   0.16    |       1.35e-15 | False           |
| f8_us_credit_chg20        | bond               |   -0.01     |   0.17    |   -0.02     |   0.15    |       0.0625   | False           |
| f8_us_credit_chg20        | intl_equity        |   -0.01     |   0.17    |   -0.01     |   0.16    |       1.35e-15 | False           |
| f8_us_credit_chg20        | dom_equity         |   -0.01     |   0.17    |   -0.01     |   0.17    |       1.31e-15 | False           |
| f8_home_fx_ret5           | commodity_physical |   -3.99e-05 |   0.00917 |    0.000754 |   0.00847 |       0.0901   | False           |
| f8_home_fx_ret5           | bond               |   -9.69e-05 |   0.0093  |    0.000629 |   0.00689 |       0.0897   | False           |
| f8_home_fx_ret5           | intl_equity        |   -6.45e-05 |   0.00866 |    0.000749 |   0.00772 |       0.0993   | False           |
| f8_home_fx_ret5           | dom_equity         |   -5.98e-06 |   0.00921 |    0.000546 |   0.00879 |       0.0613   | False           |
| f8_home_fx_rv20_z         | commodity_physical |   -0.28     |   1.54    |   -0.259    |   1.51    |       0.0142   | False           |
| f8_home_fx_rv20_z         | bond               |   -0.269    |   1.54    |   -0.0921   |   1.62    |       0.112    | False           |
| f8_home_fx_rv20_z         | intl_equity        |   -0.281    |   1.46    |   -0.285    |   1.52    |       0.00283  | False           |
| f8_home_fx_rv20_z         | dom_equity         |   -0.266    |   1.58    |   -0.31     |   1.47    |       0.0284   | False           |
| f8_local_equity_dd20      | commodity_physical |   -0.00881  |   0.027   |   -0.0142   |   0.0304  |       0.187    | False           |
| f8_local_equity_dd20      | bond               |   -0.00907  |   0.0268  |   -0.0135   |   0.0279  |       0.162    | False           |
| f8_local_equity_dd20      | intl_equity        |   -0.00874  |   0.0257  |   -0.014    |   0.03    |       0.187    | False           |
| f8_local_equity_dd20      | dom_equity         |   -0.00911  |   0.0264  |   -0.014    |   0.0319  |       0.169    | False           |
| f8_breadth_absz_gt2       | commodity_physical |    0.0571   |   0.0976  |    0.0606   |   0.124   |       0.0312   | False           |
| f8_breadth_absz_gt2       | bond               |    0.0571   |   0.0976  |    0.0645   |   0.109   |       0.0716   | False           |
| f8_breadth_absz_gt2       | intl_equity        |    0.0571   |   0.0976  |    0.0645   |   0.124   |       0.0667   | False           |
| f8_breadth_absz_gt2       | dom_equity         |    0.0588   |   0.0976  |    0.0556   |   0.143   |       0.0272   | False           |
| f9_dow                    | commodity_physical |    2        |   2       |    2        |   2       |       0        | False           |
| f9_dow                    | bond               |    2        |   2       |    2        |   2       |       0        | False           |
| f9_dow                    | intl_equity        |    2        |   2       |    2        |   2       |       0        | False           |
| f9_dow                    | dom_equity         |    2        |   2       |    2        |   2       |       0        | False           |
| f9_month_end_window       | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f9_month_end_window       | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f9_month_end_window       | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f9_month_end_window       | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f9_days_to_holiday        | commodity_physical |   10        |   2       |   10        |   5       |       0        | False           |
| f9_days_to_holiday        | bond               |   10        |   2       |   10        |   5       |       0        | False           |
| f9_days_to_holiday        | intl_equity        |   10        |   2       |   10        |   5       |       0        | False           |
| f9_days_to_holiday        | dom_equity         |   10        |   2       |   10        |   4.5     |       0        | False           |
| f9_post_long_break        | commodity_physical |    0        |   0       |    0        |   0       |     nan        | False           |
| f9_post_long_break        | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f9_post_long_break        | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f9_post_long_break        | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f10_physical              | commodity_physical |    1        |   0       |    1        |   0       |     nan        | False           |
| f10_physical              | bond               |    0        |   0       |    0        |   0       |     nan        | False           |
| f10_physical              | intl_equity        |    0        |   0       |    0        |   0       |     nan        | False           |
| f10_physical              | dom_equity         |    0        |   0       |    0        |   0       |     nan        | False           |
| f10_age_log               | commodity_physical |    7.76     |   1.22    |    7.07     |   1.78    |       0.457    | False           |
| f10_age_log               | bond               |    7.84     |   1.1     |    6.54     |   1.32    |       1.07     | True            |
| f10_age_log               | intl_equity        |    7.86     |   1.11    |    6.99     |   1.47    |       0.67     | True            |
| f10_age_log               | dom_equity         |    7.96     |   1.1     |    7.54     |   1.17    |       0.375    | False           |
| f11_mispr_z               | commodity_physical |   -0.0113   |   1.39    |    0.0433   |   1.32    |       0.0403   | False           |
| f11_mispr_z               | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_mispr_z               | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_mispr_z               | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_carry_spr             | commodity_physical |    0.597    |  14.1     |   -2.29     |   8.88    |       0.252    | False           |
| f11_carry_spr             | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_carry_spr             | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_carry_spr             | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_carry_spr_z           | commodity_physical |    0.00237  |   1.6     |    0.0387   |   1.38    |       0.0244   | False           |
| f11_carry_spr_z           | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_carry_spr_z           | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_carry_spr_z           | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_slope                 | commodity_physical |  nan        | nan       |    4.78     |   5.63    |     nan        | False           |
| f11_slope                 | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_slope                 | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_slope                 | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_backw_run             | commodity_physical |    0        |   3       |    0        |   1       |       0        | False           |
| f11_backw_run             | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_backw_run             | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f11_backw_run             | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f12_real_yield_chg20      | commodity_physical |   -0.01     |   0.24    |    0        |   0.23    |       0.0426   | False           |
| f12_real_yield_chg20      | bond               |   -0.01     |   0.24    |    0.01     |   0.25    |       0.0816   | False           |
| f12_real_yield_chg20      | intl_equity        |   -0.01     |   0.24    |    0.01     |   0.25    |       0.0816   | False           |
| f12_real_yield_chg20      | dom_equity         |   -0.01     |   0.24    |   -0.01     |   0.23    |       0        | False           |
| f12_breakeven_chg20       | commodity_physical |    0        |   0.17    |    0        |   0.15    |       0        | False           |
| f12_breakeven_chg20       | bond               |    0.01     |   0.17    |    0.01     |   0.13    |       0        | False           |
| f12_breakeven_chg20       | intl_equity        |    0        |   0.16    |    0        |   0.14    |       0        | False           |
| f12_breakeven_chg20       | dom_equity         |    0        |   0.17    |    0.01     |   0.16    |       0.0606   | False           |
| f12_usd_ret20             | commodity_physical |   -0.000257 |   0.0203  |    4.73e-05 |   0.0207  |       0.0149   | False           |
| f12_usd_ret20             | bond               |   -4.46e-06 |   0.0205  |   -0.000323 |   0.0208  |       0.0154   | False           |
| f12_usd_ret20             | intl_equity        |   -3.49e-05 |   0.0203  |    0.000435 |   0.0213  |       0.0226   | False           |
| f12_usd_ret20             | dom_equity         |   -0.000308 |   0.0203  |   -0.000251 |   0.0212  |       0.00273  | False           |
| f12_policy_spread         | commodity_physical |   -3.55     |   4.36    |   -3.31     |   4.96    |       0.0517   | False           |
| f12_policy_spread         | bond               |   -4.05     |   4.33    |   -1.9      |   1.65    |       0.717    | True            |
| f12_policy_spread         | intl_equity        |   -3.8      |   4.64    |   -3.05     |   3.49    |       0.183    | False           |
| f12_policy_spread         | dom_equity         |   -3.6      |   4.57    |   -3.58     |   3.93    |       0.00499  | False           |
| f12_gvz_z                 | commodity_physical |   -0.251    |   1.59    |   -0.11     |   1.61    |       0.0888   | False           |
| f12_gvz_z                 | bond               |   -0.283    |   1.58    |    0.0396   |   1.5     |       0.21     | False           |
| f12_gvz_z                 | intl_equity        |   -0.276    |   1.59    |   -0.0777   |   1.56    |       0.126    | False           |
| f12_gvz_z                 | dom_equity         |   -0.293    |   1.58    |   -0.23     |   1.56    |       0.0401   | False           |
| f12_ovx_z                 | commodity_physical |   -0.262    |   1.44    |   -0.244    |   1.33    |       0.0132   | False           |
| f12_ovx_z                 | bond               |   -0.303    |   1.43    |   -0.158    |   1.2     |       0.11     | False           |
| f12_ovx_z                 | intl_equity        |   -0.292    |   1.42    |   -0.242    |   1.24    |       0.0371   | False           |
| f12_ovx_z                 | dom_equity         |   -0.285    |   1.47    |   -0.26     |   1.35    |       0.0176   | False           |
| f12_gold_silver_ratio_z   | commodity_physical |    0.384    |   1.95    |    0.374    |   1.93    |       0.0051   | False           |
| f12_gold_silver_ratio_z   | bond               |    0.459    |   1.91    |    0.192    |   1.9     |       0.14     | False           |
| f12_gold_silver_ratio_z   | intl_equity        |    0.418    |   1.91    |    0.434    |   1.85    |       0.00833  | False           |
| f12_gold_silver_ratio_z   | dom_equity         |    0.348    |   1.92    |    0.496    |   1.92    |       0.0772   | False           |
| f12_copper_gold_ratio_z   | commodity_physical |   -0.39     |   2.11    |   -0.587    |   2.14    |       0.0926   | False           |
| f12_copper_gold_ratio_z   | bond               |   -0.347    |   2.13    |   -0.8      |   2.13    |       0.213    | False           |
| f12_copper_gold_ratio_z   | intl_equity        |   -0.283    |   2.16    |   -0.734    |   1.93    |       0.22     | False           |
| f12_copper_gold_ratio_z   | dom_equity         |   -0.196    |   2.16    |   -0.534    |   2.12    |       0.158    | False           |
| f13_cot_mm_net_z          | commodity_physical |   -0.0116   |   2       |   -0.117    |   1.96    |       0.0533   | False           |
| f13_cot_mm_net_z          | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f13_cot_mm_net_z          | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f13_cot_mm_net_z          | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f13_cot_mm_net_chg        | commodity_physical |   -0.0787   |   8.92    |   -0.155    |   8.37    |       0.0088   | False           |
| f13_cot_mm_net_chg        | bond               |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f13_cot_mm_net_chg        | intl_equity        |  nan        | nan       |  nan        | nan       |     nan        | False           |
| f13_cot_mm_net_chg        | dom_equity         |  nan        | nan       |  nan        | nan       |     nan        | False           |

Flagged (transfer risks): 33 of 332 feature × asset-class cells.

## Highly correlated pairs (|Spearman| ≥ 0.9, sample of 40,000 rows per market)

| market   | a                    | b                  |   spearman |
|:---------|:---------------------|:-------------------|-----------:|
| US       | f1_absz_max20        | f1_prem_std20_rel  |      0.918 |
| US       | f4_volume_z          | f7_volume_surge1   |      0.972 |
| US       | f6_nav_rv5           | f6_nav_absret_max5 |      0.958 |
| US       | f8_global_vix_z      | f8_local_vol_z     |      1.000 |
| US       | f11_mispr_z          | f11_carry_spr_z    |      0.907 |
| US       | f11_mispr_med5       | f11_carry_spr      |      0.903 |
| IN       | f1_z                 | f1_prem_adj_z      |      0.982 |
| IN       | f4_volume_z          | f7_volume_surge1   |      0.963 |
| IN       | f6_nav_rv5           | f6_nav_absret_max5 |      0.954 |
| IN       | f6_wf_spot_to_future | f11_carry_spr      |      0.905 |
| IN       | f11_mispr_z          | f11_carry_spr_z    |      0.906 |
| IN       | f11_mispr_med5       | f11_carry_spr      |      0.936 |
