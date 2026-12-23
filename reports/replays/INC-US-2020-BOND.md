# Replay: March 2020 bond-ETF discounts

Model estimate for internal research. Not investment advice.

Incident `INC-US-2020-BOND`, start 09 Mar 2020. Days shown: 07 Feb 2020 to 26 Mar 2020. Forecasts are those made each evening after the close, with the information of that evening.

## In short

- 6 of 7 funds with data had a lasting breakdown between price and NAV that began in this window (7 in all). The first began on 09 Mar 2020 (EMB). The largest gap was in EMB on 18 Mar 2020: the price was 7.7% below NAV, which is 8.0% cheaper than usual.
- HYG (the most traded fund): WATCH or higher was first shown on 13 Mar 2020 (7 trading days before its breakdown began); HIGH was never shown.
- On the last evening with a forecast before the breakdown of HYG began (23 Mar 2020, 1 trading day before) the system said: level normal, chance of a breakdown within 5 days 0.9% (WATCH begins at 1.6%, HIGH at 4.2%).
- Was it right? Of the 7 breakdowns, 6 had WATCH or HIGH on at least one of the 5 evenings before, 1 came without a warning. WATCH or HIGH was shown on 26 evenings (all funds together); a breakdown began within 5 days after 15 of them.
- Gap forecast: on 111 days with an unusual gap (all funds together) it gave on average a 88% chance that half of the gap closes within 5 days. That happened on 97 of them (87%), so the forecast was about right.

Notes:

- Caution for LQD, HYG: in at least one breakdown most of the gap disappears against the NAV of the next day, so it may come from the time difference between price and NAV.
- A day has no breakdown forecast (shown as "-") while a breakdown is running, in the 5 days after it, when price or NAV is missing on the day or on the days needed to check the outcome, or when the fund has too little history. That a breakdown is running is certain only after its third day, so in live use a forecast would still have been shown on its first days.

## All funds

| Fund | First WATCH or higher | First HIGH | Breakdown began | First WATCH came | Highest level on the 5 evenings before | Largest gap to NAV | Day |
|---|---|---|---|---|---|---|---|
| LQD | 11 Mar 2020 | 11 Mar 2020 | 17 Mar 2020 (+1 more) | 4 trading days before | HIGH | -5.1% | 19 Mar 2020 |
| HYG | 13 Mar 2020 | - | 24 Mar 2020 | 7 trading days before | WATCH | +3.3% | 26 Mar 2020 |
| JNK | 09 Mar 2020 | 26 Mar 2020 | none | - | - | +2.4% | 26 Mar 2020 |
| MUB | 12 Mar 2020 | 12 Mar 2020 | 18 Mar 2020 | 4 trading days before | HIGH | -5.8% | 18 Mar 2020 |
| EMB | - | - | 09 Mar 2020 | - | normal | -7.7% | 18 Mar 2020 |
| BKLN | 11 Mar 2020 | 11 Mar 2020 | 19 Mar 2020 | 6 trading days before | HIGH | -3.9% | 23 Mar 2020 |
| AGG | 11 Mar 2020 | - | 12 Mar 2020 | 1 trading day before | WATCH | -4.4% | 12 Mar 2020 |

No price and NAV in this window: BND.

The figure and the day table show HYG and EMB: the most traded fund, and next to it a Mirae fund with a breakdown or, if there is none, the fund with the largest gap (funds with a breakdown first). This choice was made knowing what happened; the table above has every fund.

## Figure

![March 2020 bond-ETF discounts](INC-US-2020-BOND.png)

Red area: the lasting breakdown, which was known only afterwards. Dashed vertical lines: events, on the day they became known; the numbers are in the next table.

## Events

No operational event of these funds became known in this window.

## Day by day: HYG

