# Owning gold through the future and T-bills instead of the ETF: stress test

*Model estimate for internal research. Not investment advice.* Development data only (Jan 2015 to Dec 2023). Built by `esw study carry`. Percent a year, after trading costs, before tax unless stated.

## 1. In short

- The future with the cash in T-bills beat GOLDBEES by **2.0% a year** (0.4 to 3.6), ahead in 8 of 9 years.
- About **2.3 points** have lasting causes: the futures curve charges less than the T-bill yield, and the ETF has a yearly cost. The rest is drift of prices that need not repeat (-0.3).
- Choosing the cheaper route at each roll gave 2.6% (1.2 to 4.2). Against the NAV it was no better than always holding the future, so its lead is partly luck with the ETF's premium.
- **Tax decides who can use it.** For a person taxed at 30% a year on futures the gain disappears: the yearly tax rate at which both routes are equal is about 28% on these years.
- Counted from quoted prices at the rolls alone, the future was 1.8% a year cheaper to hold (0.9 to 2.7).
- **The held-out years are short.** A true gain of 2% a year would be confirmed in 32% of cases from fund prices, and in 57% from the holding cost. Section 7 proposes the second as the main test.
- Weak spots: trading costs at the roll, a large margin that earns nothing, and years in which the futures curve rose as fast as T-bills (2019, 2021). The saving has shrunk: 0.8% a year from 2021 on.

## 2. Against which gold fund?

| case                          | version                    |   months |   pct_a_year |   lo |   hi | years_ahead   |   worst_12m |
|:------------------------------|:---------------------------|---------:|-------------:|-----:|-----:|:--------------|------------:|
| price of GOLDBEES             | always future              |      108 |          2   |  0.4 |  3.6 | 8/9           |        -3.9 |
| price of GOLDBEES             | cheaper route at each roll |      108 |          2.6 |  1.2 |  4.2 | 8/9           |        -1.5 |
| price of HDFCGOLD             | always future              |      108 |          2.1 |  0.5 |  3.7 | 8/9           |        -4   |
| price of HDFCGOLD             | cheaper route at each roll |      108 |          2   |  0.7 |  3.4 | 8/9           |        -1.8 |
| price of SBIGOLD              | always future              |      108 |          1.9 | -0.2 |  3.9 | 7/9           |        -9   |
| price of SBIGOLD              | cheaper route at each roll |      108 |          2.1 |  0.7 |  3.5 | 8/9           |        -1.6 |
| price of GOLD1                | always future              |      108 |          1.9 | -0.3 |  4   | 7/9           |        -5.9 |
| price of GOLD1                | cheaper route at each roll |      108 |          2.5 |  0.8 |  4.3 | 8/9           |        -1.5 |
| average of the four funds     | always future              |      108 |          2.1 |  0.3 |  3.8 | 7/9           |        -5.4 |
| average of the four funds     | cheaper route at each roll |      108 |          2.4 |  1.1 |  3.8 | 8/9           |        -1.4 |
| NAV of GOLDBEES               | always future              |      108 |          2.2 |  0.8 |  3.5 | 8/9           |        -1.6 |
| NAV of GOLDBEES               | cheaper route at each roll |      108 |          1.8 |  0.5 |  3.1 | 7/9           |        -2.2 |
| average NAV of the four funds | always future              |      108 |          2.2 |  0.8 |  3.6 | 8/9           |        -2   |
| average NAV of the four funds | cheaper route at each roll |      108 |          1.8 |  0.5 |  3.1 | 6/9           |        -2.5 |

`lo`, `hi`: 95% range. `worst_12m`: worst 12 months in a row, in %. Year by year against GOLDBEES:

|                            |   2015 |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |
|:---------------------------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| always future              |    2.4 |    1.7 |    4.8 |    3.8 |    0.1 |    2.5 |   -0.7 |    2   |    1.6 |
| cheaper route at each roll |    3.2 |    1.7 |    4.8 |    3.8 |    1.8 |    6.3 |   -1.3 |    1.3 |    1.4 |

