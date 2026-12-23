# Replay: COMEX-London gold dislocation

Model estimate for internal research. Not investment advice.

Incident `INC-US-2020-GOLD-EFP`, start 23 Mar 2020. Days shown: 24 Feb 2020 to 30 Apr 2020. Forecasts are those made each evening after the close, with the information of that evening.

## In short

- None of the 3 funds with data had a lasting breakdown that began in this window. The largest gap was in IAU on 13 Mar 2020: the price was 2.5% below NAV, which is 2.6% cheaper than usual.
- GLD (the most traded fund): WATCH or higher was first shown on 28 Feb 2020 (16 trading days before the start of the incident); HIGH was first shown on 28 Feb 2020 (16 trading days before the start of the incident).
- On the last evening with a forecast before the incident began (20 Mar 2020, 1 trading day before) the system said: level normal, chance of a breakdown within 5 days 1.2% (WATCH begins at 1.6%, HIGH at 4.2%).
- Was it right? WATCH or HIGH was shown on 56 evenings (all funds together); a breakdown began within 5 days after none of them.
- Gap forecast: on 27 days with an unusual gap (all funds together) it gave on average a 99% chance that half of the gap closes within 5 days. That happened on 27 of them (100%), so the forecast was about right.

Notes:

- A day has no breakdown forecast (shown as "-") while a breakdown is running, in the 5 days after it, when price or NAV is missing on the day or on the days needed to check the outcome, or when the fund has too little history. That a breakdown is running is certain only after its third day, so in live use a forecast would still have been shown on its first days.

## All funds

| Fund | First WATCH or higher | First HIGH | Breakdown began | First WATCH came | Highest level on the 5 evenings before | Largest gap to NAV | Day |
|---|---|---|---|---|---|---|---|
| GLD | 28 Feb 2020 | 28 Feb 2020 | none | - | - | -2.6% | 13 Mar 2020 |
| IAU | 28 Feb 2020 | 28 Feb 2020 | none | - | - | -2.5% | 13 Mar 2020 |
| GLDM | 28 Feb 2020 | 28 Feb 2020 | none | - | - | -2.5% | 13 Mar 2020 |

The figure and the day table show GLD and IAU: the most traded fund, and next to it a Mirae fund with a breakdown or, if there is none, the fund with the largest gap (funds with a breakdown first). This choice was made knowing what happened; the table above has every fund.

## Figure

![COMEX-London gold dislocation](INC-US-2020-GOLD-EFP.png)

Red area: the lasting breakdown, which was known only afterwards. Dashed vertical lines: events, on the day they became known; the numbers are in the next table.

## Events

No operational event of these funds became known in this window.

## Day by day: GLD

