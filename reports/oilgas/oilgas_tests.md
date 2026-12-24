# P26: US oil and gas ETFs, spot against future

Internal. Made by `python -m esw.oilgas.report` from `data/derived/oilgas/`. Rules and marks: `config/oilgas_rule.md`, committed before 2020 to 2026 was opened. "Quoted price" is the near futures contract, the oil or gas price in the news. All figures are in % or in dollars on $100, not in rupees.

## 1. The answers

**"Oil rose 10%, why did USO rise only 4%?"** Because the fund holds futures and changes them every month. If the next contract is dearer, the quoted price jumps to it and the fund does not. The split below is exact between any two days.

**It also works the other way.** From 31 December 2025 to 16 November 2026 the quoted oil price rose 49% and USO 102%, because the next contract was cheaper at every change of contracts we have prices for.

**"How far will it fall behind next month?"** Today's distance between two contracts says it, without any model.
- **Gas (UNG), 2020 to March 2024, never looked at before:** average error 0.54 points; the best simple method 3.90. When it said 1% or more, the fund did fall behind in 31 of 31 months. Both marks **met**.
- **Oil (USO), 2020 to March 2024:** error 2.21 against 2.99. Mark (a) **not met**, as expected: USO held several months at once then. Since April 2024 it holds the near contract again: 0.35 against 1.43, mark (a) met, but then most of its change is already made on the day of the forecast (section 3).
- **Brent (BNO), from August 2023:** 0.30 against 0.86, mark (a) met.
- **"The price rose and I still lost":** in 20 of 412 fund-months the quoted price rose and the holder lost. In 20 of them the distance had said beforehand that the fund would fall behind by 0.5% or more (it said so in 205 fund-months altogether).

**"Can a pair earn it?" No.** Selling the near fund and buying the 12-month fund when the distance is 1% or more left +0.56% a month in oil (-0.52 to +1.60) and -0.18% in gas (-0.97 to +0.60) up to 2019. The range includes a loss for every rule tried. Since 2020 the oil pair was on in 3 months only, and its gain is the crash of spring 2020, one event.

**Why the distance is no free money:** it is seen by everybody. In oil the pair met a distance of 3.0% a month and got 1.1% of it before costs, in gas 3.1% and 0.3%. The rest was not there to earn: prices of near and far contracts move against each other, and the 12-month fund pays for changes of contracts too.

## 2. The exact split

$100 in the ETF:

| fund   | from        | to          | quoted price   | change of contracts   | interest   | fee   | rest   | price against value   | **the ETF**   |
|:-------|:------------|:------------|:---------------|:----------------------|:-----------|:------|:-------|:----------------------|:--------------|
| USO    | 08 Feb 2016 | 08 Mar 2016 | +22.9          | -8.8                  | +0.0       | -0.1  | -0.0   | -2.4                  | **+11.7**     |
| USO    | 02 Jan 2009 | 31 Dec 2009 | +71.3          | -60.7                 | +0.2       | -0.9  | +0.0   | +0.4                  | **+10.2**     |
| USO    | 31 Dec 2015 | 30 Dec 2016 | +45.0          | -38.4                 | +0.3       | -0.8  | +0.1   | +0.3                  | **+6.5**      |
| UNG    | 31 Dec 2019 | 31 Dec 2020 | +16.0          | -61.2                 | +0.2       | -0.7  | +0.2   | +0.2                  | **-45.4**     |
| UNG    | 15 Oct 2024 | 12 Nov 2024 | +16.4          | -19.5                 | +0.3       | -0.1  |        | +0.4                  | **-2.5**      |
| BNO    | 31 Dec 2015 | 30 Dec 2016 | +50.6          | -21.3                 | +0.4       | -1.2  |        | -0.4                  | **+28.1**     |
| USO    | 31 Dec 2025 | 16 Nov 2026 | +49.3          | +48.7                 | +6.7       | -1.5  |        | -0.7                  | **+102.5**    |

