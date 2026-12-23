# P24: the contra trade with prices of the same hour, and creating units

Internal. Made by `python -m esw.contra.report` from `data/derived/contra/`. Rules and pass marks: `config/contra_rule.md`, committed before any result. All rupees are on Rs 1 lakh, per episode (signals of one metal within 5 trading days count once), after trading costs and before tax, unless it says otherwise.

## 1. The answer: no rule holds. The contra trade with futures does not pay reliably

"This ETF is dear, futures are available, I sell it, buy the future and change back: what is my possible earning?" On average +332 rupees on Rs 1 lakh in 2015 to 2023 and -156 in 2024 to 2026 (rule A). Both ranges reach from a loss to a gain. By the rule written before, that is a no: rule A missed the mark on 2015 to 2023; rule B missed the mark on 2015 to 2023; rule C missed the mark on 2015 to 2023.

| rule   | years        |                                      | trades   | episodes   | with a gain   | Rs on Rs 1 lakh   | range            | worst episode   |
|:-------|:-------------|:-------------------------------------|:---------|:-----------|:--------------|:------------------|:-----------------|:----------------|
| A      | 2015 to 2023 | both metals                          | 68       | 37         | 20            | +332              | -144 to +814     | -2,143          |
| A      | 2015 to 2023 | gold                                 | 52       | 29         | 18            | +464              | -26 to +957      | -2,143          |
| A      | 2015 to 2023 | silver                               | 16       | 8          | 2             | -147              | -1,169 to +1,291 | -1,968          |
| A      | 2024 to 2026 | both metals                          | 90       | 27         | 11            | -156              | -1,708 to +1,361 | -8,380          |
| A      | 2024 to 2026 | gold                                 | 48       | 13         | 7             | -46               | -1,191 to +917   | -3,174          |
| A      | 2024 to 2026 | silver                               | 42       | 14         | 4             | -258              | -2,492 to +2,432 | -8,380          |
| A      | 2024 to 2026 | both, without the three storm months | 44       | 22         | 9             | -115              | -1,428 to +1,240 | -4,149          |
| A      | 2024 to 2026 | gold, without them                   | 25       | 11         | 6             | -58               | -1,286 to +970   | -3,174          |
| A      | 2024 to 2026 | silver, without them                 | 19       | 11         | 3             | -172              | -1,914 to +2,339 | -4,149          |
| A      | 2024 to 2026 | both, since 1 April 2026             | 2        | 2          | 0             | -2,094            |                  | -3,133          |
| B      | 2015 to 2023 | both metals                          | 119      | 49         | 27            | +380              | -124 to +966     | -2,901          |
| B      | 2015 to 2023 | gold                                 | 89       | 38         | 23            | +569              | -40 to +1,242    | -2,901          |
| B      | 2015 to 2023 | silver                               | 30       | 11         | 4             | -274              | -1,102 to +442   | -1,633          |
| B      | 2024 to 2026 | both metals                          | 248      | 38         | 18            | +267              | -891 to +2,040   | -5,761          |
| B      | 2024 to 2026 | gold                                 | 100      | 15         | 9             | +264              | -682 to +1,249   | -3,402          |
| B      | 2024 to 2026 | silver                               | 148      | 23         | 9             | +270              | -1,495 to +3,016 | -5,761          |
| B      | 2024 to 2026 | both, without the three storm months | 203      | 31         | 16            | +408              | -677 to +2,344   | -5,761          |
| B      | 2024 to 2026 | gold, without them                   | 77       | 12         | 8             | +633              | -296 to +1,542   | -1,379          |
| B      | 2024 to 2026 | silver, without them                 | 126      | 19         | 8             | +265              | -1,429 to +3,211 | -5,761          |
| B      | 2024 to 2026 | both, since 1 April 2026             | 82       | 5          | 2             | -799              | -1,264 to +251   | -3,225          |
| C      | 2015 to 2023 | both metals                          | 155      | 53         | 26            | +207              | -86 to +533      | -1,346          |
| C      | 2015 to 2023 | gold                                 | 114      | 41         | 23            | +353              | +12 to +747      | -1,346          |
| C      | 2015 to 2023 | silver                               | 41       | 12         | 3             | -294              | -680 to +68      | -981            |
| C      | 2024 to 2026 | both metals                          | 532      | 41         | 16            | +0                | -332 to +400     | -2,135          |
| C      | 2024 to 2026 | gold                                 | 137      | 18         | 8             | +203              | -309 to +827     | -1,116          |
| C      | 2024 to 2026 | silver                               | 395      | 23         | 8             | -159              | -656 to +422     | -2,135          |
| C      | 2024 to 2026 | both, without the three storm months | 304      | 35         | 13            | +4                | -357 to +480     | -2,135          |
| C      | 2024 to 2026 | gold, without them                   | 95       | 15         | 7             | +172              | -290 to +888     | -813            |
| C      | 2024 to 2026 | silver, without them                 | 209      | 20         | 6             | -121              | -708 to +500     | -2,135          |
| C      | 2024 to 2026 | both, since 1 April 2026             | 156      | 9          | 5             | +130              | -118 to +421     | -2,135          |

