# P24: the contra trade with prices of the same hour, and creating units

Internal. Made by `python -m esw.contra.report` from `data/derived/contra/`. Rules and pass marks: `config/contra_rule.md`, committed before any result. All rupees are on Rs 1 lakh, per episode (signals of one metal within 5 trading days count once), after trading costs and before tax, unless it says otherwise.

## 1. The answer: the main test fails. Trading on the same day meets the written mark, but not firmly enough to recommend it

"This ETF is dear, futures are available, I sell it, buy the future and change back: what is my possible earning?"

- **Main test, rule A** (signal in the evening, trade at the next close): +276 on Rs 1 lakh in 2015 to 2023 and -7 in 2024 to 2026. Mark **not met**: the range reaches below 0.
- **Rule B** (signal and trade on the same day): +717 in 2015 to 2023, +1,163 in 2024 to 2026 without the storm months. Written mark met.
- **Rule C** (as B, out when half of the gap is gone): +543 and +203. Written mark met.

**Why we do not call B or C a success:**
1. The first run had two faults (world prices one hour off in summer; the NAV moved from the wrong day after holidays). With them, all three rules missed the mark. The independent reviewer found both. The rule was not changed, but the repair came after the results had been seen, and 2024 to 2026 was therefore run again (D-091).
2. All of the gain of the choice years is from before 2021. 2021 to 2023: B -40, C -373. Since 1 April 2026: B -711 in 5 episodes.
3. In 2024 to 2026 without the storms, B gained in 13 of 27 episodes; without its three best it averages -11.
4. It does not survive small changes: the range includes 0 again if the future is 0.3% dearer, if the closing half hour is taken as half of the day's money, or at Rs 10 lakh.

So: **about Rs 300 to 700 on Rs 1 lakh on average before 2024, mostly before 2021, with a loss in many cases. An idea worth watching live, not a trade to recommend.**

| rule   | years        |                                      | trades   | episodes   | with a gain   | Rs on Rs 1 lakh   | range            | worst episode   |
|:-------|:-------------|:-------------------------------------|:---------|:-----------|:--------------|:------------------|:-----------------|:----------------|
| A      | 2015 to 2023 | both metals                          | 68       | 37         | 20            | +276              | -193 to +754     | -2,334          |
| A      | 2015 to 2023 | gold                                 | 52       | 29         | 16            | +390              | -98 to +890      | -2,334          |
| A      | 2015 to 2023 | silver                               | 16       | 8          | 4             | -137              | -1,122 to +1,234 | -1,968          |
| A      | 2024 to 2026 | both metals                          | 90       | 27         | 11            | -7                | -1,548 to +1,478 | -8,380          |
| A      | 2024 to 2026 | gold                                 | 48       | 13         | 7             | +85               | -993 to +1,005   | -2,900          |
| A      | 2024 to 2026 | silver                               | 42       | 14         | 4             | -92               | -2,340 to +2,558 | -8,380          |
| A      | 2024 to 2026 | both, without the three storm months | 44       | 22         | 9             | +88               | -1,225 to +1,436 | -3,474          |
| A      | 2024 to 2026 | gold, without them                   | 25       | 11         | 6             | +97               | -1,028 to +1,068 | -2,900          |
| A      | 2024 to 2026 | silver, without them                 | 19       | 11         | 3             | +79               | -1,694 to +2,602 | -3,474          |
| A      | 2024 to 2026 | both, since 1 April 2026             | 2        | 2          | 0             | -1,645            |                  | -2,319          |
| B      | 2015 to 2023 | both metals                          | 88       | 38         | 26            | +717              | +91 to +1,514    | -1,795          |
| B      | 2015 to 2023 | gold                                 | 67       | 31         | 22            | +882              | +193 to +1,793   | -1,795          |
| B      | 2015 to 2023 | silver                               | 21       | 7          | 4             | -16               | -1,032 to +1,018 | -1,633          |
| B      | 2024 to 2026 | both metals                          | 178      | 33         | 15            | +740              | -667 to +2,552   | -6,069          |
| B      | 2024 to 2026 | gold                                 | 68       | 13         | 8             | +1,122            | -526 to +3,801   | -3,402          |
| B      | 2024 to 2026 | silver                               | 110      | 20         | 7             | +492              | -1,105 to +3,158 | -6,069          |
| B      | 2024 to 2026 | both, without the three storm months | 138      | 27         | 13            | +1,163            | -432 to +3,220   | -6,069          |
| B      | 2024 to 2026 | gold, without them                   | 44       | 9          | 7             | +2,081            | +140 to +5,265   | -728            |
| B      | 2024 to 2026 | silver, without them                 | 94       | 18         | 6             | +704              | -870 to +3,577   | -6,069          |
| B      | 2024 to 2026 | both, since 1 April 2026             | 41       | 5          | 1             | -711              | -1,208 to -410   | -1,440          |
| C      | 2015 to 2023 | both metals                          | 118      | 45         | 26            | +543              | +76 to +1,246    | -1,097          |
| C      | 2015 to 2023 | gold                                 | 87       | 36         | 23            | +775              | +243 to +1,559   | -1,062          |
| C      | 2015 to 2023 | silver                               | 31       | 9          | 3             | -386              | -702 to +5       | -1,097          |
| C      | 2024 to 2026 | both metals                          | 349      | 34         | 11            | +141              | -484 to +997     | -2,008          |
| C      | 2024 to 2026 | gold                                 | 97       | 14         | 4             | +624              | -528 to +2,506   | -1,113          |
| C      | 2024 to 2026 | silver                               | 252      | 20         | 7             | -198              | -652 to +298     | -2,008          |
| C      | 2024 to 2026 | both, without the three storm months | 192      | 27         | 9             | +203              | -512 to +1,280   | -1,448          |
| C      | 2024 to 2026 | gold, without them                   | 54       | 10         | 3             | +855              | -518 to +3,313   | -813            |
| C      | 2024 to 2026 | silver, without them                 | 138      | 17         | 6             | -181              | -729 to +396     | -1,448          |
| C      | 2024 to 2026 | both, since 1 April 2026             | 45       | 7          | 2             | -422              | -1,017 to +145   | -1,448          |

