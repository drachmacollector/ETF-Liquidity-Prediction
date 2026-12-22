# Label card (P09)

Run `20261222-140833_labels`. Built by `esw build labels`. Data to DATA_CUTOFF 2026-11-16. Labels use future data by construction and are read only by the evaluation harness (P11).

## 1. Definitions (System Specification §4.5–4.8, §4.10)

- Premium `prem = 10,000 × (close / NAV − 1)`; rows that are not `valid` (missing price or NAV, NAV spike, confirmed band lock) neither start nor extend a run, and count against the gap bridge.
- Baseline `b` = median of the last 60 eligible premiums before t (≥ 40); scale `s` = max(5, 1.4826 × MAD of the last 250) (≥ 120). Eligible = valid and not inside an episode; the label module recomputes these itself (not shared with the pricing panel).
- Dislocation day: `|prem − b| ≥ max(200, 3 × s)`.
- Episode: ≥ 3 DD days of one sign, gaps of at most 1 non-DD day bridged; baseline frozen at onset for up to 60 trading days, then `structural` (absorbed; the baseline rolls again and the episode ends when DD stops).
- Target `y` (H = 5): 1 if eligible and an onset falls in [t+1, t+5]; 0 if eligible, no onset and the window [t+1, t+9] is fully observed (all rows valid); null otherwise. Ineligible: inside an episode, within 5 days after its end, or `s` undefined. `y_h1`, `y_h3` for sensitivity.
- Secondary triggers: SEC-style (|prem| > 200.0 bps on the 8th consecutive day), SEBI-style (prem < −100.0 bps for 7 days), no-quote (India: 3rd day with zero volume), operational events (effective date).
- Timing-suspect: ≥ 50% of DD days have `|P(t)/NAV(t+1) − 1 − b| < thr` (§4.10). Kept in the primary label.

## 2. Event-count gate (T09.6)

| period     |   onsets |   groups |   years |   clusters |   structural |   timing_suspect |   y_rows |   y_positive_rate |
|:-----------|---------:|---------:|--------:|-----------:|-------------:|-----------------:|---------:|------------------:|
| India      |      361 |        5 |      18 |        109 |           21 |               50 |    95023 |            0.0137 |
| US dev     |       72 |        4 |      12 |         33 |            0 |               23 |   110683 |            0.0026 |
| US lockbox |       31 |        4 |       4 |         10 |            0 |                8 |    70112 |            0.0019 |

Gate: US development ≥ 40 onsets from ≥ 3 groups and ≥ 6 years — **PASS**; US lockbox ≥ 20 onsets — **PASS**. India: reported. `clusters` = distinct calendar months with an onset. Positive rate of `y` on rows where it is defined.

## 3. Episodes by group

| market   | group        |   episodes |   premium |   discount |   len_median |   len_p90 |   peak_median_bps |   peak_max_bps |   structural |   timing_suspect |   timing_suspect_share |
|:---------|:-------------|-----------:|----------:|-----------:|-------------:|----------:|------------------:|---------------:|-------------:|-----------------:|-----------------------:|
| IN       | IN_CTRL      |          8 |         8 |          0 |         3.50 |     10.50 |            915.38 |        1582.33 |            0 |                0 |                   0.00 |
| IN       | IN_DEBT      |         29 |        14 |         15 |         6.00 |     14.00 |            399.87 |        1952.01 |            0 |                0 |                   0.00 |
| IN       | IN_GOLD      |        214 |        98 |        116 |         6.00 |     27.80 |            458.43 |        2104.17 |           12 |               37 |                   0.17 |
| IN       | IN_INTL      |         71 |        59 |         12 |        11.00 |     60.00 |           1155.80 |       21538.53 |            9 |                4 |                   0.06 |
| IN       | IN_SILVER    |         39 |        12 |         27 |         6.00 |      9.00 |            510.49 |        2042.05 |            0 |                9 |                   0.23 |
| US       | US_BOND      |         46 |        23 |         23 |         5.00 |     10.50 |            440.61 |        1227.41 |            0 |                7 |                   0.15 |
| US       | US_COMM_FUT  |         15 |        12 |          3 |         7.00 |     22.40 |            521.82 |        3620.85 |            0 |                1 |                   0.07 |
| US       | US_COMM_PHYS |          7 |         2 |          5 |         4.00 |      5.00 |            551.39 |        1029.88 |            0 |                6 |                   0.86 |
| US       | US_INTL      |         35 |        13 |         22 |         4.00 |      6.00 |            448.46 |        1009.38 |            0 |               17 |                   0.49 |

