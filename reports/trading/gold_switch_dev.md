# Gold fund: hold metal or futures? The daily rule

*Model estimate for internal research. Not investment advice.* Development data only (2015 to 2023). Built by `esw study gold-switch`. Percent a year on the money that may switch, compared with simply holding metal, after trading costs.

## 1. In short

- **The rule:** every day, compare the future with metal over the last 10 days, T-bill interest included. If the future is cheaper by more than 36 bps (the cost of going in and out), change to the future. Go back to metal when it is no longer cheaper. Spread each change over five days.
- **Result:** 2.2% a year from 2015 (1.3 to 3.2), 1.9% from 2018 (0.9 to 2.8), 1.5% from 2021 (0.4 to 2.7). The old rule had 0.2% from 2021.
- **Careful figure:** the middle of all 90 settings gives 1.8% from 2015 and 0.9% from 2021. With settings chosen on earlier years only: 1.7% (2017 to 2023) and 1.0% (2021 to 2023). Plan with these, not with the main case.
- **In rupees:** a fund of Rs 1,000 crore may switch half. 0.9% a year is about Rs 5 crore a year; the main case would be Rs 8 crore.
- **Weak spot:** trading costs. With both costs at the high case little is left in recent years (section 3).

## 2. Why the recent years were weak

|   year |   rule |   always futures |   T-bill yield |   future cheaper by, average bps |   time in futures |
|-------:|-------:|-----------------:|---------------:|---------------------------------:|------------------:|
|   2015 |    1.7 |              1.2 |            7.7 |                             64.2 |               0.9 |
|   2016 |    3.8 |              1.9 |            6.7 |                             47.1 |               0.7 |
|   2017 |    2.9 |              2.9 |            6.1 |                             80.2 |               1.0 |
|   2018 |    2.4 |              2.8 |            6.6 |                             49.3 |               0.9 |
|   2019 |    2.4 |             -0.8 |            5.8 |                             29.9 |               0.7 |
|   2020 |    2.0 |              1.8 |            3.8 |                             52.8 |               0.9 |
|   2021 |   -0.1 |             -1.9 |            3.4 |                             10.7 |               0.4 |
|   2022 |    2.4 |              1.1 |            5.1 |                             36.5 |               0.7 |
|   2023 |    2.3 |              0.5 |            6.8 |                             56.2 |               0.9 |

- The future pays when its extra price over metal is less than T-bill interest. In 2021 T-bills paid only about 3.4%, so there was little to earn, while changing contracts six times a year still cost about 1% a year.
- The old rule looked at the gap between two futures months, and only at a contract change. The new one compares the future with metal itself, every day, and leaves when the advantage is gone.
- The old signal used the evening price of the future against the afternoon price of metal. Using the middle of the day's range cuts that noise by more than half.

## 3. Can it be broken?