Ranges: 95% for A; 98.3% for B and C, because they are extra tries. The three storm months are October 2025, January and February 2026. The years 2024 to 2026 were known before: a second look with better prices, no proof.

Mirae's own two funds (too few cases to judge):

| rule   | years        |          | trades   | episodes   | with a gain   | Rs on Rs 1 lakh   | range          | worst episode   |
|:-------|:-------------|:---------|:---------|:-----------|:--------------|:------------------|:---------------|:----------------|
| A      | 2024 to 2026 | GOLDETF  | 2        | 2          | 2             | +434              |                | +405            |
| A      | 2024 to 2026 | SILVERAG | 2        | 2          | 1             | -1,361            |                | -3,086          |
| B      | 2024 to 2026 | GOLDETF  | 3        | 3          | 3             | +380              | +286 to +470   | +286            |
| B      | 2024 to 2026 | SILVERAG | 8        | 8          | 4             | +1,128            | -700 to +3,479 | -1,394          |
| C      | 2024 to 2026 | GOLDETF  | 3        | 3          | 2             | +2,591            | -80 to +5,895  | -80             |
| C      | 2024 to 2026 | SILVERAG | 17       | 8          | 4             | +320              | -684 to +1,336 | -1,269          |

## 2. Where the money goes

| Rs on Rs 1 lakh                      | A, 2015 to 2023   | A, 2024 to 2026   | B, 2015 to 2023   | B, 2024 to 2026   | C, 2015 to 2023   | C, 2024 to 2026   |
|:-------------------------------------|:------------------|:------------------|:------------------|:------------------|:------------------|:------------------|
| gap at the signal                    | +2,801            | +3,457            | +2,844            | +2,973            | +2,740            | +2,822            |
| of it gone when the trade ends       | +1,196            | +1,118            | +1,228            | +1,098            | +1,136            | +684              |
| future against the metal in the fund | -433              | -748              | -80               | +42               | +57               | +126              |
| T-bill interest on the cash          | +417              | +447              | +413              | +446              | +103              | +39               |
| all trading costs                    | -905              | -817              | -907              | -852              | -737              | -726              |
| left                                 | +276              | -7                | +717              | +740              | +543              | +141              |

Only part of the gap goes away while the trade is open: by the time one can sell, some of it is already gone, and a fund that was dear often stays a little dear. In rule A the future takes back what the cash earns, because the next contracts cost more. The trading costs take most of the rest: four trades in and out, plus a change of the contract.

## 3. How firm is it?

Average, range, and episodes with a gain. \* = added after the result was seen, on the advice of the reviewer.

