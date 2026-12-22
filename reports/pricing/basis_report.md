# Spot and futures: what the basis tells us (P13)

*Model estimate for internal research. Not investment advice.* Development data only: India to 2023, US to 2019. Built by `esw report chain`.

**In one paragraph.** A future should cost the metal's price today plus the interest saved until delivery. Indian gold futures cost clearly less than that, and silver futures more. So the cheapest way to own the metal differs: for gold it was the future with the cash in T-bills, for silver it was the metal or the ETF.

![Yield in the futures curve against T-bills](basis_slope_vs_tbill.png)

## 1. Checks against known facts

| check                                                                                | expected    |   actual | result                         |
|:-------------------------------------------------------------------------------------|:------------|---------:|:-------------------------------|
| WTI term slope, Dec 2008 to Feb 2009 (super-contango), % a year, median              | at least 50 |     98.3 | as expected                    |
| WTI term slope, Jan to Mar 2016 (oil glut), % a year, median                         | at least 20 |     58.5 | as expected                    |
| MCX gold future against local spot, Sep to Dec 2013 (import curbs), %, median        | at most -1  |     -3.4 | as expected                    |
| COMEX gold front month against London, largest yearly median 2005 to 2019, bps       | at most 20  |     13.6 | as expected                    |
| MCX gold term slope minus T-bill, 2015 to 2019, % a year, median (textbook: about 0) | -1.5 to 1.5 |     -3   | **not as expected**, see below |

**The miss is a finding, not an error.** The textbook says the Indian gold curve should slope up by the Indian interest rate. It does not: the gap to T-bills shows in the median of every year since 2014, in prices of two contracts taken at the same moment, so no spot price or clock is involved. A holder of gold could sell it, buy the future and earn the interest. Why few do so is not settled by our data: many owners do not trade futures, and the futures need margin and daily cash. The money side is tested in P14 (T-CARRY).

## 2. Coverage

| underlying   | first      | last       |   days |   spot |   mispricing |   slope |    z |   futures_below_spot |
|:-------------|:-----------|:-----------|-------:|-------:|-------------:|--------:|-----:|---------------------:|
| comex_gold   | 2005-01-27 | 2019-12-31 |   3748 |   3748 |         3570 |       0 | 3439 |                 0.48 |
| comex_silver | 2006-04-21 | 2019-12-31 |   3444 |   3444 |         3281 |       0 | 3147 |                 0.55 |
| mcx_gold     | 2013-07-11 | 2023-12-29 |   2730 |   2568 |         2546 |    2336 | 2426 |                 0.39 |
| mcx_silver   | 2014-01-01 | 2023-12-29 |   2516 |   2383 |         2383 |    2156 | 2263 |                 0.2  |
| nymex_natgas | 2004-12-29 | 2019-12-31 |   3764 |   3301 |         3141 |    3753 | 3018 |                 0.45 |
| nymex_wti    | 2004-12-20 | 2019-12-31 |   3744 |   3601 |         3433 |    3732 | 3303 |                 0.47 |

Prices of days without trades are not used. COMEX has only the front month in free data, so it has no term slope, and its spot (London) is set 3.5 to 6.5 hours before the futures close: read it over several days, not one. WTI and gas spot and futures come from the EIA.

## 3. By year (medians)

### COMEX gold

|   year |   days |   basis_pct |   mispricing_bps |   t_bill |
|-------:|-------:|------------:|-----------------:|---------:|
|   2005 |    231 |         0.1 |             -6.2 |      3.2 |
|   2006 |    249 |         0.1 |            -13.4 |      4.8 |
|   2007 |    250 |         0   |            -18.4 |      4.7 |
|   2008 |    253 |        -0.1 |             -9.7 |      1.5 |
|   2009 |    252 |         0.1 |             14.4 |      0.2 |
|   2010 |    252 |         0.1 |             11.1 |      0.2 |
|   2011 |    252 |         0   |              5.5 |      0   |
|   2012 |    250 |         0   |              3.3 |      0.1 |
|   2013 |    252 |        -0   |             -2.3 |      0   |
|   2014 |    252 |         0   |              2.2 |      0   |
|   2015 |    252 |        -0   |             -1.4 |      0   |
|   2016 |    250 |        -0   |             -4.8 |      0.3 |
|   2017 |    251 |        -0   |             -6   |      1   |
|   2018 |    250 |        -0.1 |            -15.5 |      1.9 |
|   2019 |    252 |        -0   |            -12.3 |      2.1 |

