# The afternoon rule (P23)

Written on 23 December 2026, late evening, before any result of this rule was computed on any year. What had been seen: the first look F88 with a similar rule on 2025 and 2026, the evening rule on 2010 to 2026 (F72), and for this rule only the **number** of signals. The file is committed before the tests run; its hash stands in `records/DECISIONS.md` (D-086). Code: `src/esw/afternoon/rule.py`, `src/esw/afternoon/study.py`.

*Model estimate for internal research. Not investment advice.*

## 1. The rule

1. **Funds.** Indian gold ETFs among themselves, silver ETFs among themselves. A fund takes part when the middle of its daily trading over the last 20 days, known the day before, is at least Rs 1 crore. At least 4 funds must have a price.
2. **Price per gram.** Price at 2:15 PM (last trade of the hour before) divided by the metal in one unit. The metal in one unit is read from the fund's NAVs: NAV less the common move of all NAVs of the metal, middle of the last 60 days up to yesterday (at least 20).
3. **Gap** = price per gram against the middle fund of the metal, now. **Usual** = middle of the same figure at the last 20 closes (at least 10), with the same metal per unit.
4. **Dear:** gap minus usual, against the middle fund, is at least 1.5%.
5. **Take instead:** the fund with the greatest advantage. Advantage = the smaller of (gap of the dear fund minus gap of the other) and (the same difference of "gap minus usual"), less twice the difference in one-way trading costs of a Rs 1 lakh order (costs known the day before). It must be at least 1.5%, else no fund is named.
6. **Purchase** between 2:15 and 3:15 PM, so never at the price of the signal. **Result** = both funds sold at the close 20 trading days later, other fund minus dear fund, after trading costs, per Rs 1 lakh. A holder who switches pays purchase and sale of the other fund on top (before tax).
7. A price outside 0.7 to 1.4 times the last close is a fault or a unit split and is left out. A fund locked at its price limit is left out. Nothing is left out because of what came later.
8. Signals of one metal with at most 5 trading days between them are one episode. All figures are averages over episodes.

## 2. What was changed against the first look, and why

| First look (F88) | Now | Reason |
|---|---|---|
| Price against the fund's own NAV of the day before | Price per gram, NAVs of 60 days | The NAVs of the funds of one metal do not always describe the same hour or use the same method: over 20 days single silver NAVs moved apart by up to 14% in autumn 2025 (TATSILV, SILVERBETA). A single NAV then makes a fund look dear that is not |
| Other fund = lowest price against NAV | Greatest advantage, by level and by distance from usual, after costs | A fund that is always a little lower is no gain |
| Cases left out when the NAVs drifted apart in the 20 days after | Not left out | That uses the future |

The limit of 1.5%, the 20 days, the four funds, Rs 1 crore and the hours are those of the first look. They were not tried out again.

## 3. Tests

| Test | Data | Pass mark |
|---|---|---|
| **E1**, main test | Day files 2010 to 2023. Signal from the day's average price, purchase at the close (average of 3:00 to 3:30 PM). Funds with at least Rs 10 lakh a day, because few traded more in those years | Average per episode above 0, the whole 95% range above 0 (months drawn again), and at least 60% of the episodes better |
| **E2**, is speed the point? | The same signals, purchase at the next day's close | Same day better than next day, 95% range of the difference per episode above 0 |
| **E3**, is F88 right? | Hourly prices 2024 to 2026, first-look rule, own code of the reviewer | Same episodes, sums within 10% |
| Hourly years | This rule on 2024 to 2026 | None: these years are used up. Shown as an idea, not as proof |
| Live | Every trading afternoon from the first run on | First judgement after 10 episodes |

Number of signals, counted without results: E1 gold 192 purchases in 54 episodes, silver 5 in 2 episodes. Hourly years: gold 10 in 5, silver 26 in 3. **So E1 is a test of gold. For silver it can prove nothing.**

Shown beside the main result, whatever comes out, without a pass mark: gold and silver apart; without October 2025 and January to February 2026; cases since 1 April 2026; sold after 1 and 5 days; the holder who switches; **the simple alternative** (always take the fund with the most trading); the signal from the opening price instead of the average price; funds with at least Rs 1 crore a day; only days with at least 50 trades in both funds (from 2011); the first-look rule on the same years.

## 4. What we expect

The evening rule (2% dear, purchase at the next close) gave about Rs 700 on Rs 1 lakh in 16 of 19 episodes in 2010 to 2023. We expect E1 between Rs 700 and Rs 1,500, better in three of four episodes, and less than half of that at the next close.

## 5. Honest label

- E1 is a confirmation, not a blind exam: the neighbouring evening rule was seen on the same years.
- The average price of the day contains the last half hour, which is also the purchase. The opening price has no such overlap and is therefore shown too; openings are noisy.
- In thin funds the close can be the last trade of an earlier hour. The check with 50 trades and the one with Rs 1 crore are there for that.
- Trading costs before 2023 are estimated from later figures of NSE.
- If E1 fails, the afternoon message stays as information ("this fund is 1.8% dearer than the others now"), without a promise of rupees.

## 6. The live run

2:32 PM on trading days. Prices: Yahoo, 5-minute bars, last trade up to 2:15 PM. If Yahoo gives none, the prices of NSE's ETF page at the time of the run; the line then says so. The NAVs of the last trading day must be there, else the day is written down as "not possible". One line per dear fund and one line per metal and day, also when nothing is dear.
**Judged** like the test, with the purchase between 2:45 and 3:30 PM (average of the 5-minute bars), because the message comes at about 2:35 PM. A trading day without a line written before 2:45 PM counts as missed.

## 7. Value of a fund at 2:15 PM (T23.5)

Yesterday's NAV times (world metal × rupee now ÷ the same at the time of yesterday's NAV). Tested on 2024 to 2026 against the true NAV of the day. It enters the message only if the middle error is below 0.5% in gold and in silver; otherwise only the comparison between funds is shown. NSE's live fund value (iNAV) is written down beside it from the first live day on.
