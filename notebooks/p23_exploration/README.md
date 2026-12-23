# First looks of 23 December 2026: what could still make the results better (D-082, F88 to F94)

Scratch studies, not reviewed. The Indian years 2024 to 2026 were already open, so nothing here is proof. Prices by the hour come from Yahoo (free, about 730 trading days back); the scripts read and write their files in the current folder.

| File | Question |
|---|---|
| `same_afternoon.py` (prices: `data/raw/in_yf_intraday/first_look_2026-12-23/IN_metal_etfs_1h.parquet`, copied as `in_1h_all.parquet` into the current folder; made by `download_minutes.py 1h 730d`, then `download_hours.py`) | Buy the other fund the same afternoon instead of the next evening |
| `cost_of_one_day_delay.py` | The same with closing prices, 2010 to 2026 |
| `create_units_first_look.py` | Create units and sell them dear on the next day |
| `within_day_gaps.py` | Do gaps appear within the day that the close does not show? |
| `other_countries_count.py` | How many dear days did ETFs in Japan, China and Korea have? Counts only; what happened afterwards was **not** looked at, and it is not pursued (D-083) |
| `us_metal_trusts_first_look.py` | Sprott trusts against plain US ETFs, years to 2019 only |

**Since then (P23):** the first row was tested properly, see `reports/afternoon/afternoon_tests.md`. The 5-minute figures of `within_day_gaps.py` are wrong, because funds of different unit size are compared (I-041).