Every line adds up to the ETF's own closing price. "Interest" is what the fund earns on its cash. "Price against value" is the ETF's premium and the hour and a half between 2:30 PM (settlement) and 4:00 PM (close).

**How much stays unexplained** (only where prices of single contracts exist):

| fund   | full years with contract prices   | rest below 0.5%   | years above                              | middle of a day   |
|:-------|:----------------------------------|:------------------|:-----------------------------------------|:------------------|
| USO    | 11                                | 11                | none                                     | 0.013%            |
| UNG    | 15                                | 12                | 2015 (-0.6%), 2022 (-0.6%), 2023 (-0.8%) | 0.023%            |

Mark "below 0.5% in every full year": met for USO, not met for UNG.

### USO by year

| year   | quoted price   | change of contracts   | interest   | fee   | rest   | price against value   | $100 in USO became   | contracts from   |
|:-------|:---------------|:----------------------|:-----------|:------|:-------|:----------------------|:---------------------|:-----------------|
| 2009 * | +71.3          | -60.7                 | +0.2       | -0.9  | +0.0   | +0.4                  | 110.2                | prices           |
| 2010   | +15.1          | -14.9                 | +0.1       | -0.7  | -0.2   | -0.2                  | 99.3                 | prices           |
| 2011   | +8.2           | -9.8                  | +0.1       | -0.6  | -0.1   | +0.0                  | 97.7                 | prices           |
| 2012   | -7.1           | -4.5                  | +0.1       | -0.6  | -0.0   | -0.2                  | 87.6                 | prices           |
| 2013   | +7.2           | -1.0                  | +0.1       | -0.8  | -0.0   | +0.4                  | 105.8                | prices           |
| 2014   | -45.9          | +3.5                  | +0.0       | -0.4  | +0.0   | +0.4                  | 57.6                 | prices           |
| 2015   | -30.5          | -14.4                 | +0.0       | -0.4  | -0.0   | -0.7                  | 54.0                 | prices           |
| 2016   | +45.0          | -38.4                 | +0.3       | -0.8  | +0.1   | +0.3                  | 106.5                | prices           |
| 2017   | +12.5          | -9.3                  | +1.0       | -0.8  | -0.2   | -0.7                  | 102.5                | prices           |
| 2018   | -24.8          | +3.3                  | +1.6       | -0.6  | -0.1   | +1.0                  | 80.4                 | prices           |
| 2019   | +34.5          | -3.0                  | +2.8       | -1.1  | +0.0   | -0.7                  | 132.6                | prices           |
| 2020   | -20.5          | -47.0                 | +0.1       | -0.3  | +0.0   | -0.1                  | 32.2                 | both             |
| 2021   | +55.0          | +10.1                 | +0.1       | -1.3  |        | +0.8                  | 164.7                | NAV              |
| 2022   | +6.7           | +20.7                 | +2.6       | -0.8  |        | -0.3                  | 129.0                | NAV              |
| 2023   | -10.7          | +2.1                  | +4.9       | -0.7  |        | -0.5                  | 95.1                 | NAV              |
| 2024   | +0.1           | +8.0                  | +5.7       | -0.9  | -0.1   | +0.6                  | 113.4                | both             |
| 2025   | -19.9          | +8.5                  | +3.8       | -0.8  |        | -0.0                  | 91.5                 | NAV              |
| 2026 * | +49.3          | +48.7                 | +6.7       | -1.5  |        | -0.7                  | 202.5                | NAV              |

The columns are dollars on $100 put in at the start of the year, taken one after the other, not percent a year. So the same fee looks larger in a year in which the money grew and smaller in one in which most of it was lost.

### UNG by year