## 3. Where the gain comes from (always future, against GOLDBEES)

| year   |   curve |   margin |   rolls |   fund_cost |   india |   discount |   total |   structural |
|:-------|--------:|---------:|--------:|------------:|--------:|-----------:|--------:|-------------:|
| 2015   |     2.6 |     -0.4 |      -1 |         0.9 |    -0.1 |        0.2 |     2.2 |          2.2 |
| 2016   |     3.3 |     -0.3 |      -1 |         0.5 |     0.3 |       -1.3 |     1.4 |          2.4 |
| 2017   |     4.2 |     -0.3 |      -1 |         2.2 |    -0.2 |       -0   |     4.9 |          5.1 |
| 2018   |     4.1 |     -0.3 |      -1 |         1.3 |    -0.3 |        0   |     3.8 |          4   |
| 2019   |     0.5 |     -0.3 |      -1 |         0.6 |     0.3 |       -0.2 |     0   |         -0.1 |
| 2020   |     3   |     -0.2 |      -1 |         1.2 |    -0.1 |       -0.1 |     2.7 |          3   |
| 2021   |    -0.7 |     -0.2 |      -1 |         1   |    -0.2 |        0.3 |    -0.9 |         -0.9 |
| 2022   |     2.5 |     -0.3 |      -1 |         1.6 |    -1.5 |        0.7 |     1.9 |          2.7 |
| 2023   |     2   |     -0.5 |      -1 |         1.3 |     0.7 |       -1   |     1.5 |          1.8 |
| mean   |     2.4 |     -0.3 |      -1 |         1.2 |    -0.1 |       -0.2 |     2   |          2.3 |

- `curve`: T-bill yield minus the yearly charge in the futures curve. `margin`: interest lost on the margin. `rolls`: roll costs. `fund_cost`: the fund's running cost. `structural` is the sum of these four.
- `india`: Indian gold moving against import cost. `discount`: the ETF price moving against its NAV. Together they are the drift of the ETF price against gold in India. They can turn round.
- **Without any such drift the gain would have been about 2.3% a year.** Single years are noisy because the spot price and the future are taken hours apart.

## 4. Can it be broken?

