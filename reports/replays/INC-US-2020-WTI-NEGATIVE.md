# Replay: Negative WTI settlement and extreme front-curve contango

Model estimate for internal research. Not investment advice.

Incident `INC-US-2020-WTI-NEGATIVE`, start 20 Apr 2020. Days shown: 20 Mar 2020 to 29 Apr 2020. Forecasts are those made each evening after the close, with the information of that evening.

## In short

- 2 of 3 funds with data had a lasting breakdown between price and NAV that began in this window (2 in all). The first began on 07 Apr 2020 (USO). The largest gap was in USO on 21 Apr 2020: the price was 36.4% above NAV, which is 36.0% dearer than usual. Already in a breakdown when the window opens: USL, DBO.
- USO (the most traded fund): WATCH or higher was first shown on 20 Mar 2020 (12 trading days before its breakdown began, on the first evening with a forecast in this window, so it may have begun earlier); HIGH was first shown on 20 Mar 2020 (12 trading days before its breakdown began, on the first evening with a forecast in this window, so it may have begun earlier).
- On the last evening with a forecast before the breakdown of USO began (06 Apr 2020, 1 trading day before) the system said: level HIGH, chance of a breakdown within 5 days 10.7% (WATCH begins at 1.6%, HIGH at 4.2%).
- Was it right? Of the 2 breakdowns, 2 had WATCH or HIGH on at least one of the 5 evenings before, 0 came without a warning. WATCH or HIGH was shown on 30 evenings (all funds together); a breakdown began within 5 days after 6 of them.
- Gap forecast: on 29 days with an unusual gap (all funds together) it gave on average a 92% chance that half of the gap closes within 5 days. That happened on 28 of them (97%), so the forecast was about right.

Notes:

- A day has no breakdown forecast (shown as "-") while a breakdown is running, in the 5 days after it, when price or NAV is missing on the day or on the days needed to check the outcome, or when the fund has too little history. That a breakdown is running is certain only after its third day, so in live use a forecast would still have been shown on its first days.

## All funds

| Fund | First WATCH or higher | First HIGH | Breakdown began | First WATCH came | Highest level on the 5 evenings before | Largest gap to NAV | Day |
|---|---|---|---|---|---|---|---|
| USO | 20 Mar 2020 | 20 Mar 2020 | 07 Apr 2020 | 12 trading days before | HIGH | +36.4% | 21 Apr 2020 |
| USL | 14 Apr 2020 | 14 Apr 2020 | 15 Apr 2020 | 1 trading day before | HIGH | +18.5% | 25 Mar 2020 |
| DBO | 30 Mar 2020 | 30 Mar 2020 | already running | - | - | +4.7% | 21 Apr 2020 |

The figure and the day table show USO and USL: the most traded fund, and next to it a Mirae fund with a breakdown or, if there is none, the fund with the largest gap (funds with a breakdown first). This choice was made knowing what happened; the table above has every fund.

## Figure

![Negative WTI settlement and extreme front-curve contango](INC-US-2020-WTI-NEGATIVE.png)

Red area: the lasting breakdown, which was known only afterwards. Dashed vertical lines: events, on the day they became known; the numbers are in the next table.

## Events

| No. | Became known | Local time | Event | In force from | Funds |
|---|---|---|---|---|---|
| 1 | 20 Apr 2020 | 11:40 | issuer warns of few registered units | 20 Apr 2020 | USO |
| 2 | 21 Apr 2020 | 09:00 | creation of new units suspended | 21 Apr 2020 | USO |

## Day by day: USO