| case                                              |   from 2015 | range 2015   |   from 2018 | range 2018   |   from 2021 | range 2021   | years ahead   |   worst 12 months | time in futures   |   changes a year |
|:--------------------------------------------------|------------:|:-------------|------------:|:-------------|------------:|:-------------|:--------------|------------------:|:------------------|-----------------:|
| always futures                                    |         1.1 | -0.2 to 2.4  |         0.6 | -1.0 to 2.0  |        -0.1 | -1.8 to 1.6  | 7/9           |              -2.1 | 100%              |              0.0 |
| main case                                         |         2.2 | 1.3 to 3.2   |         1.9 | 0.9 to 2.8   |         1.5 | 0.4 to 2.7   | 8/9           |              -0.1 | 79%               |              3.2 |
| cheaper trading: 3 bps a futures leg, 5 bps metal |         2.3 | 1.3 to 3.4   |         1.8 | 0.6 to 3.0   |         1.2 | -0.7 to 2.7  | 8/9           |              -1.9 | 83%               |              3.6 |
| dearer trading: 10 bps a futures leg              |         1.6 | 0.7 to 2.6   |         1.3 | 0.3 to 2.2   |         1.0 | -0.2 to 2.1  | 8/9           |              -0.8 | 78%               |              3.1 |
| dearer trading: 25 bps metal                      |         1.6 | 0.6 to 2.7   |         1.3 | 0.2 to 2.3   |         0.8 | -0.6 to 2.0  | 8/9           |              -1.5 | 75%               |              3.0 |
| both dearer: 10 and 25 bps                        |         0.9 | -0.1 to 2.0  |         0.7 | -0.3 to 1.6  |         0.4 | -0.7 to 1.4  | 8/9           |              -1.3 | 68%               |              2.6 |
| cash earns 0.5% a year less                       |         1.8 | 0.9 to 2.8   |         1.5 | 0.6 to 2.5   |         1.2 | 0.1 to 2.3   | 8/9           |              -0.3 | 79%               |              3.2 |
| T-bills accepted as margin                        |         2.5 | 1.5 to 3.5   |         2.1 | 1.1 to 3.1   |         1.8 | 0.6 to 3.0   | 9/9           |              -0.0 | 79%               |              3.2 |
| custody of 7 bps a year saved                     |         2.2 | 1.3 to 3.2   |         2.0 | 1.0 to 2.9   |         1.6 | 0.4 to 2.7   | 8/9           |              -0.1 | 79%               |              3.2 |
| 15% margin that earns nothing                     |         1.8 | 0.8 to 2.7   |         1.5 | 0.6 to 2.5   |         1.2 | 0.1 to 2.4   | 8/9           |              -0.2 | 79%               |              3.2 |
| everything three days later                       |         2.1 | 1.0 to 3.2   |         1.7 | 0.4 to 2.9   |         2.1 | 1.1 to 3.1   | 8/9           |              -1.5 | 81%               |              3.2 |
| all on one day                                    |         2.1 | 1.1 to 3.3   |         1.6 | 0.4 to 2.8   |         0.4 | -0.9 to 1.7  | 7/9           |              -0.9 | 78%               |              3.1 |
| future at the middle of the day's range           |         2.3 | 1.4 to 3.2   |         2.0 | 1.1 to 2.9   |         1.4 | 0.3 to 2.6   | 8/9           |              -0.5 | 79%               |              3.2 |
| without the lockdown (20 Mar to 15 Jul 2020)      |         2.1 | 1.2 to 3.1   |         1.8 | 0.9 to 2.8   |         1.5 | 0.4 to 2.7   | 8/9           |              -0.1 | 79%               |              3.2 |

`range`: 95% range. The costs are assumptions: no official spread for MCX gold was found (`gold_switch_costs_evidence.md`). Middle case 5 bps a futures leg and 10 bps for each purchase or sale of metal.

All settings, percent a year:

|   share of settings below |   from 2015 |   from 2018 |   from 2021 |
|--------------------------:|------------:|------------:|------------:|
|                      0.10 |        1.54 |        1.13 |        0.66 |
|                      0.50 |        1.77 |        1.41 |        0.92 |
|                      0.90 |        2.05 |        1.80 |        1.28 |

## 4. For someone who holds a gold ETF