Timing-suspect shares are high where the NAV strike precedes the ETF close (gold/silver at the LBMA fix, international equity), as expected; they stay in the primary label and are removed in the P14 robustness run.

## 4. Structural episodes

| episode_id         | group   | onset      | end        |   n_days | direction   |   peak_dev_bps |
|:-------------------|:--------|:-----------|:-----------|---------:|:------------|---------------:|
| IN:INF082J01408#3  | IN_GOLD | 2013-10-04 | 2013-12-31 |       60 | PREMIUM     |         1237.8 |
| IN:INF082J01408#5  | IN_GOLD | 2019-10-14 | 2020-01-08 |       60 | PREMIUM     |          343.9 |
| IN:INF109KC1NT3#4  | IN_GOLD | 2013-11-06 | 2014-01-30 |       60 | PREMIUM     |         1194.3 |
| IN:INF174KA1HJ8#6  | IN_GOLD | 2013-10-03 | 2013-12-30 |       60 | PREMIUM     |         1270.9 |
| IN:INF179KC1981#2  | IN_GOLD | 2013-10-07 | 2014-01-01 |       60 | PREMIUM     |         1297.8 |
| IN:INF200KA16D8#3  | IN_GOLD | 2013-10-07 | 2014-01-01 |       60 | PREMIUM     |         1142.8 |
| IN:INF204KB17I5#5  | IN_GOLD | 2013-10-04 | 2013-12-31 |       60 | PREMIUM     |         1225.5 |
| IN:INF204KB19I1#35 | IN_INTL | 2024-05-08 | 2024-08-01 |       60 | PREMIUM     |         1378.8 |
| IN:INF205KA1BP1#3  | IN_GOLD | 2013-10-03 | 2013-12-30 |       60 | PREMIUM     |         1042.3 |
| IN:INF205KA1BP1#6  | IN_GOLD | 2015-11-13 | 2016-02-09 |       60 | DISCOUNT    |        -1714.3 |
| IN:INF247L01072#3  | IN_GOLD | 2013-10-03 | 2013-12-30 |       60 | PREMIUM     |         1270.2 |
| IN:INF247L01AP3#4  | IN_INTL | 2016-11-21 | 2017-02-13 |       60 | PREMIUM     |         2015.5 |
| IN:INF247L01AP3#5  | IN_INTL | 2018-11-13 | 2019-02-06 |       60 | DISCOUNT    |        -2218.4 |
| IN:INF247L01AP3#7  | IN_INTL | 2024-12-09 | 2025-03-03 |       60 | PREMIUM     |         2207.3 |
| IN:INF247L01AP3#8  | IN_INTL | 2026-04-16 | 2026-07-13 |       60 | PREMIUM     |         2407.7 |
| IN:INF247L01AU3#3  | IN_INTL | 2024-12-12 | 2025-03-06 |       60 | PREMIUM     |         2707.5 |
| IN:INF767K01SM1#2  | IN_GOLD | 2013-10-07 | 2014-01-01 |       60 | PREMIUM     |         1179.2 |
| IN:INF769K01HF4#3  | IN_INTL | 2024-11-11 | 2025-02-04 |       60 | PREMIUM     |         2629.4 |
| IN:INF769K01HP3#2  | IN_INTL | 2024-11-06 | 2025-01-31 |       60 | PREMIUM     |         2437.5 |
| IN:INF769K01HS7#7  | IN_INTL | 2024-10-03 | 2024-12-30 |       60 | PREMIUM     |         1836.1 |
| IN:INF846K01W80#2  | IN_GOLD | 2013-10-04 | 2013-12-31 |       60 | PREMIUM     |         1242.3 |

## 5. Top 20 episodes by |peak deviation|