| Date | Close ($) | NAV ($) | Gap to NAV, % | Chance of a breakdown in 1 / 3 / 5 days, % | Level | Chance the gap closes in 1 / 3 / 5 days, % | Cause (a hint) | Future against fair value, % | Interest rate in the future minus T-bill rate, % a year | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| 20 Mar 20 | 39.52 | 37.52 | +5.33 | 2.9 / 8.0 / 12.6 | HIGH | 79.7 / 97.5 / 98.6 | The fund is hard to trade | - | - | first HIGH |
| 23 Mar 20 | 39.04 | 38.72 | +0.83 | 1.5 / 4.4 / 7.0 | HIGH | - | The fund is hard to trade | +0.12 | +1.57 |  |
| 24 Mar 20 | 39.84 | 39.76 | +0.20 | 0.7 / 2.1 / 3.5 | WATCH | - | The fund is hard to trade | +14.17 | +184.70 |  |
| 25 Mar 20 | 40.64 | 40.56 | +0.20 | 0.7 / 2.1 / 3.5 | WATCH | - | The fund is hard to trade | +18.02 | +243.65 |  |
| 26 Mar 20 | 38.64 | 37.44 | +3.21 | 2.9 / 8.0 / 12.6 | HIGH | 79.4 / 97.5 / 98.6 | The fund is hard to trade | +36.15 | +507.45 |  |
| 27 Mar 20 | 35.76 | 35.68 | +0.22 | 0.7 / 2.1 / 3.5 | WATCH | - | The fund is hard to trade | +38.96 | +568.77 |  |
| 30 Mar 20 | 33.84 | 33.28 | +1.68 | 2.9 / 8.0 / 12.6 | HIGH | 75.9 / 96.9 / 98.3 | The fund is hard to trade | +42.48 | +704.79 |  |
| 31 Mar 20 | 33.68 | 33.92 | -0.71 | 1.6 / 4.5 / 7.2 | HIGH | - | The fund is hard to trade | -0.15 | -2.66 |  |
| 01 Apr 20 | 35.04 | 33.68 | +4.04 | 2.9 / 8.0 / 12.6 | HIGH | 79.7 / 97.5 / 98.6 | The fund is hard to trade | +0.14 | +2.59 |  |
| 02 Apr 20 | 40.88 | 42.00 | -2.67 | 2.9 / 8.0 / 12.6 | HIGH | 88.1 / 98.7 / 99.3 | Futures are out of line with the metal | +0.55 | +10.59 |  |
| 03 Apr 20 | 47.20 | 46.96 | +0.51 | 1.0 / 3.0 / 4.9 | HIGH | - | Futures are out of line with the metal | -0.07 | -1.52 |  |
| 06 Apr 20 | 43.84 | 43.20 | +1.48 | 2.4 / 6.8 / 10.7 | HIGH | - | Futures are out of line with the metal | -0.50 | -12.17 |  |
| 07 Apr 20 | 40.72 | 39.20 | +3.88 | - | - | 86.9 / 98.5 / 99.2 | Futures are out of line with the metal | +0.38 | +9.82 | breakdown begins |
| 08 Apr 20 | 42.96 | 41.44 | +3.67 | - | - | 77.1 / 97.1 / 98.4 | Futures are out of line with the metal | +0.48 | +13.35 |  |
| 09 Apr 20 | 39.84 | 38.64 | +3.11 | - | - | 62.3 / 94.3 / 96.8 | The fund is hard to trade | -0.62 | -18.82 |  |
| 13 Apr 20 | 39.44 | 38.88 | +1.44 | - | - | - | - | +0.22 | +9.95 |  |
| 14 Apr 20 | 37.28 | 36.40 | +2.42 | - | - | - | - | -0.20 | -10.61 |  |
| 15 Apr 20 | 35.44 | 34.64 | +2.31 | - | - | - | - | -0.45 | -27.63 |  |
| 16 Apr 20 | 34.88 | 33.92 | +2.83 | - | - | - | - | +0.25 | +18.28 |  |
| 17 Apr 20 | 33.68 | 33.28 | +1.20 | - | - | - | - | -0.22 | -20.07 |  |
| 20 Apr 20 | 30.00 | 27.68 | +8.38 | - | - | 66.1 / 95.1 / 97.3 | New units are blocked | - | - | incident starts; event 1 known |
| 21 Apr 20 | 22.48 | 16.48 | +36.41 | - | - | 25.3 / 77.1 / 86.2 | New units are blocked | - | - | largest gap; event 2 known |
| 22 Apr 20 | 20.08 | 18.48 | +8.66 | - | - | 26.6 / 78.3 / 87.0 | New units are blocked | +1.02 | +13.77 |  |
| 23 Apr 20 | 21.12 | 19.44 | +8.64 | - | - | 26.6 / 78.3 / 87.0 | New units are blocked | +9.55 | +134.11 |  |
| 24 Apr 20 | 20.56 | 19.44 | +5.76 | - | - | 26.6 / 78.3 / 87.0 | New units are blocked | +5.93 | +86.63 |  |
| 27 Apr 20 | 17.52 | 16.64 | +5.29 | - | - | 26.6 / 78.3 / 87.0 | New units are blocked | +5.01 | +83.04 |  |
| 28 Apr 20 | 17.04 | 16.32 | +4.41 | - | - | - | - | -0.49 | -8.53 |  |
| 29 Apr 20 | 18.00 | 17.22 | +4.53 | - | - | - | - | +0.13 | +2.32 | breakdown ends |

## Day by day: USL