| Date | Close ($) | NAV ($) | Gap to NAV, % | Chance of a breakdown in 1 / 3 / 5 days, % | Level | Chance the gap closes in 1 / 3 / 5 days, % | Cause (a hint) | Future against fair value, % | Interest rate in the future minus T-bill rate, % a year | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| 24 Feb 20 | 156.09 | 157.31 | -0.78 | 0.1 / 0.2 / 0.4 | normal | - | The whole market is under stress | +0.04 | +6.66 |  |
| 25 Feb 20 | 153.30 | 155.30 | -1.29 | 0.3 / 0.9 / 1.5 | normal | 76.1 / 96.9 / 98.3 | The whole market is under stress | -0.21 | -76.70 |  |
| 26 Feb 20 | 153.97 | 153.85 | +0.08 | 0.1 / 0.2 / 0.4 | normal | - | The whole market is under stress | - | - |  |
| 27 Feb 20 | 154.00 | 155.46 | -0.94 | 0.2 / 0.6 / 1.0 | normal | - | The whole market is under stress | -0.85 | -10.64 |  |
| 28 Feb 20 | 148.38 | 151.49 | -2.05 | 0.9 / 2.7 / 4.4 | HIGH | 57.6 / 93.1 / 96.2 | The whole market is under stress | -2.95 | -38.47 | first HIGH |
| 02 Mar 20 | 149.20 | 150.52 | -0.88 | 0.6 / 1.7 / 2.8 | WATCH | - | The whole market is under stress | -0.55 | -7.96 |  |
| 03 Mar 20 | 153.89 | 152.01 | +1.23 | 0.9 / 2.7 / 4.4 | HIGH | 82.4 / 97.9 / 98.9 | The metal or market behind the fund is under strain | +1.57 | +23.94 |  |
| 04 Mar 20 | 154.16 | 154.49 | -0.21 | 0.3 / 1.0 / 1.6 | WATCH | - | The metal or market behind the fund is under strain | -0.10 | -1.65 |  |
| 05 Mar 20 | 157.49 | 156.16 | +0.85 | 0.6 / 1.7 / 2.8 | WATCH | - | The whole market is under stress | +0.37 | +6.09 |  |
| 06 Mar 20 | 157.55 | 158.42 | -0.55 | 0.3 / 0.9 / 1.4 | normal | - | The whole market is under stress | -0.80 | -13.88 |  |
| 09 Mar 20 | 157.81 | 157.37 | +0.28 | 0.2 / 0.5 / 0.9 | normal | - | The whole market is under stress | +0.10 | +1.97 |  |
| 10 Mar 20 | 154.48 | 155.78 | -0.84 | 0.1 / 0.4 / 0.7 | normal | - | The whole market is under stress | +0.19 | +4.09 |  |
| 11 Mar 20 | 153.93 | 155.60 | -1.07 | 0.6 / 1.6 / 2.7 | WATCH | 77.9 / 97.2 / 98.5 | The whole market is under stress | -0.77 | -17.47 |  |
| 12 Mar 20 | 147.79 | 147.78 | +0.01 | 0.1 / 0.4 / 0.7 | normal | - | The whole market is under stress | +1.17 | +28.41 |  |
| 13 Mar 20 | 143.28 | 147.04 | -2.55 | 0.9 / 2.7 / 4.4 | HIGH | 88.5 / 98.7 / 99.3 | The metal or market behind the fund is under strain | -3.03 | -78.90 | largest gap |
| 16 Mar 20 | 141.64 | 139.96 | +1.20 | 0.9 / 2.7 / 4.4 | HIGH | - | The whole market is under stress | -0.13 | -4.28 |  |
| 17 Mar 20 | 143.56 | 144.53 | -0.67 | 0.6 / 1.7 / 2.8 | WATCH | - | The whole market is under stress | -0.74 | -27.09 |  |
| 18 Mar 20 | 140.70 | 140.95 | -0.18 | 0.3 / 0.9 / 1.4 | normal | - | The metal or market behind the fund is under strain | -1.40 | -56.77 |  |
| 19 Mar 20 | 138.04 | 138.69 | -0.47 | 0.5 / 1.4 / 2.3 | WATCH | - | The metal or market behind the fund is under strain | +0.29 | +13.44 |  |
| 20 Mar 20 | 140.11 | 140.59 | -0.34 | 0.2 / 0.7 / 1.2 | normal | - | The metal or market behind the fund is under strain | -0.70 | -36.33 |  |
| 23 Mar 20 | 146.30 | 143.50 | +1.95 | 0.9 / 2.7 / 4.4 | HIGH | 89.5 / 98.8 / 99.4 | The metal or market behind the fund is under strain | +2.73 | +248.80 | incident starts |
| 24 Mar 20 | 153.40 | 151.06 | +1.55 | 0.9 / 2.7 / 4.4 | HIGH | 77.1 / 97.1 / 98.4 | The metal or market behind the fund is under strain | +3.39 | +412.54 |  |
| 25 Mar 20 | 151.30 | 151.03 | +0.18 | 0.3 / 0.9 / 1.4 | normal | - | The metal or market behind the fund is under strain | +1.67 | +305.21 |  |
| 26 Mar 20 | 153.24 | 153.79 | -0.36 | 0.4 / 1.2 / 1.9 | WATCH | - | The metal or market behind the fund is under strain | +0.94 | +341.64 |  |
| 27 Mar 20 | 152.25 | 152.14 | +0.07 | 0.2 / 0.7 / 1.1 | normal | - | The metal or market behind the fund is under strain | - | - |  |
| 30 Mar 20 | 152.92 | 152.23 | +0.45 | 0.2 / 0.7 / 1.2 | normal | - | The metal or market behind the fund is under strain | +0.23 | +2.85 |  |
| 31 Mar 20 | 148.05 | 151.35 | -2.18 | 0.8 / 2.3 / 3.7 | WATCH | 89.5 / 98.8 / 99.4 | The metal or market behind the fund is under strain | -1.60 | -20.82 |  |
| 01 Apr 20 | 149.45 | 148.30 | +0.78 | 0.6 / 1.7 / 2.8 | WATCH | - | The metal or market behind the fund is under strain | +0.10 | +1.30 |  |
| 02 Apr 20 | 151.90 | 152.08 | -0.12 | 0.3 / 0.9 / 1.4 | normal | - | The metal or market behind the fund is under strain | +0.54 | +7.64 |  |
| 03 Apr 20 | 152.65 | 151.73 | +0.60 | 0.4 / 1.2 / 1.9 | WATCH | - | The fund is hard to trade | +1.27 | +18.55 |  |
| 06 Apr 20 | 156.88 | 155.04 | +1.19 | 0.8 / 2.2 / 3.7 | WATCH | - | The fund is hard to trade | +1.74 | +28.79 |  |
| 07 Apr 20 | 156.04 | 155.13 | +0.59 | 0.2 / 0.7 / 1.2 | normal | - | The fund is hard to trade | +0.93 | +16.24 |  |
| 09 Apr 20 | 158.69 | 158.08 | +0.39 | 0.2 / 0.5 / 0.8 | normal | - | The fund is hard to trade | +3.29 | +63.28 |  |
| 14 Apr 20 | 162.68 | 163.83 | -0.70 | 0.4 / 1.1 / 1.8 | WATCH | - | The fund is hard to trade | +0.84 | +21.89 |  |
| 16 Apr 20 | 161.71 | 162.66 | -0.59 | 0.3 / 0.9 / 1.5 | normal | - | The fund is hard to trade | -0.53 | -16.14 |  |
| 20 Apr 20 | 159.70 | 158.58 | +0.70 | 0.1 / 0.2 / 0.4 | normal | - | The fund is hard to trade | +0.91 | +41.55 |  |
| 22 Apr 20 | 161.73 | 160.87 | +0.53 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | +1.06 | +64.44 |  |
| 24 Apr 20 | 162.64 | 161.37 | +0.79 | 0.1 / 0.2 / 0.4 | normal | - | none stands out | +0.44 | +40.31 |  |
| 28 Apr 20 | 160.84 | 159.07 | +1.11 | 0.1 / 0.4 / 0.6 | normal | - | none stands out | - | - |  |
| 30 Apr 20 | 158.80 | 160.12 | -0.83 | 0.1 / 0.4 / 0.6 | normal | - | none stands out | -1.10 | -14.83 |  |