### COMEX silver

|   year |   days |   basis_pct |   mispricing_bps |   t_bill |
|-------:|-------:|------------:|-----------------:|---------:|
|   2006 |    176 |        -0.1 |            -23.6 |      4.9 |
|   2007 |    251 |         0.1 |             -8.9 |      4.7 |
|   2008 |    253 |        -0.1 |            -20.5 |      1.5 |
|   2009 |    252 |         0.2 |             25.6 |      0.2 |
|   2010 |    252 |         0.2 |             22.6 |      0.2 |
|   2011 |    252 |         0   |             -0.8 |      0   |
|   2012 |    250 |         0.1 |             14.9 |      0.1 |
|   2013 |    251 |        -0.2 |            -16.4 |      0   |
|   2014 |    252 |        -0.2 |            -22.1 |      0   |
|   2015 |    252 |        -0.2 |            -12.9 |      0   |
|   2016 |    250 |        -0   |             -4   |      0.3 |
|   2017 |    251 |        -0.1 |            -13.9 |      1   |
|   2018 |    250 |        -0.3 |            -39.5 |      1.9 |
|   2019 |    252 |        -0.2 |            -38.4 |      2.1 |

### MCX gold

|   year |   days |   basis_pct |   mispricing_bps |   term_slope |   t_bill |   india_only_bps |   slope_minus_t_bill |
|-------:|-------:|------------:|-----------------:|-------------:|---------:|-----------------:|---------------------:|
|   2013 |    119 |        -2.5 |           -570.8 |        nan   |      8.9 |           -581.1 |                nan   |
|   2014 |    255 |        -0.4 |           -108.6 |          1.7 |      8.6 |           -110.9 |                 -7   |
|   2015 |    258 |         0.3 |            -43.7 |          4.5 |      7.6 |            -42.8 |                 -3.1 |
|   2016 |    259 |         0.3 |            -31.2 |          4   |      6.7 |            -29.8 |                 -2.8 |
|   2017 |    255 |        -0   |            -63.7 |          2   |      6.1 |            -57.6 |                 -4.1 |
|   2018 |    256 |         0.3 |            -38.6 |          4.2 |      6.5 |            -20.8 |                 -2.3 |
|   2019 |    257 |         0.3 |            -34.8 |          3.4 |      6   |            -25.2 |                 -2.6 |
|   2020 |    258 |         0.1 |            -28.9 |          1.9 |      3.3 |            -48.4 |                 -1.4 |
|   2021 |    259 |         0.2 |            -11.8 |          2.4 |      3.4 |            -17.3 |                 -0.9 |
|   2022 |    257 |         0.2 |            -32.7 |          3   |      5.1 |            -41.8 |                 -2.2 |
|   2023 |    256 |         0.2 |            -48.6 |          3.8 |      6.8 |            -99.1 |                 -3   |

### MCX silver

|   year |   days |   basis_pct |   mispricing_bps |   term_slope |   t_bill |   india_only_bps |   slope_minus_t_bill |
|-------:|-------:|------------:|-----------------:|-------------:|---------:|-----------------:|---------------------:|
|   2014 |    223 |         0.4 |            -47.1 |        nan   |      8.6 |            -22.7 |                nan   |
|   2015 |    248 |         0.8 |            -13.4 |          8.1 |      7.5 |             -0.3 |                  0.6 |
|   2016 |    259 |         0.8 |             -1.9 |          8.6 |      6.7 |             -0.4 |                  1.8 |
|   2017 |    250 |         0.7 |             11.8 |          6.9 |      6.1 |             17.8 |                  0.8 |
|   2018 |    250 |         1.1 |             25.6 |          8.5 |      6.5 |             60.4 |                  2   |
|   2019 |    257 |         0.7 |             -2   |          8.1 |      6   |             34.8 |                  2.1 |
|   2020 |    258 |         1.2 |             61   |          8.5 |      3.3 |             20.6 |                  5.2 |
|   2021 |    259 |         0.6 |             23.8 |          7.5 |      3.4 |             -9.1 |                  4.2 |
|   2022 |    256 |         0.7 |              8.3 |          7.3 |      5.1 |             20.7 |                  2.2 |
|   2023 |    256 |         0.8 |             -3.7 |          8.7 |      6.8 |              9.8 |                  1.9 |

