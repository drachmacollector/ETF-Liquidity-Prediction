# Gold and silver ETFs in India: final report

*Internal memory of the project, not made for Mirae yet (D-082). Brought up to date in P27 with P23 to P26. Results on January 2024 to 16 November 2026; live log up to 23 Dec 2026. Model estimate for internal research. Not investment advice.*

An asterisk (\*) marks the two signals that were found after 2024 to 2026 had been looked at: the market alarm and "another gold ETF". The reading of HIGH in section 6.10 was found afterwards as well and says so each time. Their proof can only be the live log that began on 23 December 2026. Later changes to the premium call carry no asterisk; they stand in section 3. "Dearer than usual" always means: the premium to NAV minus the fund's own middle premium of the 60 trading days before.

## 1. The answers

1. **Will a high premium come down?** Yes. 347 of 368 called premiums were lower five trading days later, from 2.7% above usual to 0.2%. Mirae's two funds: 18 of 18. The ETF's own price was lower in only 43% of cases.
2. **Could October 2025 and January 2026 be seen coming?** The silver alarm\* had been on for 10 trading days when silver ETFs broke away on 8 October 2025, and on 10 of the 15 evenings before 20 January 2026. In October only its younger part gave warning, two signs picked after both storms; the part fixed beforehand came on the day of the break itself. Over both metals the alarm came on 12 times since 2024: 3 right, 6 false, 3 with or after a break.
3. **What did it cost?** Buyers paid Rs 2,855 crore too much, 64% of it in two storms.
4. **Can money be made?** Saved rather than earned: a buyer who takes another gold ETF\* instead of the dear one had Rs 1,060 more on Rs 1 lakh per episode since 2024, 11 of 11; in 2010 to 2023 the same evening rule had Rs 700, 16 of 19. The afternoon signal is another rule: it compares the funds with each other, and in 2010 to 2023 it had about Rs 1,100 (bought a day later, better in 49 of 56 episodes) to Rs 2,000 (bought the same afternoon, 53), nearly all in gold (section 6.7). The contra trade against futures does not pay a day after the signal (section 6.8).
5. **Why does India move differently?** The price chain splits any move of any fund into world price, rupee, duty, price in India, NAV and ETF premium. The parts add up exactly.
6. **Spot or futures?** A daily signal tells a gold fund when futures are dear. A gain over holding metal is not proven. In the US the distance between two contracts says beforehand how far a gas ETF falls behind the gas price; no pair of funds we tried earned it (section 6.11).
7. **And the tests fixed beforehand?** 5 of 16 are met, none of the 3 main ones (section 7). The answers above rest on other questions, the ones asked in December.

## 2. Every claim, its source and its limits

Files are named from the root of the project; `V/` stands for `runs/20261223-161539_value/` and `X/` for `runs/20261223-092953_lockbox_in_all/`. The exact value behind every figure of summary and report is in `reports/final/traceability.csv`.

| | Claim | Figure | Source | Limit |
|---|---|---|---|---|
| C1 | A called premium is lower five trading days later | 347 of 368, 94% (range by months 89% to 98%) | `V/call_days_ahead.csv` | 39 events, 65% of the calls in three months. Every day a fund was 1% dear, without our filter: 87% of 702 |
| C2 | The same for Mirae's funds | 18 of 18 | `V/call_mirae.csv` | GOLDETF 7 calls in 3 events, SILVERAG 11 in 8 |
| C3 | We say how much goes | said 2.1 points, went 2.5; average miss 1.3 points | `V/call_days_ahead.csv`, `V/call_size_error.csv` | The plainest rule, "all of it goes", missed by only 1.1 in these years, but by far more in 2014 to 2023 |
| C4 | Less dear is not a lower price | NAV +5.0%, ETF +2.4%, price lower in 43% | `V/call_price.csv` | |
| C5 | The alarm\* came before both storms | 10 trading days before 8 October 2025; 10 of 15 evenings before 20 January 2026 | `V/alarm_breaks.csv`, `V/alarm_spells.csv` | Its two signs (PRESSURE) were picked after both storms. In October 2025 all warning came from them. In January silver was warned on 6 of the last ten evenings, with a pause from 8 to 13 January, gold only 2 trading days ahead. In 2014 to 2023 they were on 8 times and warned of none of 20 breaks |
| C6 | How often the alarm\* is right, gold and silver together | 12 times on: 3 right, 6 false, 3 with or after a break | `V/alarm_score.csv` | Silver alone: 7 on, 2 right, 3 false. Two of the right ones are the same storm. 3 of 6 breaks missed. 17 November to 22 December 2026: 2 more, both false |
| C7 | The risk screen warned of the only lasting breakdown of Mirae's gold and silver funds since 2024 | SILVERAG at HIGH on 10, 13 and 14 October 2025 (28%), breakdown from 16 October | `data/desk/risk.parquet` | One case. Mirae's three overseas ETFs had 19 lasting breakdowns in the same time; nothing is forecast for them. WATCH (12%) on the last evening before. At HIGH on 32 evenings in all, 8 of them around this breakdown |
| C8 | The chance at HIGH is no true frequency: in silver it is far too low in a storm and far too high outside | said 22%, came 20% (50 of 247) | `data/desk/exam_risk.parquet` | **In the two storms 47 of 123, outside them 3 of 124.** A case is one fund on one evening: the 247 fall on 81 evenings. In gold far too high: said 22%, came 4% (9 of 236) |
| C9 | Buyers paid too much | Rs 2,855 crore on Rs 10.3 lakh crore traded; sellers gave away Rs 6,767 crore | `V/money_total.csv` | Measured against the middle fund of the same day only Rs 841 crore: the rest was market-wide. The two storms are three whole months (October 2025, January and February 2026) and hold 41% of all money traded. Rs 920 crore on 20 and 21 January 2026 alone. Rs 290 crore since 1 April 2026 |
| C10 | It was a real loss | Rs 3,190 crore behind metal in India 20 trading days later | `V/money_without_storms.csv` | Rs 1,560 crore of it from purchases on 20 and 21 January 2026. What buyers overpaid, sellers received |
| C11 | Another gold ETF\* is the better buy when yours is dear | +Rs 1,060 on Rs 1 lakh (Rs 540 to Rs 1,740), 11 of 11 episodes, 65 of 76 purchases | `V/other_fund.csv` | A smaller loss, not a profit. 62 of the purchases lie in two episodes, the last one was on 16 Feb 2026. Smallest episode +Rs 5; bought a day later +Rs 460. 6 purchases stand on an old NAV; without them 8 of 8 episodes, +Rs 1,240. The other fund is often small. Silver: 8 of 13, no recommendation |
| C12 | Holders can switch\* | +Rs 820, 9 of 11 episodes | `V/other_fund.csv` | Before tax: only for those who pay little or none |
| C13 | The price chain explains the gap to the world | GOLDETF -20.9% against -24.0%, 29 January to 30 October 2026 | `V/chain_GOLDETF.csv` | World price: New York close of the evening before. The size of a link depends on its place in the chain |
| C14 | The gold signal names the better side | 13 of 17 contract changes since 2024 | `data/desk/gold_book.parquet` | Without the cost of changing between metal and future. "Always metal" would have been right 9 times. The last change ran to 27 November 2026. As a profit not proven: +0.9% a year (-0.1 to +2.1) over 34 months |
| C15 | Our forecast of the size of a change is better than a simple method | average miss 1.3 instead of 1.6 points, 17% smaller | `X/oof/dprem_e_h5_IN_core.parquet` | All unusual gaps of gold and silver ETFs, dear and cheap. On the dear ones "all of it goes" was better still (C3) |
| C16 | In US commodity ETFs a daily warning adds little | 99% of 1,974 unusual gaps since 2020 were half gone on at least one of the next five days (after exactly five days: 85%) | `data/desk/us_exam.parquet` | Every fund and day counted. Part of such a gap is only the different closing hour. All US funds together still had 29 lasting breakdowns, most of them in spring 2020, the largest in commodity funds (USO, April 2020) |

