# P23: tests of the afternoon signal

Internal. Made by `python -m esw.afternoon.report` from `data/derived/afternoon/`. Rule and pass marks: `config/afternoon_rule.md`, committed before the tests. All rupees are on Rs 1 lakh, after trading costs, per episode (signals of one metal within 5 trading days count once), sold 20 trading days later unless it says otherwise. "Better" = episodes in which the other fund did better than the dear one. It is a smaller loss or a larger gain than with the dear fund, not a profit in itself.

## 1. Main test on 2010 to 2023: E1 MET, E2 MET

|                                                                          | purchases   | episodes   | better   | Rs on Rs 1 lakh   | range            | worst episode   |
|:-------------------------------------------------------------------------|:------------|:-----------|:---------|:------------------|:-----------------|:----------------|
| bought the same afternoon, all purchases                                 | 194         | 56         | 53       | +2,183            | +1,703 to +2,665 | -2,865          |
| the same, only purchases that also have a next close                     | 193         | 56         | 53       | +2,042            | +1,617 to +2,474 | -2,865          |
| bought at the next close                                                 | 193         | 56         | 49       | +1,110            | +709 to +1,515   | -3,175          |
| gain from being a day earlier                                            | 193         | 56         | 51       | +932              | +732 to +1,169   | -493            |
| bought at the next day's opening price (shares no price with the signal) | 193         | 56         | 48       | +1,902            | +1,380 to +2,440 | -3,455          |
| bought at the next day's average price (shares no price with the signal) | 193         | 56         | 51       | +1,346            | +949 to +1,741   | -3,401          |
| holder who switches the same afternoon (before tax)                      | 194         | 56         | 49       | +1,802            | +1,327 to +2,284 | -3,054          |
| the same holder, trading costs twice as high                             | 194         | 56         | 49       | +1,617            | +1,146 to +2,099 | -3,268          |
| same afternoon, sold after 1 day                                         | 197         | 56         | 53       | +1,107            | +925 to +1,322   | -572            |
| same afternoon, sold after 5 days                                        | 197         | 56         | 54       | +1,820            | +1,490 to +2,211 | -206            |
| simple alternative: always the most traded other fund                    | 194         | 56         | 55       | +2,165            | +1,802 to +2,559 | -362            |

One purchase has no next close (GOLDAXIS on 23 July 2020, Rs +16,329): the first trading days after a unit split, at the price limit, and no trade on the day after. **Compare the second line with the third, not the first.** 3 signals have no result after 20 days because the fund stopped trading (RELGOLD on 26 Oct 2016, RELGOLD on 27 Oct 2016, RELGOLD on 28 Oct 2016); they were positive after 5 days.

**The morning after is nearly as good** (looked at after the result, so an idea): at the next day's opening price +1,902 here and +2,965 in the hourly years, against +1,110 and +1,295 at the next close. What costs money is waiting until the next close. Openings of thin funds are noisy, and nobody is sure to get that price.

Gold alone:

|                                                      | purchases   | episodes   | better   | Rs on Rs 1 lakh   | range            | worst episode   |
|:-----------------------------------------------------|:------------|:-----------|:---------|:------------------|:-----------------|:----------------|
| bought the same afternoon, all purchases             | 189         | 54         | 51       | +2,175            | +1,684 to +2,688 | -2,865          |
| the same, only purchases that also have a next close | 188         | 54         | 51       | +2,029            | +1,591 to +2,475 | -2,865          |
| bought at the next close                             | 188         | 54         | 47       | +1,072            | +662 to +1,502   | -3,175          |
| gain from being a day earlier                        | 188         | 54         | 50       | +957              | +749 to +1,198   | -493            |

Silver alone (too few cases to prove anything):

|                                                      | purchases   | episodes   | better   | Rs on Rs 1 lakh   | range            | worst episode   |
|:-----------------------------------------------------|:------------|:-----------|:---------|:------------------|:-----------------|:----------------|
| bought the same afternoon, all purchases             | 5           | 2          | 2        | +2,388            | +1,689 to +3,086 | +1,689          |
| the same, only purchases that also have a next close | 5           | 2          | 2        | +2,388            | +1,689 to +3,086 | +1,689          |
| bought at the next close                             | 5           | 2          | 2        | +2,137            | +2,063 to +2,212 | +2,063          |
| gain from being a day earlier                        | 5           | 2          | 1        | +250              | -374 to +874     | -374            |

## 2. How firm is it?

Only purchases that have both results.