| Date | Close ($) | NAV ($) | Gap to NAV, % | Chance of a breakdown in 1 / 3 / 5 days, % | Level | Chance the gap closes in 1 / 3 / 5 days, % | Cause (a hint) | Note |
|---|---|---|---|---|---|---|---|---|
| 07 Feb 20 | 87.97 | 87.80 | +0.19 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 10 Feb 20 | 88.09 | 87.79 | +0.34 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 11 Feb 20 | 88.15 | 88.06 | +0.10 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 12 Feb 20 | 88.38 | 88.19 | +0.22 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 13 Feb 20 | 88.41 | 88.22 | +0.22 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 14 Feb 20 | 88.40 | 88.20 | +0.22 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 18 Feb 20 | 88.22 | 88.19 | +0.04 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 19 Feb 20 | 88.26 | 88.28 | -0.02 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 20 Feb 20 | 88.41 | 88.28 | +0.14 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 21 Feb 20 | 88.33 | 88.22 | +0.12 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 24 Feb 20 | 87.38 | 87.52 | -0.16 | 0.0 / 0.0 / 0.0 | normal | 65.7 / 93.3 / 97.0 | The whole market is under stress |  |
| 25 Feb 20 | 86.77 | 87.27 | -0.58 | 0.0 / 0.0 / 0.0 | normal | 54.4 / 89.7 / 95.2 | The whole market is under stress |  |
| 26 Feb 20 | 86.86 | 87.09 | -0.26 | 0.0 / 0.0 / 0.0 | normal | 36.9 / 81.0 / 90.7 | The whole market is under stress |  |
| 27 Feb 20 | 85.69 | 86.27 | -0.68 | 0.0 / 0.0 / 0.0 | normal | 45.1 / 85.7 / 93.2 | The whole market is under stress |  |
| 28 Feb 20 | 86.04 | 85.68 | +0.42 | 0.0 / 0.0 / 0.0 | normal | - | The whole market is under stress |  |
| 02 Mar 20 | 86.31 | 85.82 | +0.57 | 0.0 / 0.0 / 0.0 | normal | 44.3 / 85.2 / 93.0 | The fund is hard to trade |  |
| 03 Mar 20 | 85.94 | 86.29 | -0.41 | 0.0 / 0.0 / 0.0 | normal | 59.5 / 91.4 / 96.1 | The NAV is out of date |  |
| 04 Mar 20 | 87.12 | 86.79 | +0.38 | 0.0 / 0.0 / 0.0 | normal | - | The NAV is out of date |  |
| 05 Mar 20 | 86.02 | 86.21 | -0.22 | 0.0 / 0.0 / 0.0 | normal | 69.4 / 94.3 / 97.4 | The fund is hard to trade |  |
| 06 Mar 20 | 85.05 | 84.88 | +0.20 | 0.0 / 0.0 / 0.0 | normal | - | The fund is hard to trade |  |
| 09 Mar 20 | 81.39 | 81.84 | -0.54 | 0.0 / 0.0 / 0.0 | normal | 72.8 / 95.1 / 97.8 | The fund is hard to trade | incident starts |
| 10 Mar 20 | 82.64 | 82.40 | +0.29 | 0.0 / 0.0 / 0.0 | normal | - | The fund is hard to trade |  |
| 11 Mar 20 | 80.84 | 81.32 | -0.58 | 0.0 / 0.0 / 0.0 | normal | 72.8 / 95.1 / 97.8 | The fund is hard to trade |  |
| 12 Mar 20 | 77.61 | 78.40 | -1.01 | 0.3 / 0.8 / 1.3 | normal | 63.9 / 92.8 / 96.7 | The fund is hard to trade |  |
| 13 Mar 20 | 80.05 | 78.97 | +1.37 | 0.4 / 1.1 / 1.8 | WATCH | 76.5 / 95.9 / 98.2 | The fund is hard to trade |  |
| 16 Mar 20 | 75.65 | 75.83 | -0.24 | 0.2 / 0.5 / 0.8 | normal | - | The fund is hard to trade |  |
| 17 Mar 20 | 76.36 | 75.42 | +1.25 | 0.4 / 1.1 / 1.8 | WATCH | 79.4 / 96.5 / 98.5 | The fund is hard to trade |  |
| 18 Mar 20 | 72.99 | 72.72 | +0.37 | 0.1 / 0.3 / 0.6 | normal | - | The fund is hard to trade |  |
| 19 Mar 20 | 71.35 | 70.75 | +0.85 | 0.2 / 0.6 / 0.9 | normal | 73.3 / 95.2 / 97.9 | The fund is hard to trade |  |
| 20 Mar 20 | 69.75 | 70.65 | -1.28 | 0.4 / 1.1 / 1.8 | WATCH | 74.2 / 95.4 / 98.0 | The fund is hard to trade |  |
| 23 Mar 20 | 68.63 | 68.92 | -0.42 | 0.2 / 0.6 / 0.9 | normal | 64.2 / 92.9 / 96.8 | The fund is hard to trade |  |
| 24 Mar 20 | 71.46 | 69.78 | +2.41 | - | - | 73.3 / 95.2 / 97.9 | The fund is hard to trade | breakdown begins |
| 25 Mar 20 | 73.47 | 71.63 | +2.56 | - | - | 58.5 / 91.1 / 95.9 | The fund is hard to trade |  |
| 26 Mar 20 | 76.83 | 74.41 | +3.25 | - | - | 46.5 / 86.4 / 93.6 | The fund is hard to trade | breakdown ends; largest gap |

## Day by day: EMB

