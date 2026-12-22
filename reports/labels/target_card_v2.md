# Target card v2 (P14)

*Model estimate for internal research. Not investment advice.* Built by `esw build targets` and `esw report targets`. Results are for the development periods (US to 2019, India to 2023). For the held-out years only the number of usable rows is shown.

## 1. What we try to predict

| Target | Plain meaning |
|---|---|
| `rev_h` | The premium is unusual today. Does at least half of it close within 1, 3 or 5 trading days? |
| `rev_full_h` | Does it return to its normal range? |
| `dprem_h` | By how many basis points does the premium change? |
| `rev_adj_h` | As `rev_h`, for the premium without the clock effect (P13 fair NAV) |
| `lp_rev_h`, `dlp_h` | The same for Indian gold and silver against import cost |
| `bas_rev_h`, `dmispr_h` | The same for the future against its fair value; never across a contract change |
| `y_h`, `y_comp_h` | Does a lasting breakdown between price and NAV start? With and without creation stops |
| `trade_outcomes` | What each contra trade earned, before and after costs, in traded prices |

"Unusual" (elevated): at least 2 units from normal, outside the usual range of the last year, and at least 30 bps (§4.17.1).

## 2. Is there enough data?

| gate                                           |   value |   needed | passed   | note                   |
|:-----------------------------------------------|--------:|---------:|:---------|:-----------------------|
| Elevated premium rows, core funds, US          |    2232 |     1000 | yes      |                        |
| Distinct fund-months, US                       |    1035 |      100 | yes      |                        |
| Elevated premium rows, core funds, India       |    2856 |     1000 | yes      |                        |
| Distinct fund-months, India                    |     717 |      100 | yes      |                        |
| Elevated mispricing rows, mcx_gold             |     102 |      200 | **no**   |                        |
| Elevated mispricing rows, mcx_silver           |     131 |      200 | **no**   |                        |
| Elevated mispricing rows, comex_gold           |     181 |      200 | **no**   |                        |
| Elevated mispricing rows, comex_silver         |     149 |      200 | **no**   |                        |
| Elevated mispricing rows, nymex_natgas         |     130 |      200 | **no**   |                        |
| Elevated mispricing rows, nymex_wti            |     158 |      200 | **no**   |                        |
| Breakdown rows with an onset within 5 days, US |     288 |       40 | yes      | P09 gate counts onsets |
| Separate trades, T-CARRY, IN                   |     146 |       50 | yes      |                        |
| Separate trades, T-CHEAP, IN                   |     231 |       50 | yes      |                        |
| Separate trades, T-PEER, IN                    |    5398 |       50 | yes      |                        |
| Separate trades, T-RICH, IN                    |     326 |       50 | yes      |                        |
| Separate trades, T-CHEAP, US                   |     970 |       50 | yes      |                        |
| Separate trades, T-RICH, US                    |    1007 |       50 | yes      |                        |
| Separate trades, T-BUYER, IN                   |     355 |       50 | yes      |                        |
| Separate trades, T-BUYER, US                   |     554 |       50 | yes      |                        |

## 3. How often does an unusual premium close by half?

| split      | group                      |   usable rows (5 days) | within 1 day   | within 3 days   | within 5 days   |
|:-----------|:---------------------------|-----------------------:|:---------------|:----------------|:----------------|
| IN_dev     | Indian debt                |                    396 | 39.6%          | 72.2%           | 84.8%           |
| IN_dev     | Indian foreign-share funds |                    453 | 28.3%          | 48.5%           | 57.8%           |
| IN_dev     | Indian gold                |                   2744 | 22.0%          | 42.7%           | 54.1%           |
| IN_dev     | Indian shares (control)    |                    497 | 65.6%          | 88.9%           | 96.0%           |
| IN_dev     | Indian silver              |                    112 | 15.0%          | 34.8%           | 48.2%           |
| IN_lockbox | Indian debt                |                    577 | held out       | held out        | held out        |
| IN_lockbox | Indian foreign-share funds |                    313 | held out       | held out        | held out        |
| IN_lockbox | Indian gold                |                    673 | held out       | held out        | held out        |
| IN_lockbox | Indian shares (control)    |                    186 | held out       | held out        | held out        |
| IN_lockbox | Indian silver              |                    489 | held out       | held out        | held out        |
| US_dev     | US bonds                   |                   1165 | 49.2%          | 78.5%           | 88.2%           |
| US_dev     | US futures funds           |                   1534 | 80.5%          | 96.9%           | 98.0%           |
| US_dev     | US gold and silver         |                    698 | 85.7%          | 99.0%           | 100.0%          |
| US_dev     | US shares (control)        |                    240 | 82.9%          | 99.2%           | 100.0%          |
| US_dev     | US-listed foreign shares   |                   1648 | 79.1%          | 98.2%           | 99.7%           |
| US_lockbox | US bonds                   |                    555 | held out       | held out        | held out        |
| US_lockbox | US futures funds           |                   1524 | held out       | held out        | held out        |
| US_lockbox | US gold and silver         |                    450 | held out       | held out        | held out        |
| US_lockbox | US shares (control)        |                     27 | held out       | held out        | held out        |
| US_lockbox | US-listed foreign shares   |                    788 | held out       | held out        | held out        |