**Rule A**

|                                                       | 2015 to 2023                    | 2024 to 2026                      |
|:------------------------------------------------------|:--------------------------------|:----------------------------------|
| main result                                           | +276 (-193 to +754), 20 of 37   | -7 (-1,548 to +1,478), 11 of 27   |
| without March to May 2020                             | +176 (-311 to +667), 17 of 34   |                                   |
| only days with 50 trades in the ETF                   | +276 (-193 to +754), 20 of 37   | -18 (-1,553 to +1,460), 11 of 27  |
| 2015 to 2020                                          | +549 (-22 to +1,097), 14 of 24  |                                   |
| 2021 to 2023                                          | -229 (-884 to +635), 6 of 13    |                                   |
| without the three storm months                        |                                 | +88 (-1,225 to +1,436), 9 of 22   |
| since 1 April 2026                                    |                                 | -1,645, 0 of 2                    |
| without the three best episodes *                     | +0 (-400 to +410), 17 of 34     | -845 (-2,096 to +305), 8 of 24    |
| closing half hour taken as half of the day's money *  |                                 |                                   |
| costs doubled                                         | -629 (-1,100 to -156), 10 of 37 | -823 (-2,364 to +660), 10 of 27   |
| costs halved *                                        | +728 (+261 to +1,210), 26 of 37 | +402 (-1,132 to +1,893), 13 of 27 |
| future 0.3% dearer in and 0.3% lower out              | -324 (-793 to +154), 11 of 37   | -607 (-2,148 to +878), 11 of 27   |
| price of the future from the morning only             | +282 (-191 to +755), 19 of 37   | -196 (-1,798 to +1,233), 14 of 27 |
| price of the future from the night only               | +296 (-179 to +781), 19 of 37   | +263 (-1,286 to +1,975), 11 of 27 |
| same trades at the night price (old clock)            | +484 (+19 to +930), 22 of 37    | +872 (-705 to +3,190), 12 of 27   |
| another big ETF instead of the future, there and back | +225 (-96 to +565), 19 of 37    | -262 (-517 to +58), 6 of 27       |

**Rule B**

|                                                       | 2015 to 2023                      | 2024 to 2026                      |
|:------------------------------------------------------|:----------------------------------|:----------------------------------|
| main result                                           | +717 (+91 to +1,514), 26 of 38    | +740 (-667 to +2,552), 15 of 33   |
| without March to May 2020                             | +652 (+23 to +1,480), 24 of 36    |                                   |
| only days with 50 trades in the ETF                   | +715 (+88 to +1,514), 26 of 38    | +740 (-667 to +2,552), 15 of 33   |
| 2015 to 2020                                          | +1,329 (+528 to +2,447), 17 of 21 |                                   |
| 2021 to 2023                                          | -40 (-708 to +817), 9 of 17       |                                   |
| without the three storm months                        |                                   | +1,163 (-432 to +3,220), 13 of 27 |
| since 1 April 2026                                    |                                   | -711 (-1,208 to -410), 1 of 5     |
| without the three best episodes *                     | +356 (-94 to +868), 23 of 35      | -241 (-1,240 to +676), 12 of 30   |
| closing half hour taken as half of the day's money *  | +410 (-130 to +1,128), 25 of 44   | -67 (-1,026 to +1,504), 17 of 41  |
| costs doubled                                         | -191 (-827 to +597), 13 of 38     | -112 (-1,554 to +1,751), 10 of 33 |
| costs halved *                                        | +1,170 (+545 to +1,974), 28 of 38 | +1,166 (-228 to +2,949), 20 of 33 |
| future 0.3% dearer in and 0.3% lower out              | +117 (-509 to +914), 16 of 38     | +140 (-1,267 to +1,952), 10 of 33 |
| price of the future from the morning only             | +928 (+305 to +1,703), 26 of 38   | +1,253 (+75 to +2,757), 20 of 33  |
| price of the future from the night only               | +492 (-265 to +1,363), 25 of 38   | +92 (-1,785 to +2,478), 9 of 32   |
| same trades at the night price (old clock)            | +665 (-12 to +1,486), 21 of 38    | -81 (-1,555 to +1,488), 12 of 33  |
| another big ETF instead of the future, there and back | +375 (-172 to +1,144), 16 of 38   | -133 (-644 to +775), 7 of 33      |

**Rule C**

