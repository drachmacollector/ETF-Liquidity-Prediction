# Replay: Silver squeeze (near-miss)

Model estimate for internal research. Not investment advice.

Incident `INC-US-2021-SLV`, start 29 Jan 2021. Days shown: 30 Dec 2020 to 05 Feb 2021. Forecasts are those made each evening after the close, with the information of that evening.

## In short

- SLV: no lasting breakdown between price and NAV by our definition (at least 2% and far outside the usual range, for 3 days or more). The largest gap was on 28 Jan 2021: the price was 5.6% above NAV, which is 5.5% dearer than usual.
- SLV: WATCH or higher was first shown on 01 Feb 2021 (1 trading day after the start of the incident); HIGH was never shown.
- On the last evening with a forecast before the incident began (28 Jan 2021, 1 trading day before) the system said: level normal, chance of a breakdown within 5 days 1.4% (WATCH begins at 1.6%, HIGH at 4.2%).
- Was it right? WATCH or HIGH was shown on 1 evening; a breakdown began within 5 days after none of them.
- Gap forecast: on 2 days with an unusual gap it gave on average a 99% chance that half of the gap closes within 5 days. That happened on 2 of them (100%), so the forecast was about right. These are few cases.

Notes:

- A day has no breakdown forecast (shown as "-") while a breakdown is running, in the 5 days after it, when price or NAV is missing on the day or on the days needed to check the outcome, or when the fund has too little history. That a breakdown is running is certain only after its third day, so in live use a forecast would still have been shown on its first days.

No price and NAV in this window: SIVR.

## Figure

![Silver squeeze (near-miss)](INC-US-2021-SLV.png)

Red area: the lasting breakdown, which was known only afterwards. Dashed vertical lines: events, on the day they became known; the numbers are in the next table.

## Events

| No. | Became known | Local time | Event | In force from | Funds |
|---|---|---|---|---|---|
| 1 | 05 Feb 2021 | 17:51 | issuer warns of few registered units | 05 Feb 2021 | SLV |

## Day by day: SLV

