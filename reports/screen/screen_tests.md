# Can the chances of the risk screen be made honest? (P25)

Internal page, made by `python -m esw.screen.report` from run `20261224-102341_screen`. Rule and marks were written down before the result: `config/screen_rule.md` (sha256 `2411abd6ef83…`, D-095). The years 2024 to 2026 had been seen before, so this is a second look and no exam.

One case = one gold or silver ETF on one evening, 2024 to 3 November 2026. "Followed" = a lasting breakdown of this fund began within 5 trading days. "Tense" = the market alarm of that metal stood at PRESSURE or ALARM; "calm" = it did not. Storms = October 2025, January and February 2026.

## In short

1. **The correction chosen by the written rule meets none of the three marks.** Honest chances: **not met**. Half the false alarms: **not met**. No storm warning lost: **not met**.
2. **A plain way to read the screen helps: take HIGH seriously only while the whole market is tense.** Outside the storms the false HIGH evenings fall from 213 to 88 (59% fewer), and all 29 warned storm breakdowns stay warned. Counted as whole warnings it is 111 to 77, only 31% fewer, so mark 2 as written is still missed. The independent reviewer pointed to it **after** the result was known. It proves nothing yet; section 3 has the price.
3. **Silver, counted since 2024:** HIGH in a calm market was followed by a breakdown in 1 of 76 cases, in a tense one in 49 of 171. Nearly all of it is two storms: outside them it was 2 of 60 also in a tense market.
4. **Gold: HIGH has meant little since 2024:** 9 of 236 cases, from two episodes (July 2024, January 2026), 3 without the old NAV of 1 February 2026. The years before 2024 together did not show it: 125 of 668 came true in 2016 to 2023.
5. **No corrected chance can be trusted yet.** A version with calm and tense apart hits the average in silver, but none of the single spells (section 3). It runs in a trial log.

## 1. How often a breakdown followed

By market state, as known on the evening:

| metal   | level   | when   | cases   | the card said   | followed   | true   | without an old NAV   |
|:--------|:--------|:-------|:--------|:----------------|:-----------|:-------|:---------------------|
| gold    | HIGH    | calm   | 101     | 21%             | 3          | 3%     | 3                    |
| gold    | HIGH    | tense  | 135     | 23%             | 6          | 4%     | 0                    |
| gold    | WATCH   | calm   | 428     | 9%              | 6          | 1%     | 6                    |
| gold    | WATCH   | tense  | 117     | 9%              | 15         | 13%    | 0                    |
| silver  | HIGH    | calm   | 76      | 21%             | 1          | 1%     | 0                    |
| silver  | HIGH    | tense  | 171     | 23%             | 49         | 29%    | 45                   |
| silver  | WATCH   | calm   | 481     | 9%              | 11         | 2%     | 10                   |
| silver  | WATCH   | tense  | 110     | 10%             | 25         | 23%    | 23                   |

By date (the storms are known only afterwards):

| metal   | level   | when               | cases   | the card said   | followed   | true   | without an old NAV   |
|:--------|:--------|:-------------------|:--------|:----------------|:-----------|:-------|:---------------------|
| gold    | HIGH    | outside the storms | 95      | 21%             | 3          | 3%     | 3                    |
| gold    | HIGH    | in the storms      | 141     | 23%             | 6          | 4%     | 0                    |
| gold    | WATCH   | outside the storms | 345     | 9%              | 5          | 1%     | 5                    |
| gold    | WATCH   | in the storms      | 200     | 9%              | 16         | 8%     | 1                    |
| silver  | HIGH    | outside the storms | 124     | 22%             | 3          | 2%     | 1                    |
| silver  | HIGH    | in the storms      | 123     | 23%             | 47         | 38%    | 44                   |
| silver  | WATCH   | outside the storms | 418     | 9%              | 10         | 2%     | 9                    |
| silver  | WATCH   | in the storms      | 173     | 9%              | 26         | 15%    | 24                   |

"Without an old NAV" leaves out breakdowns that last three days only because one of the days had an old NAV (mostly Sunday, 1 February 2026, when London was closed). 8 of the 51 breakdowns since 2024 are of this kind, 6 of them in gold.

## 2. The versions against the marks

"17 / 3" = said 17%, true 3%, on evenings at HIGH of today's card; honest means at most 5 points apart. "213 → 193" = today, then the new version. False = outside the storms and no breakdown followed; a false warning is one fund on neighbouring evenings.

| version                                            | gold calm   | gold tense   | silver calm   | silver tense   | false evenings   | false warnings   | storm breakdowns warned   |
|:---------------------------------------------------|:------------|:-------------|:--------------|:---------------|:-----------------|:-----------------|:--------------------------|
| plain correction, version chosen, known on the day | 17 / 3      | 17 / 4       | 21 / 1        | 20 / 29        | 213 → 193        | 111 → 99         | 29 → 18 of 40             |
| plain correction, version chosen, stretch left out | 16 / 3      | 16 / 4       | 21 / 1        | 19 / 29        | 213 → 208        | 111 → 108        | 22 → 12 of 40             |
| the card learned again, stretch left out           | 18 / 3      | 20 / 4       | 19 / 1        | 21 / 29        | 213 → 173        | 111 → 101        | 22 → 22 of 40             |
| gold and silver learned apart, stretch left out    | 18 / 3      | 20 / 4       | 14 / 1        | 24 / 29        | 213 → 199        | 111 → 101        | 22 → 23 of 40             |
| table by size and age, stretch left out            | 8 / 3       | 8 / 4        | 8 / 1         | 10 / 29        | 213 → 90         | 111 → 78         | 22 → 3 of 40              |