|                                                       | 2015 to 2023                      | 2024 to 2026                    |
|:------------------------------------------------------|:----------------------------------|:--------------------------------|
| main result                                           | +543 (+76 to +1,246), 26 of 45    | +141 (-484 to +997), 11 of 34   |
| without March to May 2020                             | +507 (+23 to +1,228), 24 of 43    |                                 |
| only days with 50 trades in the ETF                   | +550 (+81 to +1,255), 26 of 45    | +141 (-484 to +997), 11 of 34   |
| 2015 to 2020                                          | +1,275 (+681 to +2,273), 22 of 25 |                                 |
| 2021 to 2023                                          | -373 (-540 to -151), 4 of 20      |                                 |
| without the three storm months                        |                                   | +203 (-512 to +1,280), 9 of 27  |
| since 1 April 2026                                    |                                   | -422 (-1,017 to +145), 2 of 7   |
| without the three best episodes *                     | +252 (-45 to +602), 23 of 42      | -266 (-613 to +140), 8 of 31    |
| closing half hour taken as half of the day's money *  | +293 (-121 to +855), 24 of 49     | -331 (-723 to +10), 13 of 43    |
| costs doubled                                         | -194 (-657 to +497), 16 of 45     | -585 (-1,233 to +303), 8 of 34  |
| costs halved *                                        | +911 (+439 to +1,626), 33 of 45   | +503 (-109 to +1,347), 18 of 34 |
| future 0.3% dearer in and 0.3% lower out              | -57 (-524 to +646), 16 of 45      | -459 (-1,084 to +397), 8 of 34  |
| price of the future from the morning only             | +703 (+210 to +1,426), 29 of 45   | +537 (-120 to +1,386), 17 of 34 |
| price of the future from the night only               | +366 (-138 to +1,096), 24 of 44   | -395 (-1,201 to +622), 6 of 33  |
| same trades at the night price (old clock)            | +438 (-99 to +1,145), 30 of 45    | +214 (-505 to +1,179), 16 of 34 |
| another big ETF instead of the future, there and back | +185 (-267 to +876), 17 of 45     | -251 (-667 to +506), 3 of 34    |

At Rs 10 lakh: B +386 (-199 to +961) and C +288 (-175 to +844) in 2015 to 2023; the ranges include 0. The result hangs on the costs: at half of them all three rules would have gained in 2015 to 2023. Whoever trades much more cheaply than Rs 1 lakh orders do gets another answer.

"Another big ETF" here means: the holder leaves the dear fund for the most traded other one and comes back 20 days later, paying four times. This is another question than P23, where a buyer simply chooses the other fund, or a holder changes once.

## 4. How good is the price of the future at 3:15 PM?