### Natural gas

|   year |   days |   basis_pct |   mispricing_bps |   term_slope |   t_bill |   slope_minus_t_bill |
|-------:|-------:|------------:|-----------------:|-------------:|---------:|---------------------:|
|   2004 |      2 |       nan   |            nan   |          9.1 |      2.2 |                  6.9 |
|   2005 |    245 |         1.2 |            216.4 |         14.2 |      3.1 |                 11.1 |
|   2006 |    241 |         2.8 |            272   |         39.4 |      4.8 |                 34.6 |
|   2007 |    251 |         2   |            176.7 |         22.4 |      4.7 |                 17.7 |
|   2008 |    253 |         0.4 |             49.4 |         10.9 |      1.5 |                  9.4 |
|   2009 |    251 |         2.9 |            287.5 |         44.8 |      0.2 |                 44.7 |
|   2010 |    252 |         0   |              6.8 |         16   |      0.2 |                 15.9 |
|   2011 |    248 |         0.3 |             36.8 |         15   |      0   |                 15   |
|   2012 |    252 |         2.6 |            257.5 |         40.8 |      0.1 |                 40.7 |
|   2013 |    252 |        -0.1 |             -5.2 |         11.5 |      0   |                 11.4 |
|   2014 |    252 |        -0.5 |            -58.4 |          4.3 |      0   |                  4.3 |
|   2015 |    249 |        -0.4 |            -44   |         15.8 |      0   |                 15.8 |
|   2016 |    247 |         0.6 |             24.9 |         38.4 |      0.3 |                 38.1 |
|   2017 |    248 |         0.9 |            113.2 |         24.5 |      1   |                 23.5 |
|   2018 |    261 |        -1.3 |           -140.3 |          5   |      1.9 |                  3   |
|   2019 |    260 |        -1.3 |           -151.4 |          6.5 |      2.1 |                  4.4 |

### WTI crude

|   year |   days |   basis_pct |   mispricing_bps |   term_slope |   t_bill |   slope_minus_t_bill |
|-------:|-------:|------------:|-----------------:|-------------:|---------:|---------------------:|
|   2004 |      8 |         0.1 |             -0.2 |          3.8 |      2.2 |                  1.6 |
|   2005 |    231 |         0   |             -8.6 |         15.4 |      3.1 |                 12.3 |
|   2006 |    232 |         0.1 |             -8.5 |         21.6 |      4.8 |                 16.8 |
|   2007 |    250 |         0   |            -14.4 |          5.6 |      4.7 |                  0.9 |
|   2008 |    253 |         0   |             -5.4 |          1.1 |      1.5 |                 -0.4 |
|   2009 |    252 |         0   |              3.9 |         20.2 |      0.2 |                 20.1 |
|   2010 |    252 |         0   |              2.1 |          8.5 |      0.2 |                  8.4 |
|   2011 |    250 |         0   |              0.8 |          5.4 |      0   |                  5.4 |
|   2012 |    252 |         0   |              1.5 |          5   |      0.1 |                  4.9 |
|   2013 |    252 |         0   |             -0.1 |          2.9 |      0   |                  2.8 |
|   2014 |    252 |        -0.1 |             -5.4 |         -7.6 |      0   |                 -7.6 |
|   2015 |    250 |         0   |              1.6 |         19.2 |      0   |                 19.1 |
|   2016 |    248 |         0   |              1.9 |         19.6 |      0.3 |                 19.3 |
|   2017 |    248 |         0   |             -1.2 |          7.1 |      1   |                  6.1 |
|   2018 |    261 |         0   |             -6.6 |         -2.2 |      1.9 |                 -4.2 |
|   2019 |    253 |         0.1 |             -2.8 |          1.8 |      2.1 |                 -0.3 |

`basis_pct`: future against spot. `mispricing_bps`: future against spot plus interest (5-day median). `term_slope`: next contract against near contract, % a year. `india_only_bps`: MCX mispricing minus the COMEX one.
