# Replay: Silver ETF premiums and FoF suspensions

Model estimate for internal research. Not investment advice.

Incident `INC-IN-2025-SILVER`, start 09 Oct 2025. Days shown: 10 Sep 2025 to 28 Oct 2025. Forecasts are those made each evening after the close, with the information of that evening.

## In short

- 13 of 16 funds with data had a lasting breakdown between price and NAV that began in this window (15 in all). The first began on 06 Oct 2025 (TATSILV). The largest gap was in TATSILV on 09 Oct 2025: the price was 15.5% above NAV, which is 14.9% dearer than usual.
- SILVERBEES (the most traded fund): WATCH or higher was first shown on 08 Oct 2025 (6 trading days before its breakdown began); HIGH was first shown on 08 Oct 2025 (6 trading days before its breakdown began).
- On the last evening with a forecast before the breakdown of SILVERBEES began (15 Oct 2025, 1 trading day before) the system said: level WATCH, chance of a breakdown within 5 days 12.0% (WATCH begins at 5.6%, HIGH at 14.7%).
- Was it right? Of the 15 breakdowns, 12 had WATCH or HIGH on at least one of the 5 evenings before, 2 came without a warning, and 1 had no forecast on those evenings. WATCH or HIGH was shown on 61 evenings (all funds together); a breakdown began within 5 days after 36 of them.
- Gap forecast: on 143 days with an unusual gap (all funds together) it gave on average a 76% chance that half of the gap closes within 5 days. That happened on 126 of them (88%), so the forecast was too cautious.

Notes:

- Caution for SILVERADD, SILVER1, SILVERBEES, SILVERBETA, SILVERCASE: in at least one breakdown most of the gap disappears against the NAV of the next day, so it may come from the time difference between price and NAV.
- A day has no breakdown forecast (shown as "-") while a breakdown is running, in the 5 days after it, when price or NAV is missing on the day or on the days needed to check the outcome, or when the fund has too little history. That a breakdown is running is certain only after its third day, so in live use a forecast would still have been shown on its first days.

## All funds

| Fund | First WATCH or higher | First HIGH | Breakdown began | First WATCH came | Highest level on the 5 evenings before | Largest gap to NAV | Day |
|---|---|---|---|---|---|---|---|
| SILVER360 | - | - | 10 Oct 2025 | - | normal | -5.2% | 16 Oct 2025 |
| SILVER | 29 Sep 2025 | 08 Oct 2025 | 16 Oct 2025 | 12 trading days before | HIGH | -4.2% | 23 Oct 2025 |
| SILVERAXIS | 08 Oct 2025 | 08 Oct 2025 | 13 Oct 2025 (+1 more) | 3 trading days before | HIGH | +5.2% | 14 Oct 2025 |
| SILVERADD | 09 Oct 2025 | 09 Oct 2025 | 15 Oct 2025 | 4 trading days before | HIGH | -3.6% | 23 Oct 2025 |
| ESILVER | 08 Oct 2025 | 09 Oct 2025 | 13 Oct 2025 | 3 trading days before | HIGH | +4.7% | 14 Oct 2025 |
| GROWWSLVR | no forecast | no forecast | cannot tell, too little history | - | - | +7.3% | 09 Oct 2025 |
| HDFCSILVER | 08 Oct 2025 | - | 09 Oct 2025 (+1 more) | 1 trading day before | WATCH | +6.9% | 09 Oct 2025 |
| SILVERIETF | 14 Oct 2025 | 14 Oct 2025 | 15 Oct 2025 | 1 trading day before | HIGH | -4.6% | 15 Oct 2025 |
| SILVER1 | 08 Oct 2025 | 08 Oct 2025 | 10 Oct 2025 | 2 trading days before | HIGH | -3.8% | 16 Oct 2025 |
| SILVERAG (Mirae) | 09 Oct 2025 | 10 Oct 2025 | 16 Oct 2025 | 5 trading days before | HIGH | -3.7% | 24 Oct 2025 |
| MOSILVER | no forecast | no forecast | cannot tell, too little history | - | - | +4.8% | 13 Oct 2025 |
| SILVERBEES | 08 Oct 2025 | 08 Oct 2025 | 16 Oct 2025 | 6 trading days before | HIGH | -2.9% | 16 Oct 2025 |
| SBISILVER | 08 Oct 2025 | 08 Oct 2025 | none | - | - | -3.6% | 24 Oct 2025 |
| TATSILV | 29 Sep 2025 | 24 Oct 2025 | 06 Oct 2025 | 4 trading days before | WATCH | +15.5% | 09 Oct 2025 |
| SILVERBETA | 17 Sep 2025 | 30 Sep 2025 | 08 Oct 2025 | 14 trading days before | HIGH | -8.7% | 24 Oct 2025 |
| SILVERCASE | 23 Oct 2025 | 23 Oct 2025 | 08 Oct 2025 | 10 trading days after | normal | +7.5% | 09 Oct 2025 |