40 of 48 days are shown: all days up to 10 trading days after the start, days with a note, and an even choice of the later ones.

## Day by day: IAU

| Date | Close ($) | NAV ($) | Gap to NAV, % | Chance of a breakdown in 1 / 3 / 5 days, % | Level | Chance the gap closes in 1 / 3 / 5 days, % | Cause (a hint) | Future against fair value, % | Interest rate in the future minus T-bill rate, % a year | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| 24 Feb 20 | 31.70 | 31.94 | -0.75 | 0.1 / 0.2 / 0.4 | normal | - | The whole market is under stress | +0.04 | +6.66 |  |
| 25 Feb 20 | 31.12 | 31.54 | -1.33 | 0.3 / 0.9 / 1.5 | normal | 69.8 / 95.8 / 97.7 | The whole market is under stress | -0.21 | -76.70 |  |
| 26 Feb 20 | 31.26 | 31.24 | +0.06 | 0.1 / 0.2 / 0.4 | normal | - | The whole market is under stress | - | - |  |
| 27 Feb 20 | 31.24 | 31.56 | -1.01 | 0.3 / 0.9 / 1.5 | normal | - | The whole market is under stress | -0.85 | -10.64 |  |
| 28 Feb 20 | 30.14 | 30.76 | -2.02 | 0.9 / 2.7 / 4.4 | HIGH | 50.0 / 90.9 / 94.9 | The whole market is under stress | -2.95 | -38.47 | first HIGH |
| 02 Mar 20 | 30.30 | 30.56 | -0.85 | 0.6 / 1.7 / 2.8 | WATCH | - | The whole market is under stress | -0.55 | -7.96 |  |
| 03 Mar 20 | 31.24 | 30.86 | +1.23 | 0.9 / 2.7 / 4.4 | HIGH | 83.9 / 98.1 / 99.0 | The metal or market behind the fund is under strain | +1.57 | +23.94 |  |
| 04 Mar 20 | 31.32 | 31.36 | -0.13 | 0.3 / 0.7 / 1.2 | normal | - | The metal or market behind the fund is under strain | -0.10 | -1.65 |  |
| 05 Mar 20 | 31.98 | 31.70 | +0.88 | 0.6 / 1.7 / 2.8 | WATCH | - | The whole market is under stress | +0.37 | +6.09 |  |
| 06 Mar 20 | 32.00 | 32.16 | -0.50 | 0.3 / 0.9 / 1.4 | normal | - | The whole market is under stress | -0.80 | -13.88 |  |
| 09 Mar 20 | 32.08 | 31.96 | +0.38 | 0.2 / 0.7 / 1.2 | normal | - | The whole market is under stress | +0.10 | +1.97 |  |
| 10 Mar 20 | 31.36 | 31.64 | -0.88 | 0.2 / 0.6 / 1.0 | normal | - | The whole market is under stress | +0.19 | +4.09 |  |
| 11 Mar 20 | 31.24 | 31.60 | -1.14 | 0.6 / 1.6 / 2.7 | WATCH | 77.9 / 97.2 / 98.5 | The whole market is under stress | -0.77 | -17.47 |  |
| 12 Mar 20 | 29.98 | 30.00 | -0.07 | 0.2 / 0.5 / 0.9 | normal | - | The whole market is under stress | +1.17 | +28.41 |  |
| 13 Mar 20 | 29.10 | 29.86 | -2.55 | 0.9 / 2.7 / 4.4 | HIGH | 88.5 / 98.7 / 99.3 | The metal or market behind the fund is under strain | -3.03 | -78.90 | largest gap |
| 16 Mar 20 | 28.80 | 28.42 | +1.34 | 0.9 / 2.7 / 4.4 | HIGH | 89.4 / 98.8 / 99.4 | The whole market is under stress | -0.13 | -4.28 |  |
| 17 Mar 20 | 29.20 | 29.34 | -0.48 | 0.5 / 1.4 / 2.3 | WATCH | - | The whole market is under stress | -0.74 | -27.09 |  |
| 18 Mar 20 | 28.52 | 28.62 | -0.35 | 0.4 / 1.2 / 1.9 | WATCH | - | The metal or market behind the fund is under strain | -1.40 | -56.77 |  |
| 19 Mar 20 | 28.06 | 28.16 | -0.36 | 0.4 / 1.2 / 1.9 | WATCH | - | The metal or market behind the fund is under strain | +0.29 | +13.44 |  |
| 20 Mar 20 | 28.46 | 28.54 | -0.28 | 0.2 / 0.7 / 1.2 | normal | - | The metal or market behind the fund is under strain | -0.70 | -36.33 |  |
| 23 Mar 20 | 29.70 | 29.14 | +1.92 | 0.9 / 2.7 / 4.4 | HIGH | 89.5 / 98.8 / 99.4 | The metal or market behind the fund is under strain | +2.73 | +248.80 | incident starts |
| 24 Mar 20 | 31.04 | 30.68 | +1.17 | 0.9 / 2.7 / 4.4 | HIGH | - | The metal or market behind the fund is under strain | +3.39 | +412.54 |  |
| 25 Mar 20 | 30.70 | 30.66 | +0.13 | 0.2 / 0.7 / 1.1 | normal | - | The metal or market behind the fund is under strain | +1.67 | +305.21 |  |
| 26 Mar 20 | 31.14 | 31.22 | -0.26 | 0.4 / 1.2 / 1.9 | WATCH | - | The metal or market behind the fund is under strain | +0.94 | +341.64 |  |
| 27 Mar 20 | 30.90 | 30.90 | +0.00 | 0.2 / 0.7 / 1.1 | normal | - | The metal or market behind the fund is under strain | - | - |  |
| 30 Mar 20 | 30.98 | 30.92 | +0.19 | 0.1 / 0.2 / 0.4 | normal | - | The metal or market behind the fund is under strain | +0.23 | +2.85 |  |
| 31 Mar 20 | 30.14 | 30.74 | -1.95 | 0.8 / 2.3 / 3.7 | WATCH | 89.2 / 98.8 / 99.3 | The metal or market behind the fund is under strain | -1.60 | -20.82 |  |
| 01 Apr 20 | 30.34 | 30.12 | +0.73 | 0.5 / 1.4 / 2.3 | WATCH | - | The metal or market behind the fund is under strain | +0.10 | +1.30 |  |
| 02 Apr 20 | 30.84 | 30.88 | -0.13 | 0.3 / 0.9 / 1.4 | normal | - | The metal or market behind the fund is under strain | +0.54 | +7.64 |  |
| 03 Apr 20 | 31.06 | 30.82 | +0.78 | 0.4 / 1.2 / 1.9 | WATCH | - | The metal or market behind the fund is under strain | +1.27 | +18.55 |  |
| 06 Apr 20 | 31.88 | 31.48 | +1.27 | 0.8 / 2.2 / 3.7 | WATCH | - | The fund is hard to trade | +1.74 | +28.79 |  |
| 07 Apr 20 | 31.76 | 31.50 | +0.83 | 0.3 / 0.9 / 1.4 | normal | - | The metal or market behind the fund is under strain | +0.93 | +16.24 |  |
| 09 Apr 20 | 32.18 | 32.10 | +0.25 | 0.1 / 0.4 / 0.6 | normal | - | The metal or market behind the fund is under strain | +3.29 | +63.28 |  |
| 14 Apr 20 | 33.08 | 33.28 | -0.60 | 0.3 / 0.9 / 1.5 | normal | - | The fund is hard to trade | +0.84 | +21.89 |  |
| 16 Apr 20 | 32.82 | 33.04 | -0.67 | 0.3 / 0.9 / 1.5 | normal | - | The fund is hard to trade | -0.53 | -16.14 |  |
| 20 Apr 20 | 32.46 | 32.20 | +0.81 | 0.1 / 0.3 / 0.5 | normal | - | The fund is hard to trade | +0.91 | +41.55 |  |
| 22 Apr 20 | 32.80 | 32.68 | +0.37 | 0.1 / 0.2 / 0.3 | normal | - | The fund is hard to trade | +1.06 | +64.44 |  |
| 24 Apr 20 | 33.00 | 32.78 | +0.67 | 0.1 / 0.2 / 0.4 | normal | - | The fund is hard to trade | +0.44 | +40.31 |  |
| 28 Apr 20 | 32.68 | 32.30 | +1.18 | 0.3 / 1.0 / 1.6 | normal | - | The fund is hard to trade | - | - |  |
| 30 Apr 20 | 32.22 | 32.52 | -0.92 | 0.2 / 0.6 / 1.0 | normal | - | none stands out | -1.10 | -14.83 |  |