| year   | quoted price   | change of contracts   | interest   | fee   | rest   | price against value   | $100 in UNG became   | contracts from   |
|:-------|:---------------|:----------------------|:-----------|:------|:-------|:----------------------|:---------------------|:-----------------|
| 2009 * | -6.7           | -52.0                 | +0.1       | -0.5  | -0.1   | -0.1                  | 40.6                 | prices           |
| 2010   | -20.9          | -18.8                 | +0.1       | -0.5  | -0.2   | -0.2                  | 59.4                 | prices           |
| 2011   | -32.1          | -13.3                 | +0.0       | -0.5  | -0.1   | -0.0                  | 53.9                 | prices           |
| 2012   | +12.1          | -38.4                 | +0.1       | -0.8  | -0.1   | +0.2                  | 73.1                 | prices           |
| 2013   | +26.2          | -15.9                 | +0.1       | -1.2  | -0.1   | +0.4                  | 109.5                | prices           |
| 2014   | -31.7          | +3.6                  | +0.0       | -0.8  | -0.0   | +0.3                  | 71.4                 | prices           |
| 2015   | -19.1          | -20.4                 | +0.0       | -0.8  | -0.4   | -0.7                  | 58.7                 | prices           |
| 2016   | +59.3          | -51.4                 | +0.3       | -1.2  | -0.1   | +0.8                  | 107.7                | prices           |
| 2017   | -20.7          | -16.2                 | +0.6       | -0.8  | -0.1   | -0.3                  | 62.4                 | prices           |
| 2018   | -0.4           | +4.0                  | +2.1       | -1.4  | +0.1   | +1.5                  | 106.0                | prices           |
| 2019   | -25.5          | -5.6                  | +1.5       | -0.9  | +0.1   | -1.2                  | 68.2                 | prices           |
| 2020   | +16.0          | -61.2                 | +0.2       | -0.7  | +0.2   | +0.2                  | 54.6                 | prices           |
| 2021   | +46.9          | -10.7                 | +0.1       | -1.5  | -0.1   | +1.1                  | 135.8                | prices           |
| 2022   | +20.0          | -5.6                  | +2.4       | -1.2  | -0.7   | -1.9                  | 112.9                | prices           |
| 2023   | -43.8          | -21.6                 | +1.8       | -0.4  | -0.3   | +0.2                  | 36.0                 | prices           |
| 2024   | +44.5          | -64.8                 | +4.2       | -1.0  | -0.2   | +0.1                  | 82.9                 | both             |
| 2025   | +1.5           | -31.2                 | +3.0       | -0.9  |        | +0.5                  | 72.9                 | NAV              |
| 2026 * | -15.3          | -6.1                  | +2.7       | -0.8  |        | -0.3                  | 80.1                 | NAV              |

### BNO by year

| year   | quoted price   | change of contracts   | interest   | fee   | rest   | price against value   | $100 in BNO became   | contracts from   |
|:-------|:---------------|:----------------------|:-----------|:------|:-------|:----------------------|:---------------------|:-----------------|
| 2010 * | +28.5          | -3.5                  | +0.1       | -0.7  |        | -2.4                  | 122.0                | NAV              |
| 2011   | +13.3          | +5.9                  | +0.1       | -1.1  |        | +1.4                  | 119.5                | NAV              |
| 2012   | +3.5           | +7.5                  | +0.1       | -1.1  |        | +0.0                  | 110.0                | NAV              |
| 2013   | -0.3           | +8.2                  | +0.1       | -1.1  |        | +1.6                  | 108.5                | NAV              |
| 2014   | -48.3          | -0.2                  | +0.0       | -0.5  |        | -0.1                  | 51.0                 | NAV              |
| 2015   | -35.0          | -10.0                 | +0.0       | -0.5  |        | -0.7                  | 53.9                 | NAV              |
| 2016   | +50.6          | -21.3                 | +0.4       | -1.2  |        | -0.4                  | 128.1                | NAV              |
| 2017   | +18.7          | -2.9                  | +1.1       | -1.0  |        | -0.4                  | 115.4                | NAV              |
| 2018   | -19.2          | +1.8                  | +1.6       | -0.8  |        | +1.2                  | 84.7                 | NAV              |
| 2019   | +22.7          | +13.4                 | +2.9       | -1.2  |        | -1.7                  | 136.0                | NAV              |
| 2020   | -21.5          | -16.4                 | +0.2       | -0.6  |        | +0.0                  | 61.8                 | NAV              |
| 2021   | +50.2          | +13.1                 | +0.1       | -1.7  |        | +0.7                  | 162.3                | NAV              |
| 2022   | +10.5          | +23.6                 | +2.8       | -1.4  |        | -0.2                  | 135.2                | NAV              |
| 2023   | -10.3          | +3.2                  | +4.9       | -0.9  |        | -0.4                  | 96.6                 | NAV              |
| 2024   | -3.1           | +8.8                  | +5.6       | -1.3  |        | -0.4                  | 109.7                | NAV              |
| 2025   | -18.5          | +9.5                  | +3.9       | -1.1  |        | +0.7                  | 94.6                 | NAV              |
| 2026 * | +51.9          | +50.9                 | +6.9       | -2.1  |        | -0.4                  | 207.1                | NAV              |