| holder of   | version        |   from 2015 | range 2015   |   from 2018 | range 2018   |   from 2021 | range 2021   | years ahead   |   worst 12 months | time in futures   |   changes a year |
|:------------|:---------------|------------:|:-------------|------------:|:-------------|------------:|:-------------|:--------------|------------------:|:------------------|-----------------:|
| GOLDBEES    | rule           |         2.6 | 1.1 to 4.0   |         2.3 | 0.3 to 3.8   |         2.2 | 0.9 to 3.4   | 8/9           |              -2.4 | 77%               |              3.2 |
| GOLDBEES    | always futures |         2.0 | 0.4 to 3.5   |         1.5 | -0.3 to 3.3  |         0.9 | -0.9 to 2.5  | 8/9           |              -3.5 | 100%              |              0.0 |
| SBIGOLD     | rule           |         3.3 | 1.6 to 5.0   |         2.8 | 0.8 to 4.9   |         2.3 | 1.0 to 3.5   | 9/9           |              -3.0 | 77%               |              3.2 |
| SBIGOLD     | always futures |         1.9 | -0.3 to 3.9  |         1.3 | -1.5 to 4.0  |         0.7 | -1.1 to 2.5  | 7/9           |              -8.5 | 100%              |              0.0 |
| HDFCGOLD    | rule           |         3.0 | 1.7 to 4.2   |         2.6 | 1.4 to 3.9   |         2.0 | 0.7 to 3.2   | 8/9           |              -0.2 | 77%               |              3.2 |
| HDFCGOLD    | always futures |         2.0 | 0.4 to 3.6   |         1.4 | -0.4 to 3.3  |         0.7 | -1.0 to 2.4  | 8/9           |              -3.8 | 100%              |              0.0 |

Here the fund's yearly fee is saved as well while in futures. Before tax: a person in the 30% bracket loses most of it (`futures_route_rules_tax_margin.md`).

## 5. The signal, contract by contract

`Rs lakh` per Rs 100 crore, until the next change. 41 of 53 contracts said futures at the change; they saved Rs 46 lakh each on average, 68% of them ended ahead.

**What to expect:** about 49% of the quoted gap was kept. So "cheaper by 100 bps" on Rs 100 crore means an expected saving of about Rs 49 lakh until the next contract change, with wide swings.