40 of 48 days are shown: all days up to 10 trading days after the start, days with a note, and an even choice of the later ones.

## What the system said, in full

**GLD, 28 Feb 2020: the first evening with HIGH**

> GLD: HIGH level for a lasting breakdown. Chance that one starts: under 1% within 1 day, 3% within 3 days, 4% within 5 days.
>
> Why:
>
> - The largest gap of the last 5 days was 107% of the size that counts as a breakdown: raises the risk.
> - World stock markets are more nervous than usual (7.2 usual swings above normal): raises the risk.
>
> Likely cause: the whole market is under stress; also the metal or market behind the fund is under strain.
>
> Before: Of 1,311 earlier HIGH days, 11 (1%) had a breakdown start within 5 days. In the 3 years before this day: 1 of 154. All earlier days together: 0.1%.
>
> Compare: Closest known incident: Indian gold ETFs 2 to 3% below NAV, 2015 to 2016 (began Jun 2015).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> GLD: the price against NAV is 2.1% ($214 on $10,000) lower than usual. Chance that half of this gap closes: 58% within 1 day, 93% within 3 days, 96% within 5 days.
>
> Why:
>
> - Over the last 20 days, 78% of a gap was usually still there the next day, high for a day with an unusual gap: speaks against closing.
> - A one-day move large enough to halve this gap came on 2% of the last 60 days, low for a day with an unusual gap: speaks against closing.
> - Funds of its kind have been about 0.4% ($42 on $10,000) away from their usual level over the last 20 days, high for a day with an unusual gap: speaks against closing.
>
> Likely cause: the whole market is under stress; also the metal or market behind the fund is under strain.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 1910 of 1913 earlier cases (100%). In the 3 years before this day: 703 of 703.
>
> Compare: Closest past day: USO, 12 Nov 2018, 1.7% ($173 on $10,000) lower than usual. It closed by half within 5 days. Of the 20 most similar past days, 20 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