Without the clock effect, where it can be measured:

| split      | group              |   usable rows (5 days) | within 1 day   | within 3 days   | within 5 days   |
|:-----------|:-------------------|-----------------------:|:---------------|:----------------|:----------------|
| IN_dev     | Indian gold        |                   2469 | 20.9%          | 41.4%           | 53.8%           |
| IN_dev     | Indian silver      |                    104 | 18.1%          | 42.9%           | 54.8%           |
| IN_lockbox | Indian gold        |                    604 | held out       | held out        | held out        |
| IN_lockbox | Indian silver      |                    435 | held out       | held out        | held out        |
| US_dev     | US gold and silver |                    564 | 82.1%          | 96.1%           | 97.9%           |
| US_lockbox | US gold and silver |                    486 | held out       | held out        | held out        |

How far the gap closed in 5 days (bps; negative = it widened):

| group              |   elevated_days |   typical_gap_bps |   closed_10pct |   closed_median |   closed_90pct |
|:-------------------|----------------:|------------------:|---------------:|----------------:|---------------:|
| Indian gold        |            2830 |            263.96 |        -138.35 |           76.73 |         296.4  |
| Indian silver      |             113 |            267.77 |         -85.93 |           79.2  |         280.92 |
| US futures funds   |            1534 |             86.69 |          25.98 |           84.89 |         228.94 |
| US gold and silver |             698 |            175.11 |          48.31 |          164.13 |         494.29 |

The two measures of 'unusual' (distance from normal, and the range of the last year) pointed in opposite directions on 0 of these days.

## 4. Indian premium over import cost, and futures mispricing

| split      | group   |   usable rows (5 days) | within 1 day   | within 3 days   | within 5 days   |
|:-----------|:--------|-----------------------:|:---------------|:----------------|:----------------|
| IN_dev     | gold    |                    289 | 6.9%           | 29.1%           | 48.4%           |
| IN_dev     | silver  |                    287 | 3.1%           | 16.7%           | 32.8%           |
| IN_lockbox | gold    |                     47 | held out       | held out        | held out        |
| IN_lockbox | silver  |                     58 | held out       | held out        | held out        |

| split      | group        |   usable rows (5 days) | within 1 day   | within 3 days   | within 5 days   |
|:-----------|:-------------|-----------------------:|:---------------|:----------------|:----------------|
| IN_dev     | mcx_gold     |                    102 | 59.4%          | 93.0%           | 98.0%           |
| IN_dev     | mcx_silver   |                    131 | 82.8%          | 96.1%           | 99.2%           |
| IN_lockbox | mcx_gold     |                     43 | held out       | held out        | held out        |
| IN_lockbox | mcx_silver   |                     55 | held out       | held out        | held out        |
| US_dev     | comex_gold   |                    181 | 86.8%          | 99.4%           | 100.0%          |
| US_dev     | comex_silver |                    149 | 87.5%          | 99.3%           | 100.0%          |
| US_dev     | nymex_natgas |                    130 | 40.0%          | 77.3%           | 90.0%           |
| US_dev     | nymex_wti    |                    158 | 30.1%          | 72.3%           | 81.0%           |
| US_lockbox | comex_gold   |                     86 | held out       | held out        | held out        |
| US_lockbox | comex_silver |                     94 | held out       | held out        | held out        |
| US_lockbox | nymex_natgas |                     68 | held out       | held out        | held out        |
| US_lockbox | nymex_wti    |                     84 | held out       | held out        | held out        |