| contract change   | contract   |   future cheaper by (bps) | signal   | days in futures   |   rule: Rs lakh per 100 crore |   always futures: Rs lakh |
|:------------------|:-----------|--------------------------:|:---------|:------------------|------------------------------:|--------------------------:|
| 2015-01-29        | 2015-04    |                       121 | futures  | 100%              |                           186 |                       186 |
| 2015-03-25        | 2015-06    |                       123 | futures  | 100%              |                           -23 |                       -23 |
| 2015-05-29        | 2015-08    |                        73 | futures  | 100%              |                             4 |                         4 |
| 2015-07-29        | 2015-10    |                        98 | futures  | 98%               |                            83 |                       117 |
| 2015-09-24        | 2015-12    |                        43 | futures  | 49%               |                           -47 |                      -125 |
| 2015-11-27        | 2016-02    |                       111 | futures  | 100%              |                            74 |                        74 |
| 2016-01-29        | 2016-04    |                       129 | futures  | 41%               |                           111 |                       132 |
| 2016-03-29        | 2016-06    |                       -53 | metal    | 72%               |                            17 |                       -89 |
| 2016-05-27        | 2016-08    |                        40 | futures  | 24%               |                           146 |                       142 |
| 2016-07-29        | 2016-10    |                       -25 | metal    | 55%               |                            23 |                       -73 |
| 2016-09-28        | 2016-12    |                       115 | futures  | 100%              |                           -16 |                       -16 |
| 2016-11-28        | 2017-02    |                       282 | futures  | 100%              |                            73 |                        73 |
| 2017-01-27        | 2017-04    |                       294 | futures  | 100%              |                           228 |                       228 |
| 2017-03-28        | 2017-06    |                        90 | futures  | 100%              |                            64 |                        64 |
| 2017-05-29        | 2017-08    |                        63 | futures  | 100%              |                            23 |                        23 |
| 2017-07-28        | 2017-10    |                        37 | futures  | 100%              |                           -26 |                       -26 |
| 2017-09-27        | 2017-12    |                        87 | futures  | 100%              |                            -1 |                        -1 |
| 2017-11-28        | 2018-02    |                        77 | futures  | 100%              |                            32 |                        32 |
| 2018-01-29        | 2018-04    |                       221 | futures  | 100%              |                           129 |                       129 |
| 2018-03-27        | 2018-06    |                        47 | futures  | 98%               |                            33 |                        41 |
| 2018-05-29        | 2018-08    |                        12 | futures  | 38%               |                           -47 |                       -12 |
| 2018-07-27        | 2018-10    |                        63 | futures  | 100%              |                            46 |                        43 |
| 2018-09-27        | 2018-12    |                        49 | futures  | 100%              |                           -59 |                       -59 |
| 2018-11-28        | 2019-02    |                        85 | futures  | 100%              |                            58 |                        58 |
| 2019-01-29        | 2019-04    |                       144 | futures  | 100%              |                            71 |                        71 |
| 2019-03-29        | 2019-06    |                        57 | futures  | 100%              |                            -4 |                        -4 |
| 2019-05-28        | 2019-08    |                        86 | futures  | 55%               |                            83 |                        48 |
| 2019-07-29        | 2019-10    |                       -87 | metal    | 0%                |                             0 |                      -142 |
| 2019-09-26        | 2019-12    |                      -125 | metal    | 71%               |                            71 |                       -66 |
| 2019-11-28        | 2020-02    |                       110 | futures  | 100%              |                           110 |                       110 |
| 2020-01-30        | 2020-04    |                        59 | futures  | 80%               |                           -14 |                       -96 |
| 2020-03-26        | 2020-06    |                       202 | futures  | 88%               |                            -1 |                        22 |
| 2020-05-29        | 2020-08    |                       nan | metal    | 79%               |                            10 |                        40 |
| 2020-07-29        | 2020-10    |                        48 | futures  | 100%              |                            53 |                        53 |
| 2020-09-25        | 2020-12    |                        53 | futures  | 100%              |                           -99 |                       -99 |
| 2020-11-26        | 2021-02    |                       104 | futures  | 70%               |                           113 |                       122 |
| 2021-01-29        | 2021-04    |                        37 | futures  | 85%               |                            37 |                        11 |
| 2021-03-25        | 2021-06    |                       -49 | metal    | 0%                |                             0 |                       -85 |
| 2021-05-28        | 2021-08    |                       -49 | metal    | 0%                |                            -1 |                       -54 |
| 2021-07-29        | 2021-10    |                        27 | metal    | 93%               |                            64 |                        28 |
| 2021-09-28        | 2021-12    |                        43 | futures  | 39%               |                           -60 |                       -62 |
| 2021-11-26        | 2022-02    |                        16 | metal    | 34%               |                           -41 |                        -8 |
| 2022-01-28        | 2022-04    |                        75 | futures  | 64%               |                           138 |                        80 |
| 2022-03-29        | 2022-06    |                       -47 | metal    | 52%               |                            22 |                       -67 |
| 2022-05-27        | 2022-08    |                        89 | futures  | 100%              |                            64 |                        64 |
| 2022-07-29        | 2022-10    |                        71 | futures  | 100%              |                            43 |                        43 |
| 2022-09-27        | 2022-12    |                        81 | futures  | 86%               |                            26 |                        12 |
| 2022-11-28        | 2023-02    |                        20 | metal    | 19%               |                            10 |                       -27 |
| 2023-01-27        | 2023-04    |                        74 | futures  | 93%               |                            33 |                        47 |
| 2023-03-27        | 2023-06    |                         1 | metal    | 77%               |                            -4 |                       -97 |
| 2023-05-29        | 2023-08    |                       128 | futures  | 100%              |                           130 |                       130 |
| 2023-07-28        | 2023-10    |                        62 | futures  | 100%              |                           -47 |                       -47 |
| 2023-09-27        | 2023-12    |                        55 | futures  | 99%               |                           125 |                        97 |

## 6. Silver

The same rule for silver gave -0.1% a year from 2018 (-1.5 to 1.6). A silver ETF may hold only 10% in futures, so this is a side note.

## 7. Limits

- The metal price is MCX's polled spot price. Whether a fund can really sell or buy bars within 10 bps of it has to be asked from a dealer.
- The rule was designed after looking at these years. Only later years can confirm it.
- SEBI allows a gold ETF up to 50% in gold futures; using them as a steady policy needs Mirae's compliance.