Added by P23 to P26, on data and questions of their own:

| | Claim | Figure | Source | Limit |
|---|---|---|---|---|
| C17 | The afternoon signal: whoever left the dear ETF for another one did better | about Rs 1,100 (a day later, 49 of 56 episodes) to Rs 2,000 (same day, 53) on Rs 1 lakh, 2010 to 2023 | `data/derived/afternoon/table.csv` | Gold only: 54 of the episodes. Not a profit, a smaller loss or a larger gain. The test uses the day's average price as signal, which contains the closing half hour; without it the same-day figure is about Rs 1,400 to Rs 1,800. A confirmation, no blind exam: the evening rule had been seen on these years |
| C18 | The contra trade a day later does not pay | +Rs 276 on Rs 1 lakh in 2015 to 2023 (-Rs 193 to +Rs 754), -Rs 7 since 2024 | `data/derived/contra/trade_table.csv` | Prices of the future at 3:15 PM are an estimate. Tax is left out |
| C19 | Up to 2024 one block of new units would mostly have been enough | 31 of 40 dear days of GOLDETF | `data/derived/contra/units_needed.parquet` | Two rough ways. On 28 of these days the fund traded less than one block in the whole day. Since 2025 one block was enough on none of 6 days |
| C20 | In silver HIGH on the risk screen counts only while the whole market is tense | 1 of 76 cases in a calm market, 49 of 171 in a tense one | `data/derived/screen/cases.parquet` | **Found after the result.** Outside the two storms only 2 of 60 in a tense market. In gold HIGH has meant little either way. Its price stands in section 6.10 |
| C21 | Why USO, BNO and UNG do not follow the price in the news | split between any two days, adds up to the ETF's own price | `data/derived/oilgas/split_daily.parquet` | Since April 2024, and for Brent always, the change of contracts is read from the NAV. Where contract prices exist, a rest of less than one percent stayed unexplained, above half a percent for UNG in three years |
| C22 | How far UNG falls behind in 20 trading days can be said beforehand | average miss 0.54 points against 3.90 of the best simple method, January 2020 to March 2024 | `data/derived/oilgas/forecasts.parquet` | Since April 2024 the miss is 1.18 against 3.98, in 8 months. Arithmetic that futures traders know. For USO only with the limit of section 6.11 |

## 3. What was fixed when

This table matters more than any result. The held-out years were opened on 23 December 2026: the US once, India in two parts. January 2024 to June 2025 was then computed again together with the rest, with the same result.

| Rule | Fixed | Before 2024 to 2026 were opened? |
|---|---|---|
| What counts as an unusual premium (twice its usual swing, and outside the middle ninety-five percent of its last year) and as a lasting breakdown | Specification, frozen with the pre-registration | **Yes** |
| Points cards for the closing, the size of the change and the breakdown; levels WATCH (5.6%) and HIGH (14.7%) | P17, `config/pre_registration.md` | **Yes**, on India to 2023 and the US to 2019 |
| Daily gold signal, contra trades, pass marks of all tests | P17, the same file | **Yes.** That only whole months count was settled after January 2024 to June 2025 had been seen |
| Calm gold rule and gold-only trade | `config/pre_registration_added_rules.md` | After January 2024 to June 2025, before July 2025 to November 2026 |
| Limit of 1% for a premium call; repair of the size with the last 200 known cases | D-072 | **No.** The 200 was chosen on 2014 to 2023. With limits of 0.75% or 1.5% the share is about the same (`reports/value/value_annex.md`, section 1) |
| Days with an old NAV do not count | D-073 | **No**, found by the reviewer. It lowers the share |
| What counts as right: "lower than on the evening of the call" | D-070, D-072 | **No.** The measure fixed beforehand is "half gone on at least one of the next five days": 94%. Still half gone after exactly five days: 85% |
| Two signs of pressure for the alarm\*; what counts as a break and as a warning | D-072 | **No**, after both storms had been looked at |
| How the rupees are counted | D-072, D-073, D-076 | **No.** It is a measurement, no forecast |
| Counting on which side the gold signal stood at each contract change | P21 | **No** |
| Buy another gold ETF\* | D-068, D-073 | **No**, found last |
| Afternoon signal | D-086, `config/afternoon_rule.md` | After 2024 to 2026 had been seen, but before any result of its own test on 2010 to 2023 |
| Contra trade with prices of the same hour, creating units | D-089, `config/contra_rule.md` | After. Judged on 2015 to 2023, before any of its results |
| US oil and gas ETFs | D-093, `config/oilgas_rule.md` | Before any result of 2020 to 2026 on these questions |
| Corrected chances of the risk screen | D-095, `config/screen_rule.md` | **No**, a second look |
| "HIGH counts only in a tense market" | D-096 | **No**, found after the result by the reviewer |