Most unusual days in the futures mispricing are clock noise: spot and future are priced hours apart, so the gap is gone the next day. High rates here do not mean money.

Lasting episodes (counts):

| layer   | instrument_id    | split      |   episodes |
|:--------|:-----------------|:-----------|-----------:|
| BASIS   | BAS:comex_silver | US_dev     |          1 |
| BASIS   | BAS:comex_silver | US_lockbox |          4 |
| BASIS   | BAS:mcx_gold     | IN_dev     |          2 |
| BASIS   | BAS:mcx_gold     | IN_lockbox |          1 |
| BASIS   | BAS:mcx_silver   | IN_dev     |          3 |
| BASIS   | BAS:mcx_silver   | IN_lockbox |          3 |
| BASIS   | BAS:nymex_natgas | US_dev     |         24 |
| BASIS   | BAS:nymex_natgas | US_lockbox |         13 |
| BASIS   | BAS:nymex_wti    | US_dev     |         15 |
| BASIS   | BAS:nymex_wti    | US_lockbox |          3 |
| LAYER1  | L1:gold          | IN_dev     |         15 |
| LAYER1  | L1:gold          | IN_lockbox |          2 |
| LAYER1  | L1:silver        | IN_dev     |         31 |
| LAYER1  | L1:silver        | IN_lockbox |         14 |

## 5. Lasting breakdowns

| split      | group                      |   usable rows (5 days) | within 1 day   | within 3 days   | within 5 days   |
|:-----------|:---------------------------|-----------------------:|:---------------|:----------------|:----------------|
| IN_dev     | Indian debt                |                   5927 | 0.2%           | 0.8%            | 1.2%            |
| IN_dev     | Indian foreign-share funds |                   5463 | 0.4%           | 1.2%            | 2.0%            |
| IN_dev     | Indian gold                |                  33024 | 0.4%           | 1.4%            | 2.3%            |
| IN_dev     | Indian shares (control)    |                  16043 | 0.0%           | 0.1%            | 0.2%            |
| IN_dev     | Indian silver              |                   1645 | 0.2%           | 0.7%            | 1.2%            |
| IN_lockbox | Indian debt                |                   6989 | held out       | held out        | held out        |
| IN_lockbox | Indian foreign-share funds |                   2372 | held out       | held out        | held out        |
| IN_lockbox | Indian gold                |                  11662 | held out       | held out        | held out        |
| IN_lockbox | Indian shares (control)    |                   3954 | held out       | held out        | held out        |
| IN_lockbox | Indian silver              |                   7944 | held out       | held out        | held out        |
| US_dev     | US bonds                   |                  23860 | 0.1%           | 0.3%            | 0.5%            |
| US_dev     | US futures funds           |                  30902 | 0.0%           | 0.1%            | 0.1%            |
| US_dev     | US gold and silver         |                  10819 | 0.0%           | 0.1%            | 0.2%            |
| US_dev     | US shares (control)        |                  16327 | 0.0%           | 0.0%            | 0.0%            |
| US_dev     | US-listed foreign shares   |                  28775 | 0.1%           | 0.2%            | 0.3%            |
| US_lockbox | US bonds                   |                  13672 | held out       | held out        | held out        |
| US_lockbox | US futures funds           |                  25664 | held out       | held out        | held out        |
| US_lockbox | US gold and silver         |                   6859 | held out       | held out        | held out        |
| US_lockbox | US shares (control)        |                   8595 | held out       | held out        | held out        |
| US_lockbox | US-listed foreign shares   |                  15322 | held out       | held out        | held out        |

With creation, subscription and trading stops counted as well:

| split      | group                      |   usable rows (5 days) | within 1 day   | within 3 days   | within 5 days   |
|:-----------|:---------------------------|-----------------------:|:---------------|:----------------|:----------------|
| IN_dev     | Indian debt                |                   5927 | 0.2%           | 0.8%            | 1.2%            |
| IN_dev     | Indian foreign-share funds |                   5467 | 0.4%           | 1.4%            | 2.3%            |
| IN_dev     | Indian gold                |                  33024 | 0.4%           | 1.4%            | 2.3%            |
| IN_dev     | Indian shares (control)    |                  16043 | 0.0%           | 0.1%            | 0.2%            |
| IN_dev     | Indian silver              |                   1645 | 0.2%           | 0.7%            | 1.2%            |
| IN_lockbox | Indian debt                |                   6989 | held out       | held out        | held out        |
| IN_lockbox | Indian foreign-share funds |                   2382 | held out       | held out        | held out        |
| IN_lockbox | Indian gold                |                  11662 | held out       | held out        | held out        |
| IN_lockbox | Indian shares (control)    |                   3954 | held out       | held out        | held out        |
| IN_lockbox | Indian silver              |                   7947 | held out       | held out        | held out        |
| US_dev     | US bonds                   |                  23860 | 0.1%           | 0.3%            | 0.5%            |
| US_dev     | US futures funds           |                  30902 | 0.0%           | 0.1%            | 0.1%            |
| US_dev     | US gold and silver         |                  10819 | 0.0%           | 0.1%            | 0.2%            |
| US_dev     | US shares (control)        |                  16327 | 0.0%           | 0.0%            | 0.0%            |
| US_dev     | US-listed foreign shares   |                  28775 | 0.1%           | 0.2%            | 0.3%            |
| US_lockbox | US bonds                   |                  13672 | held out       | held out        | held out        |
| US_lockbox | US futures funds           |                  25664 | held out       | held out        | held out        |
| US_lockbox | US gold and silver         |                   6859 | held out       | held out        | held out        |
| US_lockbox | US shares (control)        |                   8595 | held out       | held out        | held out        |
| US_lockbox | US-listed foreign shares   |                  15322 | held out       | held out        | held out        |

## 6. What the trades earned (development period, descriptive, not a backtest)

Basis points per trade. Signal on day t, entry at the next close, exit one close after half the gap has closed or after 20 days. One trade at a time per fund, funds trading at least Rs 10 lakh ($1 million) a day, gaps of at least 200 bps in India (US and T-CARRY: every unusual gap). `low` and `high`: 95% range. All cases: `trade_outcomes_dev.csv`.

| group              | trade   | order       |   days_held_max |   gap_at_least_bps |   trades |   before_costs |   costs |   after_costs |    low |   high |   won |
|:-------------------|:--------|:------------|----------------:|-------------------:|---------:|---------------:|--------:|--------------:|-------:|-------:|------:|
| Indian gold        | T-BUYER | any         |              20 |                200 |      112 |          101.2 |     0   |         101.2 |   26.3 |  170.5 |   0.7 |
| Indian gold        | T-CARRY | central_10L |              20 |                  0 |      116 |            2.3 |    54.9 |         -52.6 |  -74.9 |  -31.2 |   0.3 |
| Indian gold        | T-CARRY | small_1L    |              20 |                  0 |      116 |            2.3 |    44.4 |         -42.1 |  -64.5 |  -20.9 |   0.3 |
| Indian gold        | T-CHEAP | central_10L |              20 |                200 |       70 |          157   |   168.7 |         -11.7 |  -62.4 |   27.9 |   0.5 |
| Indian gold        | T-CHEAP | small_1L    |              20 |                200 |       70 |          157   |   104.5 |          52.5 |    1.2 |   92.8 |   0.6 |
| Indian gold        | T-PEER  | central_10L |              20 |                200 |      485 |           64.8 |   226.4 |        -161.6 | -194.7 | -128.5 |   0.2 |
| Indian gold        | T-PEER  | small_1L    |              20 |                200 |      485 |           64.8 |   101.7 |         -36.9 |  -60.5 |  -13.8 |   0.3 |
| Indian gold        | T-RICH  | central_10L |              20 |                200 |       91 |          100.4 |   126.4 |         -26.1 |  -70.7 |   18.8 |   0.4 |
| Indian gold        | T-RICH  | small_1L    |              20 |                200 |       91 |          100.4 |    69.1 |          31.3 |  -13.2 |   71.9 |   0.5 |
| Indian silver      | T-CARRY | central_10L |              20 |                  0 |       30 |           44.9 |    75.3 |         -30.4 |  -69.8 |   17.9 |   0.4 |
| Indian silver      | T-CARRY | small_1L    |              20 |                  0 |       30 |           44.9 |    50   |          -5.1 |  -43.4 |   38.9 |   0.4 |
| Indian silver      | T-PEER  | central_10L |              20 |                200 |       45 |           17.8 |   198.9 |        -181.1 | -210.4 | -157.2 |   0   |
| Indian silver      | T-PEER  | small_1L    |              20 |                200 |       45 |           17.8 |    96   |         -78.1 | -100.4 |  -58.7 |   0.1 |
| US futures funds   | T-BUYER | any         |              20 |                  0 |      242 |            4.3 |     0   |           4.3 |  -13.5 |   25.3 |   0.5 |
| US futures funds   | T-CHEAP | floor       |              20 |                  0 |      460 |          -11.1 |     8.6 |         -19.6 |  -28.9 |  -11.1 |   0.4 |
| US futures funds   | T-RICH  | floor       |              20 |                  0 |      455 |           -0.6 |     8.5 |          -9.1 |  -21.7 |    3.2 |   0.4 |
| US gold and silver | T-BUYER | any         |              20 |                  0 |      186 |           -8.1 |     0   |          -8.1 |  -44   |   24.5 |   0.5 |
| US gold and silver | T-CHEAP | floor       |              20 |                  0 |      297 |          -10   |     8.8 |         -18.8 |  -36.8 |    0.9 |   0.5 |
| US gold and silver | T-RICH  | floor       |              20 |                  0 |      333 |          -18.9 |     8.5 |         -27.4 |  -61.2 |    4   |   0.4 |