| Date | Close ($) | NAV ($) | Gap to NAV, % | Chance of a breakdown in 1 / 3 / 5 days, % | Level | Chance the gap closes in 1 / 3 / 5 days, % | Cause (a hint) | Note |
|---|---|---|---|---|---|---|---|---|
| 07 Feb 20 | 115.72 | 115.40 | +0.27 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 10 Feb 20 | 115.74 | 115.37 | +0.32 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 11 Feb 20 | 115.69 | 115.50 | +0.16 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 12 Feb 20 | 115.86 | 115.63 | +0.20 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 13 Feb 20 | 115.89 | 115.69 | +0.17 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 14 Feb 20 | 116.35 | 116.03 | +0.28 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 18 Feb 20 | 116.45 | 116.18 | +0.24 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 19 Feb 20 | 116.68 | 116.32 | +0.31 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 20 Feb 20 | 116.75 | 116.42 | +0.29 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 21 Feb 20 | 117.01 | 116.74 | +0.24 | 0.0 / 0.0 / 0.0 | normal | - | none stands out |  |
| 24 Feb 20 | 116.50 | 116.57 | -0.06 | 0.0 / 0.0 / 0.0 | normal | - | The whole market is under stress |  |
| 25 Feb 20 | 115.78 | 116.22 | -0.38 | 0.0 / 0.0 / 0.0 | normal | 34.2 / 79.0 / 89.7 | The whole market is under stress |  |
| 26 Feb 20 | 115.72 | 115.79 | -0.06 | 0.0 / 0.0 / 0.0 | normal | - | The whole market is under stress |  |
| 27 Feb 20 | 114.28 | 114.73 | -0.39 | 0.0 / 0.0 / 0.0 | normal | 39.3 / 82.5 / 91.6 | The whole market is under stress |  |
| 28 Feb 20 | 114.12 | 113.96 | +0.14 | 0.0 / 0.0 / 0.0 | normal | - | The whole market is under stress |  |
| 02 Mar 20 | 114.62 | 114.29 | +0.29 | 0.0 / 0.0 / 0.0 | normal | - | The whole market is under stress |  |
| 03 Mar 20 | 115.95 | 115.36 | +0.51 | 0.0 / 0.0 / 0.0 | normal | - | The whole market is under stress |  |
| 04 Mar 20 | 116.81 | 116.29 | +0.45 | 0.0 / 0.0 / 0.0 | normal | - | The whole market is under stress |  |
| 05 Mar 20 | 115.78 | 115.65 | +0.11 | 0.0 / 0.0 / 0.0 | normal | - | The whole market is under stress |  |
| 06 Mar 20 | 115.30 | 115.03 | +0.23 | 0.0 / 0.0 / 0.0 | normal | - | The whole market is under stress |  |
| 09 Mar 20 | 105.96 | 110.35 | -3.98 | - | - | 45.3 / 85.8 / 93.3 | The fund is hard to trade | incident starts; breakdown begins |
| 10 Mar 20 | 107.19 | 109.80 | -2.38 | - | - | 41.0 / 83.5 / 92.1 | The NAV is out of date |  |
| 11 Mar 20 | 102.34 | 107.55 | -4.85 | - | - | 23.1 / 68.6 / 83.4 | The NAV is out of date |  |
| 12 Mar 20 | 97.30 | 102.04 | -4.64 | - | - | 18.3 / 62.0 / 79.0 | The whole market is under stress |  |
| 13 Mar 20 | 100.06 | 102.34 | -2.22 | - | - | 23.0 / 68.5 / 83.4 | The fund is hard to trade |  |
| 16 Mar 20 | 95.44 | 99.39 | -3.98 | - | - | 16.9 / 59.7 / 77.3 | The fund is hard to trade |  |
| 17 Mar 20 | 94.51 | 98.31 | -3.86 | - | - | 16.1 / 58.3 / 76.3 | The fund is hard to trade |  |
| 18 Mar 20 | 85.80 | 92.98 | -7.72 | - | - | 11.8 / 49.2 / 69.1 | The fund is hard to trade | largest gap |
| 19 Mar 20 | 87.98 | 90.21 | -2.47 | - | - | 11.1 / 47.6 / 67.6 | The fund is hard to trade | breakdown ends |
| 20 Mar 20 | 91.09 | 92.60 | -1.63 | - | - | - | - |  |
| 23 Mar 20 | 91.35 | 90.74 | +0.67 | - | - | 23.5 / 69.0 / 83.7 | The fund is hard to trade |  |
| 24 Mar 20 | 94.20 | 92.40 | +1.94 | - | - | 21.8 / 67.0 / 82.4 | The fund is hard to trade |  |
| 25 Mar 20 | 97.98 | 96.11 | +1.95 | - | - | 15.4 / 57.0 / 75.4 | The fund is hard to trade |  |
| 26 Mar 20 | 99.60 | 98.39 | +1.23 | - | - | 13.3 / 52.8 / 72.0 | The fund is hard to trade |  |

