# Fair NAV: how much of the premium is only a clock difference? (P13)

Model estimate for internal research. Not investment advice.

Development data only: US to 2019, India to 2023.

## The idea

A fund's NAV and its market price are often struck hours apart. Example: SLV's NAV uses the London silver price of noon London, but the ETF trades until 4 pm New York, nine hours later. If silver rises 2% in between, the ETF looks 2% dear although nothing is wrong. The fair NAV moves the official NAV forward (or back) to the time of the ETF's close, using a price of the same metal. The adjusted premium compares the ETF with that.

## Result

- **Episodes P09 suspected to be clock effects:** the correction could be tested on 41; 3 disappear. In US gold and silver: 3 of 4. In Indian gold and silver: 0 of 37.
- **Episodes not suspected:** 139 tested, 1 disappears. The largest, UNG from 07 Aug 2009 (peak 19%), is a futures fund: no fair NAV is computed, so the episode is untouched.
- **US gold and silver: the correction works.** It removes a large part of the daily noise (first table).
- **India: it changes little.** The Indian NAV is struck within an hour of the ETF close for gold and about one to two hours after it for silver, so there is little to correct. Indian gaps that last for days are not clock effects.

### Premium before and after the fair NAV (bps, same days)

| family                   |   fund-days |   typical size before |   after |   spread (sd) before |   sd after |   sd change % |
|:-------------------------|------------:|----------------------:|--------:|---------------------:|-----------:|--------------:|
| Indian gold              |       40627 |                    71 |      70 |                  187 |        187 |             0 |
| Indian silver            |        2854 |                    45 |      44 |                  128 |        128 |             0 |
| US gold (GLD, IAU, GLDM) |        6447 |                    28 |      17 |                   60 |         32 |           -46 |
| US silver (SLV)          |        3431 |                    80 |      35 |                  151 |         65 |           -57 |

`typical size` = median absolute premium. `sd` = standard deviation with the extreme 1% on each side capped.

### Dislocation episodes under the adjusted premium

An episode disappears when at least half of its days fall below the P09 threshold.

| group        | kind            |   disappears |   stays |   not measured |
|:-------------|:----------------|-------------:|--------:|---------------:|
| IN_GOLD      | clock suspected |            0 |      34 |              2 |
| IN_GOLD      | not suspected   |            0 |     137 |             25 |
| IN_SILVER    | clock suspected |            0 |       3 |              0 |
| IN_SILVER    | not suspected   |            0 |       1 |              0 |
| US_COMM_PHYS | clock suspected |            3 |       1 |              0 |
| US_COMM_PHYS | not suspected   |            1 |       0 |              0 |

Funds missing from this table have no fair NAV, or share one clock for NAV and price (equity controls), so nothing can change. In India P09 suspected a clock effect because the price matched the next day's NAV better. The hours explain none of it: in those cases the NAV came to the price a day later.

The US gold and silver episodes one by one. Silver on 19 March 2008 looked 7% cheap and was not cheap at all. The crash of May 2011 stays: about half of that gap was real, or moved after the futures close.

| fund   | from        | to          | P09 suspected the clock   |   worst premium, bps |   same day, adjusted | verdict    |
|:-------|:------------|:------------|:--------------------------|---------------------:|---------------------:|:-----------|
| GLD    | 18 Jul 2006 | 21 Jul 2006 | yes                       |                 -202 |                   26 | disappears |
| SLV    | 17 Mar 2008 | 24 Mar 2008 | no                        |                 -733 |                    9 | disappears |
| SLV    | 02 May 2011 | 05 May 2011 | yes                       |                 -985 |                 -468 | stays      |
| SLV    | 22 Sep 2011 | 28 Sep 2011 | yes                       |                 -640 |                  289 | disappears |
| SLV    | 23 Aug 2019 | 27 Aug 2019 | yes                       |                  357 |                   30 | disappears |

## Which funds have a fair NAV

| group        |   fund-days with a premium |   fair NAV % |   peer premium % | main reason when missing   |
|:-------------|---------------------------:|-------------:|-----------------:|:---------------------------|
| IN_CTRL      |                      17752 |          100 |                0 | nav_late                   |
| IN_DEBT      |                       9778 |          100 |                0 | nav_late                   |
| IN_GOLD      |                      43229 |           94 |               99 | proxy_input_missing        |
| IN_INTL      |                       8510 |            0 |                0 | no_same_day_price          |
| IN_SILVER    |                       2954 |           97 |               86 | proxy_input_missing        |
| US_BOND      |                      25266 |            0 |                0 | no_same_day_price          |
| US_COMM_FUT  |                      32818 |            0 |               35 | no_price_after_settlement  |
| US_COMM_PHYS |                      11381 |           87 |               10 | no_price_after_settlement  |
| US_CTRL      |                      16927 |          100 |                0 |                            |
| US_INTL      |                      30104 |            0 |                0 | no_same_day_price          |

- **US futures funds (oil, gas, grains): none.** Their NAV uses the futures settlement at 2:30 pm New York. The futures closes we have are those same settlements (two sources agree within 0.1% on 98% of days or more), so nothing shows the move up to 4 pm.
- **IAU before December 2010: none.** Until then its NAV followed the COMEX settlement; the change to the London price shows clearly in the data.
- **Bond and foreign equity funds: none.** No free same-day price exists.
- **Indian funds from April 2026** are valued on the domestic exchange price. The hour is not published, so no clock correction is made; this was fixed without looking at results from that period.

## A second measure: dear or cheap against its peers

Funds on the same commodity share the same clock error. Subtracting the median premium of the other funds removes it, without needing any futures price.

| family                   |   fund-days |   typical size before |   after |   spread (sd) before |   sd after |   sd change % |
|:-------------------------|------------:|----------------------:|--------:|---------------------:|-----------:|--------------:|
| Indian gold              |       42714 |                    72 |      36 |                  191 |         97 |           -49 |
| Indian silver            |        2542 |                    45 |      37 |                  130 |         80 |           -38 |
| US gold (GLD, IAU, GLDM) |        1146 |                    22 |       4 |                   44 |          5 |           -88 |
| US oil funds             |       11501 |                    18 |      11 |                   34 |         19 |           -44 |

**Read with care:** it also removes a gap that all funds share. In 2015 and 2016 most Indian gold ETFs stood 2 to 3% below NAV together, and this measure shows almost none of that. It answers "which fund is dear", not "is the market dear".

Episodes under the peer measure:

| group     | kind            |   disappears |   stays |   not measured |
|:----------|:----------------|-------------:|--------:|---------------:|
| IN_GOLD   | clock suspected |           26 |      10 |              0 |
| IN_GOLD   | not suspected   |          109 |      53 |              0 |
| IN_SILVER | clock suspected |            3 |       0 |              0 |
| IN_SILVER | not suspected   |            1 |       0 |              0 |

## Limits

- COMEX closes are taken at about 1:30 pm New York, the ETF at 4 pm, so some US clock noise stays.
- For India the metal is assumed to move at a steady speed between the midday and the late-afternoon MCX price.
- The official premium stays the basis of all labels; the adjusted one is a feature and a robustness check.