Ranges: 95% for A; 98.3% for B and C, because they are extra tries. The three storm months are October 2025, January and February 2026. The years 2024 to 2026 were known before: a second look with better prices, no proof. A positive figure for B or C there does not rescue them, because they missed the mark on the years on which the choice is made.

Mirae's own two funds (too few cases to judge):

| rule   | years        |          | trades   | episodes   | with a gain   | Rs on Rs 1 lakh   | range            | worst episode   |
|:-------|:-------------|:---------|:---------|:-----------|:--------------|:------------------|:-----------------|:----------------|
| A      | 2024 to 2026 | GOLDETF  | 2        | 2          | 2             | +368              |                  | +273            |
| A      | 2024 to 2026 | SILVERAG | 2        | 2          | 1             | -1,778            |                  | -3,920          |
| B      | 2024 to 2026 | GOLDETF  | 4        | 4          | 4             | +398              | +88 to +745      | +33             |
| B      | 2024 to 2026 | SILVERAG | 12       | 12         | 5             | +164              | -1,306 to +1,968 | -2,970          |
| C      | 2024 to 2026 | GOLDETF  | 4        | 4          | 3             | +1,917            | -165 to +4,901   | -257            |
| C      | 2024 to 2026 | SILVERAG | 28       | 14         | 4             | -363              | -1,087 to +417   | -2,055          |

## 2. Where the money goes

| Rs on Rs 1 lakh                      | A, 2015 to 2023   | A, 2024 to 2026   | B, 2015 to 2023   | B, 2024 to 2026   | C, 2015 to 2023   | C, 2024 to 2026   |
|:-------------------------------------|:------------------|:------------------|:------------------|:------------------|:------------------|:------------------|
| gap at the signal                    | +2,801            | +3,457            | +2,707            | +2,934            | +2,647            | +2,761            |
| of it gone when the trade ends       | +1,196            | +1,118            | +1,045            | +689              | +755              | +330              |
| future against the metal in the fund | -377              | -897              | -205              | -97               | +88               | +292              |
| T-bill interest on the cash          | +417              | +447              | +418              | +453              | +95               | +38               |
| all trading costs                    | -905              | -817              | -903              | -841              | -743              | -711              |
| left                                 | +332              | -156              | +380              | +267              | +207              | +0                |

Only part of the gap goes away while the trade is open: by the time one can sell, some of it is already gone, and a fund that was dear often stays a little dear. The interest is earned mostly to pay for the future, because the next contracts cost more. The trading costs take most of the rest: four trades in and out, plus a change of the contract.

## 3. How firm is the no?

Average, range, and episodes with a gain.

**Rule A**

|                                                       | 2015 to 2023                   | 2024 to 2026                      |
|:------------------------------------------------------|:-------------------------------|:----------------------------------|
| main result                                           | +332 (-144 to +814), 20 of 37  | -156 (-1,708 to +1,361), 11 of 27 |
| without March to May 2020                             | +234 (-256 to +729), 17 of 34  |                                   |
| only days with 50 trades in the ETF                   | +332 (-144 to +814), 20 of 37  | -167 (-1,714 to +1,349), 11 of 27 |
| costs doubled                                         | -572 (-1,052 to -88), 12 of 37 | -973 (-2,526 to +552), 10 of 27   |
| future 0.3% dearer in and 0.3% lower out              | -268 (-744 to +214), 13 of 37  | -756 (-2,308 to +761), 11 of 27   |
| price of the future from the morning only             | +314 (-168 to +804), 21 of 37  | -347 (-1,942 to +1,079), 11 of 27 |
| price of the future from the night only               | +357 (-125 to +850), 18 of 37  | +117 (-1,475 to +1,880), 11 of 27 |
| same trades at the night price (old clock)            | +484 (+19 to +930), 22 of 37   | +872 (-705 to +3,190), 12 of 27   |
| another big ETF instead of the future, there and back | +225 (-96 to +565), 19 of 37   | -262 (-517 to +58), 6 of 27       |

