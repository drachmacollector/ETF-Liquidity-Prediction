# Why did Indian gold and silver ETFs move differently from the world price? (P13)

*Model estimate for internal research. Not investment advice.* Development data only (to 2023). Built by `esw report chain`.

**The idea.** The price of a gold ETF is a chain. The world price is set in dollars. The rupee turns it into Indian money. Import duty is added. Then comes what buyers in India pay above or below import cost. At the end stands the ETF, which follows Indian gold minus the fund's yearly cost. Every link can be measured, and the links add up exactly to the change in the ETF price.

![2013](waterfall_2013.png)

## 1. Eight examples

Points are shares of the ETF's change. They add up to it.

### 2013: the world sold gold, India hardly noticed

31 Dec 2012 to 31 Dec 2013. World gold: **-27.3%**. GOLDBEES: **-6.4%**. The rupee fell, import duty went up three times and import limits made gold scarce in India.

| Link | Points |
|---|---:|
| World price in dollars | -30.9 |
| Rupee against the dollar | +11.2 |
| Import duty | +5.6 |
| Indian price against import cost | +9.6 |
| ETF against Indian gold (fund costs, timing, ETF premium) | -1.9 |
| **GOLDBEES** | **-6.4** |

### Summer 2013: a flat world price and a jump in India

31 May 2013 to 27 Aug 2013. World gold: **-1.3%**. GOLDBEES: **+15.5%**. The rupee lost about a seventh of its value in three months, and duty rose from 6% to 10%.

| Link | Points |
|---|---:|
| World price in dollars | -1.4 |
| Rupee against the dollar | +13.9 |
| Import duty | +4.1 |
| Indian price against import cost | +2.8 |
| ETF against Indian gold (fund costs, timing, ETF premium) | -4.0 |
| **GOLDBEES** | **+15.5** |

### 2014: a flat world price and a fall in India

31 Dec 2013 to 31 Dec 2014. World gold: **-0.2%**. GOLDBEES: **-9.3%**. The scarcity of 2013 ended: import limits were eased and the Indian premium disappeared.

| Link | Points |
|---|---:|
| World price in dollars | -0.2 |
| Rupee against the dollar | +3.0 |
| Import duty | +0.0 |
| Indian price against import cost | -10.6 |
| ETF against Indian gold (fund costs, timing, ETF premium) | -1.6 |
| **GOLDBEES** | **-9.3** |

### 2018: the rupee made the difference

29 Dec 2017 to 31 Dec 2018. World gold: **-1.1%**. GOLDBEES: **+6.7%**. World gold ended the year almost unchanged. The weaker rupee alone lifted the Indian price.

| Link | Points |
|---|---:|
| World price in dollars | -1.1 |
| Rupee against the dollar | +9.1 |
| Import duty | -0.3 |
| Indian price against import cost | +0.1 |
| ETF against Indian gold (fund costs, timing, ETF premium) | -1.1 |
| **GOLDBEES** | **+6.7** |

### February 2021: duty cut

29 Jan 2021 to 05 Feb 2021. World gold: **-2.5%**. GOLDBEES: **-3.6%**. The Budget cut the total duty from 12.5% to 10.75%.

| Link | Points |
|---|---:|
| World price in dollars | -2.5 |
| Rupee against the dollar | -0.2 |
| Import duty | -1.5 |
| Indian price against import cost | -0.0 |
| ETF against Indian gold (fund costs, timing, ETF premium) | +0.8 |
| **GOLDBEES** | **-3.6** |

### July 2022: duty rise

29 Jun 2022 to 15 Jul 2022. World gold: **-6.3%**. GOLDBEES: **-1.5%**. Duty rose from 10.75% to 15% overnight and cushioned a sharp fall in the world price.

| Link | Points |
|---|---:|
| World price in dollars | -6.5 |
| Rupee against the dollar | +1.7 |
| Import duty | +3.8 |
| Indian price against import cost | -0.4 |
| ETF against Indian gold (fund costs, timing, ETF premium) | -0.0 |
| **GOLDBEES** | **-1.5** |

### Silver, March to September 2022

08 Mar 2022 to 01 Sep 2022. World silver: **-30.9%**. SILVERBEES: **-25.9%**. World silver fell by almost a third. The weaker rupee took off part of the loss.

| Link | Points |
|---|---:|
| World price in dollars | -32.0 |
| Rupee against the dollar | +3.6 |
| Import duty | +0.0 |
| Indian price against import cost | +1.6 |
| ETF against Indian silver (fund costs, timing, ETF premium) | +0.8 |
| **SILVERBEES** | **-25.9** |

### Silver, February 2023: duty rise

31 Jan 2023 to 10 Feb 2023. World silver: **-6.5%**. SILVERBEES: **-1.4%**. The Budget raised the silver duty from 10.75% to 15%.