The figure and the day table show SILVERBEES and SILVERAG: the most traded fund, and next to it a Mirae fund with a breakdown or, if there is none, the fund with the largest gap (funds with a breakdown first). This choice was made knowing what happened; the table above has every fund.

## Figure

![Silver ETF premiums and FoF suspensions](INC-IN-2025-SILVER.png)

Red area: the lasting breakdown, which was known only afterwards. Dashed vertical lines: events, on the day they became known; the numbers are in the next table.

## Events

| No. | Became known | Local time | Event | In force from | Funds |
|---|---|---|---|---|---|
| 1 | 10 Oct 2025 | 18:00 | fund-of-funds stops new money | 10 Oct 2025 | SILVER1 |
| 2 | 13 Oct 2025 | 18:00 | fund-of-funds stops new money | 13 Oct 2025 | SILVERAXIS |
| 3 | 14 Oct 2025 | 18:00 | fund-of-funds stops new money | 14 Oct 2025 | SILVERIETF |
| 4 | 20 Oct 2025 | 18:00 | end of: fund-of-funds stops new money | - | SILVERAXIS |
| 5 | 22 Oct 2025 | 18:00 | fund-of-funds takes new money again | 23 Oct 2025 | SILVER1 |
| 6 | 24 Oct 2025 | 18:00 | fund-of-funds takes new money again | 24 Oct 2025 | TATSILV |
| 7 | 27 Oct 2025 | 18:00 | fund-of-funds takes new money again | 28 Oct 2025 | SILVERIETF |

## Day by day: SILVERBEES