| Date | Close ($) | NAV ($) | Gap to NAV, % | Chance of a breakdown in 1 / 3 / 5 days, % | Level | Chance the gap closes in 1 / 3 / 5 days, % | Cause (a hint) | Note |
|---|---|---|---|---|---|---|---|---|
| 20 Mar 20 | 12.56 | 11.20 | +12.14 | - | - | 25.3 / 77.1 / 86.2 | The NAV is out of date |  |
| 23 Mar 20 | 11.61 | 11.69 | -0.68 | - | - | 48.6 / 90.4 / 94.6 | The NAV is out of date |  |
| 24 Mar 20 | 13.00 | 11.97 | +8.60 | - | - | 48.5 / 90.4 / 94.6 | The NAV is out of date |  |
| 25 Mar 20 | 14.70 | 12.41 | +18.45 | - | - | 23.9 / 75.8 / 85.3 | The NAV is out of date | largest gap |
| 26 Mar 20 | 12.48 | 12.09 | +3.23 | - | - | - | - |  |
| 27 Mar 20 | 12.47 | 12.20 | +2.21 | - | - | - | - |  |
| 30 Mar 20 | 12.38 | 12.10 | +2.31 | - | - | - | - |  |
| 31 Mar 20 | 12.27 | 12.16 | +0.90 | - | - | - | - |  |
| 01 Apr 20 | 11.95 | 11.66 | +2.49 | - | - | - | - | breakdown ends |
| 02 Apr 20 | 12.18 | 12.42 | -1.93 | - | - | 64.1 / 94.7 / 97.1 | Futures are out of line with the metal |  |
| 03 Apr 20 | 13.05 | 13.04 | +0.08 | - | - | - | - |  |
| 06 Apr 20 | 13.09 | 12.97 | +0.92 | - | - | - | - |  |
| 07 Apr 20 | 13.01 | 12.92 | +0.70 | - | - | - | - |  |
| 08 Apr 20 | 13.06 | 13.10 | -0.31 | - | - | - | - |  |
| 09 Apr 20 | 12.96 | 12.95 | +0.08 | 0.1 / 0.3 / 0.5 | normal | - | The fund is hard to trade |  |
| 13 Apr 20 | 13.59 | 13.46 | +0.97 | 0.2 / 0.5 / 0.7 | normal | - | The fund is hard to trade |  |
| 14 Apr 20 | 13.56 | 13.32 | +1.80 | 1.1 / 3.2 / 5.2 | HIGH | - | The fund is hard to trade | first HIGH |
| 15 Apr 20 | 12.85 | 12.52 | +2.64 | - | - | - | - | breakdown begins |
| 16 Apr 20 | 12.74 | 12.39 | +2.82 | - | - | - | - |  |
| 17 Apr 20 | 12.66 | 12.44 | +1.77 | - | - | - | - |  |
| 20 Apr 20 | 12.34 | 11.72 | +5.29 | - | - | - | - | incident starts; event 1 known |
| 21 Apr 20 | 10.14 | 9.44 | +7.42 | - | - | 41.5 / 87.6 / 92.9 | A rush of buying or selling | event 2 known |
| 22 Apr 20 | 10.35 | 10.24 | +1.07 | - | - | - | - |  |
| 23 Apr 20 | 10.57 | 10.27 | +2.92 | - | - | - | - |  |
| 24 Apr 20 | 10.35 | 10.20 | +1.47 | - | - | - | - |  |
| 27 Apr 20 | 9.86 | 9.61 | +2.60 | - | - | - | - | breakdown ends |
| 28 Apr 20 | 9.61 | 9.59 | +0.21 | - | - | - | - |  |
| 29 Apr 20 | 9.93 | 9.88 | +0.51 | - | - | - | - |  |

## What the system said, in full

**USO, 20 Mar 2020: the first evening with HIGH**

> USO: HIGH level for a lasting breakdown. Chance that one starts: 3% within 1 day, 8% within 3 days, 13% within 5 days.
>
> Why:
>
> - The largest gap of the last 60 days was 447% of the size that counts as a breakdown: raises the risk.
> - World stock markets are more nervous than usual (4.3 usual swings above normal): raises the risk.
>
> Likely cause: the fund is hard to trade; also the NAV is out of date.
>
> Before: Of 1,357 earlier HIGH days, 16 (1%) had a breakdown start within 5 days. In the 3 years before this day: 6 of 200. All earlier days together: 0.1%.
>
> Compare: Closest known incident: 2013 import curbs and domestic gold premium (began Jul 2013).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> USO: the price against NAV is 5.2% ($524 on $10,000) higher than usual. Chance that half of this gap closes: 80% within 1 day, 98% within 3 days, 99% within 5 days.
>
> Why:
>
> - 98% of the recent gaps among funds of its kind closed within 5 days, low for a day with an unusual gap: speaks against closing.
> - The whole gap appeared today: speaks for closing.
> - Funds of its kind have been about 0.5% ($49 on $10,000) away from their usual level over the last 20 days, high for a day with an unusual gap: speaks against closing.
>
> Likely cause: the fund is hard to trade; also the NAV is out of date.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 1977 of 1981 earlier cases (100%). In the 3 years before this day: 758 of 759.
>
> Compare: Closest past day: UNG, 08 Jul 2009, 1.0% ($102 on $10,000) higher than usual. It did not close by half within 5 days. Of the 20 most similar past days, 19 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

