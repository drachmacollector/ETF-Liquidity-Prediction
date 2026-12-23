# The contra trade with prices of the same hour, and creating units (P24)

Written on 24 December 2026, about 1:15 AM, before any gain of these rules was computed on any year. What had been seen: H-TRADE with night prices on all years (F31, F57), the choice of the fund (F72, F95), the first look at creating units with prices a day later (F90); of the rules below only the **number** of signals, and the accuracy of the prices (F102). The file is committed before the tests run; its hash stands in `records/DECISIONS.md` (D-089). Code: `src/esw/contra/`.

*Model estimate for internal research. Not investment advice.*

## Part A. Sell the dear ETF, buy the MCX future, change back later

1. **Unchanged from H-TRADE** (`esw.trading.dear_etf`, frozen): Indian gold and silver ETFs; premium positive and at least 2% above the fund's usual level; at least Rs 10 lakh of trading a day; one ETF trade costs at most 0.30%; 20 trading days; one open trade per fund; contract that fits the order; charges, half-spreads, contract changes; the money from the sale earns the T-bill yield except 7% margin; before tax. Whoever does this **owns the ETF already**. A private person cannot sell ETF units he does not have for 20 days.
2. **New clock.** ETF: closing price, NSE's average of 3:00 to 3:30 PM. Future: its price in the same half hour = world metal by the minute times the ratio future / world metal, on the line between MCX's true opening price and true settlement of the day (`esw.contra.clock`). Middle error 0.13% (gold) and 0.21% (silver) in 2015 to 2023 (F102).
3. **Three rules.**

| Rule | Signal | Entry | Exit |
|---|---|---|---|
| **A**, main test | H-TRADE's: in the evening, closing price against the NAV of the day | close of the next day | 20 trading days later |
| **B** | the same day before 3:00 PM (point 4) | close of the same day | 20 trading days later |
| **C** | as B | as B | the day after an evening on which the premium above usual is at most half of the signal's, at most 20 days |

4. **Signal before 3:00 PM.** Price: the day's average price with the closing half hour taken out as if it had been 35% of the money (it is about 12 to 19% today). So signal and sale share no price; if too much is taken out, the figure gets worse, not better. Value: yesterday's NAV times the move of the same future contract from the time of that NAV to today's hours 9:15 AM to 3:00 PM, for which only today's opening price of the future and world metal are used. Trading and cost limits: known the day before.
5. **Counting.** Signals of one metal within 5 trading days are one episode. All figures are averages over episodes. Ranges: months drawn again.

### Tests

| Step | Data | Pass mark |
|---|---|---|
| Choice | Entries and exits in May 2015 to December 2023, Rs 1 lakh, gold and silver together | Average per episode after costs above 0 with the whole range above 0: 95% range for A; 98.3% range for B and C, because they are extra tries |
| Second look | 2024 to 16 November 2026, once, only rules that passed the choice are judged | Average per episode above 0 **without** episodes that began in October 2025, January or February 2026 |

Years 2024 to 2026 are used up: this is a second look at seen years with better prices, no proof. A rule "holds" only if it passes both. **If none holds, part A has failed: no further versions.** All three rules are shown for both periods whatever comes out.

**Shown beside it, without a pass mark:** gold and silver apart; Rs 10 lakh; since 1 April 2026; without March to May 2020; costs doubled; the future 0.3% dearer at the way in and 0.3% lower at the way out; only days with at least 50 trades in the ETF at both ends; price of the future from the opening ratio only and from the night ratio only; the same trades with the night price of the future, on the same cases; what closed (premium) and what the rest came from; **another big ETF instead of the future** on the same cases (most traded other fund of the metal, there and back, after both funds' costs).

**Number of trades, counted without results, 2015 to 2023, Rs 1 lakh:** A 68 in 37 episodes (gold 29, silver 8), B 120 in 50 (38, 12), C 155 in 54 (41, 13). With night prices the code gives the 71 trades of H-TRADE exactly.

**What we expect.** Night prices gave +0.73% a trade in these years. Better clocks shrink the range and do not raise the average: A between +0.4% and +0.9%, likely to pass the choice. B a little higher than A. In 2024 to 2026 without the storms the night version lost 0.34% a trade; futures cost more than interest. We do not expect A to hold there.

## Part B. Creating units

Only for the fund house's market makers, who may deal in creation units on every business day (`reference/creation_rules_in.csv`). Paper earning.

1. **Metal in a unit:** NAV divided by the metal price it was struck on (import price until 31 March 2026, Indian price after), middle of the 60 days up to yesterday.
2. **Signal before 3:00 PM:** price as in A4 against metal in the unit times yesterday's Indian metal price at 3:15 PM moved with the future. At least **1%** above. (0.5% and 2% are shown, not chosen from.)
3. **Same hour:** units sold at the closing price (3:00 to 3:30 PM), metal bought at the Indian price of 3:15 PM (MCX's polled spot between the polls, IBJA where frozen). No price of the signal is used again.
4. **One day later:** units sold and the future bought in the same half hour; the metal is bought and the future sold at 3:15 PM of the next day. For a market maker who gets the metal only the day after.
5. **Costs:** metal 0.10% and 0.28% (F39), ETF sale by NSE's measured cost for the size plus charges, future both ways, 0.05% assumed for handling because the documents state no amount.
6. **Size:** 5% and 10% of the day's trading, in whole blocks of 1 kg gold or 30 kg silver (Mirae's blocks; assumed for the others). Smaller days earn nothing.
7. **Days without proof that metal or units could be had are shown apart and never counted as earning:** silver 9 to 27 October 2025 (press: creating units "challenging"; funds of funds closed). The notices of June 2026 on gold ETFs stopped direct purchases of big investors, not of market makers, and those of October 2026 concern funds of funds; gold is therefore not taken out.
8. **Mark:** same hour, metal at 0.28%, average per episode in 2015 to 2023 above 0 with the whole 95% range above 0, and in 2024 to 2026 the same sign without the three storm months.

**How many units would have been enough?** Days on which GOLDETF or SILVERAG closed at least 1% above the dearer of NAV and metal value. Units needed to bring that to 0.5%, two rough ways: (a) one large order against the order book, NSE's measured cost for Rs 1 lakh scaled by size as in our cost model; (b) selling over a day, by the common rule that a day's whole trading moves a price by about one normal day's swing, and less trading by the square root. Whole blocks, kg and Rs crore. A range, not a promise: nobody can say how many buyers would have come.

**What we expect.** The sale is locked in at the same hour, so the average must be close to the gap less costs, about +0.7% to +1.5% on signal days; large sums only in the storms, much of them on days without proof.