| metal   | years              | test                                                                    | days   | middle error   | 9 of 10 days below   |
|:--------|:-------------------|:------------------------------------------------------------------------|:-------|:---------------|:---------------------|
| gold    | 2015 to 2023       | last night's price moved to the opening, against the true opening price | 2025   | 0.10%          | 0.39%                |
| gold    | 2015 to 2023       | ratio of the nights before and after, against the true opening          | 1988   | 0.12%          | 0.40%                |
| gold    | 2015 to 2023       | highest price of the early afternoon, against the true one              | 274    | 0.09%          | 0.29%                |
| gold    | 2015 to 2023       | lowest price of the early afternoon, against the true one               | 250    | 0.10%          | 0.26%                |
| gold    | 2015 to 2023       | against MCX's polled metal price of 3:15 PM                             | 1022   | 0.23%          | 0.65%                |
| gold    | 2024 to 2026       | last night's price moved to the opening, against the true opening price | 693    | 0.12%          | 0.52%                |
| gold    | 2024 to 2026       | ratio of the nights before and after, against the true opening          | 689    | 0.12%          | 0.48%                |
| gold    | 2024 to 2026       | highest price of the early afternoon, against the true one              | 82     | 0.12%          | 0.30%                |
| gold    | 2024 to 2026       | lowest price of the early afternoon, against the true one               | 105    | 0.11%          | 0.37%                |
| gold    | 2024 to 2026       | against MCX's polled metal price of 3:15 PM                             | 340    | 0.26%          | 0.75%                |
| gold    | three storm months | last night's price moved to the opening, against the true opening price | 58     | 0.23%          | 1.23%                |
| gold    | three storm months | ratio of the nights before and after, against the true opening          | 58     | 0.25%          | 1.23%                |
| gold    | three storm months | highest price of the early afternoon, against the true one              | 6      | 0.15%          | 0.29%                |
| gold    | three storm months | lowest price of the early afternoon, against the true one               | 6      | 0.10%          | 0.27%                |
| gold    | three storm months | against MCX's polled metal price of 3:15 PM                             | 25     | 0.42%          | 1.35%                |
| silver  | 2015 to 2023       | last night's price moved to the opening, against the true opening price | 2029   | 0.16%          | 0.62%                |
| silver  | 2015 to 2023       | ratio of the nights before and after, against the true opening          | 1990   | 0.17%          | 0.60%                |
| silver  | 2015 to 2023       | highest price of the early afternoon, against the true one              | 285    | 0.16%          | 0.45%                |
| silver  | 2015 to 2023       | lowest price of the early afternoon, against the true one               | 270    | 0.15%          | 0.49%                |
| silver  | 2015 to 2023       | against MCX's polled metal price of 3:15 PM                             | 1194   | 0.38%          | 0.95%                |
| silver  | 2024 to 2026       | last night's price moved to the opening, against the true opening price | 692    | 0.23%          | 1.10%                |
| silver  | 2024 to 2026       | ratio of the nights before and after, against the true opening          | 687    | 0.24%          | 1.05%                |
| silver  | 2024 to 2026       | highest price of the early afternoon, against the true one              | 99     | 0.23%          | 0.58%                |
| silver  | 2024 to 2026       | lowest price of the early afternoon, against the true one               | 87     | 0.23%          | 0.75%                |
| silver  | 2024 to 2026       | against MCX's polled metal price of 3:15 PM                             | 398    | 0.54%          | 1.63%                |
| silver  | three storm months | last night's price moved to the opening, against the true opening price | 56     | 0.44%          | 2.13%                |
| silver  | three storm months | ratio of the nights before and after, against the true opening          | 56     | 0.66%          | 3.13%                |
| silver  | three storm months | highest price of the early afternoon, against the true one              | 10     | 0.72%          | 2.57%                |
| silver  | three storm months | lowest price of the early afternoon, against the true one               | 8      | 0.36%          | 1.84%                |
| silver  | three storm months | against MCX's polled metal price of 3:15 PM                             | 48     | 1.74%          | 4.24%                |

The mark was a middle error clearly below the gap of 2%, target 0.3%. Gold and silver are below it in all years; in the three storm months silver is not, and single silver trades of those weeks can be wrong by 2% and more. Dukascopy and HistData show the same prices minute by minute (112 metal-days, middle difference 0.00%). That proves the clock, not the price: the two probably come from the same place. COMEX by the hour (from August 2024) moves with them.

## 5. Creating units: what a market maker could have earned on paper

Signal before 3:00 PM at least 1% above the metal in the unit; units sold at the close, metal bought at the same hour; 10% of the day's trading in whole blocks; metal at 0.28%.