| Link | Points |
|---|---:|
| World price in dollars | -6.8 |
| Rupee against the dollar | +1.4 |
| Import duty | +3.8 |
| Indian price against import cost | -0.4 |
| ETF against Indian silver (fund costs, timing, ETF premium) | +0.6 |
| **SILVERBEES** | **-1.4** |

## 2. Every year, GOLDBEES

First three columns: change over the year. The rest: contribution of each link, in log points.

|   year |   World price % |   GOLDBEES % |   Difference, points |   Rupee against the dollar |   Import duty |   Indian price against import cost |   ETF against Indian gold or silver |
|-------:|----------------:|-------------:|---------------------:|---------------------------:|--------------:|-----------------------------------:|------------------------------------:|
|   2008 |             4.9 |         26.2 |                 21.3 |                       21.2 |          -0.2 |                               -1.6 |                                -0.9 |
|   2009 |            25.6 |         24.9 |                 -0.6 |                       -4.1 |           0.5 |                                2.5 |                                 0.6 |
|   2010 |            28.8 |         21.7 |                 -7.1 |                       -3.5 |           0.3 |                               -1.3 |                                -1.2 |
|   2011 |             9.6 |         29.9 |                 20.3 |                       16.3 |          -0.3 |                                2.3 |                                -1.2 |
|   2012 |             7.5 |         11.2 |                  3.8 |                        3.9 |           2.9 |                               -2   |                                -1.3 |
|   2013 |           -27.3 |         -6.4 |                 20.9 |                       11.6 |           5.8 |                               10   |                                -2   |
|   2014 |            -0.2 |         -9.3 |                 -9.1 |                        3.2 |           0   |                              -11.1 |                                -1.6 |
|   2015 |           -11.7 |         -7.5 |                  4.2 |                        4   |           0   |                                1.5 |                                -0.8 |
|   2016 |             9.1 |         12.5 |                  3.4 |                        2.9 |           0   |                               -0.8 |                                 1   |
|   2017 |            11.9 |          2.4 |                 -9.5 |                       -6.2 |           0   |                               -0.2 |                                -2.5 |
|   2018 |            -1.1 |          6.7 |                  7.8 |                        8.8 |          -0.3 |                                0.1 |                                -1.1 |
|   2019 |            18.3 |         22.9 |                  4.6 |                        1.9 |           2.2 |                                0.5 |                                -0.8 |
|   2020 |            25   |         27   |                  2   |                        3   |           0   |                               -0.7 |                                -0.7 |
|   2021 |            -4.2 |         -5.2 |                 -1   |                        1.5 |          -1.6 |                                0   |                                -1   |
|   2022 |             0.7 |         12.8 |                 12.1 |                       10.5 |           3.8 |                               -1.8 |                                -1.1 |
|   2023 |            14.1 |         14.7 |                  0.6 |                        0.5 |           0   |                                0.6 |                                -0.6 |

**Reading.** The rupee explains most of the difference in most years. Duty matters only on the days it changes. The Indian premium is small except when imports are restricted, as in 2013.

## 3. Why gold ETFs stood 2 to 3% below their NAV in 2015 and 2016

![NAV and price in Indian gold](nav_vs_local_gold.png)

A gold ETF starts with a fixed weight of gold and loses its yearly cost, so its value in gold should fall in a smooth line. The **ETF price** nearly did. The **NAV** did not: it stood far below the line at the end of 2013 and above it in 2015 and 2016. Until March 2026 the NAV was built from the London price, the rupee, duty and an add-on, not from the price of gold in India. After 2014 Indian gold lost its premium over import cost, but the NAV kept its old level against import cost. So the ETF looked cheap without being cheap (and dear at the end of 2013, for the opposite reason). The World Gold Council reported the same weakness, with a record local discount of USD 53 an ounce (about 4%) in July 2016 ([source](https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-q3-2016/key-themes)); our series shows up to 3% below import cost in that month. **A discount to NAV was then not a bargain.** Since April 2026 the NAV uses the Indian exchange price, which should remove this effect.

|   date |   ETF price in gold |   NAV in gold |
|-------:|--------------------:|--------------:|
|   2008 |               100   |         100   |
|   2009 |                98.8 |          98.9 |
|   2010 |                97.9 |          97.8 |
|   2011 |                96.9 |          97   |
|   2012 |                95.6 |          96   |
|   2013 |                93.8 |          94.2 |
|   2014 |                92.5 |          92.7 |
|   2015 |                91.5 |          93.1 |
|   2016 |                90.5 |          93.1 |
|   2017 |                90   |          91.1 |
|   2018 |                89.3 |          89.8 |
|   2019 |                88.5 |          89.2 |
|   2020 |                88.2 |          88.1 |
|   2021 |                87.2 |          87.1 |
|   2022 |                86.2 |          86.7 |
|   2023 |                85.6 |          85.6 |