| case                                              | version                    |   months |   pct_a_year |   lo |   hi | years_ahead   |   worst_12m |
|:--------------------------------------------------|:---------------------------|---------:|-------------:|-----:|-----:|:--------------|------------:|
| headline                                          | always future              |      108 |          2   |  0.4 |  3.6 | 8/9           |        -3.9 |
| headline                                          | cheaper route at each roll |      108 |          2.6 |  1.2 |  4.2 | 8/9           |        -1.5 |
| low trading cost: 2 bps half-spread per leg       | always future              |      108 |          2.4 |  0.8 |  3.9 | 8/9           |        -3.5 |
| low trading cost: 2 bps half-spread per leg       | cheaper route at each roll |      108 |          2.9 |  1.5 |  4.5 | 8/9           |        -1.3 |
| roll costs doubled                                | always future              |      108 |          1   | -0.6 |  2.6 | 7/9           |        -4.9 |
| roll costs doubled                                | cheaper route at each roll |      108 |          2   |  0.6 |  3.6 | 8/9           |        -2   |
| large orders: 15 bps half-spread per leg          | always future              |      108 |          0.8 | -0.8 |  2.4 | 7/9           |        -5.1 |
| large orders: 15 bps half-spread per leg          | cheaper route at each roll |      108 |          1.6 | -0.1 |  3.4 | 7/9           |        -2.1 |
| very large orders: 25 bps half-spread per leg     | always future              |      108 |         -0.4 | -2   |  1.2 | 4/9           |        -6.3 |
| very large orders: 25 bps half-spread per leg     | cheaper route at each roll |      108 |          1   | -0.2 |  2.2 | 7/9           |        -0.8 |
| margin 10%, earning nothing                       | always future              |      108 |          1.8 |  0.2 |  3.3 | 7/9           |        -4.2 |
| margin 10%, earning nothing                       | cheaper route at each roll |      108 |          2.4 |  1.1 |  4.1 | 8/9           |        -1.6 |
| margin 15%, earning nothing                       | always future              |      108 |          1.5 | -0.1 |  3   | 7/9           |        -4.4 |
| margin 15%, earning nothing                       | cheaper route at each roll |      108 |          2.3 |  0.9 |  3.9 | 8/9           |        -1.6 |
| margin 25%, earning nothing                       | always future              |      108 |          0.9 | -0.7 |  2.4 | 7/9           |        -5   |
| margin 25%, earning nothing                       | cheaper route at each roll |      108 |          1.5 | -0   |  3.3 | 7/9           |        -1.8 |
| cash earns T-bill minus 25 bps                    | always future              |      108 |          1.8 |  0.2 |  3.3 | 7/9           |        -4.1 |
| cash earns T-bill minus 25 bps                    | cheaper route at each roll |      108 |          2.5 |  1.1 |  4.1 | 8/9           |        -1.6 |
| cash earns T-bill minus 50 bps                    | always future              |      108 |          1.6 | -0.1 |  3.1 | 7/9           |        -4.4 |
| cash earns T-bill minus 50 bps                    | cheaper route at each roll |      108 |          2.3 |  0.9 |  3.9 | 8/9           |        -1.7 |
| bills held to maturity (91-day ladder)            | always future              |      108 |          2   |  0.4 |  3.6 | 8/9           |        -3.7 |
| bills held to maturity (91-day ladder)            | cheaper route at each roll |      108 |          2.6 |  1.2 |  4.2 | 8/9           |        -1.5 |
| decision one more day late                        | always future              |      108 |          2   |  0.4 |  3.6 | 8/9           |        -3.9 |
| decision one more day late                        | cheaper route at each roll |      108 |          2.7 |  1.3 |  4.3 | 8/9           |        -1.5 |
| roll 3 days later                                 | always future              |      108 |          2.5 |  0.8 |  4.2 | 8/9           |        -3.3 |
| roll 3 days later                                 | cheaper route at each roll |      108 |          3   |  1.4 |  4.6 | 8/9           |        -1.1 |
| roll 3 days earlier                               | always future              |      108 |          1.8 |  0   |  3.4 | 8/9           |        -5.3 |
| roll 3 days earlier                               | cheaper route at each roll |      108 |          2.2 |  0.6 |  3.7 | 9/9           |        -2.9 |
| margin 15%, bill minus 50 bps, 15 bps half-spread | always future              |      108 |         -0.1 | -1.7 |  1.4 | 4/9           |        -6.1 |
| margin 15%, bill minus 50 bps, 15 bps half-spread | cheaper route at each roll |      108 |          0.9 | -0.3 |  2.2 | 7/9           |        -1.6 |

- Break-even: the future would have to cost about 18 bps per leg more at every roll before the gain is gone (6 rolls a year, two legs).
- "Roll 3 days later" falls inside MCX's delivery period, so it is not a usable improvement.
- The 5 bps half-spread is an assumption with no measured source; the traded contract moves in steps of Re 1 (about 0.2 bps). A real quote for the calendar spread would settle the largest cost item.
- The exchange's minimum margin (5 to 7%) is used in the headline. Brokers ask for more, and a buffer for daily losses is needed; see the 15% and 25% rows.

Other periods:

| case                                   | version                    |   months |   pct_a_year |   lo |   hi | years_ahead   |   worst_12m |
|:---------------------------------------|:---------------------------|---------:|-------------:|-----:|-----:|:--------------|------------:|
| from 2016                              | always future              |       96 |          2   |  0.2 |  3.6 | 7/8           |        -3.9 |
| from 2017                              | always future              |       84 |          2   |  0.2 |  3.7 | 6/7           |        -3.9 |
| from 2018                              | always future              |       72 |          1.5 | -0.4 |  3.3 | 5/6           |        -3.9 |
| from 2019                              | always future              |       60 |          1.1 | -1.1 |  3   | 4/5           |        -3.9 |
| from 2020                              | always future              |       48 |          1.3 | -0.8 |  3.3 | 3/4           |        -0.9 |
| from 2021                              | always future              |       36 |          1   | -0.7 |  2.6 | 2/3           |        -0.9 |
| from 2022                              | always future              |       24 |          1.8 | -0.3 |  3.7 | 2/2           |         0.6 |
| without 2015                           | always future              |       96 |          2   |  0.2 |  3.6 | 7/8           |        -3.9 |
| without 2016                           | always future              |       96 |          2.1 |  0.5 |  3.6 | 7/8           |        -3.9 |
| without 2017                           | always future              |       96 |          1.7 | -0   |  3.3 | 7/8           |        -3.9 |
| without 2018                           | always future              |       96 |          1.8 |  0   |  3.5 | 7/8           |        -3.9 |
| without 2019                           | always future              |       96 |          2.3 |  0.7 |  3.9 | 7/8           |        -1.7 |
| without 2020                           | always future              |       96 |          2   |  0.4 |  3.5 | 7/8           |        -3.4 |
| without 2021                           | always future              |       96 |          2.4 |  0.6 |  3.9 | 8/8           |        -3.9 |
| without 2022                           | always future              |       96 |          2   |  0.3 |  3.6 | 7/8           |        -3.9 |
| without 2023                           | always future              |       96 |          2.1 |  0.3 |  3.7 | 7/8           |        -3.9 |
| without 2015-2016                      | always future              |       84 |          2   |  0.2 |  3.7 | 6/7           |        -3.9 |
| without 2017-2018 (the two best years) | always future              |       84 |          1.4 | -0.5 |  3.2 | 6/7           |        -3.9 |
| from 2016                              | cheaper route at each roll |       96 |          2.5 |  1   |  4.2 | 7/8           |        -1.5 |
| from 2017                              | cheaper route at each roll |       84 |          2.6 |  1.1 |  4.3 | 6/7           |        -1.5 |
| from 2018                              | cheaper route at each roll |       72 |          2.2 |  0.6 |  4.1 | 5/6           |        -1.5 |
| from 2019                              | cheaper route at each roll |       60 |          1.9 |  0.1 |  3.9 | 4/5           |        -1.5 |
| from 2020                              | cheaper route at each roll |       48 |          1.9 | -0.2 |  4.5 | 3/4           |        -1.5 |
| from 2021                              | cheaper route at each roll |       36 |          0.5 | -1.3 |  2.3 | 2/3           |        -1.5 |
| from 2022                              | cheaper route at each roll |       24 |          1.4 | -1.1 |  3.5 | 2/2           |        -0.4 |
| without 2015                           | cheaper route at each roll |       96 |          2.5 |  1   |  4.2 | 7/8           |        -1.5 |
| without 2016                           | cheaper route at each roll |       96 |          2.7 |  1.3 |  4.2 | 7/8           |        -1.5 |
| without 2017                           | cheaper route at each roll |       96 |          2.3 |  0.7 |  3.9 | 7/8           |        -1.5 |
| without 2018                           | cheaper route at each roll |       96 |          2.4 |  0.8 |  4.1 | 7/8           |        -1.5 |
| without 2019                           | cheaper route at each roll |       96 |          2.7 |  1.1 |  4.3 | 7/8           |        -1.5 |
| without 2020                           | cheaper route at each roll |       96 |          2.1 |  0.7 |  3.5 | 7/8           |        -1.5 |
| without 2021                           | cheaper route at each roll |       96 |          3.1 |  1.5 |  4.7 | 8/8           |        -0.4 |
| without 2022                           | cheaper route at each roll |       96 |          2.7 |  1.1 |  4.4 | 7/8           |        -2.6 |
| without 2023                           | cheaper route at each roll |       96 |          2.7 |  1   |  4.4 | 7/8           |        -1.5 |
| without 2015-2016                      | cheaper route at each roll |       84 |          2.6 |  1.1 |  4.3 | 6/7           |        -1.5 |
| without 2017-2018 (the two best years) | cheaper route at each roll |       84 |          2.1 |  0.4 |  3.9 | 6/7           |        -1.5 |