| episode_id         | group       | onset      | end        |   n_dd_days | direction   |   peak_dev_bps |   peak_prem_bps | structural   | timing_suspect   | incident_id                              |
|:-------------------|:------------|:-----------|:-----------|------------:|:------------|---------------:|----------------:|:-------------|:-----------------|:-----------------------------------------|
| IN:INF247L01AU3#4  | IN_INTL     | 2026-09-08 | 2026-11-16 |          46 | PREMIUM     |        21538.5 |         23545.5 | False        | False            | INC-IN-2024-INTL;INC-IN-2026-INTL        |
| IN:INF769K01HP3#4  | IN_INTL     | 2026-09-08 | 2026-11-16 |          46 | PREMIUM     |         6338.2 |          8342.5 | False        | False            | INC-IN-2024-INTL;INC-IN-2026-INTL        |
| IN:INF769K01HF4#4  | IN_INTL     | 2026-09-08 | 2026-11-16 |          46 | PREMIUM     |         4284.4 |          6248.9 | False        | False            | INC-IN-2024-INTL;INC-IN-2026-INTL        |
| US:USO#0           | US_COMM_FUT | 2020-04-07 | 2020-04-29 |          14 | PREMIUM     |         3620.9 |          3640.8 | False        | False            | INC-US-2020-USO;INC-US-2020-WTI-NEGATIVE |
| IN:INF247L01AU3#3  | IN_INTL     | 2024-12-12 | 2025-03-06 |          59 | PREMIUM     |         2707.5 |          2383.9 | True         | False            | INC-IN-2024-INTL                         |
| IN:INF769K01HF4#3  | IN_INTL     | 2024-11-11 | 2025-02-04 |          52 | PREMIUM     |         2629.4 |          2663.0 | True         | False            | INC-IN-2024-INTL                         |
| IN:INF769K01HF4#1  | IN_INTL     | 2024-03-28 | 2024-06-11 |          48 | PREMIUM     |         2556.6 |          2626.2 | False        | False            | INC-IN-2024-INTL                         |
| IN:INF769K01HP3#2  | IN_INTL     | 2024-11-06 | 2025-01-31 |          55 | PREMIUM     |         2437.5 |          2361.0 | True         | False            | INC-IN-2024-INTL                         |
| IN:INF204KB19I1#24 | IN_INTL     | 2014-01-03 | 2014-03-21 |          50 | PREMIUM     |         2434.2 |          2381.8 | False        | False            |                                          |
| IN:INF247L01AP3#8  | IN_INTL     | 2026-04-16 | 2026-07-13 |          60 | PREMIUM     |         2407.7 |          2766.7 | True         | False            | INC-IN-2024-INTL;INC-IN-2026-INTL        |
| IN:INF247L01AP3#5  | IN_INTL     | 2018-11-13 | 2019-02-06 |          60 | DISCOUNT    |        -2218.4 |          -299.9 | True         | False            |                                          |
| IN:INF247L01AP3#7  | IN_INTL     | 2024-12-09 | 2025-03-03 |          60 | PREMIUM     |         2207.3 |          2195.2 | True         | False            | INC-IN-2024-INTL                         |
| IN:INF204KB19I1#31 | IN_INTL     | 2018-05-24 | 2018-06-15 |          17 | PREMIUM     |         2150.7 |          2216.4 | False        | False            |                                          |
| IN:INF204KB19I1#21 | IN_INTL     | 2013-07-23 | 2013-10-08 |          52 | DISCOUNT    |        -2144.2 |         -2289.9 | False        | False            |                                          |
| IN:INF767K01SM1#12 | IN_GOLD     | 2020-05-21 | 2020-06-22 |          22 | PREMIUM     |         2104.2 |          1879.0 | False        | False            |                                          |
| IN:INF204KB19I1#17 | IN_INTL     | 2013-03-07 | 2013-05-10 |          40 | PREMIUM     |         2060.6 |          1828.0 | False        | False            |                                          |
| IN:INF247L01AU3#2  | IN_INTL     | 2024-07-10 | 2024-07-22 |           8 | PREMIUM     |         2052.2 |          2498.3 | False        | False            | INC-IN-2024-INTL                         |
| IN:INF109KC1Y56#2  | IN_SILVER   | 2026-01-23 | 2026-02-03 |           8 | DISCOUNT    |        -2042.1 |         -2037.2 | False        | False            | INC-IN-2026-CRASH                        |
| IN:INF204KC1402#3  | IN_SILVER   | 2026-01-23 | 2026-02-02 |           7 | DISCOUNT    |        -2038.0 |         -2036.2 | False        | False            | INC-IN-2026-CRASH                        |
| IN:INF579M01BC3#2  | IN_SILVER   | 2026-01-27 | 2026-02-02 |           6 | DISCOUNT    |        -2017.4 |         -2036.0 | False        | False            | INC-IN-2026-CRASH                        |

## 6. Linking to the incident catalogue (T09.5)

An episode links to an incident when its instrument is listed and the onset lies within [approx_onset − 10, approx_end + 10] trading days; to operational events with `effective_at` within [onset − 20, end + 5].