\* Not a full year. "Contracts from prices": the change of contracts is computed from the contracts' own prices and the rest is what nobody can explain. "NAV": no free prices of single contracts, or USO held several months; the change of contracts is then what the NAV leaves after price, interest and fee, and there is no rest. 20 April 2020, when oil closed at -$37.63, cannot be a first or last day.

## 3. How far will the fund fall behind in 20 trading days?

One case per fund and month, two weeks before the near contract ends. A quarter of the change is made at that day's settlement, the rest is still ahead; for USO since 2024 see below. In points of log %, close to normal % for small figures. Minus = the fund did better than the quoted price.

|                                         | months   | fell behind on average   | error of the forecast   | best simple method   | difference, range   | within 0.5 point   | within 1 point   | said 1% or more, came true   | largest miss   | mark a / b    |
|:----------------------------------------|:---------|:-------------------------|:------------------------|:---------------------|:--------------------|:-------------------|:-----------------|:-----------------------------|:---------------|:--------------|
| USO, learning years to 2019             | 126      | +0.75                    | 0.09                    | 0.57 (last month)    | -0.64 to -0.32      | 122 of 126         | 125 of 126       | 33 of 33                     | 1.1            | not judged    |
| **USO, E1: January 2020 to March 2024** | 51       | +1.22                    | 2.21                    | 2.99 (nothing)       | -1.96 to -0.03      | 19 of 51           | 33 of 51         | 3 of 3                       | 47.1           | not met / met |
| USO, E1 without March to June 2020      | 47       | -0.50                    | 1.17                    | 1.41 (nothing)       | -0.53 to +0.08      | 18 of 47           | 31 of 47         | 1 of 1                       | 5.7            | not judged    |
| USO, only while it held several months  | 48       | +1.28                    | 2.34                    | 3.14 (nothing)       | -2.07 to -0.01      | 16 of 48           | 30 of 48         | 3 of 3                       | 47.1           | not judged    |
| **USO, E2: from April 2024**            | 25       | -1.94                    | 0.35                    | 1.43 (last month)    | -2.40 to -0.31      | 21 of 25           | 22 of 25         | 0 of 0                       | 2.3            | met / no case |
| USO, April 2024 to 2025                 | 16       | -1.27                    | 0.14                    | 0.43 (last month)    | -0.41 to -0.18      | 16 of 16           | 16 of 16         | 0 of 0                       | 0.3            | not judged    |
| USO, 2026                               | 9        | -3.12                    | 0.73                    | 3.20 (last month)    | -4.77 to -0.53      | 5 of 9             | 6 of 9           | 0 of 0                       | 2.3            | not judged    |
| UNG, learning years to 2019             | 126      | +2.15                    | 0.33                    | 2.31 (last month)    | -2.53 to -1.49      | 105 of 126         | 118 of 126       | 76 of 77                     | 5.9            | not judged    |
| **UNG, E1: January 2020 to March 2024** | 51       | +2.55                    | 0.54                    | 3.90 (average)       | -4.16 to -2.58      | 31 of 51           | 43 of 51         | 31 of 31                     | 2.8            | met / met     |
| UNG, E1 without March to June 2020      | 47       | +2.17                    | 0.48                    | 3.82 (average)       | -4.12 to -2.55      | 29 of 47           | 41 of 47         | 27 of 27                     | 2.8            | not judged    |
| **UNG, E2: from April 2024**            | 8        | +5.77                    | 1.18                    | 3.98 (last month)    | -4.85 to -1.24      | 4 of 8             | 5 of 8           | 7 of 7                       | 3.9            | not judged    |
| **BNO, E2: from August 2023**           | 25       | -1.65                    | 0.30                    | 0.86 (last month)    | -0.90 to -0.23      | 21 of 25           | 24 of 25         | 0 of 0                       | 1.3            | met / no case |