## What the system said, in full

**HYG, 23 Mar 2020: the evening before the breakdown began**

> HYG: normal level for a lasting breakdown. Chance that one starts: under 1% within 1 day, under 1% within 3 days, under 1% within 5 days.
>
> Why:
>
> - The largest gap of the last 5 days was 70% of the size that counts as a breakdown: raises the risk.
> - World stock markets are more nervous than usual (3.8 usual swings above normal): raises the risk.
>
> Likely cause: the fund is hard to trade; also the NAV is out of date.
>
> Before: Of 84,211 earlier normal days, 94 (0%) had a breakdown start within 5 days. In the 3 years before this day: 38 of 28,801. All earlier days together: 0.2%.
>
> Compare: Closest known incident: March 2020 bond-ETF discounts (began Mar 2020).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> HYG: the price against NAV is 0.5% ($54 on $10,000) lower than usual. Chance that half of this gap closes: 64% within 1 day, 93% within 3 days, 97% within 5 days.
>
> Why:
>
> - 76% of the recent gaps among funds of its kind closed within 5 days, low for a day with an unusual gap: speaks against closing.
> - None of the gap is new today: speaks against closing.
>
> Likely cause: the fund is hard to trade; also the NAV is out of date.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 1895 of 1955 earlier cases (97%). In the 3 years before this day: 605 of 628.
>
> Compare: Closest past day: TLT, 16 Aug 2007, 0.3% ($35 on $10,000) lower than usual. It closed by half within 5 days. Of the 20 most similar past days, 20 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

**HYG, 26 Mar 2020: the day of the largest gap**

> No breakdown forecast on this day.

<!-- -->

> HYG: the price against NAV is 3.1% ($313 on $10,000) higher than usual. Chance that half of this gap closes: 47% within 1 day, 86% within 3 days, 94% within 5 days.
>
> Why:
>
> - 76% of the recent gaps among funds of its kind closed within 5 days, low for a day with an unusual gap: speaks against closing.
> - 22% of the gap appeared today: speaks against closing.
> - Funds of its kind have been about 1.2% ($117 on $10,000) away from their usual level over the last 20 days, high for a day with an unusual gap: speaks against closing.
>
> Likely cause: the fund is hard to trade; also the NAV is out of date.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 1938 of 1998 earlier cases (97%). In the 3 years before this day: 648 of 671.
>
> Compare: Closest past day: JNK, 29 Dec 2008, 4.8% ($479 on $10,000) higher than usual. It did not close by half within 5 days. Of the 20 most similar past days, 15 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

HYG: HIGH was never shown in this window, so there is no text for a first HIGH evening.

**EMB, 06 Mar 2020: the evening before the breakdown began**

> EMB: normal level for a lasting breakdown. Chance that one starts: under 1% within 1 day, under 1% within 3 days, under 1% within 5 days.
>
> Why:
>
> - The largest gap of the last 60 days was 33% of the size that counts as a breakdown: lowers the risk.
> - World stock markets are more nervous than usual (5.7 usual swings above normal): raises the risk.
>
> Likely cause: the whole market is under stress.
>
> Before: Of 83,878 earlier normal days, 73 (0%) had a breakdown start within 5 days. In the 3 years before this day: 17 of 28,873. All earlier days together: 0.1%.
>
> Compare: Closest known incident: 2008 credit crisis: bond ETF discounts (began Oct 2008).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

**EMB, 18 Mar 2020: the day of the largest gap**

> No breakdown forecast on this day.

<!-- -->

> EMB: the price against NAV is 8.0% ($796 on $10,000) lower than usual. Chance that half of this gap closes: 12% within 1 day, 49% within 3 days, 69% within 5 days.
>
> Why:
>
> - Over the last 60 days, 100% of a gap was usually still there the next day, high for a day with an unusual gap: speaks against closing.
>
> Likely cause: the fund is hard to trade; also the whole market is under stress.
>
> Before: When the forecast was 50 to 70%, the gap closed within 5 days in 31 of 53 earlier cases (58%). In the 3 years before this day: 1 of 1.
>
> Compare: Closest past day: MUB, 20 Jun 2013, 2.3% ($228 on $10,000) lower than usual. It closed by half within 5 days. Of the 20 most similar past days, 16 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

EMB: HIGH was never shown in this window, so there is no text for a first HIGH evening.

Model estimate for internal research. Not investment advice.