- **The choice on old years.** On 2016 to 2023 the program had to choose one of six versions. It took the one without the market state, with an error of 403 against 406 for the one with it: hardly a difference, and nearly all of these cases are gold. By the same score today's card had 399, so by this score the correction was not better there either.
- **Why it fails in the first silver storm.** Before October 2025 silver at HIGH had almost never been right, so an honest count said 12% just when the breakdowns came, and true was 66%. 22 of 40 storm breakdowns would have had no HIGH before them; with today's card it is 11.
- **Learning the card again**, with the storms among its lessons, keeps all storm warnings, has 173 false evenings instead of 213 and a slightly smaller squared error than today's card. But it learned from years after the test, and signals look back up to 60 days: with 75 instead of 10 trading days left out after each storm the lead is gone (October 2025 149.6 against 149.0 today, January and February 2026 69.6 against 69.7). In gold it says as much too high as today. By the rule it does not replace the correction.
- "22 warned" in the rows with a stretch left out is today's card on evenings with a judged outcome only; a reader of the screen saw 29.

## 3. What was found after the result

Nothing in this section was in the written rule. It was looked at after 2024 to 2026 were known, so only new days can prove it.

**Ways to read HIGH.** Storm breakdowns: 40. Others since 2024: 11. Of 2016 to 2023: 114.

| reading                         | false evenings outside   | false warnings outside   | false evenings in the storms   | storm breakdowns warned   | others warned   | 2016 to 2023: false, warned   |
|:--------------------------------|:-------------------------|:-------------------------|:-------------------------------|:--------------------------|:----------------|:------------------------------|
| today's screen                  | 213                      | 111                      | 211                            | 29 (lost 0, gained 0)     | 4               | 549, 67                       |
| HIGH only in a tense market     | 88                       | 77                       | 163                            | 29 (lost 0, gained 0)     | 1               | 402, 51                       |
| the same, in silver only        | 150                      | 92                       | 199                            | 29 (lost 0, gained 0)     | 3               | 543, 67                       |
| HIGH only at ALARM              | 80                       | 74                       | 133                            | 27 (lost 2, gained 0)     | 1               | 399, 51                       |
| corrected, version chosen       | 193                      | 99                       | 208                            | 18 (lost 11, gained 0)    | 4               | 529, 62                       |
| corrected, calm and tense apart | 189                      | 119                      | 324                            | 33 (lost 0, gained 4)     | 3               | 431, 52                       |

**What "HIGH only in a tense market" costs:** 3 of 4 warnings since 2024 outside the storms, and 16 of 67 in 2016 to 2023, all in gold. PRESSURE, one half of "tense", was itself found after both storms had been seen (D-072); with ALARM alone it is much the same.

