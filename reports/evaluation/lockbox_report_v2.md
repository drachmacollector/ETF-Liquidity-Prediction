# The held-out years: final results, US 2020 to 2026 and India 2024 to 2026

*Model estimate for internal research. Not investment advice.* Rules frozen before the opening (MI-11, D-063; added rules D-065 to D-067). US: run `20261223-084731_lockbox_us`. India, all months: run `20261223-092953_lockbox_in_all`. All tables: `lockbox_annex_v2.md`. Replays: `../replays/`. What we wrote after India part 1, before part 2 was opened: `lockbox_report_part1_interim.md`.

## 1. In short

- **None of the three main tests is met.** We may not claim that the gold future is always the cheaper way to own gold, that the dear-ETF trade earns money, or that our card tells better than a simple table which gaps close.
- **The daily gold signal did its job, but the gain is not proven.** Over 34 unseen months it earned 0.9% a year against holding metal (range -0.1 to 2.1), about Rs 4 crore a year on Rs 500 crore. In the second half of 2025 the future stopped being cheaper than metal, from December it was clearly dear. The signal went back to metal in time and stayed there.
- **That step aside was worth a lot to anyone who would have held futures all the time:** always holding the future lost 6.4% a year from July 2025. The signal was 3.0% a year better than "always the future" on the 34 months (0.5 to 5.8). This comparison was not one of the tests.
- **New lead for buyers, found last: if your gold fund is dear today, buy another gold fund.** On unseen days with a fund 2% dearer than usual, the cheapest other fund did about Rs 1,000 better on Rs 1 lakh per episode, in 15 of 15 episodes, without any bet on gold. It was found after looking and such days have become rare, so it needs a live test (section 4).
- **Both rules we added before part 2 failed.** Selling a dear gold ETF for the future lost Rs 2,440 per trade on Rs 1 lakh. The calm gold rule earned 0.3% a year, not clear of zero.
- **Three forecasts passed:** how much an unusual gold or silver gap will change (error 20% smaller), warnings of lasting breakdowns in India, and which MCX mispricing closes next day.

## 2. The tests

| Test | Question | Result (95% range) | Met | Older years |
|---|---|---|---|---|
| **H-CARRY** (main) | Is gold through the future, with the cash in T-bills, cheaper than a gold ETF? | -1.5% a year (-6.6 to 3.6), 16 contracts. In real prices -1.4% (-4.7 to 1.7) | **no** | +1.8 |
| **H-TRADE** (main) | You hold a dear ETF: does changing to the future for 20 days pay? | +99 bps a trade (-114 to 499), 90 trades. Without October 2025 and February 2026: -34 | **no** | +73 |
| **H-REV** (main) | Do we know better than a simple table which gaps close? | 0.956 against 0.951: +0.005 (-0.006 to 0.016) | **no** | +0.102 |
| **H-FUND** | Does the daily metal-or-future rule save a gold fund money? | +0.9% a year (-0.1 to 2.1), 34 months | **no** | +2.2 |
| **H-SIMPLE** | Does trading every 2% gap pay? | +61 bps a trade (21 to 81), 195 trades | **yes, but** see below | +18 |
| **H-SELECT** | Does our rule pick better trades than "every 2% gap"? | +38 bps (-175 to 423) | **no** | +56 |
| **H-DPREM** | Do we forecast the change of an unusual gap (gold, silver)? | error 20% smaller (14 to 33%) | **yes** | 10% |
| **H-BRK India** | Do we warn of lasting breakdowns better than the best simple method? | 0.077 against 0.042: +0.035 (0.009 to 0.069) | **yes** | +0.052 |
| **H-BRK US** | The same in the US | 0.073 against 0.031: +0.042 (-0.008 to 0.076) | **no** | +0.006 |
| **H-WHERE** | Are gold and silver ETFs easier to forecast than other Indian funds? | 0.62 against 0.94: -0.33 (-0.42 to -0.19) | **no, the opposite** | -0.10 |
| **H-L1** | Can we forecast the Indian premium over import cost? | 0.58, 0.5 is guessing (0.41 to 0.77) | **no** | 0.60 |
| **H-BASIS India / US** | Can we tell which futures mispricing closes next day? | 0.63 against 0.45: +0.18 (0.03 to 0.32) / 0.66 against 0.57: +0.09 (0.01 to 0.20) | **yes / yes** | -0.02 / -0.04 |
| **H-EXPL** | Do our cause tags match the incident list? | 4 of 11; 7 were needed | **no** (luck 35%) | 5 of 10 |
| **H-FUND-2** (added) | Calm gold rule, from July 2025 | +0.3% a year (-0.3 to 0.9), 16 months | **no** | +2.1 |
| **H-TRADE-2** (added) | Dear ETF, gold only, from July 2025 | -244 bps a trade (-457 to -70), 28 trades, 20 of them in January 2026 | **no, it lost** | +84 |