## 4. Street price, MCX spot and MCX future

Medians by year. Street = IBJA afternoon rate. `future_vs_mcx_bps` = near MCX future against the MCX spot.

| metal   |   year |   days_with_street |   street_vs_mcx_bps |   typical_size_bps |   future_vs_mcx_bps |
|:--------|-------:|-------------------:|--------------------:|-------------------:|--------------------:|
| gold    |   2013 |                  0 |                 nan |                nan |                -259 |
| gold    |   2014 |                232 |                  20 |                 24 |                 -45 |
| gold    |   2015 |                241 |                  19 |                 19 |                  32 |
| gold    |   2016 |                216 |                  18 |                 23 |                  22 |
| gold    |   2017 |                239 |                  15 |                 17 |                  -3 |
| gold    |   2018 |                237 |                  11 |                 12 |                  28 |
| gold    |   2019 |                225 |                   2 |                  8 |                  29 |
| gold    |   2020 |                103 |                 -11 |                 15 |                   9 |
| gold    |   2021 |                169 |                  -1 |                 10 |                  19 |
| gold    |   2022 |                130 |                   1 |                 10 |                  17 |
| gold    |   2023 |                 58 |                   2 |                  9 |                  18 |
| silver  |   2022 |                127 |                  38 |                 41 |                  64 |
| silver  |   2023 |                 58 |                  20 |                 23 |                  80 |

Silver before the first silver ETF, street against MCX spot:

|   date |   days |   street_vs_mcx_bps |
|-------:|-------:|--------------------:|
|   2014 |    232 |                 219 |
|   2015 |    241 |                 219 |
|   2016 |    216 |                 164 |
|   2017 |    239 |                  80 |
|   2018 |    237 |                  17 |
|   2019 |    225 |                   9 |
|   2020 |    103 |                  26 |
|   2021 |    169 |                  11 |
|   2022 |    130 |                  38 |
|   2023 |     58 |                  20 |

In gold the two spot prices agree closely. In silver the street price stood 1.5 to 2% above MCX until 2017, so silver levels before and after that must not be mixed. On days when the MCX price was frozen or missing, the street price, moved to MCX's level, takes its place (D-047). Tested on days with both prices, it is typically within 11 bps (gold) and 24 bps (silver) of the MCX price.

## 5. Checks and coverage

| check                                                                      |   actual |   low |   high | ok   |
|:---------------------------------------------------------------------------|---------:|------:|-------:|:-----|
| Indian gold above import cost, Sep to Dec 2013 (import curbs), bps, median |      879 |   300 |    nan | True |
| The same, highest 5-day median                                             |     1273 |   800 |    nan | True |
| Indian gold against import cost, 2017 to 2019 (open imports), bps, median  |       32 |  -100 |    100 | True |

The links multiply back to the total within 4.5e-12 bps on 45,004 complete fund-days (95% of all).

| group     |    y |   fund_days |   complete |   street_price_used |
|:----------|-----:|------------:|-----------:|--------------------:|
| IN_GOLD   | 2007 |         501 |       0.9  |                   0 |
| IN_GOLD   | 2008 |        1188 |       0.97 |                   0 |
| IN_GOLD   | 2009 |        1364 |       0.96 |                   0 |
| IN_GOLD   | 2010 |        1915 |       0.93 |                   0 |
| IN_GOLD   | 2011 |        2653 |       0.96 |                   0 |
| IN_GOLD   | 2012 |        3342 |       0.92 |                   0 |
| IN_GOLD   | 2013 |        3486 |       0.94 |                   0 |
| IN_GOLD   | 2014 |        3402 |       0.94 |                  42 |
| IN_GOLD   | 2015 |        3282 |       0.94 |                  27 |
| IN_GOLD   | 2016 |        3170 |       0.95 |                 376 |
| IN_GOLD   | 2017 |        2976 |       0.94 |                  72 |
| IN_GOLD   | 2018 |        2952 |       0.96 |                  48 |
| IN_GOLD   | 2019 |        2905 |       0.97 |                  72 |
| IN_GOLD   | 2020 |        2772 |       0.92 |                 396 |
| IN_GOLD   | 2021 |        2728 |       0.99 |                 264 |
| IN_GOLD   | 2022 |        2728 |       0.98 |                  55 |
| IN_GOLD   | 2023 |        3120 |       0.95 |                  12 |
| IN_SILVER | 2022 |         926 |       0.91 |                  24 |
| IN_SILVER | 2023 |        2055 |       0.95 |                   7 |

Limits: the world price and the rupee are the last values before the Indian day, so a one-day comparison holds some timing noise. The duty of 2007 to 2012 was a fixed rupee amount per 10 g and is shown as a percentage of the day's price.