**Rule B**

|                                                       | 2015 to 2023                   | 2024 to 2026                      |
|:------------------------------------------------------|:-------------------------------|:----------------------------------|
| main result                                           | +380 (-124 to +966), 27 of 49  | +267 (-891 to +2,040), 18 of 38   |
| without March to May 2020                             | +316 (-212 to +924), 25 of 46  |                                   |
| only days with 50 trades in the ETF                   | +381 (-124 to +966), 27 of 49  | +267 (-891 to +2,040), 18 of 38   |
| costs doubled                                         | -523 (-1,022 to +67), 14 of 49 | -573 (-1,743 to +1,226), 11 of 38 |
| future 0.3% dearer in and 0.3% lower out              | -220 (-724 to +366), 17 of 49  | -333 (-1,491 to +1,440), 12 of 38 |
| price of the future from the morning only             | +555 (-23 to +1,241), 25 of 49 | +591 (-377 to +2,085), 20 of 38   |
| price of the future from the night only               | +156 (-347 to +696), 23 of 49  | -148 (-1,708 to +2,074), 11 of 37 |
| same trades at the night price (old clock)            | +289 (-240 to +881), 25 of 49  | -398 (-1,358 to +654), 11 of 38   |
| another big ETF instead of the future, there and back | +80 (-308 to +567), 16 of 49   | -351 (-596 to -22), 7 of 38       |

At Rs 10 lakh the picture is the same (`trade_table.csv`). The same hour did not turn the trade into a gain: in 2024 to 2026 the good average of the old night prices came from the clock itself.

"Another big ETF" here means: the holder leaves the dear fund for the most traded other one and comes back 20 days later, paying four times. This is another question than P23, where a buyer simply chooses the other fund, or a holder changes once.

## 4. How good is the price of the future at 3:15 PM?

| metal   | years              | test                                                           | days   | middle error   | 9 of 10 days below   |
|:--------|:-------------------|:---------------------------------------------------------------|:-------|:---------------|:---------------------|
| gold    | 2015 to 2023       | last night's price moved to 9:00 AM, against the true opening  | 2038   | 0.13%          | 0.46%                |
| gold    | 2015 to 2023       | ratio of the nights before and after, against the true opening | 2018   | 0.13%          | 0.43%                |
| gold    | 2015 to 2023       | highest price of the early afternoon, against the true one     | 285    | 0.09%          | 0.29%                |
| gold    | 2015 to 2023       | lowest price of the early afternoon, against the true one      | 264    | 0.11%          | 0.27%                |
| gold    | 2015 to 2023       | against MCX's polled metal price of 3:15 PM                    | 1026   | 0.23%          | 0.67%                |
| gold    | 2024 to 2026       | last night's price moved to 9:00 AM, against the true opening  | 696    | 0.16%          | 0.59%                |
| gold    | 2024 to 2026       | ratio of the nights before and after, against the true opening | 695    | 0.17%          | 0.59%                |
| gold    | 2024 to 2026       | highest price of the early afternoon, against the true one     | 89     | 0.13%          | 0.32%                |
| gold    | 2024 to 2026       | lowest price of the early afternoon, against the true one      | 96     | 0.12%          | 0.40%                |
| gold    | 2024 to 2026       | against MCX's polled metal price of 3:15 PM                    | 340    | 0.29%          | 0.74%                |
| gold    | three storm months | last night's price moved to 9:00 AM, against the true opening  | 58     | 0.23%          | 1.23%                |
| gold    | three storm months | ratio of the nights before and after, against the true opening | 58     | 0.27%          | 1.24%                |
| gold    | three storm months | highest price of the early afternoon, against the true one     | 5      | 0.05%          | 0.30%                |
| gold    | three storm months | lowest price of the early afternoon, against the true one      | 5      | 0.11%          | 0.29%                |
| gold    | three storm months | against MCX's polled metal price of 3:15 PM                    | 25     | 0.42%          | 1.35%                |
| silver  | 2015 to 2023       | last night's price moved to 9:00 AM, against the true opening  | 2055   | 0.22%          | 0.77%                |
| silver  | 2015 to 2023       | ratio of the nights before and after, against the true opening | 2034   | 0.21%          | 0.68%                |
| silver  | 2015 to 2023       | highest price of the early afternoon, against the true one     | 306    | 0.15%          | 0.48%                |
| silver  | 2015 to 2023       | lowest price of the early afternoon, against the true one      | 277    | 0.18%          | 0.51%                |
| silver  | 2015 to 2023       | against MCX's polled metal price of 3:15 PM                    | 1195   | 0.38%          | 0.96%                |
| silver  | 2024 to 2026       | last night's price moved to 9:00 AM, against the true opening  | 694    | 0.31%          | 1.21%                |
| silver  | 2024 to 2026       | ratio of the nights before and after, against the true opening | 691    | 0.31%          | 1.20%                |
| silver  | 2024 to 2026       | highest price of the early afternoon, against the true one     | 101    | 0.18%          | 0.72%                |
| silver  | 2024 to 2026       | lowest price of the early afternoon, against the true one      | 86     | 0.23%          | 0.77%                |
| silver  | 2024 to 2026       | against MCX's polled metal price of 3:15 PM                    | 398    | 0.55%          | 1.67%                |
| silver  | three storm months | last night's price moved to 9:00 AM, against the true opening  | 56     | 0.48%          | 2.07%                |
| silver  | three storm months | ratio of the nights before and after, against the true opening | 56     | 0.74%          | 3.11%                |
| silver  | three storm months | highest price of the early afternoon, against the true one     | 10     | 0.72%          | 2.57%                |
| silver  | three storm months | lowest price of the early afternoon, against the true one      | 6      | 0.20%          | 0.97%                |
| silver  | three storm months | against MCX's polled metal price of 3:15 PM                    | 48     | 1.74%          | 4.92%                |