- **H-SIMPLE passes on all months but not without October 2025 and February 2026** (+49, -12 to 71), two months we had partly seen before. At Rs 10 lakh it does not pass either (+42, -20 to 78). All the gain is in silver (+175; gold -84), and a few wild days decide. We do not build on it.
- **H-BASIS earns nothing:** trading MCX mispricing lost about 100 bps a trade with our exit rule, and was not clear of zero with any other.
- **One doubtful price in H-CARRY:** MCX's full file for 30 January 2026, a day of a contract change on which gold fell about 10%, is missing; a second source fills it. Changing the contract one trading day later gives -2.3 instead of -1.5% a year. The answer stays "no" (I-020).
- Part 1 came out exactly as before in the full run: same forecasts, same trades.

## 3. Gold: metal or future

| % a year on the money that may switch, against metal | 2015 to 2023 | Jan 2024 to Jun 2025 | Jul 2025 to Oct 2026 | All unseen months |
|---|---|---|---|---|
| **Daily rule** (frozen) | +2.2 (1.3 to 3.2) | +1.7 (-0.1 to 3.8) | 0.0 (-0.3 to 0.3) | +0.9 (-0.1 to 2.1) |
| Always the future | +1.1 (-0.2 to 2.4) | +1.7 (-0.6 to 4.2) | **-6.4** (-10.2 to -3.0) | -2.1 (-5.3 to 0.8) |
| Calm rule (added) | +2.1 (1.1 to 3.1) | +1.7 (-0.6 to 4.2) | +0.3 (-0.3 to 0.9) | +1.1 (-0.2 to 2.5) |

- **What changed:** until autumn 2025 the next gold contract usually cost less extra than T-bills pay. From December 2025 it mostly cost clearly more: 10 to 20% a year in most months, while T-bills paid 5.3%. Holding the future became expensive. The prices of GOLDBEES, which do not use our metal price, show the same loss (-5.9% a year).
- **What the signal did:** it held futures 93% of the time in early 2024, 56% in early 2025, and almost never after that. Its worst 12 months since 2015 cost 0.1%. "Always the future" lost 8% in its worst 12 months.
- **What it cannot do:** earn anything while the future is dear. In such years the benefit is a loss avoided, and only for someone who would have used futures.
- **The price of metal still decides.** With 0.25% a purchase or sale instead of 0.10%, the rule lost 0.6% a year on the unseen months (-2.1 to 0.8).
- **The calm rule is no improvement.** With metal at 0.28% it lost 1.2% a year in part 2, where the frozen rule did not trade at all.

## 4. Buyers: your fund is dear today, what now?

Listed as "reported, not tested" before the opening: waiting. Found afterwards: buying another fund. A fund counts as dear when it stands 2% or more above its usual level.

| Gold, Rs on Rs 1 lakh | 2010 to 2023 | All unseen days | Episodes on unseen days |
|---|---|---|---|
| **Buy the cheapest other gold fund today**, difference after 20 days | 260 (-700 to 1,260) | **1,340 (1,090 to 1,820)** | **15 of 15 better, on average 980** |
| The same, difference after 5 days | 330 (-40 to 720) | 1,110 (730 to 1,600) | 14 of 15 better, on average 760 |
| Wait 5 days, measured against gold | 550 (290 to 850) | 1,930 (400 to 2,200) | 13 of 15 better, on average 740 |
| Wait 5 days, in rupees really paid | not measured | **-2,280: the ETF was dearer five days later** | cheaper on 42% of days |