**GLD, 13 Mar 2020: the day of the largest gap**

> GLD: HIGH level for a lasting breakdown. Chance that one starts: under 1% within 1 day, 3% within 3 days, 4% within 5 days.
>
> Why:
>
> - The largest gap of the last 5 days was 130% of the size that counts as a breakdown: raises the risk.
> - World stock markets are more nervous than usual (5.4 usual swings above normal): raises the risk.
>
> Likely cause: the metal or market behind the fund is under strain; also the whole market is under stress.
>
> Before: Of 1,331 earlier HIGH days, 11 (1%) had a breakdown start within 5 days. In the 3 years before this day: 1 of 174. All earlier days together: 0.1%.
>
> Compare: Closest known incident: Indian gold ETFs 2 to 3% below NAV, 2015 to 2016 (began Jun 2015).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> GLD: the price against NAV is 2.6% ($261 on $10,000) lower than usual. Chance that half of this gap closes: 88% within 1 day, 99% within 3 days, over 99% within 5 days.
>
> Why:
>
> - The gap is new: yesterday less than half of it was there: speaks for closing.
> - 98% of the gap appeared today: speaks for closing.
> - Metal in India is 0.6 usual swings dearer than normal against its import cost, the other side of this gap: speaks for closing.
>
> Likely cause: the metal or market behind the fund is under strain; also the whole market is under stress.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 1945 of 1948 earlier cases (100%). In the 3 years before this day: 726 of 726.
>
> Compare: Closest past day: GLD, 25 Sep 2019, 1.6% ($160 on $10,000) lower than usual. It closed by half within 5 days. Of the 20 most similar past days, 20 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