**The corrected chance with calm and tense apart.** It warns of 33 storm breakdowns instead of 29, but with 324 false evenings inside the storms instead of 211, and 119 false warnings outside them instead of 111. In gold it is off by 13 and 14 points. Its squared error (thousandths, below 0 = better than today's card):

| tested           | gold                | silver              | October 2025   | January and February 2026   | all                 |
|:-----------------|:--------------------|:--------------------|:---------------|:----------------------------|:--------------------|
| known on the day | -0.5 (-1.0 to -0.1) | -0.0 (-0.8 to 1.1)  | +9.1           | -3.6 (-4.2 to -3.0)         | -0.3 (-0.8 to 0.3)  |
| stretch left out | -0.5 (-1.1 to -0.1) | -0.8 (-1.6 to -0.2) | -6.4           | -5.0 (-5.7 to -4.3)         | -0.6 (-1.2 to -0.2) |

Known on the day it is no better in silver and worse in October 2025. With October 2025 left out it is better there only because January and February 2026 are among its lessons.

**The good average in tense silver is luck.** One spell after the other, evenings at HIGH:

| evenings                   | cases at HIGH   | the card said   | corrected   | true   |
|:---------------------------|:----------------|:----------------|:------------|:-------|
| 09 Apr 2025 to 11 Apr 2025 | 3               | 19%             | 18%         | 0%     |
| 30 Sep 2025 to 28 Oct 2025 | 32              | 20%             | 23%         | 66%    |
| 29 Dec 2025 to 07 Jan 2026 | 29              | 22%             | 35%         | 7%     |
| 19 Jan 2026 to 09 Feb 2026 | 68              | 25%             | 29%         | 38%    |
| 04 Mar 2026                | 12              | 28%             | 29%         | 0%     |
| 23 Mar 2026                | 15              | 24%             | 28%         | 0%     |
| 15 May 2026                | 12              | 18%             | 26%         | 0%     |

It said between 18% and 35%; what followed was between 0% and 66%, each time at least 9 points away. In 4 of 7 tense spells of silver nothing followed.

## 4. One thing changed at a time

Points too high (+) or too low (-) on evenings at HIGH; the rest as above.

| check                                      | gold calm   | gold tense   | silver calm   | silver tense   | false evenings   | false warnings   | storm breakdowns warned   |
|:-------------------------------------------|:------------|:-------------|:--------------|:---------------|:-----------------|:-----------------|:--------------------------|
| main                                       | +14         | +13          | +19           | -9             | 213 → 193        | 111 → 99         | 29 → 18                   |
| pull of 2 months                           | +14         | +13          | +19           | -8             | 213 → 186        | 111 → 97         | 29 → 18                   |
| pull of 10 months                          | +14         | +13          | +19           | -9             | 213 → 195        | 111 → 100        | 29 → 18                   |
| none, 5 years                              | +12         | +10          | +19           | -9             | 213 → 148        | 111 → 77         | 29 → 14                   |
| none, 3 years                              | +6          | +4           | +19           | -10            | 213 → 115        | 111 → 64         | 29 → 14                   |
| two, all years                             | +13         | +14          | +6            | +0             | 213 → 189        | 111 → 119        | 29 → 33                   |
| two, 5 years                               | +6          | +13          | +4            | +0             | 213 → 127        | 111 → 92         | 29 → 23                   |
| two, 3 years                               | +4          | +8           | +3            | +0             | 213 → 102        | 111 → 68         | 29 → 16                   |
| three market states                        | +13         | +11          | +6            | -3             | 213 → 150        | 111 → 108        | 29 → 31                   |
| HIGH from 10%                              | +14         | +13          | +19           | -9             | 410 → 207        | 156 → 107        | 33 → 18                   |
| HIGH from 20%                              | +14         | +13          | +19           | -9             | 117 → 82         | 82 → 44          | 25 → 12                   |
| without breakdowns that rest on an old NAV | +14         | +17          | +20           | -8             | 215 → 195        | 112 → 100        | 24 → 13                   |

"none" = without the market state, "two" = calm and tense; the years are the memory. Three years of memory and calm and tense apart come nearest to honest and to half the false alarms, and warn of 16 instead of 29 storm breakdowns.

## 5. The market alarm

| rule                  | years        | times on   | right   | with or after a break   | false   | breaks warned   |
|:----------------------|:-------------|:-----------|:--------|:------------------------|:--------|:----------------|
| today's rule          | 2014 to 2023 | 16         | 4       | 5                       | 7       | 6 of 20         |
| today's rule          | 2024 to 2026 | 12         | 3       | 3                       | 6       | 3 of 6          |
| ALARM two evenings    | 2014 to 2023 | 14         | 2       | 6                       | 6       | 4 of 20         |
| ALARM two evenings    | 2024 to 2026 | 8          | 3       | 1                       | 4       | 3 of 6          |
| PRESSURE two evenings | 2014 to 2023 | 14         | 4       | 5                       | 5       | 6 of 20         |
| PRESSURE two evenings | 2024 to 2026 | 12         | 3       | 3                       | 6       | 3 of 6          |
| both two evenings     | 2014 to 2023 | 12         | 2       | 6                       | 4       | 4 of 20         |
| both two evenings     | 2024 to 2026 | 8          | 3       | 1                       | 4       | 3 of 6          |
| both metals at once   | 2014 to 2023 | 2          | 0       | 1                       | 1       | 0 of 20         |
| both metals at once   | 2024 to 2026 | 10         | 2       | 3                       | 5       | 2 of 6          |

No version meets its mark (at most half of the false alarms, nothing lost). Waiting for a second evening of ALARM takes the false ones from 6 to 4 since 2024 and would have lost 2 of 6 warned breaks before. Today's rule stays.

## 6. What follows

- The frozen card, its levels and the evening log stay as they are.
- The dashboard says beside a level how often it came true for this metal in a calm and in a tense market, and outside the storms.
- A trial log writes every evening the level, the market and the chance with calm and tense apart (`docs/operations/SCREEN_LOG.md`). It judges both ideas of section 3. **This departs from the written rule:** by it only the version chosen could have been logged, and that one failed the condition (squared error in silver +0.6 against today's card with the stretch left out). The log costs nothing and claims nothing (D-096).
- No further versions are tried.

## 7. Limits

- Two storms. Every percentage of silver in a tense market hangs on them.
- Left-out tests learn from later years; today's card did not. The levels of 2026 also come from a card fitted on 2025.
- The levels and the signals of the card were chosen on years up to 2023, so the shares of those years are too good.
- The first run (`20261224-101251_screen`) learned the side checks of section 4 from 2016 on instead of 2014; repaired (I-051). The marks were the same in both.
- Funds are not independent: 171 silver cases in a tense market are 7 spells.

Model estimate for internal research. Not investment advice.