- **Buying another fund is the better answer.** Both funds hold gold, so there is no bet on the gold price. In the older years it was better in 48 of 55 episodes, about Rs 990 each.
- **It held when an outside reviewer tried to break it:** with trading costs of the other fund doubled still about Rs 770 per episode (12 of 15), with only the five largest funds Rs 750, without the two biggest episodes Rs 920. Weak spots: on the very first day of an episode the gain is smaller (Rs 620 per episode), and the other fund often trades only a few crore a day, so large orders are untested.
- **It is a smaller loss, not a profit:** the gain is measured against buying the dear fund.
- **Waiting is a bet on gold.** The premium shrinks, but gold rose in these weeks, and buyers who waited paid more.
- **Most of these days come from two episodes:** July 2024 and January to February 2026. That is why the table counts episodes too.
- **Such days have become rare.** Since the NAV change of 1 April 2026 there were two fund-days with a gold fund 2% dear, and six with one 1% dear. The next rush of buyers will show whether they return.
- **Silver:** the same picture, less clear (11 of 15 episodes better after 60 days, 9 of 15 after 20).
- Without a dear fund it hardly matters which one you buy: the cheapest fund instead of GOLDBEES saved Rs 340 over a year and nothing over 20 or 60 days.

## 5. Why the dear-ETF trade failed

- One pair of days shows it. Trades signalled on 20 January 2026 earned Rs 2,460 on Rs 1 lakh in gold, those of 21 January lost Rs 8,460. Entry and exit were one day apart, in days when gold moved by up to 10%.
- The ETF closes in the afternoon, our future is priced at night. In wild weeks that difference swamps a 3% gap. Pricing the future at the middle of its day makes the gold loss smaller (-140 instead of -244 in part 2) but does not remove it.
- From December 2025 the future was dear as well, so the seller of the ETF bought something dear.
- Silver earned +338 on average (-86 to 831), nearly all in October and December 2025. That is description, not evidence.

## 6. Warnings

| India, frozen levels | Breakdowns | Warned | Simple method | An alert day was followed by a breakdown | Any day |
|---|---|---|---|---|---|
| HIGH | 65 | 26 | 23 | 12% | 1.0% |
| WATCH | 65 | 45 | 30 | 8% | 1.0% |

- Half of the warnings came four or more trading days ahead.
- October 2025, silver: 12 of 15 breakdowns had a WATCH or HIGH within the five evenings before. January and February 2026: 17 of 24.
- For gold funds alone the card is no better than the simple table.
- US: 15 of 29 breakdowns warned at HIGH (simple method 6), 24 of them between February and July 2020. Without March 2020 the card is clearly better (+0.051, 0.002 to 0.067).

## 7. Where does it work? (for the panel)

- **Easiest to forecast:** other Indian funds. Bond and index funds close their gaps nearly always (99%), overseas funds with stopped units rarely (27%).
- **Gold and silver:** 93% of days with an unusual gap saw half of it gone within 5 days, against 52% before 2024. Who buys can wait; who wants to trade the gap comes too late or meets the noise.
- **US funds:** 99% of commodity gaps close within 5 days by themselves. Nothing to earn.

## 8. Does it hold if we change the setup?

- **Breakdown definition:** the card beats the simple method in 25 of 27 versions in India (clearly in 14), in 26 of 27 in the US (clearly in 14).
- **1 and 3 days ahead, without the clock effect, without doubtful incidents:** same picture, except that the closing forecast for 1 day ahead without the clock effect is slightly better than the simple table (+0.057, 0.002 to 0.102).
- **Pairs of ETFs** (sell one, buy another, and back) lose in most versions, up to 165 bps a trade. A few versions with 23 to 150 trades earn.
- **After the NAV change of 1 April 2026** there were almost no unusual gold and silver gaps (22 fund-days in seven months). The new NAV follows the Indian price, so gaps of the old kind may not come back.

## 9. What we do with it (D-068)

1. **Keep the daily gold signal** as "when to use futures, when to stay away". Claim the loss avoided against always holding futures, not a gain over metal. It earned nothing from July 2025 on, and it needs metal at about 0.10% a trade.
2. **Test "your fund is dear, buy this one instead" live** and build it as the main help for buyers. Show rupees and episodes.
3. **Keep the forecast of the gap change and the Indian breakdown warnings** as information. For gold funds alone the warnings add nothing.
4. **Drop** the dear-ETF trade in both versions, the calm gold rule, "always the future", waiting as advice, and the cause tags as anything more than a hint.
5. No unseen month is left in the data. Every new claim is checked on live days from now on.

## 10. Limits

- The held-out years are used up. Everything found now can only be checked on live data.
- October 2025 and February 2026 were partly known before (A8), and the AI knows public news about all these years.
- Trading costs of metal and of large orders are assumptions.
- Days with a dear fund come in clusters; 15 episodes are few.
- Section 4 is exploratory: the idea came after all data were seen.