| Date | Close (Rs) | NAV (Rs) | Gap to NAV, % | Chance of a breakdown in 1 / 3 / 5 days, % | Level | Chance the gap closes in 1 / 3 / 5 days, % | Cause (a hint) | Import cost to Indian spot, % | Spot to NAV, % | NAV to price, % | Future against fair value, % | Interest rate in the future minus T-bill rate, % a year | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 Sep 25 | 119.34 | 119.88 | -0.45 | 0.2 / 0.5 / 0.9 | normal | - | none stands out | +1.43 | -0.51 | -0.45 | -0.51 | -2.16 |  |
| 11 Sep 25 | 119.30 | 119.79 | -0.41 | 0.2 / 0.6 / 1.0 | normal | - | none stands out | +0.56 | -0.73 | -0.41 | +0.89 | +3.83 |  |
| 12 Sep 25 | 123.66 | 123.28 | +0.31 | 0.1 / 0.2 / 0.4 | normal | - | none stands out | +2.19 | -0.55 | +0.31 | -0.40 | -1.75 |  |
| 15 Sep 25 | 123.08 | 122.85 | +0.19 | 0.1 / 0.2 / 0.4 | normal | - | none stands out | +0.13 | -0.74 | +0.19 | +0.26 | +1.16 |  |
| 16 Sep 25 | 124.62 | 124.13 | +0.39 | 0.1 / 0.3 / 0.6 | normal | - | none stands out | +0.88 | -0.77 | +0.39 | -1.27 | -5.81 |  |
| 17 Sep 25 | 121.76 | 120.82 | +0.78 | 0.2 / 0.5 / 0.9 | normal | 68.6 / 89.8 / 94.4 | none stands out | -1.21 | -1.10 | +0.78 | -0.31 | -1.45 |  |
| 18 Sep 25 | 123.04 | 122.24 | +0.66 | 0.2 / 0.5 / 0.9 | normal | - | none stands out | +1.30 | -0.40 | +0.66 | -0.65 | -3.03 |  |
| 19 Sep 25 | 123.65 | 123.20 | +0.37 | 0.1 / 0.3 / 0.6 | normal | - | none stands out | +2.44 | -0.81 | +0.37 | +0.38 | +1.80 |  |
| 22 Sep 25 | 128.22 | 127.65 | +0.45 | 0.1 / 0.4 / 0.7 | normal | - | none stands out | +3.71 | -0.80 | +0.45 | -0.30 | -1.49 |  |
| 23 Sep 25 | 129.74 | 129.78 | -0.03 | 0.1 / 0.4 / 0.7 | normal | - | none stands out | +2.23 | -0.51 | -0.03 | -0.54 | -2.68 |  |
| 24 Sep 25 | 129.99 | 129.08 | +0.71 | 0.3 / 1.0 / 1.7 | normal | - | none stands out | +1.22 | -1.19 | +0.71 | -1.43 | -7.25 |  |
| 25 Sep 25 | 132.37 | 131.95 | +0.31 | 0.1 / 0.5 / 0.8 | normal | - | none stands out | +2.58 | +0.04 | +0.31 | -0.12 | -0.61 |  |
| 26 Sep 25 | 133.01 | 132.73 | +0.21 | 0.1 / 0.3 / 0.5 | normal | - | none stands out | +2.20 | -1.04 | +0.21 | +1.72 | +8.97 |  |
| 29 Sep 25 | 139.06 | 138.20 | +0.62 | 0.3 / 0.9 / 1.5 | normal | - | none stands out | +2.94 | -1.46 | +0.62 | -1.49 | -8.12 |  |
| 30 Sep 25 | 136.07 | 136.34 | -0.20 | 0.3 / 0.8 / 1.4 | normal | - | none stands out | +1.59 | -2.21 | -0.20 | -1.56 | -8.61 |  |
| 01 Oct 25 | 139.87 | 139.14 | +0.53 | 0.2 / 0.6 / 1.1 | normal | - | none stands out | +3.49 | -0.93 | +0.53 | -0.87 | -4.88 |  |
| 03 Oct 25 | 139.76 | 139.34 | +0.30 | 0.1 / 0.4 / 0.7 | normal | - | none stands out | +4.37 | -1.44 | +0.30 | -0.41 | -2.35 |  |
| 06 Oct 25 | 143.67 | 142.85 | +0.57 | 0.2 / 0.7 / 1.2 | normal | - | none stands out | +3.51 | -1.96 | +0.57 | -1.77 | -10.79 |  |
| 07 Oct 25 | 143.82 | 143.25 | +0.40 | 0.2 / 0.7 / 1.3 | normal | - | none stands out | +2.61 | -2.01 | +0.40 | -3.07 | -18.99 |  |
| 08 Oct 25 | 150.93 | 146.59 | +2.96 | 4.0 / 11.7 / 18.8 | HIGH | 57.6 / 84.6 / 91.3 | The NAV is out of date | +6.52 | -1.89 | +2.96 | -2.14 | -13.46 | first HIGH |
| 09 Oct 25 | 156.16 | 151.58 | +3.02 | 4.8 / 14.1 / 22.3 | HIGH | 17.7 / 46.5 / 62.5 | Futures are out of line with the metal | +5.82 | -1.19 | +3.02 | -6.78 | -43.42 | incident starts |
| 10 Oct 25 | 153.92 | 155.63 | -1.10 | 4.7 / 13.9 / 21.9 | HIGH | 66.5 / 88.9 / 93.9 | Futures are out of line with the metal | +14.15 | -2.40 | -1.10 | -10.22 | -66.59 | event 1 known |
| 13 Oct 25 | 164.34 | 163.58 | +0.47 | 1.7 / 5.2 / 8.7 | WATCH | - | Futures are out of line with the metal | +20.41 | -3.12 | +0.47 | -10.35 | -71.28 | event 2 known |
| 14 Oct 25 | 174.31 | 170.05 | +2.51 | 8.3 / 22.6 / 33.8 | HIGH | 53.5 / 82.3 / 89.9 | The metal or market behind the fund is under strain | +16.71 | -2.71 | +2.51 | -10.55 | -74.09 | event 3 known |
| 15 Oct 25 | 168.56 | 167.52 | +0.62 | 2.4 / 7.2 / 12.0 | WATCH | - | The metal or market behind the fund is under strain | +15.39 | -3.60 | +0.62 | -8.21 | -58.75 |  |
| 16 Oct 25 | 157.21 | 161.87 | -2.88 | - | - | 65.2 / 88.3 / 93.6 | The metal or market behind the fund is under strain | +9.74 | -3.96 | -2.88 | -1.78 | -12.96 | breakdown begins; largest gap |
| 17 Oct 25 | 160.60 | 163.37 | -1.69 | - | - | 35.6 / 69.1 / 81.1 | Futures are out of line with the metal | +7.84 | -4.10 | -1.69 | -9.12 | -67.93 |  |
| 20 Oct 25 | 148.82 | 152.04 | -2.12 | - | - | 33.1 / 66.7 / 79.4 | The NAV is out of date | +6.73 | -4.46 | -2.12 | -1.59 | -12.65 | event 4 known |
| 21 Oct 25 | 145.30 | - | - | - | - | - | - | - | - | - | - | - | price or NAV not usable |
| 23 Oct 25 | 141.94 | 145.12 | -2.19 | - | - | 46.1 / 77.6 / 86.9 | The NAV is out of date | - | - | -2.19 | - | - | event 5 known |
| 24 Oct 25 | 138.75 | 141.84 | -2.18 | - | - | 21.9 / 53.2 / 68.6 | none stands out | - | - | -2.18 | - | - | event 6 known |
| 27 Oct 25 | 138.85 | 140.11 | -0.90 | - | - | - | - | +1.68 | -5.69 | -0.90 | -3.06 | -28.64 | event 7 known |
| 28 Oct 25 | 133.81 | 136.38 | -1.88 | - | - | 26.6 / 59.5 / 73.8 | none stands out | +2.54 | -5.47 | -1.88 | +0.53 | +5.13 | breakdown ends |