- **USO since 2024 is easier than it looks.** It now changes at the start of the month. On the decision day it had already moved 46% (2024 and 2025) and 84% (2026) of its money. What the distance then says is mostly that the price in the news is about to switch to a contract the fund already holds. True, and useful to know, but not a warning of a cost still to come.
- USO, 2020 to March 2024, mark b: "met" rests on 3 months, 2 of them in spring 2020.
- The archive copies hold settlements of zero to a few trading days before the decision day. This makes the forecast a little worse, not better.
- January to March 2009 is left out, because USO then changed all contracts on one day.
- **Mark a:** average error at most half of the best simple method's, whole range of the difference below 0. **Mark b:** when it says 1% or more, the fund falls behind by at least 0.5% in 9 of 10 months.
- All years and funds together: said 1% or more in 151 months, came true in 150. *Added after the result:* said at least 1% **better** than the quoted price in 65 months, came true in 59.
- UNG since April 2024 has only 8 months, because the archive has few copies of the gas page. One Brent copy (8 December 2024) was dropped after the review, because no second source has its price; with it 26 months and an error of 0.29.

**Largest misses since 2020:**

| fund   | from        | to          | said   | true   | quoted price   |
|:-------|:------------|:------------|:-------|:-------|:---------------|
| USO    | 07 Apr 2020 | 06 May 2020 | +19.5  | +66.6  | +1.5           |
| USO    | 05 May 2020 | 03 Jun 2020 | +7.6   | +17.4  | +41.8          |
| USO    | 08 Mar 2022 | 05 Apr 2022 | -3.3   | -9.0   | -19.3          |
| USO    | 08 Feb 2022 | 09 Mar 2022 | -1.6   | +3.8   | +19.6          |
| USO    | 06 Jul 2022 | 03 Aug 2022 | -3.8   | -8.1   | -8.3           |
| UNG    | 12 Sep 2024 | 10 Oct 2024 | +14.9  | +11.0  | +12.7          |
| USO    | 07 Nov 2022 | 06 Dec 2022 | -1.4   | -5.3   | -21.2          |
| UNG    | 16 Jan 2024 | 13 Feb 2024 | -16.1  | -13.3  | -54.1          |

From 7 April to 6 May 2020 the quoted oil price rose 2% and the value of USO fell 48%. The distance had said 19 points behind. Right in direction, far too small.

**Asked on any day**, not only two weeks before the change; neighbouring days overlap:

| fund   | trading days ahead   | years                      | days   | size of what happened   | error   | middle error   | within 1 point   |
|:-------|:---------------------|:---------------------------|:-------|:------------------------|:--------|:---------------|:-----------------|
| UNG    | 20                   | to 2019                    | 2665   | 2.75                    | 0.62    | 0.30           | 84%              |
| UNG    | 20                   | January 2020 to April 2024 | 1049   | 4.36                    | 1.10    | 0.48           | 67%              |
| UNG    | 60                   | to 2019                    | 2665   | 7.41                    | 2.66    | 1.60           | 35%              |
| UNG    | 60                   | January 2020 to April 2024 | 1009   | 10.37                   | 3.37    | 1.82           | 32%              |
| USO    | 20                   | to 2019                    | 2670   | 1.00                    | 0.19    | 0.09           | 97%              |
| USO    | 20                   | January 2020 to April 2024 | 1049   | 2.80                    | 1.93    | 0.73           | 63%              |
| USO    | 60                   | to 2019                    | 2671   | 2.79                    | 1.03    | 0.60           | 66%              |
| USO    | 60                   | January 2020 to April 2024 | 1009   | 7.58                    | 4.87    | 1.09           | 46%              |

**What it does not say:** where oil goes. Falling behind is not the same as losing money.

## 4. Can a pair earn it?

Sell the near fund short, buy the 12-month fund (USO and USL, UNG and UNL), both at the closing price of the day after the decision; sized so that it does not bet on oil. % of the near leg, per month.

| pair   | rule                                         | years                                   | months on   | episodes   | distance   | before costs   | spreads   | borrowing   | left a month, %   | range          | months with a gain   | worst month   |
|:-------|:---------------------------------------------|:----------------------------------------|:------------|:-----------|:-----------|:---------------|:----------|:------------|:------------------|:---------------|:---------------------|:--------------|
| oil    | A: distance 1% or more                       | to 2019                                 | 39          | 7          | 2.96       | +1.07          | 0.10      | 0.42        | +0.56             | -0.52 to +1.60 | 21                   | -11.8         |
| oil    | A: distance 1% or more                       | 2020 to 2026                            | 3           | 2          | 9.38       | +12.99         | 0.38      | 0.41        | +12.20            |                | 2                    | -1.6          |
| oil    | A: distance 1% or more                       | 2020 to 2026 without March to June 2020 | 1           | 1          | 1.16       | -0.70          | 0.48      | 0.38        | -1.56             |                | 0                    | -1.6          |
| oil    | B: always                                    | to 2019                                 | 142         | 1          | 0.92       | +0.57          | 0.01      | 0.42        | +0.14             | -0.31 to +0.71 | 67                   | -11.8         |
| oil    | B: always                                    | 2020 to 2026                            | 82          | 1          | -0.51      | +0.53          | 0.02      | 0.42        | +0.09             | -1.03 to +1.76 | 26                   | -12.1         |
| oil    | B: always                                    | 2020 to 2026 without March to June 2020 | 78          | 1          | -0.89      | -0.16          | 0.02      | 0.42        | -0.59             | -1.22 to -0.09 | 22                   | -12.1         |
| oil    | C: holder changes funds, distance 1% or more | to 2019                                 | 39          | 7          | 2.96       | +0.82          | 0.08      | 0.00        | +0.75             | -0.56 to +2.07 | 20                   | -10.5         |
| oil    | C: holder changes funds, distance 1% or more | 2020 to 2026                            | 3           | 2          | 9.38       | +10.22         | 0.29      | 0.00        | +9.93             |                | 1                    | -6.2          |
| oil    | C: holder changes funds, distance 1% or more | 2020 to 2026 without March to June 2020 | 1           | 1          | 1.16       | -0.95          | 0.44      | 0.00        | -1.39             |                | 0                    | -1.4          |
| gas    | A: distance 1% or more                       | to 2019                                 | 68          | 20         | 3.11       | +0.30          | 0.31      | 0.17        | -0.18             | -0.97 to +0.60 | 29                   | -10.4         |
| gas    | A: distance 1% or more                       | 2020 to 2026                            | 53          | 12         | 6.24       | +0.73          | 0.28      | 0.17        | +0.29             | -1.55 to +2.13 | 27                   | -15.4         |
| gas    | A: distance 1% or more                       | 2020 to 2026 without March to June 2020 | 49          | 12         | 6.12       | +0.24          | 0.30      | 0.17        | -0.22             | -2.00 to +1.62 | 24                   | -15.4         |
| gas    | B: always                                    | to 2019                                 | 118         | 1          | 1.66       | -0.03          | 0.04      | 0.17        | -0.24             | -0.99 to +0.52 | 53                   | -10.1         |
| gas    | B: always                                    | 2020 to 2026                            | 82          | 1          | 3.02       | +0.67          | 0.06      | 0.17        | +0.45             | -1.28 to +2.23 | 46                   | -15.4         |
| gas    | B: always                                    | 2020 to 2026 without March to June 2020 | 78          | 1          | 2.78       | +0.36          | 0.05      | 0.17        | +0.14             | -1.60 to +1.94 | 43                   | -15.4         |
| gas    | C: holder changes funds, distance 1% or more | to 2019                                 | 68          | 20         | 3.11       | +0.57          | 0.21      | 0.00        | +0.36             | -1.02 to +1.70 | 35                   | -12.3         |
| gas    | C: holder changes funds, distance 1% or more | 2020 to 2026                            | 53          | 12         | 6.24       | +1.39          | 0.16      | 0.00        | +1.23             | -0.74 to +3.25 | 32                   | -20.2         |
| gas    | C: holder changes funds, distance 1% or more | 2020 to 2026 without March to June 2020 | 49          | 12         | 6.12       | +0.90          | 0.17      | 0.00        | +0.73             | -1.22 to +2.66 | 28                   | -20.2         |

