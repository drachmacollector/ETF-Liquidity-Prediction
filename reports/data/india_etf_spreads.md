# What it costs to trade Indian gold and silver ETFs

Written 22 December 2026 · Issue I-011 · Code: `src/esw/trading/spread.py` · Data: `reference/spread_evidence.csv`

All numbers are the cost of **one trade, one way**, in basis points (1 bps = 0.01%). A round trip costs twice as much, and a pair of ETFs four times. Brokerage and taxes are not included.

## The answer

- NSE publishes the number we needed. Each month it reports the *impact cost* of every ETF: how far from the middle price a ₹1 lakh market order is filled, measured on real order books four times a day over six months.
- We found 41 monthly files between February 2010 and December 2023.
- **GOLDBEES has cost about 3 to 5 bps one way since 2011**, so 5 bps was a fair to slightly high assumption for it.
- **SBIGOLD, HDFCGOLD and GOLD1 have cost about 4 to 19 bps since 2011**, depending on the year. For them 5 bps was usually too low.
- **Thin funds cost about 25 to 250 bps.** 5 bps was far too low for them.
- The old daily-price estimate (EDGE) was wrong for the busy funds: 23 bps a side for GOLDBEES against a published 4.
- These costs are for orders of ₹1 lakh. **Nobody publishes the cost of larger orders**, and that is now the main unknown.

## Cost by fund and year

Middle estimate, ₹1 lakh order, median day of the year. Estimates for 2007 to February 2010 use later information and are rough.

| Fund | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GOLDBEES | 15 | 17 | 11 | 6 | 4 | 3 | 3 | 4 | 5 | 5 | 4 | 3 | 5 | 4 | 3 | 3 | 3 |
| SBIGOLD |  |  | 31 | 21 | 14 | 6 | 10 | 10 | 10 | 11 | 8 | 6 | 11 | 11 | 4 | 6 | 4 |
| HDFCGOLD |  |  |  | 15 | 19 | 9 | 14 | 16 | 15 | 18 | 13 | 11 | 15 | 11 | 6 | 7 | 7 |
| GOLD1 | 37 | 32 | 31 | 14 | 9 | 7 | 10 | 12 | 15 | 17 | 15 | 12 | 14 | 12 | 7 | 9 | 8 |
| GOLDBETA | 17 | 23 | 21 | 10 | 11 | 7 | 11 | 13 | 13 | 11 | 10 | 13 | 15 | 15 | 12 | 16 | 12 |
| GOLDIETF |  |  |  | 38 | 48 | 27 | 43 | 47 | 50 | 77 | 58 | 26 | 44 | 27 | 10 | 9 | 8 |
| GOLDAXIS |  |  |  | 54 | 53 | 19 | 28 | 36 | 38 | 46 | 28 | 33 | 37 | 27 | 11 | 14 | 11 |
| QGOLDHALF |  | 95 | 85 | 48 | 42 | 19 | 32 | 39 | 41 | 38 | 26 | 24 | 27 | 15 | 18 | 22 | 12 |
| LICMFGOLD |  |  |  |  | 30 | 31 | 45 | 50 | 90 | 68 | 91 | 52 | 77 | 99 | 48 | 50 | 26 |
| BSLGOLDETF |  |  |  |  | 70 | 58 | 79 | 81 | 125 | 134 | 126 | 102 | 118 | 72 | 23 | 28 | 29 |
| IVZINGOLD |  |  |  | 68 | 73 | 30 | 47 | 66 | 123 | 144 | 253 | 124 | 206 | 162 | 54 | 62 | 37 |
| GOLDETF |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 59 |
| GOLDADD |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 96 |
| EGOLD |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 51 |
| SILVERBEES |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 11 | 4 |
| SILVERIETF |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 12 | 9 |
| HDFCSILVER |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 34 | 13 |
| SILVER |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 24 | 13 |
| SILVERBETA |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 38 |
| SILVERAXIS |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 73 | 45 |
| SILVER1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 46 |
| SILVERADD |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 127 | 51 |
| SILVERAG |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 54 |
| ESILVER |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 33 |

Low / middle / high estimate for the main funds. SILVER1 is a thin silver fund and IVZINGOLD a thin gold fund. Silver ETFs did not exist before 2022.