## Day by day: SILVERAG

| Date | Close (Rs) | NAV (Rs) | Gap to NAV, % | Chance of a breakdown in 1 / 3 / 5 days, % | Level | Chance the gap closes in 1 / 3 / 5 days, % | Cause (a hint) | Import cost to Indian spot, % | Spot to NAV, % | NAV to price, % | Future against fair value, % | Interest rate in the future minus T-bill rate, % a year | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 Sep 25 | 122.28 | 121.95 | +0.27 | 0.0 / 0.0 / 0.1 | normal | - | The fund is hard to trade | +1.43 | -0.51 | +0.27 | -0.51 | -2.16 |  |
| 11 Sep 25 | 121.89 | 121.86 | +0.03 | 0.0 / 0.0 / 0.1 | normal | - | The fund is hard to trade | +0.56 | -0.73 | +0.03 | +0.89 | +3.83 |  |
| 12 Sep 25 | 125.74 | 125.41 | +0.26 | 0.0 / 0.0 / 0.1 | normal | - | The fund is hard to trade | +2.19 | -0.54 | +0.26 | -0.40 | -1.75 |  |
| 15 Sep 25 | 125.76 | 124.98 | +0.63 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | +0.13 | -0.74 | +0.63 | +0.26 | +1.16 |  |
| 16 Sep 25 | 126.74 | 126.28 | +0.36 | 0.0 / 0.0 / 0.1 | normal | - | none stands out | +0.88 | -0.76 | +0.36 | -1.27 | -5.81 |  |
| 17 Sep 25 | 123.66 | 122.92 | +0.60 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | -1.21 | -1.09 | +0.60 | -0.31 | -1.45 |  |
| 18 Sep 25 | 125.35 | 124.36 | +0.80 | 0.0 / 0.1 / 0.2 | normal | 50.9 / 80.7 / 88.9 | none stands out | +1.30 | -0.39 | +0.80 | -0.65 | -3.03 |  |
| 19 Sep 25 | 125.99 | 125.34 | +0.52 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | +2.44 | -0.79 | +0.52 | +0.38 | +1.80 |  |
| 22 Sep 25 | 130.31 | 129.86 | +0.35 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | +3.71 | -0.79 | +0.35 | -0.30 | -1.49 |  |
| 23 Sep 25 | 132.07 | 132.02 | +0.04 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | +2.23 | -0.51 | +0.04 | -0.54 | -2.68 |  |
| 24 Sep 25 | 132.29 | 131.31 | +0.75 | 0.1 / 0.2 / 0.4 | normal | 76.7 / 93.0 / 96.2 | none stands out | +1.22 | -1.19 | +0.75 | -1.43 | -7.25 |  |
| 25 Sep 25 | 134.73 | 134.23 | +0.37 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | +2.58 | +0.04 | +0.37 | -0.12 | -0.61 |  |
| 26 Sep 25 | 135.38 | 135.02 | +0.26 | 0.0 / 0.1 / 0.1 | normal | - | none stands out | +2.20 | -1.05 | +0.26 | +1.72 | +8.97 |  |
| 29 Sep 25 | 141.80 | 140.60 | +0.86 | 0.0 / 0.1 / 0.2 | normal | 65.8 / 88.6 / 93.7 | none stands out | +2.94 | -1.45 | +0.86 | -1.49 | -8.12 |  |
| 30 Sep 25 | 139.70 | 138.70 | +0.72 | 0.1 / 0.2 / 0.4 | normal | - | none stands out | +1.59 | -2.21 | +0.72 | -1.56 | -8.61 |  |
| 01 Oct 25 | 142.39 | 141.55 | +0.59 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | +3.49 | -0.92 | +0.59 | -0.87 | -4.88 |  |
| 03 Oct 25 | 142.48 | 141.76 | +0.51 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | +4.37 | -1.43 | +0.51 | -0.41 | -2.35 |  |
| 06 Oct 25 | 146.04 | 145.33 | +0.49 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | +3.51 | -1.96 | +0.49 | -1.77 | -10.79 |  |
| 07 Oct 25 | 146.34 | 145.73 | +0.42 | 0.0 / 0.1 / 0.2 | normal | - | none stands out | +2.61 | -2.01 | +0.42 | -3.07 | -18.99 |  |
| 08 Oct 25 | 151.16 | 149.11 | +1.37 | 0.8 / 2.6 / 4.5 | normal | 50.6 / 80.6 / 88.8 | none stands out | +6.52 | -1.90 | +1.37 | -2.14 | -13.46 |  |
| 09 Oct 25 | 156.52 | 154.19 | +1.51 | 1.2 / 3.8 / 6.5 | WATCH | 17.7 / 46.5 / 62.5 | Futures are out of line with the metal | +5.82 | -1.20 | +1.51 | -6.78 | -43.42 | incident starts |
| 10 Oct 25 | 155.41 | 158.31 | -1.83 | 3.5 / 10.4 / 16.8 | HIGH | 63.2 / 87.4 / 93.0 | Futures are out of line with the metal | +14.15 | -2.41 | -1.83 | -10.22 | -66.59 | event 1 known; first HIGH |
| 13 Oct 25 | 164.58 | 166.40 | -1.09 | 3.8 / 11.4 / 18.4 | HIGH | 33.0 / 66.6 / 79.3 | Futures are out of line with the metal | +20.41 | -3.13 | -1.09 | -10.35 | -71.28 | event 2 known |
| 14 Oct 25 | 176.44 | 172.97 | +2.00 | 6.5 / 18.2 / 28.0 | HIGH | 57.3 / 84.5 / 91.2 | The metal or market behind the fund is under strain | +16.71 | -2.72 | +2.00 | -10.55 | -74.09 | event 3 known |
| 15 Oct 25 | 171.79 | 170.41 | +0.81 | 2.4 / 7.5 / 12.4 | WATCH | - | The metal or market behind the fund is under strain | +15.39 | -3.60 | +0.81 | -8.21 | -58.75 |  |
| 16 Oct 25 | 158.86 | 164.66 | -3.52 | - | - | 62.2 / 86.9 / 92.7 | The metal or market behind the fund is under strain | +9.74 | -3.96 | -3.52 | -1.78 | -12.96 | breakdown begins |
| 17 Oct 25 | 161.43 | 166.19 | -2.86 | - | - | 32.4 / 66.0 / 78.9 | Futures are out of line with the metal | +7.84 | -4.10 | -2.86 | -9.12 | -67.93 |  |
| 20 Oct 25 | 149.49 | 154.68 | -3.36 | - | - | 24.0 / 56.1 / 71.0 | The NAV is out of date | +6.73 | -4.45 | -3.36 | -1.59 | -12.65 | event 4 known |
| 21 Oct 25 | 147.23 | - | - | - | - | - | - | - | - | - | - | - | price or NAV not usable |
| 23 Oct 25 | 142.75 | 147.66 | -3.33 | - | - | 43.0 / 75.3 / 85.4 | The NAV is out of date | - | - | -3.33 | - | - | event 5 known |
| 24 Oct 25 | 139.05 | 144.33 | -3.66 | - | - | 15.2 / 42.1 / 58.2 | none stands out | - | - | -3.66 | - | - | breakdown ends; largest gap; event 6 known |
| 27 Oct 25 | 141.66 | 142.58 | -0.65 | - | - | - | - | +1.68 | -5.66 | -0.65 | -3.06 | -28.64 | event 7 known |
| 28 Oct 25 | 136.94 | 138.80 | -1.34 | - | - | 24.0 / 56.1 / 71.0 | The NAV is out of date | +2.54 | -5.44 | -1.34 | +0.53 | +5.13 |  |