| incident_id              | near_miss   | include_in_validation   |   matched_episodes | first_onset   | reason_if_unmatched                                                                                                                          |
|:-------------------------|:------------|:------------------------|-------------------:|:--------------|:---------------------------------------------------------------------------------------------------------------------------------------------|
| INC-IN-2013-GOLD         | n           | y                       |                 42 | 2013-08-22    |                                                                                                                                              |
| INC-IN-2016-NAVGAP       | n           | y                       |                 40 | 2015-07-20    |                                                                                                                                              |
| INC-IN-2020-COVID        | n           | y                       |                 30 | 2020-02-28    |                                                                                                                                              |
| INC-IN-2022-INTL         | n           | y                       |                  4 | 2022-03-14    |                                                                                                                                              |
| INC-IN-2024-INTL         | n           | y                       |                 25 | 2024-03-28    |                                                                                                                                              |
| INC-IN-2025-SILVER       | n           | y                       |                 15 | 2025-10-06    |                                                                                                                                              |
| INC-IN-2026-CRASH        | n           | y                       |                 22 | 2026-01-19    |                                                                                                                                              |
| INC-IN-2026-INTL         | n           | y                       |                  5 | 2026-04-16    |                                                                                                                                              |
| INC-US-2007-UNG-NOV      | y           | n                       |                  0 | NaT           | no valid premium rows in the window for US:UNG                                                                                               |
| INC-US-2008-BOND         | n           | y                       |                 24 | 2008-09-18    |                                                                                                                                              |
| INC-US-2009-UNG          | n           | y                       |                  1 | 2009-08-07    |                                                                                                                                              |
| INC-US-2009-UNG-MAY      | y           | y                       |                  0 | NaT           | scale undefined: valid premiums exist but fewer than SCALE_MIN prior valid days (NAV history of US:UNG starts 2009-01-02)                    |
| INC-US-2011-EGPT         | n           | n                       |                  0 | NaT           | no instrument in the pricing panel (US:EGPT: excluded or no NAV history)                                                                     |
| INC-US-2011-SLV          | n           | y                       |                  1 | 2011-05-02    |                                                                                                                                              |
| INC-US-2012-TVIX         | n           | n                       |                  0 | NaT           | no instrument in the pricing panel (EXT:TVIX: excluded or no NAV history)                                                                    |
| INC-US-2013-TAPER        | n           | y                       |                  1 | 2013-06-20    |                                                                                                                                              |
| INC-US-2015-CHINA        | n           | y                       |                  0 | NaT           | no instrument in the pricing panel (US:ASHR: excluded or no NAV history)                                                                     |
| INC-US-2015-GREK         | n           | y                       |                  0 | NaT           | scale undefined: valid premiums exist but fewer than SCALE_MIN prior valid days (NAV history of US:GREK starts 2015-04-13)                   |
| INC-US-2020-BOND         | n           | y                       |                  7 | 2020-03-09    |                                                                                                                                              |
| INC-US-2020-GOLD-EFP     | y           | y                       |                  0 | NaT           | near miss: max |dev| 261 bps vs threshold 200 (1.31x) on 2020-03-13 (US:IAU); 8 DD day(s) in the window, fewer than PERSIST_MIN in one run   |
| INC-US-2020-USO          | n           | y                       |                  1 | 2020-04-07    |                                                                                                                                              |
| INC-US-2020-WTI-NEGATIVE | n           | y                       |                  2 | 2020-04-07    |                                                                                                                                              |
| INC-US-2021-SLV          | y           | y                       |                  0 | NaT           | near miss: max |dev| 548 bps vs threshold 409 (1.34x) on 2021-01-28 (US:SLV); 1 DD day(s) in the window, fewer than PERSIST_MIN in one run   |
| INC-US-2022-RUSSIA       | n           | n                       |                  0 | NaT           | no instrument in the pricing panel (US:RSX, US:ERUS: excluded or no NAV history)                                                             |
| INC-US-2022-WEAT         | y           | n                       |                  1 | 2022-03-01    |                                                                                                                                              |
| INC-US-2025-SILVER       | y           | y                       |                  0 | NaT           | near miss: max |dev| 459 bps vs threshold 329 (1.39x) on 2025-10-17 (US:SLV); 2 DD day(s) in the window, fewer than PERSIST_MIN in one run   |
| INC-US-2026-METALS       | n           | y                       |                  0 | NaT           | near miss: max |dev| 1994 bps vs threshold 396 (5.04x) on 2026-01-30 (US:SLV); 14 DD day(s) in the window, fewer than PERSIST_MIN in one run |