| Fund | 2013 | 2017 | 2020 | 2023 |
|---|---|---|---|---|
| GOLDBEES | 1/3/6 | 2/4/7 | 2/4/8 | 1/3/4 |
| SBIGOLD | 4/10/15 | 4/8/13 | 5/11/16 | 2/4/6 |
| HDFCGOLD | 6/14/21 | 5/13/19 | 5/11/16 | 3/7/10 |
| GOLD1 | 4/10/16 | 6/15/24 | 5/12/19 | 3/8/11 |
| IVZINGOLD | 20/47/72 | 109/253/464 | 70/162/230 | 16/37/54 |
| SILVERBEES |  |  |  | 2/4/6 |
| SILVERIETF |  |  |  | 4/9/13 |
| HDFCSILVER |  |  |  | 5/13/18 |
| SILVER1 |  |  |  | 20/46/66 |

- **Low:** a small or patient order that pays only the gap between the best bid and offer.
- **Middle:** the published cost, brought up to date.
- **High:** adds the error of the estimate and widens on days when the price moves more than usual. On the worst 5% of days in 2020 the high case for GOLDBEES was 24 bps or more.

## Larger orders

The code scales the cost with order size: an order ten times larger costs about 2.5 to 3 times as many bps. The rule comes from comparing funds (a fund with a tenth of the trading costs about 2.5 to 3 times as much). It has not been checked against real large orders.

| Middle estimate, 2023 | ₹1 lakh | ₹10 lakh | ₹1 crore |
|---|---:|---:|---:|
| GOLDBEES | 3 | 7 | 19 |
| SBIGOLD | 4 | 10 | 25 |
| HDFCGOLD | 7 | 18 | 45 |
| GOLD1 | 8 | 20 | 51 |
| SILVERBEES | 4 | 11 | 27 |
| IVZINGOLD | 37 | 93 | 235 |

For the thin funds, ₹1 crore is many times a normal day's trading, so those figures mean "not possible in one go".

## How the estimate works

1. Take the fund's last published cost.
2. Move it for changes in the fund's trading and price swings since then. More trading lowers the cost and bigger swings raise it. For gold and silver ETFs these two facts explain 93% of the differences in published cost.
3. If the fund has no published value yet, use the two facts alone.
4. Never go below half a price tick.

Only information known on the day is used, except before March 2010, where the result is marked `backcast`. A file counts as known from the month after the one in its name. We know it was often out earlier, so this is cautious.

## How sure we are

**Test on Indian funds.** We hid each published value and predicted it from earlier files only.

| Test, gold and silver ETFs | Typical error | Nine in ten within |
|---|---:|---:|
| Last known file recent (these overlap in time, so this flatters) | 13% | 46% |
| Files less than 6 months old ignored | 18% | 58% |
| Files less than 24 months old ignored | 18% | 56% |

- The published value was above the high case in 3 to 7% of tests.
- With a fund's own history removed completely, the typical error is about 20%. New silver funds came out up to twice too expensive in that test.
- We chose how fast old values lose weight using these same tests. The choice made little difference.

**Test on US funds.** We applied the Indian formula to 17 US funds using 2019 prices and compared it with published spreads.

| Method | Typical error, one way | Size against the truth |
|---|---:|---:|
| Our formula with the half-tick floor | 0.06 bps (worst 2.4) | 1.03 times |
| Our formula without the floor | 0.3 bps (worst 3.1) | 0.83 times |
| EDGE from daily prices | 14 bps (worst 26) | 15 times |

This test is helpful but not strong. Only GLD and IAU have a spread from 2019. The others are from 2022 or 2026, the sources round to 1 bps, and for many of these funds the tick alone sets the spread.

**Second method on Indian funds.** One-minute prices for 18 ETFs over seven trading days in December 2026 rank the funds almost the same way as the published costs (rank correlation 0.91). They give a spread of about 0.43 of the published cost, because the published cost also includes the depth used by ₹1 lakh and is rounded to 1 bps. The low case uses this ratio.

**Peer check.** The part of a fund's price gap to its peers that reverses the next day was 13 to 23 bps for GOLDBEES. That includes noise and is a ceiling on the cost, so it agrees with the published 2 to 6 bps.

## Why the daily-price estimate failed