**GLD, 20 Mar 2020: the evening before the incident began**

> GLD: normal level for a lasting breakdown. Chance that one starts: under 1% within 1 day, under 1% within 3 days, 1% within 5 days.
>
> Why:
>
> - The largest gap of the last 5 days was 57% of the size that counts as a breakdown: raises the risk.
> - World stock markets are more nervous than usual (4.3 usual swings above normal): raises the risk.
>
> Likely cause: the metal or market behind the fund is under strain; also the whole market is under stress.
>
> Before: Of 84,183 earlier normal days, 91 (0%) had a breakdown start within 5 days. In the 3 years before this day: 35 of 28,813. All earlier days together: 0.1%.
>
> Compare: Closest known incident: May 2011 silver crash and SLV discount (began May 2011).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

**IAU, 28 Feb 2020: the first evening with HIGH**

> IAU: HIGH level for a lasting breakdown. Chance that one starts: under 1% within 1 day, 3% within 3 days, 4% within 5 days.
>
> Why:
>
> - The largest gap of the last 5 days was 104% of the size that counts as a breakdown: raises the risk.
> - World stock markets are more nervous than usual (7.2 usual swings above normal): raises the risk.
>
> Likely cause: the whole market is under stress; also the metal or market behind the fund is under strain.
>
> Before: Of 1,311 earlier HIGH days, 11 (1%) had a breakdown start within 5 days. In the 3 years before this day: 1 of 154. All earlier days together: 0.1%.
>
> Compare: Closest known incident: Indian gold ETFs 2 to 3% below NAV, 2015 to 2016 (began Jun 2015).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> IAU: the price against NAV is 2.1% ($208 on $10,000) lower than usual. Chance that half of this gap closes: 50% within 1 day, 91% within 3 days, 95% within 5 days.
>
> Why:
>
> - Over the last 20 days, 76% of a gap was usually still there the next day, high for a day with an unusual gap: speaks against closing.
> - A one-day move large enough to halve this gap came on 2% of the last 60 days, low for a day with an unusual gap: speaks against closing.
> - Funds of its kind have been about 0.4% ($42 on $10,000) away from their usual level over the last 20 days, high for a day with an unusual gap: speaks against closing.
>
> Likely cause: the whole market is under stress; also the metal or market behind the fund is under strain.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 1910 of 1913 earlier cases (100%). In the 3 years before this day: 703 of 703.
>
> Compare: Closest past day: GLD, 05 May 2011, 2.6% ($263 on $10,000) lower than usual. It closed by half within 5 days. Of the 20 most similar past days, 20 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