### The same question from quoted prices only

Holding-cost advantage: T-bill interest on the cash plus the ETF's yearly cost (0.8%, assumed), minus the price step to the next contract and the roll cost. Both contracts are quoted at the same moment, so there is no clock noise and no ETF premium in it.

| case                                              |   periods |   pct_a_year |   lo |   hi | years_ahead   |   worst_6_rolls |
|:--------------------------------------------------|----------:|-------------:|-----:|-----:|:--------------|----------------:|
| headline                                          |        54 |          1.8 |  0.9 |  2.7 | 8/10          |            -0.9 |
| low trading cost: 2 bps half-spread per leg       |        54 |          2.2 |  1.3 |  3.1 | 8/10          |            -0.6 |
| roll costs doubled                                |        54 |          0.8 | -0   |  1.7 | 7/10          |            -1.9 |
| large orders: 15 bps half-spread per leg          |        54 |          0.6 | -0.3 |  1.5 | 7/10          |            -2.1 |
| margin 15%, earning nothing                       |        54 |          1.3 |  0.4 |  2.2 | 7/10          |            -1.3 |
| cash earns T-bill minus 50 bps                    |        54 |          1.4 |  0.5 |  2.3 | 7/10          |            -1.4 |
| margin 15%, bill minus 50 bps, 15 bps half-spread |        54 |         -0.3 | -1.2 |  0.5 | 5/10          |            -2.9 |
| without counting the ETF's yearly cost            |        54 |          1   |  0.1 |  1.9 | 7/10          |            -1.7 |
| from 2018                                         |        35 |          1.2 |  0.1 |  2.3 | 5/6           |            -0.9 |
| from 2020                                         |        23 |          1.1 | -0.1 |  2.3 | 3/4           |            -0.9 |
| from 2021                                         |        17 |          0.8 | -0.9 |  2.5 | 2/3           |            -0.9 |

## 5. Checks of the method

- **One timing slip found and fixed.** The rule's switch was booked from the morning of the roll day, although it is traded at that day's close. It now earns from the next day. Effect on the rule: from 2.4 to 2.6% a year; "always future" is unchanged.
- The T-bill yield and the curve are those of the day before. RBI's auction yield is simple interest on the price paid (365-day year), which is how it is used.
- Rolls use the prices of both contracts on the same day; the jump between contracts is never booked. The held contract traded on every day since 2015.
- **Clock noise.** ETF close and futures settlement are hours apart: about 57 bps of noise on a single day, cancelled the next. Plain monthly sums keep it at every month end, and give 2.1% (-1.2 to 5.4). Month averages remove most of it.

## 6. Can the held-out years prove it?

Chance that the lower end of the 95% range is above zero after 34 months, from simulated periods built out of development years:

| measure                                               |   half_width_pct | true gain 0%   | true gain 1%   | true gain 1.5%   | true gain 2%   | true gain 2.5%   | true gain 3%   |
|:------------------------------------------------------|-----------------:|:---------------|:---------------|:-----------------|:---------------|:-----------------|:---------------|
| GOLDBEES NAV, always future                           |             2.24 | 3%             | 18%            | 31%              | 45%            | 58%              | 70%            |
| GOLDBEES price, always future                         |             2.73 | 1%             | 11%            | 20%              | 32%            | 46%              | 60%            |
| GOLDBEES price, cheaper route                         |             2.61 | 0%             | 9%             | 18%              | 31%            | 48%              | 65%            |
| P14 way (plain months), GOLDBEES price, always future |             5.41 | 0%             | 1%             | 3%               | 5%             | 10%              | 16%            |
| average of four funds, always future                  |             3.01 | 1%             | 9%             | 18%              | 29%            | 43%              | 55%            |
| holding-cost advantage per roll                       |             1.74 | 2%             | 31%            | 48%              | 57%            | 72%              | 88%            |

With no true gain at all the tests would pass in 1% (fund price) and 2% (holding cost) of cases; 2.5% is intended.

Every stretch of the same length inside the development period:

| measure                              |   stretches |   worst_pct | positive   | pass   |
|:-------------------------------------|------------:|------------:|:-----------|:-------|
| GOLDBEES price, always future        |          75 |        -0.3 | 97%        | 31%    |
| GOLDBEES price, cheaper route        |          75 |         0.1 | 100%       | 65%    |
| average of four funds, always future |          75 |        -0.4 | 96%        | 32%    |
| GOLDBEES NAV, always future          |          75 |         0.2 | 100%       | 31%    |

## 7. Proposed test (H-CARRY)

- **Primary.** The holding-cost advantage of the MCX gold future over a gold ETF, percent a year, for every holding period that starts in the held-out years (16 periods). ETF cost 0.8%, exchange margin earning nothing, 5 bps half-spread and charges per leg. Range: mean plus or minus Student's t (as many degrees of freedom as whole blocks of three rolls) times the block-bootstrap standard error.
- **Pass:** the lower end of the range is above zero, **and** the gain measured against the traded price of GOLDBEES (month averages, base December 2023) is above zero as a point figure. The second condition makes sure that the saving showed up in real prices.
- **Secondary, reported without pass or fail:** the gain against GOLDBEES with its own range; the cheaper-route rule; the average of four funds; the NAV of GOLDBEES; costs doubled; 15% margin.
- If the first condition fails with a positive figure, the result is "not confirmed", not "wrong".

## 8. After tax (illustration, rates are assumptions)

| investor                                      |   future_pct |   etf_pct |   difference |
|:----------------------------------------------|-------------:|----------:|-------------:|
| a fund that pays no tax itself                |         11.3 |       9   |          2.3 |
| a company taxed at 25% either way             |          8.5 |       7.3 |          1.2 |
| a person: 30% a year against 12.5% at the end |          8   |       8.2 |         -0.2 |
| a person: 30% a year against 20% at the end   |          8   |       7.7 |          0.3 |

Yearly simulation on 9 years in which gold rose a lot, which is why a yearly tax on futures gains weighs so much against a tax paid once at the end.

## 9. How much money fits?