| cost of a unit            | result                            | years                                       | metal   | fund-days   | episodes   | with a gain   | Rs on Rs 1 lakh   | range            | worst episode   |
|:--------------------------|:----------------------------------|:--------------------------------------------|:--------|:------------|:-----------|:--------------|:------------------|:-----------------|:----------------|
| metal (rule)              | before costs                      | 2015 to 2023                                | both    | 169         | 25         | 15            | +263              | -284 to +768     | -3,822          |
| metal (rule)              | before costs                      | 2015 to 2023                                | gold    | 110         | 16         | 9             | +251              | -558 to +926     | -3,822          |
| metal (rule)              | before costs                      | 2015 to 2023                                | silver  | 59          | 9          | 6             | +285              | -248 to +823     | -1,046          |
| metal (rule)              | before costs                      | 2024 to 2026                                | both    | 1261        | 47         | 34            | +236              | -120 to +614     | -3,346          |
| metal (rule)              | before costs                      | 2024 to 2026 without the three storm months | both    | 1200        | 44         | 32            | +284              | -64 to +661      | -2,830          |
| metal (rule)              | before costs                      | 2024 to 2026 without the three storm months | gold    | 795         | 27         | 25            | +659              | +454 to +895     | -321            |
| metal (rule)              | before costs                      | 2024 to 2026 without the three storm months | silver  | 405         | 17         | 7             | -313              | -1,007 to +454   | -2,830          |
| metal (rule)              | before costs                      | three storm months, days with units         | both    | 61          | 3          | 2             | -463              | -3,346 to +1,095 | -3,346          |
| metal (rule)              | before costs                      | since 1 April 2026                          | both    | 153         | 16         | 9             | -72               | -430 to +175     | -1,828          |
| metal (rule)              | before costs                      | silver, 9 to 27 October 2025, no proof      | both    | 48          | 1          | 1             | +1,368            |                  | +1,368          |
| metal (rule)              | after costs                       | 2015 to 2023                                | both    | 169         | 25         | 4             | -801              | -1,367 to -303   | -4,738          |
| metal (rule)              | after costs                       | 2015 to 2023                                | gold    | 110         | 16         | 2             | -925              | -1,782 to -229   | -4,738          |
| metal (rule)              | after costs                       | 2015 to 2023                                | silver  | 59          | 9          | 2             | -579              | -1,055 to -39    | -1,718          |
| metal (rule)              | after costs                       | 2024 to 2026                                | both    | 1261        | 47         | 11            | -868              | -1,321 to -405   | -5,816          |
| metal (rule)              | after costs                       | 2024 to 2026 without the three storm months | both    | 1200        | 44         | 11            | -781              | -1,224 to -318   | -5,816          |
| metal (rule)              | after costs                       | 2024 to 2026 without the three storm months | gold    | 795         | 27         | 10            | -293              | -527 to -36      | -1,414          |
| metal (rule)              | after costs                       | 2024 to 2026 without the three storm months | silver  | 405         | 17         | 1             | -1,556            | -2,458 to -610   | -5,816          |
| metal (rule)              | after costs                       | three storm months, days with units         | both    | 61          | 3          | 0             | -2,147            | -5,327 to -8     | -5,327          |
| metal (rule)              | after costs                       | since 1 April 2026                          | both    | 153         | 16         | 0             | -1,106            | -1,567 to -781   | -3,124          |
| metal (rule)              | after costs                       | silver, 9 to 27 October 2025, no proof      | both    | 48          | 1          | 0             | -370              |                  | -370            |
| metal (rule)              | metal a day later, hedged         | 2015 to 2023                                | both    | 151         | 23         | 5             | -575              | -1,010 to -192   | -3,109          |
| metal (rule)              | metal a day later, hedged         | 2015 to 2023                                | gold    | 98          | 14         | 2             | -825              | -1,447 to -326   | -3,109          |
| metal (rule)              | metal a day later, hedged         | 2015 to 2023                                | silver  | 53          | 9          | 3             | -186              | -511 to +217     | -1,038          |
| metal (rule)              | metal a day later, hedged         | 2024 to 2026                                | both    | 1149        | 43         | 10            | -783              | -1,183 to -384   | -5,768          |
| metal (rule)              | metal a day later, hedged         | 2024 to 2026 without the three storm months | both    | 1089        | 40         | 9             | -711              | -1,042 to -336   | -4,805          |
| metal (rule)              | metal a day later, hedged         | 2024 to 2026 without the three storm months | gold    | 729         | 24         | 8             | -216              | -486 to +79      | -1,787          |
| metal (rule)              | metal a day later, hedged         | 2024 to 2026 without the three storm months | silver  | 360         | 16         | 1             | -1,454            | -2,176 to -652   | -4,805          |
| metal (rule)              | metal a day later, hedged         | three storm months, days with units         | both    | 60          | 3          | 1             | -1,737            | -5,768 to +825   | -5,768          |
| metal (rule)              | metal a day later, hedged         | since 1 April 2026                          | both    | 143         | 15         | 1             | -1,138            | -1,468 to -858   | -3,084          |
| metal (rule)              | metal a day later, hedged         | silver, 9 to 27 October 2025, no proof      | both    | 48          | 1          | 0             | -1,097            |                  | -1,097          |
| dearer of NAV and metal * | before costs                      | 2015 to 2023                                | both    | 81          | 16         | 9             | +404              | -108 to +911     | -1,046          |
| dearer of NAV and metal * | before costs                      | 2015 to 2023                                | gold    | 60          | 11         | 6             | +506              | -29 to +1,013    | -483            |
| dearer of NAV and metal * | before costs                      | 2015 to 2023                                | silver  | 21          | 5          | 3             | +179              | -649 to +1,289   | -1,046          |
| dearer of NAV and metal * | before costs                      | 2024 to 2026                                | both    | 463         | 46         | 31            | +36               | -344 to +410     | -3,346          |
| dearer of NAV and metal * | before costs                      | 2024 to 2026 without the three storm months | both    | 425         | 44         | 30            | +92               | -265 to +459     | -2,830          |
| dearer of NAV and metal * | before costs                      | 2024 to 2026 without the three storm months | gold    | 283         | 24         | 22            | +469              | +257 to +719     | -451            |
| dearer of NAV and metal * | before costs                      | 2024 to 2026 without the three storm months | silver  | 142         | 20         | 8             | -360              | -1,056 to +277   | -2,830          |
| dearer of NAV and metal * | before costs                      | three storm months, days with units         | both    | 38          | 2          | 1             | -1,207            |                  | -3,346          |
| dearer of NAV and metal * | before costs                      | since 1 April 2026                          | both    | 101         | 13         | 6             | -422              | -926 to -71      | -1,965          |
| dearer of NAV and metal * | before costs                      | silver, 9 to 27 October 2025, no proof      | both    | 48          | 1          | 1             | +1,340            |                  | +1,340          |
| dearer of NAV and metal * | after costs, sold in small orders | 2015 to 2023                                | both    | 81          | 16         | 5             | -112              | -602 to +377     | -1,488          |
| dearer of NAV and metal * | after costs, sold in small orders | 2015 to 2023                                | gold    | 60          | 11         | 4             | -32               | -530 to +455     | -1,006          |
| dearer of NAV and metal * | after costs, sold in small orders | 2015 to 2023                                | silver  | 21          | 5          | 1             | -287              | -1,124 to +828   | -1,488          |
| dearer of NAV and metal * | after costs, sold in small orders | 2024 to 2026                                | both    | 463         | 46         | 15            | -449              | -826 to -77      | -3,844          |
| dearer of NAV and metal * | after costs, sold in small orders | 2024 to 2026 without the three storm months | both    | 425         | 44         | 14            | -392              | -746 to -26      | -3,366          |
| dearer of NAV and metal * | after costs, sold in small orders | 2024 to 2026 without the three storm months | gold    | 283         | 24         | 10            | +8                | -202 to +256     | -893            |
| dearer of NAV and metal * | after costs, sold in small orders | 2024 to 2026 without the three storm months | silver  | 142         | 20         | 4             | -872              | -1,563 to -236   | -3,366          |
| dearer of NAV and metal * | after costs, sold in small orders | three storm months, days with units         | both    | 38          | 2          | 1             | -1,712            |                  | -3,844          |
| dearer of NAV and metal * | after costs, sold in small orders | since 1 April 2026                          | both    | 101         | 13         | 0             | -891              | -1,402 to -530   | -2,491          |
| dearer of NAV and metal * | after costs, sold in small orders | silver, 9 to 27 October 2025, no proof      | both    | 48          | 1          | 1             | +840              |                  | +840            |