**IAU, 13 Mar 2020: the day of the largest gap**

> IAU: HIGH level for a lasting breakdown. Chance that one starts: under 1% within 1 day, 3% within 3 days, 4% within 5 days.
>
> Why:
>
> - The largest gap of the last 5 days was 131% of the size that counts as a breakdown: raises the risk.
> - World stock markets are more nervous than usual (5.4 usual swings above normal): raises the risk.
>
> Likely cause: the metal or market behind the fund is under strain; also the whole market is under stress.
>
> Before: Of 1,331 earlier HIGH days, 11 (1%) had a breakdown start within 5 days. In the 3 years before this day: 1 of 174. All earlier days together: 0.1%.
>
> Compare: Closest known incident: Indian gold ETFs 2 to 3% below NAV, 2015 to 2016 (began Jun 2015).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> IAU: the price against NAV is 2.6% ($261 on $10,000) lower than usual. Chance that half of this gap closes: 88% within 1 day, 99% within 3 days, over 99% within 5 days.
>
> Why:
>
> - The gap is new: yesterday less than half of it was there: speaks for closing.
> - 95% of the gap appeared today: speaks for closing.
> - Metal in India is 0.6 usual swings dearer than normal against its import cost, the other side of this gap: speaks for closing.
>
> Likely cause: the metal or market behind the fund is under strain; also the whole market is under stress.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 1945 of 1948 earlier cases (100%). In the 3 years before this day: 726 of 726.
>
> Compare: Closest past day: GLD, 25 Sep 2019, 1.6% ($160 on $10,000) lower than usual. It closed by half within 5 days. Of the 20 most similar past days, 20 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

**IAU, 20 Mar 2020: the evening before the incident began**

> IAU: normal level for a lasting breakdown. Chance that one starts: under 1% within 1 day, under 1% within 3 days, 1% within 5 days.
>
> Why:
>
> - The largest gap of the last 5 days was 64% of the size that counts as a breakdown: raises the risk.
> - World stock markets are more nervous than usual (4.3 usual swings above normal): raises the risk.
>
> Likely cause: the metal or market behind the fund is under strain; also the whole market is under stress.
>
> Before: Of 84,183 earlier normal days, 91 (0%) had a breakdown start within 5 days. In the 3 years before this day: 35 of 28,813. All earlier days together: 0.1%.
>
> Compare: Closest known incident: May 2011 silver crash and SLV discount (began May 2011).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

Model estimate for internal research. Not investment advice.
