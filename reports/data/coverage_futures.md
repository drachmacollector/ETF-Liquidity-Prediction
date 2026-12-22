# Futures and street-price coverage (P12)

MCX contracts: 788, 2013-07-11 to 2026-12-21. Sources and checks: D-042, D-046.

## Contracts and trading days per year (days with volume)

| symbol     |   year |   contracts |   days |
|:-----------|-------:|------------:|-------:|
| GOLD       |   2013 |           1 |    119 |
| GOLD       |   2014 |           7 |    255 |
| GOLD       |   2015 |          11 |    258 |
| GOLD       |   2016 |          10 |    259 |
| GOLD       |   2017 |          11 |    255 |
| GOLD       |   2018 |           9 |    256 |
| GOLD       |   2019 |           9 |    257 |
| GOLD       |   2020 |           9 |    258 |
| GOLD       |   2021 |           8 |    259 |
| GOLD       |   2022 |           9 |    257 |
| GOLD       |   2023 |           9 |    256 |
| GOLD       |   2024 |           9 |    257 |
| GOLD       |   2025 |          11 |    258 |
| GOLD       |   2026 |          10 |    252 |
| GOLDGUINEA |   2015 |          11 |    172 |
| GOLDGUINEA |   2016 |          15 |    255 |
| GOLDGUINEA |   2017 |          14 |    240 |
| GOLDGUINEA |   2018 |          14 |    228 |
| GOLDGUINEA |   2019 |          15 |    250 |
| GOLDGUINEA |   2020 |          15 |    257 |
| GOLDGUINEA |   2021 |          15 |    256 |
| GOLDGUINEA |   2022 |          15 |    252 |
| GOLDGUINEA |   2023 |          15 |    254 |
| GOLDGUINEA |   2024 |          15 |    251 |
| GOLDGUINEA |   2025 |          17 |    257 |
| GOLDGUINEA |   2026 |          17 |    249 |
| GOLDM      |   2015 |          11 |    172 |
| GOLDM      |   2016 |          15 |    255 |
| GOLDM      |   2017 |          15 |    240 |
| GOLDM      |   2018 |          15 |    228 |
| GOLDM      |   2019 |          15 |    250 |
| GOLDM      |   2020 |          15 |    257 |
| GOLDM      |   2021 |          15 |    256 |
| GOLDM      |   2022 |          15 |    252 |
| GOLDM      |   2023 |          15 |    254 |
| GOLDM      |   2024 |          15 |    251 |
| GOLDM      |   2025 |          18 |    257 |
| GOLDM      |   2026 |          18 |    249 |
| GOLDPETAL  |   2015 |          11 |    172 |
| GOLDPETAL  |   2016 |          15 |    255 |
| GOLDPETAL  |   2017 |          15 |    240 |
| GOLDPETAL  |   2018 |          15 |    228 |
| GOLDPETAL  |   2019 |          15 |    250 |
| GOLDPETAL  |   2020 |          15 |    257 |
| GOLDPETAL  |   2021 |          15 |    256 |
| GOLDPETAL  |   2022 |          15 |    252 |
| GOLDPETAL  |   2023 |          15 |    254 |
| GOLDPETAL  |   2024 |          15 |    251 |
| GOLDPETAL  |   2025 |          17 |    257 |
| GOLDPETAL  |   2026 |          17 |    249 |
| GOLDTEN    |   2025 |          14 |    193 |
| GOLDTEN    |   2026 |          17 |    249 |
| SILVER     |   2014 |           6 |    250 |
| SILVER     |   2015 |          10 |    257 |
| SILVER     |   2016 |           9 |    259 |
| SILVER     |   2017 |          10 |    254 |
| SILVER     |   2018 |           9 |    256 |
| SILVER     |   2019 |           7 |    257 |
| SILVER     |   2020 |           7 |    258 |
| SILVER     |   2021 |           7 |    259 |
| SILVER     |   2022 |           8 |    257 |
| SILVER     |   2023 |           8 |    256 |
| SILVER     |   2024 |           8 |    256 |
| SILVER     |   2025 |           9 |    257 |
| SILVER     |   2026 |           8 |    249 |
| SILVER100  |   2026 |          12 |    145 |
| SILVER1000 |   2015 |           1 |      3 |
| SILVER1000 |   2017 |           1 |      2 |
| SILVERM    |   2015 |           8 |    172 |
| SILVERM    |   2016 |          10 |    255 |
| SILVERM    |   2017 |          10 |    240 |
| SILVERM    |   2018 |           8 |    228 |
| SILVERM    |   2019 |           8 |    250 |
| SILVERM    |   2020 |           8 |    257 |
| SILVERM    |   2021 |           8 |    256 |
| SILVERM    |   2022 |           9 |    252 |
| SILVERM    |   2023 |           9 |    254 |
| SILVERM    |   2024 |          10 |    251 |
| SILVERM    |   2025 |          10 |    257 |
| SILVERM    |   2026 |          10 |    249 |
| SILVERMIC  |   2015 |           7 |    172 |
| SILVERMIC  |   2016 |           9 |    255 |
| SILVERMIC  |   2017 |           9 |    240 |
| SILVERMIC  |   2018 |           8 |    228 |
| SILVERMIC  |   2019 |           9 |    250 |
| SILVERMIC  |   2020 |           9 |    257 |
| SILVERMIC  |   2021 |           9 |    256 |
| SILVERMIC  |   2022 |           9 |    252 |
| SILVERMIC  |   2023 |          10 |    254 |
| SILVERMIC  |   2024 |           9 |    251 |
| SILVERMIC  |   2025 |           9 |    257 |
| SILVERMIC  |   2026 |           9 |    249 |

From May 2015 every listed contract is present. Before that only the near contract (gold from Jul 2013, silver from Jan 2014) and part of the next gold contract, so the term slope is often missing.

Expired contracts whose last price is more than 5 days before expiry: 0.

## IBJA street rates: days per year

| metal   |   purity | session   |   2014 |   2015 |   2016 |   2017 |   2018 |   2019 |   2020 |   2021 |   2022 |   2023 |   2024 |   2025 |   2026 |
|:--------|---------:|:----------|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|-------:|
| gold    |      995 | AM        |      0 |     43 |     35 |     20 |    108 |    133 |     68 |    137 |    138 |     60 |     64 |    167 |    237 |
| gold    |      995 | PM        |      0 |     42 |     33 |     20 |    107 |    133 |     67 |    134 |    135 |     59 |     64 |    166 |    235 |
| gold    |      999 | AM        |    239 |    244 |    245 |    246 |    243 |    231 |    139 |    194 |    138 |     60 |     64 |    167 |    237 |
| gold    |      999 | PM        |    293 |    282 |    246 |    246 |    243 |    232 |    140 |    193 |    135 |     59 |     64 |    228 |    235 |
| silver  |      999 | AM        |    240 |    244 |    245 |    246 |    243 |    231 |    139 |    194 |    138 |     60 |     64 |    167 |    237 |
| silver  |      999 | PM        |    293 |    282 |    246 |    246 |    243 |    232 |    140 |    193 |    135 |     59 |     64 |    166 |    235 |