## What the system said, in full

**SILVERBEES, 08 Oct 2025: the first evening with HIGH**

> SILVERBEES: HIGH level for a lasting breakdown. Chance that one starts: 4% within 1 day, 12% within 3 days, 19% within 5 days.
>
> Why:
>
> - Today's gap is 140% of the size that counts as a breakdown: raises the risk.
> - Metal in India is 2.8 usual swings dearer than normal against its import cost, the same side as this gap: raises the risk.
> - The market expects larger gold price swings than usual (1.5 usual swings above normal): raises the risk.
>
> Likely cause: the NAV is out of date.
>
> Before: Of 1,029 earlier HIGH days, 167 (16%) had a breakdown start within 5 days. In the 3 years before this day: 7 of 111. All earlier days together: 1.2%.
>
> Compare: Closest known incident: COMEX-London gold dislocation (began Mar 2020).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> SILVERBEES: the price against NAV is 2.8% (Rs 2,807 on Rs 1 lakh) higher than usual. Chance that half of this gap closes: 58% within 1 day, 85% within 3 days, 91% within 5 days.
>
> Why:
>
> - 91% of the gap appeared today: speaks for closing.
> - Funds of its kind have been about 0.4% (Rs 405 on Rs 1 lakh) away from their usual level over the last 20 days, low for a day with an unusual gap: speaks for closing.
> - Over the last 20 days, 61% of a gap was usually still there the next day, low for a day with an unusual gap: speaks for closing.
>
> Likely cause: the NAV is out of date.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 770 of 883 earlier cases (87%). In the 3 years before this day: 405 of 444.
>
> Compare: Closest past day: ESILVER, 26 Aug 2024, 1.3% (Rs 1,250 on Rs 1 lakh) higher than usual. It closed by half within 5 days. Of the 20 most similar past days, 19 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