### Analogue anchors refined (onset − 1 trading day of the earliest linked episode)

| incident_id              | anchor_before_run   | anchor     | episode_onset   |   onset_minus_approx_onset_tdays | review_in_MI08   |
|:-------------------------|:--------------------|:-----------|:----------------|---------------------------------:|:-----------------|
| INC-US-2008-BOND         | 2008-09-17          | 2008-09-17 | 2008-09-18      |                               -9 | False            |
| INC-US-2009-UNG          | 2009-08-06          | 2009-08-06 | 2009-08-07      |                               23 | True             |
| INC-US-2013-TAPER        | 2013-06-19          | 2013-06-19 | 2013-06-20      |                                1 | False            |
| INC-US-2020-BOND         | 2020-03-06          | 2020-03-06 | 2020-03-09      |                                0 | False            |
| INC-US-2020-USO          | 2020-04-06          | 2020-04-06 | 2020-04-07      |                               -9 | False            |
| INC-US-2022-WEAT         | 2022-02-28          | 2022-02-28 | 2022-03-01      |                               -4 | False            |
| INC-IN-2013-GOLD         | 2013-08-21          | 2013-08-21 | 2013-08-22      |                               21 | True             |
| INC-IN-2020-COVID        | 2020-02-27          | 2020-02-27 | 2020-02-28      |                               -6 | False            |
| INC-IN-2022-INTL         | 2022-03-11          | 2022-03-11 | 2022-03-14      |                               27 | True             |
| INC-IN-2024-INTL         | 2024-03-27          | 2024-03-27 | 2024-03-28      |                               -1 | False            |
| INC-IN-2025-SILVER       | 2025-10-03          | 2025-10-03 | 2025-10-06      |                               -3 | False            |
| INC-IN-2026-CRASH        | 2026-01-16          | 2026-01-16 | 2026-01-19      |                               -9 | False            |
| INC-IN-2026-INTL         | 2026-04-15          | 2026-04-15 | 2026-04-16      |                              110 | True             |
| INC-US-2020-WTI-NEGATIVE | 2020-04-06          | 2020-04-06 | 2020-04-07      |                               -8 | False            |
| INC-US-2011-SLV          | 2011-05-02          | 2011-04-29 | 2011-05-02      |                                0 | False            |
| INC-IN-2016-NAVGAP       | 2015-06-01          | 2015-07-17 | 2015-07-20      |                               35 | True             |

Anchors before P09 are recorded in D-024. Rows with `review_in_MI08 = True` have a data-detected onset more than 20 trading days from the catalogue's approximate onset (open-ended incidents link to any later episode); they are listed for the user's catalogue review (MI-08).

### Largest US episodes not linked to an incident (candidates for the catalogue; adding needs the P03 protocol)

| episode_id   | group        | onset      |   n_dd_days | direction   |   peak_dev_bps |
|:-------------|:-------------|:-----------|------------:|:------------|---------------:|
| US:USL#0     | US_COMM_FUT  | 2020-03-10 |          14 | PREMIUM     |         1843.5 |
| US:TUR#0     | US_INTL      | 2008-10-02 |           4 | DISCOUNT    |        -1009.4 |
| US:HYG#0     | US_BOND      | 2008-09-15 |           3 | DISCOUNT    |         -959.2 |
| US:UGA#0     | US_COMM_FUT  | 2020-03-13 |           7 | PREMIUM     |          934.9 |
| US:TUR#2     | US_INTL      | 2008-12-05 |           3 | PREMIUM     |          932.9 |
| US:TUR#1     | US_INTL      | 2008-11-05 |           4 | DISCOUNT    |         -782.2 |
| US:INDA#2    | US_INTL      | 2020-03-11 |           3 | DISCOUNT    |         -781.4 |
| US:SLV#0     | US_COMM_PHYS | 2008-03-17 |           5 | DISCOUNT    |         -775.4 |
| US:SLV#2     | US_COMM_PHYS | 2011-09-22 |           4 | DISCOUNT    |         -701.7 |
| US:FXI#2     | US_INTL      | 2011-10-04 |           5 | PREMIUM     |          656.2 |

### Largest Indian episodes not linked to an incident