| symbol   |   year |   traded_a_day_crore |   open_interest_crore |   10_cr_share_of_oi |   10_cr_share_of_a_day |   100_cr_share_of_oi |   100_cr_share_of_a_day |   1000_cr_share_of_oi |   1000_cr_share_of_a_day |
|:---------|-------:|---------------------:|----------------------:|--------------------:|-----------------------:|---------------------:|------------------------:|----------------------:|-------------------------:|
| GOLD     |   2015 |             3773.7   |              2503.18  |               0.004 |                  0.003 |                0.04  |                   0.026 |                 0.399 |                    0.265 |
| GOLD     |   2016 |             4711.43  |              3134.71  |               0.003 |                  0.002 |                0.032 |                   0.021 |                 0.319 |                    0.212 |
| GOLD     |   2017 |             2561.54  |              2323.04  |               0.004 |                  0.004 |                0.043 |                   0.039 |                 0.43  |                    0.39  |
| GOLD     |   2018 |             2605.3   |              3050.03  |               0.003 |                  0.004 |                0.033 |                   0.038 |                 0.328 |                    0.384 |
| GOLD     |   2019 |             4501.58  |              7303.22  |               0.001 |                  0.002 |                0.014 |                   0.022 |                 0.137 |                    0.222 |
| GOLD     |   2020 |             6231     |              9078.48  |               0.001 |                  0.002 |                0.011 |                   0.016 |                 0.11  |                    0.16  |
| GOLD     |   2021 |             3757.68  |              6785.97  |               0.001 |                  0.003 |                0.015 |                   0.027 |                 0.147 |                    0.266 |
| GOLD     |   2022 |             3399.42  |              8827.35  |               0.001 |                  0.003 |                0.011 |                   0.029 |                 0.113 |                    0.294 |
| GOLD     |   2023 |             3668.89  |             10150.5   |               0.001 |                  0.003 |                0.01  |                   0.027 |                 0.099 |                    0.273 |
| GOLDM    |   2015 |              454.536 |               279.52  |               0.036 |                  0.022 |                0.358 |                   0.22  |                 3.578 |                    2.2   |
| GOLDM    |   2016 |              596.055 |               325.665 |               0.031 |                  0.017 |                0.307 |                   0.168 |                 3.071 |                    1.678 |
| GOLDM    |   2017 |              310.251 |               225.637 |               0.044 |                  0.032 |                0.443 |                   0.322 |                 4.432 |                    3.223 |
| GOLDM    |   2018 |              303.589 |               250.881 |               0.04  |                  0.033 |                0.399 |                   0.329 |                 3.986 |                    3.294 |
| GOLDM    |   2019 |              631.062 |               403.317 |               0.025 |                  0.016 |                0.248 |                   0.158 |                 2.479 |                    1.585 |
| GOLDM    |   2020 |             1818.92  |               597.624 |               0.017 |                  0.005 |                0.167 |                   0.055 |                 1.673 |                    0.55  |
| GOLDM    |   2021 |             1015.86  |               974.837 |               0.01  |                  0.01  |                0.103 |                   0.098 |                 1.026 |                    0.984 |
| GOLDM    |   2022 |              749.578 |               804.118 |               0.012 |                  0.013 |                0.124 |                   0.133 |                 1.244 |                    1.334 |
| GOLDM    |   2023 |              798.81  |              1117.61  |               0.009 |                  0.013 |                0.089 |                   0.125 |                 0.895 |                    1.252 |

In 2023, MCX's 1 kg contract had about Rs 10,151 crore outstanding and Rs 3,669 crore traded a day. Rs 10 crore is nothing, Rs 100 crore is easy, and Rs 1,000 crore is 10% of the outstanding contracts: rolls spread over days, and the exchange's position limits have to be checked.

## 10. Silver (description only)

| case               | version                    |   months |   pct_a_year |   lo |   hi | years_ahead   |   worst_12m |
|:-------------------|:---------------------------|---------:|-------------:|-----:|-----:|:--------------|------------:|
| silver, SILVERBEES | always future              |       22 |           -3 | -5.6 | -0.1 | 0/2           |        -4.8 |
| silver, SILVERBEES | cheaper route at each roll |       22 |            0 |  0   |  0   | 0/2           |         0   |

Under two years of data. The silver curve charges more than the T-bill yield, so the future is the dear way to own silver.

## 11. A gold fund: metal or futures? (H-FUND)

The fund holds metal and swaps it for the future with T-bills only when the future was quoted cheaper the day before. Percent a year on the money that may switch, against metal at the Indian spot price; every change is paid at that day's prices. The fund's own expense is not counted.