<!-- -->

> SILVERBEES, 08 Oct 2025: import cost (world price, rupee and duty) is the base. Silver in India trades 6.5% above import cost, the fund's NAV stands 1.9% below silver in India, and the fund's price is 3.0% above its NAV. Together: the price is 7.6% above import cost. The nearest MCX future is 1.3% below silver in India. In 5 trading days the price rose 10.4%: world price +1.2%, silver in India against import cost +4.7%, NAV against silver in India +1.2%, the fund's price against its NAV +3.1%. The largest part: silver in India against import cost.

**SILVERBEES, 15 Oct 2025: the evening before the breakdown began**

> SILVERBEES: WATCH level for a lasting breakdown. Chance that one starts: 2% within 1 day, 7% within 3 days, 12% within 5 days.
>
> Why:
>
> - The market expects larger gold price swings than usual (3.3 usual swings above normal): raises the risk.
> - Metal in India is 8.3 usual swings dearer than normal against its import cost, the same side as this gap: raises the risk.
> - The largest gap of the last 60 days was 143% of the size that counts as a breakdown: raises the risk.
>
> Likely cause: the metal or market behind the fund is under strain; also futures are out of line with the metal.
>
> Before: Of 2,382 earlier WATCH days, 200 (8%) had a breakdown start within 5 days. In the 3 years before this day: 46 of 751. All earlier days together: 1.2%. The simple method shown beside it says 6% within 5 days.
>
> Compare: Closest known incident: COMEX-London gold dislocation (began Mar 2020).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> SILVERBEES, 15 Oct 2025: import cost (world price, rupee and duty) is the base. Silver in India trades 15.4% above import cost, the fund's NAV stands 3.6% below silver in India, and the fund's price is 0.6% above its NAV. Together: the price is 11.9% above import cost. The nearest MCX future is 7.4% below silver in India. In 5 trading days the price rose 11.0%: world price +6.4%, rupee -0.1%, silver in India against import cost +8.0%, NAV against silver in India -1.0%, the fund's price against its NAV -2.3%. The largest part: silver in India against import cost.