The mark was a middle error clearly below the gap of 2%, target 0.3%. Gold is below it in all years, silver until 2023; silver from 2024 on is at the mark and in the storms far above it. World prices from two sources differ by 0.02% (gold, 57 days) and 0.07% (silver, 55 days) in the middle.

## 5. Creating units: what a market maker could have earned on paper

Signal before 3:00 PM at least 1% above the metal in the unit; units sold at the close, metal bought at the same hour; 10% of the day's trading in whole blocks; metal at 0.28%.

| cost of a unit            | result                            | years                                       | metal   | fund-days   | episodes   | with a gain   | Rs on Rs 1 lakh   | range            | worst episode   |
|:--------------------------|:----------------------------------|:--------------------------------------------|:--------|:------------|:-----------|:--------------|:------------------|:-----------------|:----------------|
| metal (rule)              | before costs                      | 2015 to 2023                                | both    | 173         | 26         | 17            | +381              | -12 to +794      | -1,046          |
| metal (rule)              | before costs                      | 2015 to 2023                                | gold    | 111         | 15         | 9             | +453              | -10 to +981      | -686            |
| metal (rule)              | before costs                      | 2015 to 2023                                | silver  | 62          | 11         | 8             | +282              | -239 to +785     | -1,046          |
| metal (rule)              | before costs                      | 2024 to 2026                                | both    | 1435        | 47         | 35            | +214              | -114 to +555     | -3,346          |
| metal (rule)              | before costs                      | 2024 to 2026 without the three storm months | both    | 1374        | 44         | 33            | +260              | -39 to +593      | -2,830          |
| metal (rule)              | before costs                      | 2024 to 2026 without the three storm months | gold    | 874         | 25         | 23            | +602              | +399 to +815     | -241            |
| metal (rule)              | before costs                      | 2024 to 2026 without the three storm months | silver  | 500         | 19         | 10            | -189              | -790 to +432     | -2,830          |
| metal (rule)              | before costs                      | three storm months, days with units         | both    | 61          | 3          | 2             | -463              | -3,346 to +1,095 | -3,346          |
| metal (rule)              | before costs                      | since 1 April 2026                          | both    | 265         | 19         | 12            | -85               | -369 to +151     | -1,191          |
| metal (rule)              | before costs                      | silver, 9 to 27 October 2025, no proof      | both    | 49          | 1          | 1             | +1,410            |                  | +1,410          |
| metal (rule)              | after costs                       | 2015 to 2023                                | both    | 173         | 26         | 4             | -573              | -954 to -199     | -2,443          |
| metal (rule)              | after costs                       | 2015 to 2023                                | gold    | 111         | 15         | 2             | -613              | -1,140 to -79    | -2,443          |
| metal (rule)              | after costs                       | 2015 to 2023                                | silver  | 62          | 11         | 2             | -519              | -1,033 to -28    | -1,718          |
| metal (rule)              | after costs                       | 2024 to 2026                                | both    | 1435        | 47         | 12            | -860              | -1,279 to -440   | -5,816          |
| metal (rule)              | after costs                       | 2024 to 2026 without the three storm months | both    | 1374        | 44         | 12            | -773              | -1,158 to -357   | -5,816          |
| metal (rule)              | after costs                       | 2024 to 2026 without the three storm months | gold    | 874         | 25         | 10            | -323              | -569 to -78      | -1,440          |
| metal (rule)              | after costs                       | 2024 to 2026 without the three storm months | silver  | 500         | 19         | 2             | -1,364            | -2,170 to -604   | -5,816          |
| metal (rule)              | after costs                       | three storm months, days with units         | both    | 61          | 3          | 0             | -2,147            | -5,327 to -8     | -5,327          |
| metal (rule)              | after costs                       | since 1 April 2026                          | both    | 265         | 19         | 0             | -1,083            | -1,414 to -795   | -2,419          |
| metal (rule)              | after costs                       | silver, 9 to 27 October 2025, no proof      | both    | 49          | 1          | 0             | -343              |                  | -343            |
| metal (rule)              | metal a day later, hedged         | 2015 to 2023                                | both    | 158         | 25         | 7             | -421              | -787 to -126     | -2,905          |
| metal (rule)              | metal a day later, hedged         | 2015 to 2023                                | gold    | 100         | 14         | 3             | -565              | -1,064 to -184   | -2,905          |
| metal (rule)              | metal a day later, hedged         | 2015 to 2023                                | silver  | 58          | 11         | 4             | -239              | -685 to +190     | -1,505          |
| metal (rule)              | metal a day later, hedged         | 2024 to 2026                                | both    | 1339        | 44         | 11            | -648              | -1,035 to -301   | -5,768          |
| metal (rule)              | metal a day later, hedged         | 2024 to 2026 without the three storm months | both    | 1279        | 41         | 10            | -568              | -853 to -276     | -4,805          |
| metal (rule)              | metal a day later, hedged         | 2024 to 2026 without the three storm months | gold    | 811         | 23         | 9             | -237              | -456 to -20      | -1,117          |
| metal (rule)              | metal a day later, hedged         | 2024 to 2026 without the three storm months | silver  | 468         | 18         | 1             | -991              | -1,627 to -368   | -4,805          |
| metal (rule)              | metal a day later, hedged         | three storm months, days with units         | both    | 60          | 3          | 1             | -1,737            | -5,768 to +825   | -5,768          |
| metal (rule)              | metal a day later, hedged         | since 1 April 2026                          | both    | 264         | 18         | 1             | -867              | -1,074 to -647   | -2,274          |
| metal (rule)              | metal a day later, hedged         | silver, 9 to 27 October 2025, no proof      | both    | 49          | 1          | 0             | -577              |                  | -577            |
| dearer of NAV and metal * | before costs                      | 2015 to 2023                                | both    | 86          | 16         | 6             | +163              | -391 to +705     | -1,517          |
| dearer of NAV and metal * | before costs                      | 2015 to 2023                                | gold    | 64          | 10         | 5             | +359              | -131 to +878     | -483            |
| dearer of NAV and metal * | before costs                      | 2015 to 2023                                | silver  | 22          | 6          | 1             | -164              | -995 to +857     | -1,517          |
| dearer of NAV and metal * | before costs                      | 2024 to 2026                                | both    | 605         | 47         | 32            | +37               | -267 to +328     | -3,346          |
| dearer of NAV and metal * | before costs                      | 2024 to 2026 without the three storm months | both    | 567         | 45         | 31            | +93               | -184 to +368     | -2,830          |
| dearer of NAV and metal * | before costs                      | 2024 to 2026 without the three storm months | gold    | 317         | 24         | 22            | +483              | +286 to +727     | -356            |
| dearer of NAV and metal * | before costs                      | 2024 to 2026 without the three storm months | silver  | 250         | 21         | 9             | -353              | -849 to +72      | -2,830          |
| dearer of NAV and metal * | before costs                      | three storm months, days with units         | both    | 38          | 2          | 1             | -1,207            |                  | -3,346          |
| dearer of NAV and metal * | before costs                      | since 1 April 2026                          | both    | 211         | 17         | 8             | -218              | -528 to +30      | -1,603          |
| dearer of NAV and metal * | before costs                      | silver, 9 to 27 October 2025, no proof      | both    | 46          | 1          | 1             | +1,647            |                  | +1,647          |
| dearer of NAV and metal * | after costs, sold in small orders | 2015 to 2023                                | both    | 86          | 16         | 5             | -319              | -865 to +214     | -2,023          |
| dearer of NAV and metal * | after costs, sold in small orders | 2015 to 2023                                | gold    | 64          | 10         | 4             | -129              | -605 to +373     | -1,006          |
| dearer of NAV and metal * | after costs, sold in small orders | 2015 to 2023                                | silver  | 22          | 6          | 1             | -636              | -1,473 to +386   | -2,023          |
| dearer of NAV and metal * | after costs, sold in small orders | 2024 to 2026                                | both    | 605         | 47         | 13            | -441              | -744 to -152     | -3,844          |
| dearer of NAV and metal * | after costs, sold in small orders | 2024 to 2026 without the three storm months | both    | 567         | 45         | 12            | -385              | -661 to -111     | -3,366          |
| dearer of NAV and metal * | after costs, sold in small orders | 2024 to 2026 without the three storm months | gold    | 317         | 24         | 10            | +29               | -168 to +273     | -813            |
| dearer of NAV and metal * | after costs, sold in small orders | 2024 to 2026 without the three storm months | silver  | 250         | 21         | 2             | -858              | -1,348 to -436   | -3,366          |
| dearer of NAV and metal * | after costs, sold in small orders | three storm months, days with units         | both    | 38          | 2          | 1             | -1,712            |                  | -3,844          |
| dearer of NAV and metal * | after costs, sold in small orders | since 1 April 2026                          | both    | 211         | 17         | 0             | -695              | -997 to -455     | -2,069          |
| dearer of NAV and metal * | after costs, sold in small orders | silver, 9 to 27 October 2025, no proof      | both    | 46          | 1          | 1             | +1,147            |                  | +1,147          |