\* Added after the result was seen (D-090). Indian metal was often cheaper than import cost, but the fund takes only bars of the London standard. So a unit costs the dearer of the two, and most "gaps" of 2024 and 2025 were no premium.

- **By the written mark this is a no as well.** On the days with a signal, on average little was left at the close, and selling a tenth of a day's trading in one order costs more than that. That cost is scaled up from orders of Rs 1 lakh and uncertain, so do not quote the loss. The no does not depend on it: the lines "sold in small orders" show the kind case, and they are not reliably positive either.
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

One block is 1 kg of gold (GOLDETF) or 30 kg of silver (SILVERAG). The range comes from two rough ways, the order book and a whole day's trading; a crowd that goes on buying needs more. **On 31 of 40 dear days of GOLDETF up to 2024 a single block of 1 kg was enough by both ways.** On 23 July 2024 the import duty was cut during the day, so price and value of that day (and the days around it) do not describe the same moment. The dear days of a quiet market point to a missing seller of one block, not to missing metal. January 2026 was another matter.

## 7. What is left for whoever asks "can I make money from this?"

- **Buyers:** choose the other fund (P23, `reports/afternoon/afternoon_tests.md`).
- **Holders of a dear fund:** changing into the future is not proven to pay. If at all, on the same day and in gold, not a day later. Watch it live before anybody trades it.
- **The fund house:** no trading gain to promise, but in quiet markets very few blocks keep the price at its value.

Model estimate for internal research. Not investment advice.