**SILVERBEES, 16 Oct 2025: the day of the largest gap**

> No breakdown forecast on this day.

<!-- -->

> SILVERBEES: the price against NAV is 3.1% (Rs 3,066 on Rs 1 lakh) lower than usual. Chance that half of this gap closes: 65% within 1 day, 88% within 3 days, 94% within 5 days.
>
> Why:
>
> - The whole gap appeared today: speaks for closing.
> - Over the last 20 days, 22% of a gap was usually still there the next day, low for a day with an unusual gap: speaks for closing.
> - Metal in India is 7.3 usual swings dearer than normal against its import cost, the other side of this gap: speaks for closing.
>
> Likely cause: the metal or market behind the fund is under strain; also the NAV is out of date.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 799 of 912 earlier cases (88%). In the 3 years before this day: 429 of 468.
>
> Compare: Closest past day: GOLDIETF, 24 Mar 2020, 4.6% (Rs 4,596 on Rs 1 lakh) lower than usual. It closed by half within 5 days. Of the 20 most similar past days, 19 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

<!-- -->

> SILVERBEES, 16 Oct 2025: import cost (world price, rupee and duty) is the base. Silver in India trades 9.7% above import cost, the fund's NAV stands 4.0% below silver in India, and the fund's price is 2.9% below its NAV. Together: the price is 2.4% above import cost. The nearest MCX future is 1.0% below silver in India. In 5 trading days the price rose 0.7%: world price +4.8%, silver in India against import cost +3.6%, NAV against silver in India -2.0%, the fund's price against its NAV -5.9%. The largest part: the fund's price against its NAV.

**SILVERAG, 10 Oct 2025: the first evening with HIGH**

> SILVERAG: HIGH level for a lasting breakdown. Chance that one starts: 3% within 1 day, 10% within 3 days, 17% within 5 days.
>
> Why:
>
> - Today's gap is 103% of the size that counts as a breakdown: raises the risk.
> - The market expects larger gold price swings than usual (2.2 usual swings above normal): raises the risk.
> - The fund's price rose 9.1% in 5 days: raises the risk.
>
> Likely cause: futures are out of line with the metal; also the metal or market behind the fund is under strain.
>
> Before: Of 1,029 earlier HIGH days, 167 (16%) had a breakdown start within 5 days. In the 3 years before this day: 7 of 111. All earlier days together: 1.2%. The simple method shown beside it says 17% within 5 days.
>
> Compare: Closest known incident: COMEX-London gold dislocation (began Mar 2020).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> SILVERAG: the price against NAV is 2.1% (Rs 2,054 on Rs 1 lakh) lower than usual. Chance that half of this gap closes: 63% within 1 day, 87% within 3 days, 93% within 5 days.
>
> Why:
>
> - The whole gap appeared today: speaks for closing.
> - Over the last 20 days, 15% of a gap was usually still there the next day, low for a day with an unusual gap: speaks for closing.
> - Metal in India is 4.6 usual swings dearer than normal against its import cost, the other side of this gap: speaks for closing.
>
> Likely cause: futures are out of line with the metal; also the metal or market behind the fund is under strain.
>
> Before: When the forecast was 70% or more, the gap closed within 5 days in 776 of 889 earlier cases (87%). In the 3 years before this day: 410 of 449.
>
> Compare: Closest past day: BSLGOLDETF, 24 Mar 2020, 4.3% (Rs 4,320 on Rs 1 lakh) lower than usual. It closed by half within 5 days. Of the 20 most similar past days, 18 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