\* Added after the result was seen (D-090). Indian metal was often cheaper than import cost, but the fund takes only bars of the London standard. So a unit costs the dearer of the two, and most "gaps" of 2024 and 2025 were no premium.

- **By the written mark this is a no as well.** On the days with a signal, on average little was left at the close, and selling a tenth of a day's trading in one order costs more than that. That cost is scaled up from orders of Rs 1 lakh and uncertain; the lines "sold in small orders" show the kind case, and they are not positive either.
- **October 2025, silver:** the one large and lasting gap. There is no proof that units could be created then: the fund houses said metal was hard to get. It is not counted.
- These are public prices, not a dealer's screen. A market maker who sees both prices live may do better; we cannot show it.

## 6. What the fund house needs: how many units would have calmed GOLDETF and SILVERAG?

Days on which the fund closed at least 1% above the dearer of NAV and metal value, and the units that would have brought this down to 0.5%.

| fund     | month          | dear days   | worst day          | kg a day (middle day)   | Rs crore a day   | kg on the worst day   | traded, Rs crore   | paid above value, Rs lakh   |
|:---------|:---------------|:------------|:-------------------|:------------------------|:-----------------|:----------------------|:-------------------|:----------------------------|
| GOLDETF  | April 2023     | 1           | 12 Apr, 1.1% above | 1 to 1                  | 0.6 to 0.6       | 1 to 1                | 0.0                | 0.0                         |
| GOLDETF  | May 2023       | 3           | 26 May, 1.6% above | 1 to 1                  | 0.6 to 0.6       | 1 to 1                | 0.0                | 0.0                         |
| GOLDETF  | June 2023      | 1           | 13 Jun, 1.2% above | 1 to 1                  | 0.6 to 0.6       | 1 to 1                | 0.0                | 0.0                         |
| GOLDETF  | September 2023 | 1           | 12 Sep, 1.3% above | 1 to 1                  | 0.6 to 0.6       | 1 to 1                | 0.1                | 0.1                         |
| GOLDETF  | October 2023   | 5           | 09 Oct, 1.2% above | 1 to 1                  | 0.6 to 0.6       | 1 to 1                | 1.9                | 2.2                         |
| GOLDETF  | November 2023  | 1           | 10 Nov, 1.0% above | 1 to 1                  | 0.6 to 0.6       | 1 to 1                | 0.8                | 0.8                         |
| GOLDETF  | December 2023  | 4           | 29 Dec, 1.2% above | 1 to 1                  | 0.6 to 0.6       | 1 to 1                | 1.4                | 1.5                         |
| GOLDETF  | January 2024   | 10          | 03 Jan, 1.3% above | 1 to 1                  | 0.6 to 0.6       | 1 to 1                | 3.2                | 3.5                         |
| GOLDETF  | February 2024  | 7           | 16 Feb, 1.3% above | 1 to 1                  | 0.6 to 0.6       | 1 to 2                | 41.3               | 53.1                        |
| GOLDETF  | July 2024      | 7           | 23 Jul, 4.8% above | 1 to 3                  | 0.7 to 2.1       | 51 to 218             | 85.3               | 105.3                       |
| GOLDETF  | February 2025  | 1           | 07 Feb, 1.1% above | 3 to 4                  | 2.5 to 3.4       | 3 to 4                | 2.9                | 3.2                         |
| GOLDETF  | April 2025     | 1           | 01 Apr, 2.2% above | 26 to 41                | 23.6 to 37.2     | 26 to 41              | 9.0                | 19.9                        |
| GOLDETF  | January 2026   | 4           | 21 Jan, 5.2% above | 58 to 101               | 84.8 to 147.7    | 237 to 665            | 288.2              | 1,038.0                     |
| SILVERAG | October 2023   | 6           | 06 Oct, 3.9% above | 30 to 30                | 0.2 to 0.2       | 30 to 120             | 0.3                | 0.7                         |
| SILVERAG | May 2024       | 1           | 07 May, 1.2% above | 30 to 30                | 0.2 to 0.2       | 30 to 30              | 0.3                | 0.4                         |
| SILVERAG | June 2024      | 1           | 12 Jun, 1.0% above | 30 to 30                | 0.3 to 0.3       | 30 to 30              | 0.1                | 0.1                         |
| SILVERAG | July 2024      | 1           | 23 Jul, 2.1% above | 60 to 150               | 0.5 to 1.3       | 60 to 150             | 0.4                | 0.8                         |
| SILVERAG | August 2024    | 4           | 28 Aug, 1.5% above | 30 to 30                | 0.2 to 0.2       | 30 to 60              | 0.5                | 0.7                         |
| SILVERAG | April 2025     | 1           | 03 Apr, 1.6% above | 30 to 60                | 0.3 to 0.6       | 30 to 60              | 0.8                | 1.3                         |
| SILVERAG | October 2025   | 1           | 09 Oct, 1.5% above | 120 to 180              | 1.9 to 2.8       | 120 to 180            | 22.7               | 34.3                        |
| SILVERAG | January 2026   | 1           | 21 Jan, 1.9% above | 240 to 270              | 7.5 to 8.5       | 240 to 270            | 48.4               | 92.6                        |

One block is 1 kg of gold (GOLDETF) or 30 kg of silver (SILVERAG). The range comes from two rough ways, the order book and a whole day's trading; a crowd that goes on buying needs more. **On 31 of 40 dear days of GOLDETF up to 2024 a single block of 1 kg was enough by both ways.** On 23 July 2024 the import duty was cut during the day, so price and value of that day (and the days around it) do not describe the same moment. So the dear days of a quiet market were not a shortage of metal but of somebody who sold one block. January 2026 was another matter.

## 7. What is left for whoever asks "can I make money from this?"

- **Buyers:** choose the other fund (P23, `reports/afternoon/afternoon_tests.md`).
- **Holders of a dear fund:** the future does not pay reliably. Changing the fund once does better than going there and back.
- **The fund house:** no trading gain to promise, but in quiet markets very few blocks keep the price at its value.

Model estimate for internal research. Not investment advice.