| Date | Close ($) | NAV ($) | Gap to NAV, % | Chance of a breakdown in 1 / 3 / 5 days, % | Level | Chance the gap closes in 1 / 3 / 5 days, % | Cause (a hint) | Future against fair value, % | Interest rate in the future minus T-bill rate, % a year | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| 30 Dec 20 | 24.76 | 24.45 | +1.28 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | +0.68 | +8.87 |  |
| 31 Dec 20 | 24.57 | 24.61 | -0.18 | 0.0 / 0.0 / 0.1 | normal | - | none stands out | -0.59 | -8.00 |  |
| 04 Jan 21 | 25.35 | 25.34 | +0.03 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | +0.04 | +0.58 |  |
| 05 Jan 21 | 25.67 | 25.57 | +0.41 | 0.0 / 0.0 / 0.1 | normal | - | none stands out | +0.21 | +3.43 |  |
| 06 Jan 21 | 25.34 | 25.58 | -0.93 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | -2.02 | -35.11 |  |
| 07 Jan 21 | 25.26 | 25.21 | +0.19 | 0.0 / 0.0 / 0.0 | normal | - | none stands out | +0.24 | +4.45 |  |
| 08 Jan 21 | 23.51 | 24.76 | -5.05 | 0.2 / 0.6 / 0.9 | normal | 87.4 / 98.5 / 99.2 | none stands out | -7.76 | -148.99 |  |
| 11 Jan 21 | 23.21 | 23.25 | -0.17 | 0.1 / 0.2 / 0.3 | normal | - | none stands out | +0.86 | +19.70 |  |
| 12 Jan 21 | 23.72 | 23.72 | +0.01 | 0.1 / 0.2 / 0.3 | normal | - | none stands out | -0.56 | -13.72 |  |
| 13 Jan 21 | 23.44 | 23.54 | -0.43 | 0.1 / 0.2 / 0.3 | normal | - | none stands out | +0.72 | +18.73 |  |
| 14 Jan 21 | 23.71 | 23.46 | +1.06 | 0.1 / 0.3 / 0.5 | normal | - | none stands out | +1.95 | +54.83 |  |
| 15 Jan 21 | 22.95 | 23.46 | -2.16 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | -1.67 | -50.94 |  |
| 19 Jan 21 | 23.38 | 23.50 | -0.52 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | -0.07 | -3.36 |  |
| 20 Jan 21 | 24.01 | 23.50 | +2.16 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | +1.73 | +89.96 |  |
| 21 Jan 21 | 24.15 | 24.03 | +0.49 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | -0.18 | -10.74 |  |
| 22 Jan 21 | 23.66 | 23.52 | +0.58 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | +0.80 | +58.11 |  |
| 25 Jan 21 | 23.55 | 23.82 | -1.12 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | -0.71 | -129.82 |  |
| 26 Jan 21 | 23.65 | 23.60 | +0.22 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | +0.50 | +182.18 |  |
| 27 Jan 21 | 23.42 | 23.40 | +0.10 | 0.0 / 0.0 / 0.1 | normal | - | none stands out | - | - |  |
| 28 Jan 21 | 24.72 | 23.42 | +5.57 | 0.3 / 0.9 / 1.4 | normal | 87.4 / 98.5 / 99.2 | none stands out | +2.78 | +37.57 | largest gap |
| 29 Jan 21 | 24.99 | 25.47 | -1.88 | 0.3 / 0.7 / 1.2 | normal | - | none stands out | -1.89 | -26.60 | incident starts |
| 01 Feb 21 | 26.76 | 27.48 | -2.64 | 0.3 / 1.0 / 1.7 | WATCH | - | A rush of buying or selling | -0.65 | -10.32 |  |
| 02 Feb 21 | 24.54 | 25.38 | -3.33 | 0.2 / 0.6 / 1.0 | normal | - | A rush of buying or selling | -3.46 | -57.43 |  |
| 03 Feb 21 | 24.93 | 24.90 | +0.13 | 0.1 / 0.2 / 0.3 | normal | - | A rush of buying or selling | +0.27 | +4.74 |  |
| 04 Feb 21 | 24.48 | 24.52 | -0.18 | 0.0 / 0.1 / 0.2 | normal | - | A rush of buying or selling | -0.69 | -12.53 |  |
| 05 Feb 21 | 24.95 | 24.65 | +1.24 | 0.1 / 0.2 / 0.4 | normal | - | New units are blocked | +1.81 | +34.73 | event 1 known |

## What the system said, in full

**SLV, 28 Jan 2021: the evening before the incident began and the day of the largest gap**

> SLV: normal level for a lasting breakdown. Chance that one starts: under 1% within 1 day, under 1% within 3 days, 1% within 5 days.
>
> Why:
>
> - The largest gap of the last 5 days was 132% of the size that counts as a breakdown: raises the risk.
> - The market expects gold price swings of about the usual size: lowers the risk.
>
> Cause: no single cause stands out.
>
> Before: Of 91,832 earlier normal days, 114 (0%) had a breakdown start within 5 days. In the 3 years before this day: 58 of 27,842. All earlier days together: 0.2%.
>
> Compare: Closest known incident: COMEX-London gold dislocation (began Mar 2020).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> SLV: the price against NAV is 5.5% ($548 on $10,000) higher than usual. Chance that half of this gap closes: 87% within 1 day, 98% within 3 days, over 99% within 5 days.
>
> Why:
>
> - The whole gap appeared today: speaks for closing.
> - 100% of the recent gaps among funds of its kind closed within 5 days, high for a day with an unusual gap: speaks for closing.
> - Funds of its kind have been about 0.4% ($43 on $10,000) away from their usual level over the last 20 days, high for a day with an unusual gap: speaks against closing.
>
> Cause: no single cause stands out.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 2299 of 2316 earlier cases (99%). In the 3 years before this day: 960 of 974.
>
> Compare: Closest past day: GSG, 30 Jan 2007, 2.1% ($207 on $10,000) higher than usual. It closed by half within 5 days. Of the 20 most similar past days, 20 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

SLV: HIGH was never shown in this window, so there is no text for a first HIGH evening.

Model estimate for internal research. Not investment advice.