| episode_id         | group   | onset      |   n_dd_days | direction   |   peak_dev_bps |
|:-------------------|:--------|:-----------|------------:|:------------|---------------:|
| IN:INF204KB19I1#24 | IN_INTL | 2014-01-03 |          50 | PREMIUM     |         2434.2 |
| IN:INF247L01AP3#5  | IN_INTL | 2018-11-13 |          60 | DISCOUNT    |        -2218.4 |
| IN:INF204KB19I1#31 | IN_INTL | 2018-05-24 |          17 | PREMIUM     |         2150.7 |
| IN:INF204KB19I1#21 | IN_INTL | 2013-07-23 |          52 | DISCOUNT    |        -2144.2 |
| IN:INF767K01SM1#12 | IN_GOLD | 2020-05-21 |          22 | PREMIUM     |         2104.2 |
| IN:INF204KB19I1#17 | IN_INTL | 2013-03-07 |          40 | PREMIUM     |         2060.6 |
| IN:INF247L01AP3#4  | IN_INTL | 2016-11-21 |          60 | PREMIUM     |         2015.5 |
| IN:INF200KA1JT1#1  | IN_DEBT | 2019-08-05 |          13 | PREMIUM     |         1952.0 |
| IN:INF204KB19I1#28 | IN_INTL | 2018-03-21 |          16 | PREMIUM     |         1830.8 |
| IN:INF247L01AP3#3  | IN_INTL | 2016-01-28 |          15 | PREMIUM     |         1684.5 |

## 7. Secondary triggers

| trigger_type   |   count |
|:---------------|--------:|
| noquote        |     239 |
| op_event       |      25 |
| sebi           |     580 |
| sec            |     507 |

## 8. Sensitivity variants (System Specification §4.13 grid; HORIZON variants are `y_h1`, `y_h3`)

| variant           |   India |   US dev |   US lockbox |
|:------------------|--------:|---------:|-------------:|
| floor100_k2.5_pm2 |    1051 |      566 |          248 |
| floor100_k2.5_pm3 |     657 |      213 |           79 |
| floor100_k2.5_pm5 |     360 |       57 |           27 |
| floor100_k3_pm2   |     776 |      410 |          175 |
| floor100_k3_pm3   |     482 |      136 |           63 |
| floor100_k3_pm5   |     276 |       45 |           26 |
| floor100_k4_pm2   |     524 |      202 |          105 |
| floor100_k4_pm3   |     328 |       64 |           47 |
| floor100_k4_pm5   |     171 |       24 |           21 |
| floor200_k2.5_pm2 |     690 |      270 |           82 |
| floor200_k2.5_pm3 |     442 |       89 |           32 |
| floor200_k2.5_pm5 |     246 |       31 |           10 |
| floor200_k3_pm2   |     549 |      209 |           67 |
| floor200_k3_pm3   |     361 |       72 |           31 |
| floor200_k3_pm5   |     206 |       27 |           10 |
| floor200_k4_pm2   |     414 |      123 |           50 |
| floor200_k4_pm3   |     274 |       42 |           26 |
| floor200_k4_pm5   |     145 |       17 |            9 |
| floor300_k2.5_pm2 |     424 |      111 |           51 |
| floor300_k2.5_pm3 |     283 |       36 |           10 |
| floor300_k2.5_pm5 |     168 |       10 |            3 |
| floor300_k3_pm2   |     365 |       87 |           41 |
| floor300_k3_pm3   |     250 |       32 |            9 |
| floor300_k3_pm5   |     145 |        8 |            3 |
| floor300_k4_pm2   |     300 |       59 |           35 |
| floor300_k4_pm3   |     203 |       23 |            9 |
| floor300_k4_pm5   |     105 |        6 |            3 |

Counts only; the variants are not used for any modelling choice before P14.

## 9. Figures (three random episodes from different groups; verification checklist)

![episode_IN_INF767K01MV5_12.png](figures/episode_IN_INF767K01MV5_12.png)
![episode_IN_INF846K011K1_3.png](figures/episode_IN_INF846K011K1_3.png)
![episode_US_INDA_2.png](figures/episode_US_INDA_2.png)

## 10. Known limitations

- `y = 0` needs every row of the look-ahead window to be valid: funds with NAV gaps lose some negative rows.
- NAV spikes are flagged with the next day's NAV (P07); this is legitimate here (labels may use future data).
- Indian rows in unverified band regimes are not `confirmed_locked` by rule (lock_class `unknown`), so a price held at the band limit can still form an episode; `lock_class_inferred` (D-019) is reported in P08.
- The UNG 2009 episode starts on 7 Aug 2009, 22 trading days after the documented start (D-021).
- Incident mechanism labels are pending the user's review (MI-08); linking uses only instruments and dates.