Ranges: 95% for A, 98.3% for B and C (extra tries); quarters drawn again; none with fewer than 8 months. Mark: whole range above 0 up to 2019 and the same sign since 2020 without spring 2020. **Not met by any rule, in oil or gas.**

The rule file says -0.28% for rule B in gas up to 2019; the table has one month more (decision of December 2019).

**Rule A under other assumptions:**

|                           | oil, to 2019           | oil, 2020 on, without spring 2020   | gas, to 2019           | gas, 2020 on, without spring 2020   |
|:--------------------------|:-----------------------|:------------------------------------|:-----------------------|:------------------------------------|
| main result               | +0.56 (-0.52 to +1.60) | -1.56                               | -0.18 (-0.97 to +0.60) | -0.22 (-2.00 to +1.62)              |
| spreads halved            | +0.61 (-0.47 to +1.65) | -1.32                               | -0.03 (-0.81 to +0.75) | -0.08 (-1.84 to +1.77)              |
| spreads doubled           | +0.45 (-0.65 to +1.50) | -2.04                               | -0.50 (-1.29 to +0.30) | -0.52 (-2.32 to +1.33)              |
| borrowing fee halved      | +0.76 (-0.31 to +1.81) | -1.37                               | -0.10 (-0.89 to +0.68) | -0.14 (-1.92 to +1.70)              |
| borrowing fee doubled     | +0.14 (-0.94 to +1.18) | -1.95                               | -0.35 (-1.14 to +0.43) | -0.39 (-2.17 to +1.45)              |
| as if traded at the value | +0.20 (-0.74 to +1.12) | -1.31                               | -0.15 (-0.92 to +0.61) | -0.22 (-2.01 to +1.57)              |

UNL traded less than $20,000 on one of the two days in 15 of 68 months of rule A up to 2019, so even these costs are friendly.

## 5. Limits

- Free prices (Yahoo, agency, archive copies) are for research only.
- The forecast is arithmetic every futures trader knows. Its use is for people who buy the ETF and look at the oil price in the news.
- Borrowing fees and spreads of earlier years are not public; today's are used.
- The yearly returns of the funds and the crash of 2020 were known before the rule was written.
- Change of contracts for Brent cannot be checked against contract prices.
- An independent reviewer (an AI assistant) recomputed forecasts, split and pair with own code from the raw files; the figures agreed. Not checked by the reviewer: spreads, borrowing fees, distances rebuilt from the fund after April 2024 (used only to switch the pair on or off).

Model estimate for internal research. Not investment advice.