Order sizes: `small_1L` Rs 1 lakh, `central_10L` Rs 10 lakh, `floor` lowest plausible US cost, `any` no cost applies (the buyer only chooses the day).

## 7. The cheapest way to own the metal (T-CARRY for owners)

Percent a year, after costs, before tax. Gold from 2015; silver metal from 2015, SILVERBEES from 2022.

| strategy                                               | from       |   years |   mean_pct |   lo |   hi | years_positive   |   worst_12m_pct |
|:-------------------------------------------------------|:-----------|--------:|-----------:|-----:|-----:|:-----------------|----------------:|
| Gold: future and T-bills instead of GOLDBEES           | 2015-01-01 |     9   |        2.1 | -1.2 |  5.4 | 8/9              |            -7.4 |
| Gold: the better route at each roll, against GOLDBEES  | 2015-01-01 |     9   |        2.4 |  0.2 |  4.8 | 8/9              |            -0.6 |
| Gold: future and T-bills instead of HDFCGOLD           | 2015-01-01 |     9   |        2.2 | -0.8 |  5.1 | 8/9              |            -6.7 |
| Gold: the better route at each roll, against HDFCGOLD  | 2015-01-01 |     9   |        1.8 | -0.3 |  3.9 | 7/9              |            -5   |
| Gold: future and T-bills instead of SBIGOLD            | 2015-01-01 |     9   |        2   | -0.6 |  4.7 | 8/9              |            -7.1 |
| Gold: the better route at each roll, against SBIGOLD   | 2015-01-01 |     9   |        2.2 |  0.3 |  4.1 | 7/9              |            -2   |
| Gold: future and T-bills instead of GOLD1              | 2015-01-01 |     9   |        1.9 | -1.7 |  5.4 | 7/9              |            -6.7 |
| Gold: the better route at each roll, against GOLD1     | 2015-01-01 |     9   |        2.4 | -0.6 |  5.4 | 8/9              |            -0.9 |
| Silver: own metal, sell the future, above T-bills      | 2015-05-06 |     8.6 |        1.1 | -2.9 |  4.8 | 8/9              |            -4.1 |
| Silver: own SILVERBEES, sell the future, above T-bills | 2022-02-08 |     1.9 |        0.1 | -7.3 |  8.5 | 1/2              |            -2.5 |

`mean_pct`: average yearly gain. `lo`, `hi`: 95% range. `years_positive`: calendar years ahead. The rule has no fitted number: at each contract change it compares yesterday's futures slope with yesterday's T-bill yield.

**Reading.** The future with the cash in T-bills was a cheaper way to own gold than the ETF in most years, because the futures curve rises by less than the interest rate and the ETF charges a yearly cost. It needs margin, daily cash settlement and a roll every two months, and tax is not included.

## 8. Limits

- Trades above Rs 10 lakh are not costed: no evidence exists for larger orders in thin funds (D-048).
- ETF legs trade at 15:30 and futures settle in the evening, so single trades contain a few hours of price moves. The error averages out.
- US trades are hedged with the fund's own basket (its NAV) and the lowest plausible cost, so the US figures are upper bounds.
- Silver ETFs have less than two development years.
