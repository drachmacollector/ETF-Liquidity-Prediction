# US oil and gas ETFs: spot against future (P26)

Written on 24 December 2026, before any result of the years 2020 to 2026 was computed for these questions. The file is committed before the exam runs; its hash stands in `records/DECISIONS.md` (D-093). Code: `src/esw/oilgas/`.

*Model estimate for internal research. Not investment advice.*

**What had been seen.** All learning years (up to 31 December 2019), including the results of the pair trade below. Of 2020 to 2026: the annual reports of the funds (fees, yearly returns of the funds, what USO held), what everybody knows of the oil crash of spring 2020, borrowing fees of the last twelve months, and the agreement of two price sources from August 2023 to April 2024. Not seen: how far a fund fell behind in any month, how good the forecast was, and any gain of the pair.

## Prices and dates

1. **Quoted price** = settlement of the contract nearest to its end, as in the news: Yahoo `CL=F`, `NG=F`, `BZ=F`. Oil spot prices are not used (ten days late, F27).
2. **Contracts 1 to 4:** US energy agency, to 5 April 2024. After that: copies of oilprice.com in the Internet Archive, one per month, last price less change = settlement of the day before. On all 15 copies that overlap with the agency both sources agree to the cent.
3. **NAV and closing price** of USO, BNO, UNG, USL, UNL: our store, splits taken out. NAV and settlement are both of 2:30 PM New York, closing prices of 4:00 PM. Days with a wrong NAV in the issuer's file are found by a rule (`curve.faulty_nav_days`) and left out; so is 20 April 2020, when the quoted price was below zero.
4. **Change of contracts:** annual reports. Four equal days from two weeks before the last trading day. USO: one day until March 2009; several months at once from 16 April 2020 to January 2024; ten days from the start of the month in 2024 and 2025, five in 2026. Checked on the learning years: contracts, interest and fee explain a day's NAV to 0.013% (USO) and 0.022% (UNG) in the middle.
5. **Fee:** all costs after waivers, from the annual reports (`reference/uscf_fees.csv`); 2026 as 2025. **Interest:** three-month T-bill.

## Part A. The split

$100 in the ETF between any two days = quoted price × change of contracts × interest × fee × rest × ETF price against value. Six factors, so it adds up to the ETF's own price. Where contract prices exist, "change of contracts" comes from them and "rest" is what is left unexplained. Elsewhere (Brent always; WTI and gas after 5 April 2024; USO while it held several months) the change of contracts is read from the NAV and there is no rest; the page says which.

**Mark:** adds up to less than one cent on $100 for every pair of days tried; the rest is below 0.5% in every full year with contract prices.

## Part B. How far will the fund fall behind in the next 20 trading days?

1. **Behind** = change of the quoted price less change of the fund's NAV over 20 trading days (log %).
2. **Said** = distance today between the contract quoted now and the one that will be quoted in 20 trading days (log %), less T-bill interest and plus the fee for these days. **Nothing is fitted.**
3. **Main cases:** one per fund and month, the first trading day on or after two weeks before the near contract's last trading day. The change of contracts is then still ahead. Every day is shown beside it.
4. **Simple methods on the same cases:** the fund's average so far; last month's figure; "nothing". The best of the three is the opponent.
5. **Never:** a contract price rebuilt from the fund's own NAV (`curve.rebuild_next`). It contains the answer. Brent therefore has no learning years; it is judged only where archive copies exist.

| Exam | Data | Mark, for each fund |
|---|---|---|
| E1, main | USO and UNG, January 2020 to March 2024, agency prices | (a) average error at most half of the best simple method's, with the whole 95% range of the difference below 0; (b) when it says 1% or more, the fund truly fell behind by at least 0.5% in 9 of 10 months |
| E2 | USO, UNG, BNO, months with an archive copy up to October 2026 (BNO from August 2023, others from April 2024) | the same two marks; fewer than 15 cases are shown but not judged |

Shown beside it: without March to June 2020; USO while it held several months apart; within 0.5 and 1 point; the largest misses; months in which the quoted price rose and the holder still lost; 60 trading days ahead with contract 4.

**What we expect.** Learning years: average error 0.09 points for USO against 0.54 for the best simple method, 0.30 against 2.04 for UNG. UNG will pass. USO will be much worse while it held several months, because the forecast supposes the near contract, and may miss mark (a). After January 2024 it should be as before.

**What it does not say.** Falling behind is not the same as losing money, and it is not a forecast of the price. The quoted price rises on its way to the dearer contract; whether a holder gains depends on oil.

## Part C. Can a pair earn it?

1. **Pairs:** USO against USL (12 months of oil), UNG against UNL (12 months of gas). Decision on the same day of the month as in part B, after the settlement; trade at the **closing price of the next day**, both funds at the same time; held to the close after the next decision.
2. **Size:** $1 short in the near fund, `b` dollars in the far one; `b` from three-day moves of the last 60 trading days, known at the decision, so that the pair does not bet on oil.
3. **Costs:** half spread USO 0.02%, USL 0.20%, UNG 0.05%, UNL 0.30%, also on what is changed each month; borrowing 5% a year for USO and 2% for UNG (middle of the last twelve months at one large broker: 5.0 and 1.7); T-bill interest on both legs.
4. **Distance** after 5 April 2024: archive copy; if there is none, rebuilt from the fund (error in the middle 0.04 to 0.08 points; used only to decide on or off).

| Rule | On when | Who |
|---|---|---|
| **A**, main | distance of 1% or more | sells the near fund short |
| **B** | always | the same |
| **C** | distance of 1% or more | holds the near fund already, changes into the far one, no short sale, no `b` |

**Mark:** net gain a month above 0 with the whole range above 0 (95% for A; 98.3% for B and C, extra tries; quarters drawn again), on the learning years **and** the same sign in 2020 to 2026 without March to June 2020, for oil and gas apart.

**Result on the learning years, already known: no rule passes for oil or gas.** Net a month: A oil +0.56% (-0.52 to 1.60), A gas -0.18% (-0.97 to 0.60); B oil +0.14% (-0.31 to 0.71), gas -0.28% (-1.02 to 0.47); C oil +0.75% (-0.56 to 2.07), gas +0.36% (-1.02 to 1.70). **Part C has therefore failed before the later years are opened.** These years are still shown once, so that nobody has to ask. No further versions.

Shown beside it: costs halved and doubled, borrowing halved and doubled, as if traded at NAV, episodes (months in a row with the pair on), worst month, months in which the far fund traded less than $20,000 on one of the two days.

## Runs

`python -m esw.oilgas.run learn` (to 2019), then `... run exam` (2020 to 16 November 2026, once). If a fault is repaired later, both states are told.