| check                                                       | episodes   | better   | same afternoon   | range            | next close   | a day earlier           |
|:------------------------------------------------------------|:-----------|:---------|:-----------------|:-----------------|:-------------|:------------------------|
| main test                                                   | 56         | 53       | +2,042           | +1,617 to +2,474 | +1,110       | +932 (+732 to +1,169)   |
| without evening sessions and weeks of a unit split *        | 52         | 49       | +2,052           | +1,589 to +2,527 | +1,019       | +1,033 (+780 to +1,341) |
| without days on which a fund touched its price limit *      | 55         | 52       | +1,970           | +1,556 to +2,380 | +1,104       | +867 (+688 to +1,061)   |
| without March to May 2020 *                                 | 54         | 51       | +1,915           | +1,544 to +2,273 | +976         | +938 (+732 to +1,187)   |
| without the closing half hour, if it was 20% of the money * | 63         | 57       | +1,848           | +1,482 to +2,250 | +1,130       | +718 (+508 to +950)     |
| the same, if it was 35% *                                   | 65         | 57       | +1,430           | +1,112 to +1,762 | +972         | +459 (+286 to +637)     |
| signal from the opening price                               | 168        | 122      | +365             | +229 to +501     | +295         | +70 (-26 to +165)       |
| only funds with Rs 1 crore a day                            | 8          | 8        | +1,885           | +1,167 to +2,605 | +1,033       | +852 (+180 to +1,688)   |
| only days with 50 trades in both funds                      | 53         | 50       | +2,022           | +1,600 to +2,464 | +1,156       | +866 (+697 to +1,061)   |
| 2010 to 2016                                                | 28         | 25       | +1,865           | +1,260 to +2,453 | +773         | +1,092 (+748 to +1,523) |
| 2017 to 2023                                                | 28         | 28       | +2,219           | +1,656 to +2,836 | +1,446       | +772 (+575 to +983)     |
| rule of the first look                                      | 56         | 51       | +1,847           | +1,436 to +2,292 | +1,199       | +649 (+430 to +892)     |

\* Added after the result was seen (D-087). The day's average price contains the closing half hour, which is also the purchase. Since September 2026 that half hour held 12% of the money on the middle fund-day and 19% on average; for the test years it is not known. The rule text says that a fund at its price limit is left out; the code did not do it, because the data hold no confirmed case. The line without such days shows the effect.

## 3. Real hourly prices, 2024 to 2026 (used years: an idea, no proof)

| check                                           | episodes   | better   | same afternoon   | range            | next close   | a day earlier           |
|:------------------------------------------------|:-----------|:---------|:-----------------|:-----------------|:-------------|:------------------------|
| this rule, both metals                          | 8          | 7        | +3,261           | +1,257 to +5,145 | +1,295       | +1,966 (+462 to +3,143) |
| gold                                            | 5          | 4        | +2,857           | +80 to +5,172    | +957         | +1,900 (+64 to +3,143)  |
| silver                                          | 3          | 3        | +3,935           | +2,511 to +5,119 | +1,858       | +2,077 (+410 to +3,379) |
| without October 2025, January and February 2026 | 3          | 2        | +2,374           | +419 to +6,285   | +1,836       | +538 (-31 to +1,676)    |
| since 1 April 2026                              | 0          |          |                  |                  |              |                         |
| rule of the first look (F88)                    | 17         | 15       | +1,932           | +942 to +3,114   | +946         | +986 (+593 to +1,410)   |
| the same, no case left out by later NAVs *      | 16         | 14       | +1,636           | +821 to +2,786   | +781         | +856 (+409 to +1,367)   |
| first look without the three storm months       | 12         | 10       | +1,365           | +482 to +2,935   | +693         | +672 (+450 to +929)     |
| first look since 1 April 2026                   | 1          | 1        | +289             | +289 to +289     | -427         | +715 (+715 to +715)     |

The last signal of this rule in the used years is of 04 February 2026. 8 episodes prove nothing: one more or one less purchase can halve the figure for the next close.

## 4. Value of a fund at 2:15 PM (T23.5)

| metal   | years              | days   | middle error   | 9 of 10 days below   | without the estimate (yesterday's NAV)   |
|:--------|:-------------------|:-------|:---------------|:---------------------|:-----------------------------------------|
| gold    | since April 2026   | 169    | 0.19%          | 0.54%                | 0.77%                                    |
| gold    | until March 2026   | 371    | 0.18%          | 0.55%                | 0.55%                                    |
| silver  | since April 2026   | 169    | 0.42%          | 1.40%                | 1.27%                                    |
| silver  | until March 2026   | 370    | 0.39%          | 1.54%                | 1.11%                                    |
| gold    | all                | 540    | 0.18%          | 0.54%                | 0.58%                                    |
| silver  | all                | 539    | 0.40%          | 1.50%                | 1.17%                                    |
| gold    | three storm months | 54     | 0.27%          | 0.92%                | 1.35%                                    |
| silver  | three storm months | 54     | 1.39%          | 3.36%                | 2.67%                                    |

Shown in the message with its error. The signal does not use it.

## 5. The price source

Yahoo's hourly prices against NSE's day file: 39 funds, 17,599 fund-days. The last price is within 0.2% of NSE's close on 91% of them and more than 1% off on 0.6%, mostly on stormy days, because NSE's close is an average of the last half hour. 142 fund-days are missing on 8 dates, nearly all special sessions.

Model estimate for internal research. Not investment advice.