**What had been seen before.** Some Indian values of 2024 to 2026 were known from early data checks (D-033), and both storms were in the news. The assistant (AI) that wrote the code knows public news about all these years too. The signs and settings of the cards were chosen on older years only; the points are fitted again each January on all years before.

## 4. Data

| Data | Source | Check |
|---|---|---|
| ETF prices, units traded, average price | NSE daily files from 2007 | One file for every trading day |
| NAV | AMFI, older scheme codes joined | Agrees with a mirror of AMFI. GOLDBEES from March 2007, no jump at the hand-overs |
| Metal in India | MCX spot price; since 23 December 2026 the jewellers' association (IBJA), moved to MCX's level | Typical difference 0.1 to 0.2% (D-051) |
| Futures | MCX daily files as republished by a broker; COMEX | Volumes of four gold contracts equal an official MCX export on all shared days of 2023. Silver was not compared with one |
| World price, rupee, duty | COMEX and London metal, USD/INR, customs notifications | Duty rows verified in official papers. A surcharge of 2018 to 2021 is missing in the table the cards were fitted with; the price chain has it (I-029) |
| T-bills | RBI auctions | Two auctions in both sources agree. The test used an old yield from 1 October 2026 on; no signal changes (I-028) |
| Trading costs | NSE impact cost, 2010 to 2023; since then estimated from each fund's trading | Predicts unseen months within about a fifth |

23 gold and 16 silver ETFs since 2024; six young ones with less than a year of prices are left out. Days on which the NAV was not renewed are left out of calls, breaks and rupees, because such a gap closes by itself; "another gold ETF" keeps them (C11). The models use every figure only from the moment it was published. For 9 of the 368 calls the NAV itself came out after 8:00 AM of the next trading day; all of them were right. **Licences:** IBJA prices and the republished MCX files are free for research only, US prices from Tiingo and Yahoo for personal use.

## 5. Method in short

- **Points cards.** Each signal falls into a group, each group has points, the sum gives a chance. Anyone can add them up by hand; the dashboard shows every card. Decision trees were tried and never did clearly better.
- **Premium call.** The card on the size of the change says what share of the gap goes; the middle error of the last 200 finished cases is added, so that recent years count more. Its signals: how long the gap has lasted, how fast gaps of the fund closed before, what is new today, how many other funds are off, how dear metal is in India.
- **Breakdown card.** Its signals: how near the gap is to the limit today, in the last week and the last quarter, trading cost of the fund, expected swings of gold, US credit, metal in India, the last days' price.
- **Alarm\*.** PRESSURE: ETF trading, measured against its own last weeks, and the price of metal in India against import cost are both in the top 10% of all earlier evenings since 2010. ALARM: half of the funds are at HIGH. Break: the middle fund is 2% or more off its usual premium. Right: a break follows while the alarm is on or within 10 trading days.
- **Rupees.** At the average price of the day, from 0.5% off usual on, counted on the metal in the units bought: Rs 1 lakh at a premium of a tenth buys metal worth Rs 90,909.
- **Another fund\*.** Wanted fund 2% dearer than usual and above its NAV, other fund at least 0.5% cheaper after costs; both trade Rs 1 crore a day; both bought at the next close; compared after 20 trading days.
- **Test.** Each year is forecast with a card fitted on the years before it. Ranges come from drawing whole months again and again; for the gold signal blocks of three months, for another fund whole episodes.

## 6. Results

### 6.1 The premium call

| Trading days later | Calls | Less dear | Half gone | Dearer than usual, % | Said, points | Went, points | Average miss, points |
|---|--:|--:|--:|--:|--:|--:|--:|
| 1 | 382 | 75% | 48% | 2.7 | 1.1 | 1.3 | 1.8 |
| 3 | 381 | 90% | 72% | 2.7 | 1.7 | 2.3 | 1.6 |
| 5 | 368 | 94% | 85% | 2.7 | 2.1 | 2.5 | 1.3 |

| Market on that evening | Calls | Events | Less dear after five days | Went, points |
|---|--:|--:|--:|--:|
| Alarm\* | 146 | 5 | 98% | 4.0 |
| Pressure\* | 31 | 6 | 71% | -0.2 |
| Calm | 191 | 37 | 95% | 1.9 |

(An event that passes through several states counts in each of them.) While pressure builds, do not count on a quick fall. TATSILV makes most of the difference: without it 88% of 25 calls came down. 21 calls were wrong; all of them are listed in `reports/value/value_annex.md`. 14 more calls have no result, 13 of them from 14 October 2025, because five trading days later NSE held only its one-hour Diwali session and no NAV exists.