- **It cannot see small spreads.** Gold moves 40 to 60 bps on a normal day. A 4 bps spread is lost in that. The same method gives 28 bps for GLD, whose real spread is under 1 bps.
- **Opening prices were strange.** In 2021 GOLDBEES often opened far above the previous close and came straight back: on 35% of days the open was more than 150 bps away and at least half reversed. On 1 January 2021 it opened 9% up and closed almost unchanged. The method reads this as a huge spread.
- **Other daily methods did no better.** Dropping the open (Abdi-Ranaldo, Corwin-Schultz) or using Roll on returns with the fund value removed gave values that jump between years and are often negative.
- **The NSE close is an average** of the last 30 minutes, not a trade at the bid or offer, which breaks the assumption behind most of these methods.

## What is still uncertain

1. **Order size.** Everything above ₹1 lakh is a rule of thumb.
2. **Cost on signal days.** The published number is a six-month average. We trade when prices are out of line, and spreads are probably wider then. Use the high case as the test.
3. **Missing months.** There are no files for June 2016 to February 2019, nor for July 2021 to April 2023. Estimates there lean on trading and price swings.
4. **Timing.** The published cost is for an immediate order at a random time, not for the closing average.

## Data that would reduce the uncertainty

Ranked by how much each would help. We created no accounts and entered no logins. Prices and coverage marked * come from search extracts or third-party pages and must be checked before paying.

1. **NSE historical order and trade data (paid).** Settles order size and signal days, for every year.
   - Cost: about ₹6.25 lakh a year for students and researchers*. NSE's policy mentions a free trial of up to six months of data for new trading clients*.
   - Steps: write to marketdata@nse.co.in*; ask for order-book snapshots or order data for the ETF symbols only, for 2013, 2017, 2020 and 2023; ask for the trial or a sample first.
2. **Record live order books ourselves (free with a broker account).** Settles order size for today's market.
   - Steps: open a free API app at a broker such as Angel One or Upstox; keep the keys in `.env`; we record the five best bids and offers for the gold and silver ETFs every minute for two to four weeks.
   - Limit: covers only today's market, and five levels may not reach ₹1 crore in thin funds.
3. **One-minute price history (free with an Angel One account).** Gives spreads by day, including signal days.
   - Coverage: NSE shares from about 2016*, 30 days per request*. We have not confirmed ETFs or old symbols. Upstox is an alternative from January 2022*. Zerodha costs ₹500 a month*.
   - Steps: log in at smartapi.angelone.in; create an app; turn on two-step login codes; put the keys in `.env`; we download the ETF bars and run the method already tested above.
4. **The missing monthly impact-cost files (free).** Fills the 2016-2019 and 2021-2023 gaps.
   - Steps: open nseindia.com, All Reports, Equities; find "Security Category Impact Cost"; if it has an archive or date choice, download the months not in our table (names look like `C_CATG_JAN2018.T01`); otherwise ask NSE Clearing. We have not confirmed that an archive choice exists.

## Sources

- NSE, how impact cost is measured (₹1 lakh, four snapshots a day, six months): <https://www.nseindia.com/static/products-services/equity-market-categorisation-stocks-imposition-of-margins>
- NSE monthly files: 12 from `nsearchives.nseindia.com/content/nsccl/`, 29 from the Internet Archive's copies of `nseindia.com/content/nsccl/C_CATG.T01`. The link for every value is in the evidence table.
- State Street filing with the SEC, June 2019 spreads of GLD and IAU: <https://www.sec.gov/Archives/edgar/data/1222333/000119312519197955/d753444dfwp.htm>
- ETF.com spread table, April 2022: <https://finance.yahoo.com/news/etfs-highest-lowest-trading-spreads-121500519.html>
- iShares fund pages, 30-day median spreads, 21 December 2026.

**Looked for and not found:** a published study with measured spreads of Indian gold ETFs; a maximum spread that NSE or SEBI sets for gold ETF market makers; spreads published by fund houses. SEBI requires at least two market makers per ETF and lets pay depend on spreads, but we found no number. Some pages refused our reader or did not load and were left alone.

**2026 data we looked at.** One-minute bars for 18 Indian ETFs over seven trading days, and the December 2026 impact-cost file (the November file was downloaded but not used). We used them for spread levels only. No price, return or premium pattern was viewed, and the estimator uses no published cost from after December 2023. Its low case does use the 0.43 ratio from 2026.

Model estimate for internal research. Not investment advice.