<!-- -->

> SILVERAG, 10 Oct 2025: import cost (world price, rupee and duty) is the base. Silver in India trades 14.1% above import cost, the fund's NAV stands 2.4% below silver in India, and the fund's price is 1.8% below its NAV. Together: the price is 9.3% above import cost. The nearest MCX future is 9.4% below silver in India. In 5 trading days the price rose 8.7%: world price +1.8%, rupee +0.1%, silver in India against import cost +9.0%, NAV against silver in India +0.2%, the fund's price against its NAV -2.4%. The largest part: silver in India against import cost.

**SILVERAG, 15 Oct 2025: the evening before the breakdown began**

> SILVERAG: WATCH level for a lasting breakdown. Chance that one starts: 2% within 1 day, 7% within 3 days, 12% within 5 days.
>
> Why:
>
> - The market expects larger gold price swings than usual (3.3 usual swings above normal): raises the risk.
> - Metal in India is 8.3 usual swings dearer than normal against its import cost, the same side as this gap: raises the risk.
> - The largest gap of the last 5 days was 103% of the size that counts as a breakdown: raises the risk.
>
> Likely cause: the metal or market behind the fund is under strain; also futures are out of line with the metal.
>
> Before: Of 2,382 earlier WATCH days, 200 (8%) had a breakdown start within 5 days. In the 3 years before this day: 46 of 751. All earlier days together: 1.2%. The simple method shown beside it says 14% within 5 days.
>
> Compare: Closest known incident: COMEX-London gold dislocation (began Mar 2020).
>
> Risk: Most warnings are not followed by a breakdown, and some breakdowns come without one. A large gap counts as a breakdown only if it lasts at least 3 days.

<!-- -->

> SILVERAG, 15 Oct 2025: import cost (world price, rupee and duty) is the base. Silver in India trades 15.4% above import cost, the fund's NAV stands 3.6% below silver in India, and the fund's price is 0.8% above its NAV. Together: the price is 12.1% above import cost. The nearest MCX future is 7.4% below silver in India. In 5 trading days the price rose 12.8%: world price +6.4%, rupee -0.1%, silver in India against import cost +8.0%, NAV against silver in India -1.0%, the fund's price against its NAV -0.6%. The largest part: silver in India against import cost.

**SILVERAG, 24 Oct 2025: the day of the largest gap**

> No breakdown forecast on this day.

<!-- -->

> SILVERAG: the price against NAV is 3.9% (Rs 3,874 on Rs 1 lakh) lower than usual. Chance that half of this gap closes: 15% within 1 day, 42% within 3 days, 58% within 5 days.
>
> Why:
>
> - Funds of its kind have been about 1.6% (Rs 1,552 on Rs 1 lakh) away from their usual level over the last 20 days, high for a day with an unusual gap: speaks against closing.
> - Over the last 20 days, 57% of a gap was usually still there the next day, low for a day with an unusual gap: speaks for closing.
> - 9% of the gap appeared today: speaks against closing.
>
> Cause: no single cause stands out.
>
> Before: When the forecast was 50 to 70%, the gap closed within 5 days in 257 of 434 earlier cases (59%). In the 3 years before this day: 97 of 121.
>
> Compare: Closest past day: BSLGOLDETF, 06 Aug 2019, 1.8% (Rs 1,800 on Rs 1 lakh) lower than usual. It did not close by half within 5 days. Of the 20 most similar past days, 9 closed.
>
> Risk: A gap can also close because the NAV moves to the price. Then nobody earns anything.

Model estimate for internal research. Not investment advice.