|   future_half_spread_bps |   metal_cost_bps |   from | version                  | time_in_futures   |   months |   pct_a_year |    lo |   hi | years_ahead   |   worst_12m |
|-------------------------:|-----------------:|-------:|:-------------------------|:------------------|---------:|-------------:|------:|-----:|:--------------|------------:|
|                        5 |               10 |   2015 | always futures           | 100%              |      108 |         1.26 | -0.01 | 2.54 | 7/9           |       -1.72 |
|                        5 |               10 |   2018 | always futures           | 100%              |       72 |         0.81 | -0.76 | 2.18 | 4/6           |       -1.72 |
|                        5 |               10 |   2021 | always futures           | 100%              |       36 |         0.08 | -1.62 | 1.71 | 2/3           |       -1.7  |
|                        5 |               10 |   2015 | only when quoted cheaper | 73%               |      108 |         1.75 |  0.56 | 2.94 | 8/9           |       -1.37 |
|                        5 |               10 |   2018 | only when quoted cheaper | 67%               |       72 |         0.91 | -0.39 | 2.16 | 5/6           |       -1.37 |
|                        5 |               10 |   2021 | only when quoted cheaper | 56%               |       36 |         0.23 | -1.33 | 1.81 | 2/3           |       -1.37 |
|                        5 |               25 |   2015 | always futures           | 100%              |      108 |         1.26 | -0.01 | 2.54 | 7/9           |       -1.72 |
|                        5 |               25 |   2018 | always futures           | 100%              |       72 |         0.81 | -0.76 | 2.18 | 4/6           |       -1.72 |
|                        5 |               25 |   2021 | always futures           | 100%              |       36 |         0.08 | -1.62 | 1.71 | 2/3           |       -1.7  |
|                        5 |               25 |   2015 | only when quoted cheaper | 73%               |      108 |         1.43 |  0.2  | 2.67 | 7/9           |       -1.99 |
|                        5 |               25 |   2018 | only when quoted cheaper | 67%               |       72 |         0.56 | -0.83 | 1.89 | 4/6           |       -1.99 |
|                        5 |               25 |   2021 | only when quoted cheaper | 56%               |       36 |        -0.17 | -1.87 | 1.47 | 1/3           |       -1.99 |
|                        2 |               10 |   2015 | always futures           | 100%              |      108 |         1.62 |  0.35 | 2.9  | 7/9           |       -1.36 |
|                        2 |               10 |   2018 | always futures           | 100%              |       72 |         1.17 | -0.4  | 2.54 | 4/6           |       -1.36 |
|                        2 |               10 |   2021 | always futures           | 100%              |       36 |         0.44 | -1.26 | 2.08 | 2/3           |       -1.33 |
|                        2 |               10 |   2015 | only when quoted cheaper | 75%               |      108 |         1.96 |  0.75 | 3.18 | 8/9           |       -1.22 |
|                        2 |               10 |   2018 | only when quoted cheaper | 69%               |       72 |         1.07 | -0.32 | 2.39 | 5/6           |       -1.22 |
|                        2 |               10 |   2021 | only when quoted cheaper | 61%               |       36 |         0.26 | -1.42 | 1.93 | 2/3           |       -1.22 |
|                       15 |               10 |   2015 | always futures           | 100%              |      108 |         0.06 | -1.22 | 1.36 | 6/9           |       -2.92 |
|                       15 |               10 |   2018 | always futures           | 100%              |       72 |        -0.39 | -1.97 | 0.99 | 3/6           |       -2.92 |
|                       15 |               10 |   2021 | always futures           | 100%              |       36 |        -1.12 | -2.85 | 0.54 | 1/3           |       -2.9  |
|                       15 |               10 |   2015 | only when quoted cheaper | 46%               |      108 |         1.31 |  0.14 | 2.47 | 7/9           |       -1.5  |
|                       15 |               10 |   2018 | only when quoted cheaper | 39%               |       72 |         0.58 | -0.52 | 1.74 | 4/6           |       -1.5  |
|                       15 |               10 |   2021 | only when quoted cheaper | 33%               |       36 |        -0.15 | -1.93 | 1.61 | 1/3           |       -1.5  |

Clear over the whole period, weak in recent years: from 2021 the gain cannot be told apart from zero.