![Mirae's page on the evening of 21 January 2026](pictures/mirae_2026-01-21.png)

*Dashboard, evening of 21 January 2026, drawn up afterwards from what was known then.* GOLDETF stood 5.4% above usual. The page said 0.9 points for the next day and 3.4 for five days; 5.5 went on the next day (price -7.0%, NAV -1.9%). Five trading days later the premium was 4.4 points lower, but the price had moved by +9.0%, because gold rose. The page also named IVZINGOLD as a buy candidate\*, Rs 2,980 cheaper on metal worth Rs 1 lakh that evening. A buyer who acted at the next close gained only Rs 90, because the premium was already gone.

### 6.2 The market alarm\*

| Metal | On from | To | Evenings on | Largest gap of the middle fund, % | Outcome |
|---|---|---|--:|--:|---|
| gold | 29 Jul 2024 | 5 Aug 2024 | 6 | 1.5 | only after a break |
| gold | 11 Apr 2025 | 15 Apr 2025 | 2 | 0.5 | false |
| gold | 10 Oct 2025 | 24 Oct 2025 | 9 | 1.4 | false |
| gold | 16 Jan 2026 | 10 Feb 2026 | 15 | 4.8 | right, a break followed, after 2 trading days |
| gold | 23 Mar 2026 | 23 Mar 2026 | 1 | 1.7 | false |
| silver | 29 Jul 2024 | 30 Jul 2024 | 2 | 0.8 | false |
| silver | 9 Apr 2025 | 11 Apr 2025 | 2 | 0.5 | false |
| silver | 23 Sep 2025 | 28 Oct 2025 | 23 | 3.5 | right, a break followed, after 10 trading days |
| silver | 29 Dec 2025 | 9 Feb 2026 | 25 | 9.2 | right, a break followed, after 15 trading days |
| silver | 4 Mar 2026 | 4 Mar 2026 | 1 | 3.2 | break on the same day |
| silver | 23 Mar 2026 | 23 Mar 2026 | 1 | 3.3 | break on the same day |
| silver | 15 May 2026 | 15 May 2026 | 1 | 1.4 | false |

Breaks since 2024 and the evenings with the alarm on among the 10 before:

| Metal | First day | Largest gap of the middle fund, % | Evenings on before |
|---|---|--:|--:|
| gold | 23 Jul 2024 | 3.4 | 0 |
| gold | 20 Jan 2026 | 4.8 | 2 |
| silver | 8 Oct 2025 | 3.5 | 10 |
| silver | 20 Jan 2026 | 9.2 | 6 |
| silver | 4 Mar 2026 | 3.2 | 0 |
| silver | 23 Mar 2026 | 3.3 | 0 |

A plain alarm on the gap itself came on 17 times since 2024 and was right 1 time. In 2014 to 2023 it was the better one: it warned of 17 of 20 breaks, with 29 false alarms. With other limits for the two signs at least two of the three breaks stay warned in 15 of 16 settings.

![Alarm history](pictures/alarm_history.png)

### 6.3 The risk screen

| All Indian funds, five days ahead | Breakdowns warned | Cases at this level followed by one |
|---|--:|--:|
| Our card, HIGH | 26 of 65 | 12% |
| Our card, WATCH or HIGH | 45 of 65 | 8% |
| Simple method, HIGH | 23 of 65 | 9% |
| Simple method, WATCH or HIGH | 30 of 65 | 5% |

A case is one fund on one evening. Over all cases a breakdown followed in about 1%. The simple method is a small model on ten common signs. The levels were set on the years to 2023, so that a fund stands at HIGH on about one evening a quarter at most, on average over all Indian funds.

**For gold and silver alone the lead over the simple method is not proven.** On a score from zero to one, higher is better: all Indian funds 0.077 against 0.042; gold 0.033 against 0.025; silver 0.151 against 0.150. This simple method was the best one before 2024. Another one, a table of size and age of the gap, did better in the test years: 0.053, gold 0.035 (above our card), silver 0.106. "Today's gap is already big" scores 0.037, 0.022 and 0.089. And in silver nearly all hits fall into the two storms: 47 of 123 cases at HIGH there, 3 of 124 outside them.

 The 15% and 30% shown in December were examples.

![Risk screen of SILVERAG on 14 October 2025](pictures/risk_2025-10-14.png)

*SILVERAG, 14 October 2025.* 9 October 6% (WATCH), 10 October 17% (HIGH), 13 October 18% (HIGH), 14 October 28% (HIGH), 15 October 12% (WATCH); breakdown 16 to 24 October, up to 3.9% below usual. The card gives the chance, not the direction: the fund was 1.8% dear on the 14th and 3.7% below usual two trading days later. On that evening only 1 of the 34 earlier cases of silver ETFs at HIGH with a known outcome had been followed by a breakdown, and the page says so.

![Reasons and points](pictures/risk_2025-10-14_points.png)

### 6.4 Rupees

| Days | Traded, Rs crore | Overpaid | Given away | Behind metal 20 days later |
|---|--:|--:|--:|--:|
| all | 1,026,847 | 2,855 | 6,767 | 3,187 |
| without 20 and 21 January 2026 | 989,957 | 1,935 | 6,767 | 1,623 |
| without October 2025 | 960,360 | 2,336 | 6,353 | 2,726 |
| without January and February 2026 | 667,542 | 1,557 | 1,679 | 1,480 |
| without both storms | 601,055 | 1,039 | 1,265 | 1,019 |
| since the NAV rule of 1 April 2026 | 279,122 | 292 | 327 | 193 |

"Behind metal" compares with the price of metal in India. About sellers less is certain: of the Rs 6,767 crore given away 81% lie in the storm months, Rs 1,670 crore on 2 February 2026 alone, a day on which the NAV itself stood above metal at the hour the ETF closed. Those who bought on such cheap days were Rs 3,550 crore ahead of metal 20 trading days later, about half of the sum.

![Which fund cost its buyers how much](pictures/money_funds.png)

*Funds with little trading are left out of the picture.*

On every Rs 1 lakh traded buyers of GOLDETF paid Rs 100 too much (GOLDBEES Rs 120, TATAGOLD Rs 560), buyers of SILVERAG Rs 290 (SILVERBEES Rs 280, TATSILV Rs 680). SILVERAG is not cheaper than SILVERBEES. After a rival closed 1% dear, Rs 1 lakh typically bought Rs 1,030 more metal in GOLDETF than in TATAGOLD, but Rs 60 less in SILVERAG than in SILVERBEES. After GOLDETF itself was dear, it bought Rs 50 less than GOLDBEES. On ordinary days all these funds differ by under Rs 100.

| Another fund\*, on Rs 1 lakh | Years | Episodes better | Average | Range | Bought a day later |
|---|---|--:|--:|--:|--:|
| Gold, buyer | 2010 to 2023 | 16 of 19 | +Rs 700 | +Rs 400 to +Rs 1,020 | +Rs 620 |
| Gold, holder | 2010 to 2023 | 16 of 19 | +Rs 510 | +Rs 220 to +Rs 800 | +Rs 430 |
| Silver, buyer | 2010 to 2023 | 4 of 8 | +Rs 70 | -Rs 110 to +Rs 250 | +Rs 30 |
| Silver, holder | 2010 to 2023 | 2 of 8 | -Rs 170 | -Rs 360 to +Rs 10 | -Rs 220 |
| Gold, buyer | 2024 to 2026 | 11 of 11 | +Rs 1,060 | +Rs 540 to +Rs 1,740 | +Rs 460 |
| Gold, holder | 2024 to 2026 | 9 of 11 | +Rs 820 | +Rs 290 to +Rs 1,510 | +Rs 230 |
| Silver, buyer | 2024 to 2026 | 8 of 13 | +Rs 260 | -Rs 130 to +Rs 660 | +Rs 130 |
| Silver, holder | 2024 to 2026 | 5 of 13 | +Rs 10 | -Rs 360 to +Rs 410 | -Rs 110 |

### 6.5 The price chain

![Price chain of GOLDETF, 29 January to 30 October 2026](pictures/chain_gold_2026.png)

| GOLDETF, points | World | Rupee | Duty | Price in India | NAV | ETF premium | ETF price, % |
|---|--:|--:|--:|--:|--:|--:|--:|
| 29 Jan 2026 to 30 Oct 2026 | -24.0 | +3.1 | +6.7 | -6.0 | +0.2 | -0.9 | **-20.9** |
| 29 Dec 2023 to 31 Dec 2024 | +25.7 | +3.2 | -10.1 | +1.4 | -0.6 | -1.2 | **+18.4** |
| 31 Dec 2024 to 31 Dec 2025 | +67.5 | +8.9 | 0.0 | -1.2 | -3.2 | +0.9 | **+72.9** |
| 31 Dec 2025 to 13 Nov 2026 | -11.4 | +3.7 | +7.8 | +2.0 | -0.1 | -0.5 | **+1.5** |
| 1 Oct 2025 to 15 Oct 2025 | +7.5 | -0.1 | 0.0 | +1.0 | -0.6 | -0.7 | **+7.1** |
| 15 Oct 2025 to 27 Oct 2025 | -0.6 | -1.0 | 0.0 | -2.3 | -0.3 | 0.0 | **-4.2** |
| 29 Jan 2026 to 2 Feb 2026 | -10.5 | +0.2 | 0.0 | -7.1 | +2.1 | -2.8 | **-18.1** |
| 12 May 2026 to 15 May 2026 | -0.9 | +1.3 | +8.5 | -4.7 | 0.0 | -0.1 | **+4.1** |

| SILVERAG, points | World | Rupee | Duty | Price in India | NAV | ETF premium | ETF price, % |
|---|--:|--:|--:|--:|--:|--:|--:|
| 29 Jan 2026 to 30 Oct 2026 | -53.9 | +1.8 | +4.1 | -4.1 | +0.5 | +0.4 | **-51.2** |
| 29 Dec 2023 to 31 Dec 2024 | +20.6 | +3.0 | -9.7 | +2.7 | -0.1 | -0.5 | **+16.0** |
| 31 Dec 2024 to 31 Dec 2025 | +165.8 | +14.1 | 0.0 | -11.5 | -7.5 | -4.7 | **+156.2** |
| 31 Dec 2025 to 13 Nov 2026 | -35.4 | +2.7 | +5.7 | +4.3 | +0.3 | +1.5 | **-20.9** |
| 1 Oct 2025 to 15 Oct 2025 | +8.8 | -0.1 | 0.0 | +12.5 | -0.9 | +0.3 | **+20.6** |
| 15 Oct 2025 to 27 Oct 2025 | -3.8 | -1.0 | 0.0 | -11.3 | -0.2 | -1.2 | **-17.5** |
| 29 Jan 2026 to 2 Feb 2026 | -30.8 | +0.2 | 0.0 | -7.1 | +3.9 | -5.4 | **-39.2** |
| 12 May 2026 to 15 May 2026 | -0.7 | +1.3 | +8.6 | -8.4 | +0.4 | -1.7 | **-0.5** |

The import duty went from 6% to 15% on 13 May 2026. The links are rounded so that they add up to the printed total; one of them can be off by a tenth of a point. The first day matters: on 30 January 2026 Indian prices fell while the New York close of the evening before, used here, hardly moved. In October 2025 SILVERBEES rose 20.5% from the 1st to the 15th; 12.5 points of that came from the price of silver in India against its import cost.

### 6.6 Metal or future

| Contract change | Signal | Future against metal, Rs lakh on Rs 100 crore | Better side named |
|---|---|--:|---|
| 29 Jan 2024 | futures | +114 | yes |
| 28 Mar 2024 | futures | +73 | yes |
| 29 May 2024 | futures | +71 | yes |
| 29 Jul 2024 | futures | +30 | yes |
| 26 Sep 2024 | metal | -33 | yes |
| 28 Nov 2024 | futures | +20 | yes |
| 30 Jan 2025 | metal | +40 | no |
| 27 Mar 2025 | metal | -44 | yes |
| 29 May 2025 | futures | -79 | no |
| 29 Jul 2025 | metal | +6 | no |
| 25 Sep 2025 | metal | -38 | yes |
| 28 Nov 2025 | metal | -503 | yes |
| 30 Jan 2026 | metal | +179 | no |
| 24 Mar 2026 | metal | -150 | yes |
| 29 May 2026 | metal | -239 | yes |
| 29 Jul 2026 | metal | -37 | yes |
| 25 Sep 2026 | metal | -134 | yes |

As a rule for a gold fund, all costs in: +0.9% a year against metal over 34 months, range -0.1 to +2.1. Always holding the future: -2.1% a year. All of the gain came in 2024 (+2.6%; 2025 -0.1%, 2026 0.0%). The value is a loss avoided, and only for a fund that would have used futures.

### 6.7 The afternoon signal (P23)

At 2:32 PM all gold ETFs, and all silver ETFs, are compared with each other per gram of metal, on prices of about 2:15 PM. A fund that is at least 1.5% dearer than usual against the others is named, and a less dear one beside it. Tested on NSE's day files of 2010 to 2023, with the day's average price as the signal, because prices of 2:15 PM do not exist for these years: whoever took the other fund had about Rs 2,000 more on Rs 1 lakh when buying at that day's close and about Rs 1,100 when buying a day later, after 20 trading days and all trading costs. Better in 53 and 49 of 56 episodes; the worst one -Rs 2,860 (same day). The average price contains the closing half hour, which is also the purchase; without it the same-day figure is about Rs 1,400 to Rs 1,800. 54 of the episodes are gold, so nothing is proven in silver. Any big fund would have done as well: the value lies in leaving the dear one. Full tables: `reports/afternoon/afternoon_tests.md`.

### 6.8 The contra trade with prices of the same hour (P24)

The trade tests of section 7 compared an afternoon price of the ETF with a night price of the future. Repaired, the answer stays: a day after the signal +Rs 276 on Rs 1 lakh in 2015 to 2023, a gain in 20 of 37 episodes, and -Rs 7 in 2024 to 2026, 11 of 27. **Where the money goes:** of a gap of Rs 2,801 on Rs 1 lakh only Rs 1,196 goes away while the trade is open; the cash earns Rs 417, the future takes Rs 433, trading costs Rs 905.

Trading at the close of the same day looked better in the older years and met its written mark, but it is not firm and is recommended to nobody: -Rs 40 on average in 2021 to 2023, a gain in 1 of 5 episodes since April 2026, and -Rs 11 since 2024 outside the storms without its three best episodes. A paper log without money watches it. Full tables: `reports/contra/contra_tests.md`.

### 6.9 New units (P24)

GOLDETF closed 1% or more above its value (the dearer of NAV and metal in the unit) on 46 days, SILVERAG on 16. Up to the end of 2024 one block would have been enough on 31 of 40 days for GOLDETF (1 kg of gold) and on 9 of 13 for SILVERAG (30 kg of silver). "Enough" means: down to within half a percent of value. But on 28 and 8 of these days the whole day's trading in the fund was worth less than that block, so a dealer would have been left with most of it. Since 2025 one block was enough on none of 6 days for GOLDETF and none of 3 for SILVERAG. On 21 January 2026 GOLDETF would have needed 237 to 665 kg. For a market maker public prices show no reliable earning: +Rs 263 on Rs 1 lakh before all costs in 2015 to 2023, range -Rs 284 to +Rs 768.

### 6.10 How to read HIGH (P25)

The chances of the risk screen could not be made honest from the past: none of three written marks was met. What helps is the reading. ETFs at HIGH since 2024, how often a lasting breakdown followed:

| | Calm market | Tense market (PRESSURE or ALARM) | Tense, outside the storms |
|---|--:|--:|--:|
| Silver | 1 of 76 | 49 of 171 | 2 of 60 |
| Gold | 3 of 101 | 6 of 135 | none of 30 |

(Without the old NAV of 1 February 2026 only 3 gold cases are left, all in a calm market: for gold the reading does not help. Evenings on which a breakdown was running or had just ended are not counted; 483 of the 808 evenings at HIGH are.) Counting HIGH only in a tense market cuts the false evenings outside the storms from 213 to 88 and whole false warnings from 111 to 77, and keeps all 29 warnings of breakdowns inside the storms. **It was found after the result, and it has a price:** 3 of 4 other warnings since 2024 and 16 of 67 in 2016 to 2023 would be lost. Counting only breakdowns that do not rest on an old NAV it loses all 3 other warnings since 2024. The card, its levels and the alarm stay as they are; a trial log judges the reading. Full tables: `reports/screen/screen_tests.md`.

### 6.11 US oil and gas ETFs (P26)

"Oil rose, why did USO rise less?" Because the fund changes its futures contract every month. A hundred dollars in the fund:

| Fund | From | To | Price in the news | Change of contracts | Interest | Fee | Rest | Price against value | The ETF |
|---|---|---|--:|--:|--:|--:|--:|--:|--:|
| USO | 2 Jan 2009 | 31 Dec 2009 | +71.3 | -60.7 | +0.1 | -0.9 | 0.0 | +0.4 | **+10.2** |
| USO | 8 Feb 2016 | 8 Mar 2016 | +22.9 | -8.8 | 0.0 | 0.0 | 0.0 | -2.4 | **+11.7** |
| UNG | 31 Dec 2019 | 31 Dec 2020 | +16.0 | -61.3 | +0.2 | -0.7 | +0.2 | +0.2 | **-45.4** |
| USO | 31 Dec 2025 | 16 Nov 2026 | +49.3 | +48.7 | +6.7 | -1.5 | 0.0 | -0.7 | **+102.5** |

The steps are rounded so that they add up. The last line has no free prices of the single contracts: the change of contracts is what the NAV leaves, so its rest is zero by construction.

How far the fund will fall behind in the next 20 trading days is the distance between two contracts today, less interest, plus the fee; nothing is estimated.

| Fund and years | Months | Average miss, points | Best simple method |
|---|--:|--:|--:|
| UNG, January 2020 to March 2024 | 51 | 0.54 | 3.90 |
| UNG, since April 2024 | 8 | 1.18 | 3.98 |
| USO, January 2020 to March 2024 (mark missed) | 51 | 2.21 | 2.99 |
| USO, since April 2024 | 25 | 0.35 | 1.43 |
| BNO, since August 2023 | 25 | 0.30 | 0.86 |

(Points of log percent, close to normal percent for small figures.) UNG was said to fall 1% or more behind in 31 months up to March 2024: it fell behind in all of them, by at least 0.8 points, and by 1% or more in 29. **Limit for USO:** in 2020 to 2023 it held several months at once, and since 2024 it had already changed 46% (2024 and 2025) and 84% (2026) of its money on the day of the forecast, so its good figures are mostly arithmetic. **No pair earns the distance:** selling the near fund and buying the one that holds twelve months left +0.56% a month in oil (-0.52% to +1.60%) and -0.18% in gas (-0.97% to +0.60%) up to 2019. Full tables: `reports/oilgas/oilgas_tests.md`.

## 7. The tests that were fixed beforehand

5 of 16 are met, and none of the 3 main ones. The figures of the ranking tests lie between zero and one, higher is better. With so many tests one can be met by luck; the ranges are not widened for that.

| Test | Question | Result (range) | Met |
|---|---|---|---|
| H-CARRY | Main test: is gold through the future, with the cash in T-bills, better than a gold ETF? | -1.5% a year (-6.6 to +3.6) | no |
| H-TRADE | Main test: you hold a dear ETF, does changing to the future for 20 trading days pay? | +Rs 990 a trade on Rs 1 lakh (-Rs 1,140 to +Rs 4,990) | no |
| H-REV | Main test: do we tell better than a simple table which gaps close within five days? | 0.956 against 0.951, difference +0.005 (-0.006 to +0.016) | no |
| H-DPREM | Do we say better than a simple method how much an unusual gap changes? (joint error of a low, a middle and a high forecast) | error 20% smaller (14% to 33%) | **yes** |
| H-BRK IN | Do we warn of lasting breakdowns in India better than the simple method that was best before 2024? | 0.077 against 0.042, difference +0.035 (+0.009 to +0.069) | **yes** |
| H-BRK US | The same in the US | 0.073 against 0.031, difference +0.042 (-0.008 to +0.076) | no |
| H-BASIS IN | Can we tell which MCX mispricing closes the next day? | 0.629 against 0.449, difference +0.180 (+0.035 to +0.324) | **yes** |
| H-BASIS US | The same for COMEX | 0.663 against 0.569, difference +0.094 (+0.006 to +0.205) | **yes** |
| H-SIMPLE | Does trading every 2% gap pay? | +Rs 610 a trade on Rs 1 lakh (+Rs 210 to +Rs 810) | **yes** |
| H-SELECT | Does our rule pick better trades than every 2% gap? | +Rs 380 a trade on Rs 1 lakh (-Rs 1,750 to +Rs 4,230) | no |
| H-FUND | Does the daily metal-or-future rule beat holding metal? | +0.9% a year (-0.1 to +2.1) | no |
| H-WHERE | Are gold and silver ETFs easier to forecast than other Indian funds? | 0.616 against 0.943, difference -0.327 (-0.423 to -0.187) | no |
| H-L1 | Can we forecast the price in India against import cost? | 0.585 against 0.500, difference +0.085 (-0.092 to +0.274) | no |
| H-EXPL | Do our cause tags match the list of incidents? | 4 of 11 right | no |
| H-FUND-2 | Added: does the calmer gold rule beat holding metal, from July 2025 on? | +0.3% a year (-0.3 to +0.9) | no |
| H-TRADE-2 | Added: does the dear-ETF trade pay in gold alone, from July 2025 on? | -Rs 2,440 a trade on Rs 1 lakh (-Rs 4,570 to -Rs 700) | no |

Runs: `20261223-084731_lockbox_us`, `20261223-092953_lockbox_in_all`. Full tables: `reports/evaluation/lockbox_report_v2.md` and its annex.

## 8. What did not work

- **Contra trade: dear ETF against the future.** +Rs 990 a trade on Rs 1 lakh over 90 trades, but -Rs 340 without October 2025 and February 2026. In wild weeks the hours between the afternoon price of the ETF and the night price of the future swamp the gap. Tested again with prices of the same hour: still no (section 6.8).
- **Creating units and selling them dear.** Not reliably above zero even before costs, on public prices (section 6.9).
- **Honest chances on the risk screen.** All three written marks were missed (section 6.10). Learning the card again with both storms among its lessons did not help reliably either, nor did other versions of the alarm.
- **Earning the distance between two oil or gas contracts.** No rule tried was reliably above zero (section 6.11).
- **The contra trade in gold only.** Added before the last months were opened, because silver had lost. Result -Rs 2,440 a trade over 28 trades, most of them in January 2026.
- **Trading every 2% gap.** +Rs 610 a trade, so the test is met. Without two wild months +Rs 490, range -Rs 120 to +Rs 710, and larger orders do not pass either: not used.
- **Gold always through the future.** Paid until the middle of 2025, then the future became dear. -2.1% a year since January 2024.
- **The daily gold signal as a profit.** +0.9% a year, not clear of zero; with a dearer metal trade it loses. The calmer version earned +0.3% a year, also not clear of zero.
- **Trading MCX mispricing.** Which gaps close the next day can be told a little (H-BASIS), but the trade lost money after costs.
- **The risk screen for gold and silver alone.** Met over all Indian funds, but no proven lead over a simple method in the two metals this report is about (section 6.3).
- **Telling which gaps close.** In 2024 to 2026 nearly all of them closed. The card is no better than a simple table of size and age.
- **Forecasting the price in India against import cost.** Not better than guessing in a way that could be trusted.
- **Gold and silver easier to forecast than other Indian funds.** The panel expected it; the opposite came out. Bond and index funds close their gaps almost always.
- **Warnings for US funds.** Just missed their mark, and nearly all breakdowns fell into spring 2020. Shown as background only.
- **Naming the cause of a gap.** 4 of 11 right, no better than luck. Not shown.
- **Waiting until the premium is gone.** The premium went, but the metal rose more in more than half of the cases. No advice.
- **Always moving from the dear to the cheap fund.** A few weeks decide the result. Not a product (D-071).
- **Another silver ETF.** Better in 8 of 13 episodes. Shown as information only.
- **What Mirae's own data would add.** Planned, not measured: no public data on new units exist for India, and the US card does not use them, so there was nothing to compare.

## 9. What was shown on 16 December and what became of it

| Shown | Now |
|---|---|
| Chance of a breakdown in 1, 3 and 5 days, levels, reasons, closest incident on one screen | Built, for every Indian gold and silver ETF, any evening since 2024 |
| WATCH from 15%, HIGH from 30% | Changed: WATCH from 5.6% and HIGH from 14.7% for five days, set by the number of alerts we assumed a desk can bear. Mirae was not asked yet |
| "Or creations suspended" as part of a breakdown | Built as a second version of the label and reported beside the main one |
| NAV rolled forward to the closing time | Built for US gold and silver funds. In India it changes little: Indian gaps are real. For US oil and grain funds it is not possible |
| SIVR, PPLT, PALL, EGPT, ASHR, VOO | Not covered: no free daily NAV history. Corn, wheat and soybean funds were added |
| LightGBM as the model | Changed at the panel's wish: points cards. Trees were tried and never did clearly better |
| Must beat "alarm when today's gap is already big" | Compared for alarm and risk screen. The alarm\* is better since 2024, the simple one was better in 2014 to 2023; the risk screen scores higher (section 6.3) |
| India tested with the US model, unchanged | Changed: India got its own cards, fitted on Indian years |
| Festivals, Budget weeks, rebalancing | Built with verified dates (wedding season by a rule of thumb) and tested, but no card uses them. The brief names the dates |

## 10. Limits

- **Few storms.** Two of them hold 64% of the money and 47% of the calls. 12 alarms are few.
- **The market changed.** Since 1 April 2026 NAVs follow the Indian price; 5 calls came after that day in the research years, and 15 more on 3 evenings of November 2026, all of them less dear five days later.
- **Trading costs are estimates.** The last NSE figures we have are of December 2023. Large orders are not tested.
- **Closing prices and daily averages.** Nobody trades exactly at them. The hours of world price, metal, ETF and future differ.
- **Tax is left out** of every result.
- **Duty is kept by hand.** After every Budget and every notification the table must be checked the same evening, otherwise the price chain is wrong.
- **The held-out years are used up.** Only live days can confirm anything found now.
- **Licences and wording.** Research use only until Mirae holds its own data licences; nothing here is written for clients.

## 11. The live log

Up to 23 Dec 2026: evenings written in time 1, late 0, missing 0.

| Written before the outcome | Said | Judged | Right | Still open |
|---|--:|--:|--:|--:|
| Premium call | 0 | 0 | 0 | 0 |
| Market alarm\* | 0 | 0 | 0 | 0 |
| Another gold ETF\* | 0 | 0 | 0 | 0 |
| Another silver ETF\* | 0 | 0 | 0 | 0 |
| Metal or future | 0 | 0 | 0 | 0 |

These are counts, not results. First judgement after 20 calls in 5 events, 5 alarms and 10 episodes. Only lines written before 8:00 AM of the next trading day count; the time of arrival is noted by GitHub, not by us. The project there is private, so the list can be shown on a screen, not looked up.

**All five live logs**, as of 24 Dec 2026, 4:46 PM (the evening log's line on metal or future is counted apart, because it waits for MCX's file of the next morning):

| Log | Since | In time | Partly | Late | No answer possible | Missing | Still to come |
|---|---|--:|--:|--:|--:|--:|--:|
| Evening signals | 23 Dec 2026 | 1 | 0 | 0 | 0 | 0 | 1 |
| Evening: metal or future | 23 Dec 2026 | 0 | 0 | 1 | 0 | 0 | 1 |
| Afternoon signal | 24 Dec 2026 | 1 | 0 | 0 | 0 | 0 | 0 |
| Paper log: dear ETF against future | 24 Dec 2026 | 0 | 0 | 0 | 0 | 0 | 1 |
| US oil and gas ETFs | 24 Dec 2026 | 0 | 0 | 0 | 0 | 0 | 1 |
| Corrected chances (on trial) | 24 Dec 2026 | 0 | 0 | 0 | 0 | 0 | 1 |

Newest state, and what became of every line: `reports/forward/all_logs.md`.

## 12. How it was checked

- **One opening.** Rules, limits and pass marks were written down and sealed with a checksum before the held-out years were opened; the code opens them a second time only with a logged reason.
- **Reviews by separate AI assistants**, not the one that wrote the code, before each of the last phases was called done. **No person has recomputed the figures yet**; Mirae's quant would be the first. The reviewers worked from the raw tables and found, among others: gaps that were only an old NAV, rupees counted on the money instead of the metal, a comparison that favoured Mirae. All corrected before this report.
- **Knowledge of the day.** For five past evenings all later data were removed; the brief stayed the same letter for letter.
- **P23 to P26** had one independent reviewer each, with own code from the raw files. Found and repaired among others: world prices one hour off in summer and a NAV moved from the wrong day (P24), the calendar of Brent prices (P26), unfavourable figures that had been left out (P25). Lists: D-087, D-091, D-094, D-096.
- **For the first version of this report** two more: one recomputed figures of summary and report from the raw tables with own code, one checked every sentence against code and records. What they found and what was changed: `records/acceptance/P22_acceptance.md`.
- **For this version (P27, 24 December 2026)** again two reviewers, one for figures with own code, one for every sentence, and again a clean copy: all tables of the sections above, those of P23 to P26 included, came out the same. The exams of section 7 were not repeated this time. Lists: D-098, `records/acceptance/P27_acceptance.md`.
- **From scratch (P22, 23 December 2026):** in a clean copy with a new environment all tables were built again from the downloaded files, and the test years were computed again. All data tables, forecasts, trades and rupee sums came out the same; only the names of similar past incidents differ on some days (I-034).

To repeat it: `python -m esw value build` (rupees, calls, alarm), `python -m esw daily --no-update` (brief, dashboard, scorecard), `python -m esw report final` (this report). Runs: `20261223-161539_value`, `20261223-092953_lockbox_in_all`, `20261223-084731_lockbox_us`.

Model estimate for internal research. Not investment advice.