**USO, 06 Apr 2020: the evening before the breakdown began**

> USO: HIGH level for a lasting breakdown. Chance that one starts: 2% within 1 day, 7% within 3 days, 11% within 5 days.
>
> Why:
>
> - The largest gap of the last 60 days was 447% of the size that counts as a breakdown: raises the risk.
> - The market expects larger gold price swings than usual (2.9 usual swings above normal): raises the risk.
>
> Likely cause: futures are out of line with the metal; also the fund is hard to trade.
>
> Before: Of 1,456 earlier HIGH days, 43 (3%) had a breakdown start within 5 days. In the 3 years before this day: 33 of 299. All earlier days together: 0.2%.
>
> Compare: Closest known incident: 2013 import curbs and domestic gold premium (began Jul 2013).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

**USO, 21 Apr 2020: the day of the largest gap**

> No breakdown forecast on this day.

<!-- -->

> USO: the price against NAV is 36.0% ($3,604 on $10,000) higher than usual. Chance that half of this gap closes: 25% within 1 day, 77% within 3 days, 86% within 5 days.
>
> Why:
>
> - Over the last 60 days, 100% of a gap was usually still there the next day, high for a day with an unusual gap: speaks against closing.
> - A one-day move large enough to halve this gap came on 0% of the last 60 days, low for a day with an unusual gap: speaks against closing.
> - Funds of its kind have been about 0.5% ($48 on $10,000) away from their usual level over the last 20 days, high for a day with an unusual gap: speaks against closing.
>
> Likely cause: new units are blocked; also the fund is hard to trade.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 2118 of 2126 earlier cases (100%). In the 3 years before this day: 889 of 894.
>
> Compare: Closest past day: USL, 20 Mar 2020, 12.0% ($1,204 on $10,000) higher than usual. It closed by half within 5 days. Of the 20 most similar past days, 18 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

**USL, 25 Mar 2020: the day of the largest gap**

> No breakdown forecast on this day.

<!-- -->

> USL: the price against NAV is 18.3% ($1,833 on $10,000) higher than usual. Chance that half of this gap closes: 24% within 1 day, 76% within 3 days, 85% within 5 days.
>
> Why:
>
> - Over the last 60 days, 77% of a gap was usually still there the next day, high for a day with an unusual gap: speaks against closing.
> - A one-day move large enough to halve this gap came on 2% of the last 60 days, low for a day with an unusual gap: speaks against closing.
> - Funds of its kind have been about 0.5% ($50 on $10,000) away from their usual level over the last 20 days, high for a day with an unusual gap: speaks against closing.
>
> Likely cause: the NAV is out of date; also the metal or market behind the fund is under strain.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 2007 of 2011 earlier cases (100%). In the 3 years before this day: 788 of 789.
>
> Compare: Closest past day: GSG, 25 Jul 2013, 0.7% ($67 on $10,000) higher than usual. It did not close by half within 5 days. Of the 20 most similar past days, 13 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

**USL, 14 Apr 2020: the evening before the breakdown began and the first evening with HIGH**

> USL: HIGH level for a lasting breakdown. Chance that one starts: 1% within 1 day, 3% within 3 days, 5% within 5 days.
>
> Why:
>
> - The largest gap of the last 60 days was 917% of the size that counts as a breakdown: raises the risk.
> - The market expects larger gold price swings than usual (1.8 usual swings above normal): raises the risk.
>
> Likely cause: the fund is hard to trade; also a rush of buying or selling.
>
> Before: Of 1,495 earlier HIGH days, 43 (3%) had a breakdown start within 5 days. In the 3 years before this day: 33 of 338. All earlier days together: 0.2%.
>
> Compare: Closest known incident: COMEX-London gold dislocation (began Mar 2020).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

Model estimate for internal research. Not investment advice.
