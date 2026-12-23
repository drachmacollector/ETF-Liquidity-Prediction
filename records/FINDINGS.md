# Findings: what we found, what we made of it, what we decided

The project's story in plain language, for new sessions and for the final presentation. Update it in every phase; never delete an entry, mark it as replaced. Details live in the files named in each row. F1 to F44 are on **development data** (US to 2019, India to 2023). F45 to F54 are the first results on the held-out years (US 2020 to 2026, final; India January 2024 to June 2025, interim, kept as written). **F55 to F61 are the final results on all held-out months.**

*Model estimate for internal research. Not investment advice.*

## 1. Where things stand (23 Dec 2026, P19)

1. **ETF price gaps are real and do close**, but how, and whether anyone can earn from it, differs a lot by market.
2. **US commodity ETFs:** big gaps are mostly a clock effect. Nothing left to earn a day later.
3. **Indian gold ETFs:** gaps last for days and close in traded prices. Before costs the trade is clearly positive; after real costs only big gaps in small orders are (point 6).
4. **The strongest money lead (F11, F19 to F21):** from 2015 to 2023, owning gold through the MCX future with the cash in T-bills was about 2% a year better than owning a gold ETF, after trading costs and before tax. It survived a hard stress test, but it was smaller in recent years (about 1% from 2021).
5. **Who can use it.** A gold ETF may hold up to half its assets in gold futures and pays no tax. Tax takes most of the gain from a person in the 30% bracket.
6. **The metal-or-future rule was improved and now works in recent years too (F29).** Compare the future with metal every day, T-bill interest included; change only when the gap pays for the way in and out. Plan with about 1.8% a year from 2015 and 1.0% from 2021 on the money that may switch (the old rule had 0.2% from 2021). On a fund of Rs 1,000 crore with half able to switch, 1.0% is about Rs 5 crore a year. First real quotes (F39) leave the plan figure about where it was; only later years can confirm it.
7. **Small trades (F31):** only one side is worth it: the ETF you hold is at least 2% dearer than usual, so sell it, buy the future and keep the cash in T-bills. About +76 bps a trade at Rs 10 lakh (-8 to 160), only about two to three chances a year. Not proven.
8. **The forecasts promised to the panel work (F36, F37):** a points card anyone can fill in by hand says how likely a gap is to close in 1, 3 or 5 days, and warns of lasting breakdowns. Clearly better than simple methods up to 2020, a little better or equal from 2021.
9. **Other clear uses:** telling a buyer which gold ETF is cheapest today (F6), warning a buyer to wait when the ETF is dear (F24), and explaining why India moved differently from the world (F12).
10. **The rules are now fixed (D-P17-PREREG-B).** The gold rule, the dear-ETF trade and the forecast cards were frozen with the user's approval before any later year was opened, so the later years can judge them fairly.
11. **Every signal explains itself (F40):** the signal, the reasons, its record, a past case, the main risk. Causes of a gap are only a hint (F41).

12. **First exam on unseen years (P19, 23 Dec 2026).** Nothing broke, little is proven yet. The gold rule earned 1.7% a year (range -0.1 to 3.8), about what we had planned with, but only if metal trades cheaply. The dear-ETF trade worked for gold (+Rs 770 on Rs 1 lakh) and lost for silver (-Rs 1,390). The forecast of the size of a gap change and the Indian breakdown warnings passed. India has 17 more closed months; the verdicts come after them.

13. **Final exam (P19, all months to November 2026, 23 Dec 2026).** None of the three main tests is met. The daily gold signal earned 0.9% a year (-0.1 to 2.1), not proven, but it left the future in time: always holding the future lost 6.4% a year from July 2025. Both rules added before part 2 failed. Three forecasts passed (size of a gap change, Indian breakdown warnings, MCX mispricing).
14. **New course (D-068).** Best lead now: if your gold ETF is 2% dearer than usual, buy the cheapest other gold ETF today. About Rs 1,000 better on Rs 1 lakh per episode since 2024, 15 of 15 episodes, no bet on gold. Found after looking, rare since April 2026: it needs live proof.

## 2. Results so far

| # | Finding | Numbers | Source | Status |
|---|---|---|---|---|
| F1 | Big US commodity gaps close within 5 days but cannot be captured a day later | Close within 5 days: 96 to 100%. Next-day capture: -4 to +2 bps | `notebooks/p12_exploration/gap_closing_first_look.py` | Stands (before costs) |
| F2 | Indian gold gaps close slowly, and part is still there a day later | Close by half within 5 days: 51 to 57%. The gap shrinks by 44 to 53 bps after a one-day delay | same | Stands; part of it is the NAV moving, not the price |
| F3 | Indian gold ETFs traded well below NAV in 2015-2016, market-wide | Median discount about 2% in 2015 and 3% in 2016 for most funds; GOLDBEES 1.6% and 2.4%; HDFC 0.8% and 1.6% | `nav_timing_and_yearly_premium.py` | Explained by F13 |
| F4 | ETF against MCX future, gap of 2% or more, up to 20 days | Before costs +101 bps (ETF rich, 90 trades) and +157 bps (ETF cheap, 70 trades). After measured costs: Rs 1 lakh +32 (-12 to 71) and +53 (1 to 93); Rs 10 lakh -26 and -12 | `esw study hedged` | Stands |
| F5 | Switching from a dear to a cheap gold ETF | Holder, one switch, gap 2% or more, Rs 1 lakh: +26 bps (-5 to 55). Loses at Rs 10 lakh. A desk doing both legs and back loses | `esw study switching` | Stands |
| F6 | A buyer who picks the cheapest liquid fund instead of GOLDBEES when it is 1% or more dearer | +47 bps over 20 days (26 to 67), 1,472 fund-days; only about +11 bps in 2023 | `buyer_picks_cheapest_fund.py` | Stands; a wider spread when selling later is not deducted |
| F7 | MCX gold futures stood about 2% below local gold in late 2013 | Import curbs made metal scarce. From 2015 to 2023 futures are 0 to 70 bps below fair value | `esw build chain` | Known fact reproduced |
| F9 | Silver ETF against MCX silver future, 2022-2023 only | Rich side +124 to +183 bps after costs at Rs 1 lakh, but only 10 to 11 trades in 4 months. Cheap side lost money | `esw study hedged --metal silver` | Too few trades to conclude |
| F10 | Silver futures are priced well above the interest rate | Second contract 7 to 9% a year above the first (2015-2023), T-bill 3 to 8%; gold 2 to 5% | `esw build chain` | Lead for a carry trade, untested |
| F8 | Trading size is small in most funds | Up to 2019, funds other than GOLDBEES typically traded about Rs 0.01 to 1.2 crore a day (middle value about Rs 9 lakh) | `nav_timing_and_yearly_premium.py` | Stands; volumes have grown since |
| F11 | Gold through the MCX future with the cash in T-bills, against holding the ETF | +1.9 to +2.2% a year from 2015 (range about -1 to +5), ahead in 7 to 8 of 9 years against four funds. Choosing the cheaper route at each contract change: +1.8 to +2.4%, worst 12 months much milder. After trading costs, before tax | `esw.trading.carry`, `reports/labels/target_card_v2.md` §7 | Ranges replaced by F19 |
| F19 | F11 after a stress test with a quieter measure (replaces the ranges in F11) | Always the future: +2.0% a year (0.4 to 3.6), 8 of 9 years. Picking the cheaper route at each contract change: +2.6 (1.2 to 4.2), partly luck. From quoted prices alone: 1.8 (0.9 to 2.7). About 2.3 points come from lasting causes: futures curve below T-bills +2.4, ETF cost +1.2, contract changes -1.0, margin -0.3 | `esw study carry`, `reports/trading/carry_dev.md` | Main lead; pre-registered as H-CARRY |
| F20 | What breaks F11 | Contract-change costs doubled: +1.0. Costs of 25 bps a leg: below zero. 15% margin, lower interest and higher costs together: -0.1. From 2021 on: +1.0 (0.8 from quoted prices) | same, §4 | Stands |
| F21 | Who can use F11 | Gold ETF: up to 50% of assets, no tax. See F28 for the gain. Limit per fund: 5 tonnes (about Rs 3,000 crore at 2023 prices). Multi-asset fund: 10%. Company: keeps part. Person at 30%: nothing left (break-even tax about 28%) | `reports/trading/futures_route_rules_tax_margin.md` | Rules checked in SEBI papers; whether SEBI accepts steady use is open |
| F12 | Why India moved differently: 2013 | World gold -27%, GOLDBEES -6%: rupee +11 points, duty +6, scarcity in India +10. Every year since 2008 is explained the same way | `reports/pricing/waterfall_report.md` | Stands |
| F13 | Why gold ETFs stood 2 to 3% below NAV in 2015-2016 | The NAV followed import cost, the ETF price followed gold in India. The World Gold Council reports a record local discount of USD 53/oz in July 2016 | same, §3 | Stands; answers F3. The discount was no bargain |
| F14 | Gold futures rise too slowly, silver futures too fast | Futures curve minus T-bill: gold about -3 points a year (2015-2019 median), silver above T-bills in every year | `reports/pricing/basis_report.md` | Stands; the source of F11 and F10 |
| F15 | US gold and silver premiums are mostly a clock effect | Moving the NAV to the ETF's closing time removes 46% (gold) and 57% (silver) of the noise | `reports/pricing/fairnav_report.md` | Stands; in India it changes nothing, so Indian gaps are real |
| F16 | What tells whether a gap closes, and whether it earns (India) | Closing: a new gap closes, an old one stays (single signals reach AUC 0.74). Earning: only gap size and the ETF's distance from Indian gold hold up among 97 signals | `reports/features/feature_evidence.md` | First look, one signal at a time |
| F17 | Trades that do not pay | Pairs of ETFs: -37 to -181 bps after costs. One-day futures mispricing: about 2 bps before costs of 44 in gold | `target_card_v2.md` §6 | Stands (negative) |
| F18 | "ETF against Indian gold" as the trade signal instead of the premium to NAV | No better after costs with a simple threshold rule | `notebooks/p13_exploration/local_gap_trade.py` | Stands (negative); useful as an extra signal (F16) |
| F28 | A gold fund that swaps metal for futures only when they were quoted cheaper the day before, all changes at that day's prices | On the money that may switch: +1.75% a year from 2015 (0.6 to 2.9), 8 of 9 years; +0.9 from 2018 (-0.4 to 2.2); +0.2 from 2021 (-1.3 to 1.8). Always futures: 1.3, 0.8, 0.1. In futures 73% of the time | `reports/trading/carry_dev.md` §11, `esw.trading.carry.fund_switch` | Lead idea, in the final exam as H-FUND. Replaces a first look of the same day that gave 1.1 and 0.7 for the later periods because it did not trade the switch at real prices. Rule replaced by F29 |
| F29 | Gold fund, metal or futures: a daily rule on the future against metal itself (replaces F28 as the lead rule) | On the money that may switch, after costs: +2.2% a year from 2015 (1.3 to 3.2), +1.9 from 2018 (0.9 to 2.8), +1.5 from 2021 (0.4 to 2.7). **Careful figures:** middle of 90 settings 1.8 and 0.9; settings chosen on earlier years only 1.7 (2017 to 2023) and 1.0 (2021 to 2023). About half of the quoted gap is kept. Both costs at the high case: 0.9 and 0.4 | `esw study gold-switch`, `reports/trading/gold_switch_dev.md` | Lead idea; designed on these years, so only later years can confirm it |
| F30 | Why the recent years were weak | T-bills paid 3.4% in 2021, so the future had little to offer, while six contract changes a year cost about 1%. The old rule looked at two futures months, only at a contract change, and at prices taken hours apart | same, §2 | Stands |
| F31 | The ETF you hold is at least 2% dearer than usual: sell it, buy the future, cash in T-bills, back after 20 days | With contracts that fit the order: Rs 10 lakh +76 bps (-8 to 160), 21 trades; Rs 1 lakh +84 (26 to 131), 55 trades, but -23 on the 7 trades from 2021. Settings chosen on earlier years only: +39 and +66, both with 0 inside the range | `esw study money-rules`, `reports/trading/money_rules_dev.md` | Better than F22 at Rs 10 lakh; few trades, not proven |
| F32 | The same daily rule for someone who holds a gold ETF | GOLDBEES +2.6% a year from 2015 (1.1 to 4.0) and +2.2 from 2021 (0.9 to 3.4); SBI and HDFC alike. The fund's yearly fee saved is part of it. Before tax | `gold_switch_dev.md` §4 | Stands; for untaxed or lightly taxed holders |
| F33 | Models that predict the gain of a trade from several signals | First looks of +87 and +166 bps collapsed when the fit changed slightly or the right contract was used | `reports/models/trials_money.csv` | Dropped (negative) |
| F34 | Buyers, one-year view | Cheapest fund of the day (premium plus trading cost) instead of GOLDBEES: Rs 655 per Rs 1 lakh, Rs 250 from 2021. Waiting 5 days when 2% dear: Rs 545, but gold's own move is four times larger | `money_rules_dev.md` §3, §4 | Stands; extends F6 and F24 |
| F35 | What it costs to trade gold futures and metal | No official spread for MCX gold exists in public. Best guess 1 to 6 bps a leg for small orders, 3 to 10 for large ones, 5 to 25 for metal. Custody and insurance cost a big fund 6 to 8 bps a year | `reports/trading/gold_switch_costs_evidence.md` | Open: ask a broker and a dealer |
| F36 | Which unusual gaps close? A points card, India gold and silver | Against the best simple method (PR-AUC, 1 is perfect): 1 day 0.51 against 0.37, 3 days 0.72 against 0.60, 5 days 0.80 against 0.70. Clear on the tuning years; on 2021 to 2023 only 0.75 against 0.70 for 5 days, with 0 inside the range. When it says 70% or more, 82% closed; below 30%, 24% | `esw models dev`, `reports/models/model_dev_report_v2.md` | Best forecast of the project. Mostly tells calm from stressed times; 1,374 settings were tried |
| F37 | Is a lasting breakdown coming? India | At one alert day per fund and quarter the card warned of 66 of 141 breakdowns, about 3 days ahead; the simple method of 37. On 2021 to 2023 both warned of 15 of 22 | same | Better on the whole, not confirmed in recent years: show both |
| F38 | Does the closing forecast pick better trades? | No: on the dear-ETF trades with a forecast, those with the highest chance to close earned least at Rs 1 lakh (39 bps against 212 for the lowest) | `notebooks/p17_exploration/forecast_checks.py` | Stands (negative); confirms F16: closing is not earning |
| F39 | First real quotes for gold (23 Dec 2026, about 11:00) | MCX, 1 kg contract: February 24 rupees between buy and sell price, April 77 rupees, so about 1 and 3 bps a leg (we assumed 5). One dealer's list price for 995 bars: 700 rupees, 28 bps a purchase or sale (we assumed 10). Gold rule with these costs, development years, middle of all settings: 1.7% a year from 2015 and 0.8% from 2021 (assumed costs: 1.8 and 0.9; real futures cost with 10 bps metal: 2.1 and 1.3) | `notebooks/p17_exploration/gold_switch_quotes.py` | One moment and one dealer. Futures are cheaper than assumed; the price of metal is now the open point |
| F40 | Every signal now explains itself | Reasons in plain words, how often it was right before that day, the closest past case and the main risk: 143,253 forecasts, 2,299 days of the gold rule, 510 dear-ETF signals, 45,004 price-chain texts | `esw explain dev`, `reports/explain/explain_dev_report_v2.md` | Done on development years |
| F41 | Can the system name the cause of a gap? | Only as a hint. It named the listed cause in 5 of 10 incidents; always saying "outdated NAV" gets 4. The planned method (points of the card) got 0. Blocked units are recognised every time (3 of 3), because the stop is a public notice | same, §5 | Not better than luck; we expect the held-out test to fail |
| F42 | How much is a warning worth? | India: a breakdown followed within 5 days on 17% of HIGH days, 9% of WATCH days and 0.7% of normal days. US: under 1% even on HIGH days | same, §3 | India useful; US warnings are background only |
| F43 | Do the most similar past days forecast well? | They rank gaps worse than the card (0.71 against 0.77 for Indian gold and silver, 0.5 is guessing), but on average they are right: 52% closed, 52% expected | same, §4 | Good as an illustration; the card decides |
| F44 | "Trade every 2% gap" on the same terms as our main trade | Rs 1 lakh: +18 bps (-51 to 74) on 157 trades; Rs 10 lakh: 0. Dear side +74, cheap side -45. On the old terms it was +43 (10 to 75) | `notebooks/p18_exploration/every_gap_same_terms.py` | Choosing the dear side is what earns |
| F45 | **Held-out, India part 1:** the daily gold rule (H-FUND) | +1.7% a year (-0.1 to 3.8) on the money that may switch, 18 months; 1.8% in the first half of 2024, 0.8% in the second, 0 in the first half of 2025. Always futures: also 1.7% | `reports/evaluation/lockbox_report_v2.md` §3 | Interim: positive, not proven. Rs 500 crore: about Rs 8 crore a year |
| F46 | **Held-out:** the gold rule hangs on the price of metal | With 0.25% a purchase or sale: -0.8% a year; with the dealer's 0.28% (F39): -0.6%. It changed six times a year, twice as often as before | same | Main weakness. The calm rule (F53) trades metal far less |
| F47 | **Held-out:** gold through the future against a gold ETF (H-CARRY) | From quoted prices +2.5% a year (-2.5 to 7.5), only 8 contracts; against GOLDBEES in real prices +2.7% (0.6 to 4.7). Silver: -4.3% | same | Interim: positive in both years, not proven |
| F48 | **Held-out:** you hold a dear ETF (H-TRADE) | Rs 1 lakh, per trade: gold +77 bps (54 to 103), 20 trades; silver -139 (-233 to -60), 10 trades; both +5 (-124 to 50). 12 of the 20 gold trades come from one event, the duty cut of 23 Jul 2024 | same | Interim: not met. Without one trade of +502 bps gold is at +55. The dearer silver future (F10) explains about a quarter of the silver loss, the rest is not explained |
| F49 | **Held-out:** which gaps close (H-REV) | The gap closed within 5 days on 93% of fund-days with an unusual gold or silver gap, 52% before. The card 0.952, simple table 0.942 | same | Nothing left to tell apart in calm months |
| F50 | **Held-out:** size of the change of a gap (H-DPREM) | Indian gold and silver: error 26% smaller than the simple method (21 to 37%); 10% on the older years. Other Indian funds 5%, US commodity funds 1%, both with 0 inside the range | same | Pass mark met on part 1 |
| F51 | **Held-out:** breakdown warnings (H-BRK) | India: clearly better ranking than the simple method, but at HIGH only 4 of 26 warned (WATCH 13, simple method 5). US, final: 15 of 29 warned at HIGH against 6; pass mark missed because almost all fell in spring 2020 | same | India met on part 1; US not met |
| F52 | **Held-out:** other tests | Where it works: other Indian funds are easier to forecast than gold and silver (0.93 against 0.58). Cause tags 3 of 8, luck. COMEX mispricing: ranking met, no money in it (F17). Every 2% gap: +2 bps | same | As expected, except COMEX |
| F53 | Two better rules, found after part 1 | **Calm gold rule** (leave the future only when it is dearer by one change in and out): 2.1% a year from 2015, 1.1 from 2021 and 1.7 in part 1, where it held the future all the time; with metal at 0.28%: 1.6 and 1.7, where the frozen rule had 1.5 and -0.6. **Dear-ETF trade in gold only:** +84 bps and +77 bps (six episodes) | `notebooks/p19_exploration/better_rules.py` | Ideas only. Part 2 can test them if they are written down first |
| F54 | **Held-out:** buyers | Waiting 5 days when a gold ETF is 2% dear: about Rs 2,050 on Rs 1 lakh (46 fund-days, 5 months). Cheapest fund instead of GOLDBEES: Rs 330 in a year, -Rs 56 in a month | same | Waiting confirmed on few days; the funds now cost nearly the same (F6, F34) |
| F55 | **Final:** gold signal (H-FUND) | +0.9% a year (-0.1 to 2.1) over 34 unseen months; 0.0 from July 2025. Always the future: -2.1, and -6.4 (-10.2 to -3.0) from July 2025. Signal minus always the future: +3.0 (0.5 to 5.8), not a test. 2015 to 2026: +1.9 (1.1 to 2.7), worst 12 months -0.1% | `reports/evaluation/lockbox_report_v2.md` §3 | Not met. Value = loss avoided. Loses with metal at 0.25% |
| F56 | **Final:** gold through the future against a gold ETF (H-CARRY) | -1.5% a year (-6.6 to 3.6); in prices -1.4. From December 2025 the next contract mostly cost 10 to 20% a year more, T-bills paid 5.3% | same | Not met. F11 and F19 do not hold in every market |
| F57 | **Final:** dear-ETF trade (H-TRADE), every 2% gap (H-SIMPLE), gold only (H-TRADE-2) | +99 bps (-114 to 499), all from silver in October and December 2025; +61 (21 to 81), but not without October 2025 and February 2026; -244 (-457 to -70) | same, §2, §5 | Dropped. The night price of the future against the afternoon close of the ETF swamps the gap in wild weeks |
| F58 | **Final:** forecasts | Change of a gap: error 20% smaller, met. Breakdowns India: met, HIGH warned 26 of 65 (simple method 23), WATCH 45 (30); a HIGH day was followed by one in 12% of cases, any day 1%. MCX mispricing: met, but no money in it. Which gaps close: not met. Cause tags 4 of 11 | same | Three of the forecasts hold on unseen years |
| F59 | Waiting when a gold ETF is dear | Against gold it saved Rs 1,930 on Rs 1 lakh in 5 days, but in rupees buyers paid Rs 2,280 more, because gold rose; cheaper on 42% of days | same, §4 | Dropped as advice (replaces the reading of F24, F34, F54) |
| F60 | **Your gold ETF is 2% dear: buy another gold ETF today** | Cheapest liquid other fund, 20 days: +134 bps (109 to 182) on 115 unseen fund-days; +98 per episode, 15 of 15 better. 2010 to 2023: +99 per episode, 48 of 55. Costs of the other fund doubled: +77, 12 of 15. Since April 2026 only two such days | `notebooks/p19_exploration/buy_another_fund.py` | Best lead for buyers; found after looking, checked by an outside reviewer, needs live proof |
| F61 | The NAV change of 1 April 2026 calmed the market | 22 fund-days with an unusual gold or silver gap in seven months, against 1,139 in the 27 months before | same, §8 | Fewer chances for every rule that needs a dear or cheap ETF |
| F22 | Simple trading rules, tested year by year on unseen later years (India, ETF against future, up to 20 days) | Rs 1 lakh: every gap +3 (-25 to 27); gaps of 200 bps or more +43 (10 to 75), 133 trades; dear side alone +67 (31 to 99). Rs 10 lakh: all lose except "expected gain above known cost" at +19 (-16 to 52) | `reports/evaluation/baselines_dev_v2.md` §2 | Stands. The 200 bps limit was chosen on these years, so it still needs the held-out test |
| F23 | The rule-based points score | Ranks closing gaps a little (AUC 0.58) but does not pick better trades: -7 bps against +3 for trading everything | same | Stands (negative) |
| F24 | A buyer who waits when an Indian metal ETF is unusually dear | Avoids +52 bps of premium in 5 days (11 to 82) and +101 in 20 days (27 to 158); 68% and 75% of cases. The gold price can move meanwhile | same | Stands |
| F25 | Which gaps close? Simple methods, India gold and silver, 5 days | "The gap is already big" ranks the wrong way round (AUC 0.32): big gaps last. A table by size and age of the gap reaches 0.65 | same, §3 | The mark for the P17 models |
| F26 | Warnings of lasting breakdowns, India | At one alert day per fund and quarter, simple methods warn of 21 to 26% of 141 cases, 3 to 4 days ahead | same, §5 | The mark for P17 |
| F27 | Oil and gas mispricing cannot be forecast in time | US energy agency prices appear about ten days late, after the forecast window has closed | `esw.evaluation.tasks` | Dropped as a forecast |

**Replaced figures, do not quote:** switching +45 and +68 bps (ignored costs and overlapping trades); futures trade +59 and +82 bps (assumed a 5 bps spread for every fund).

Figures use the complete fund list including closed funds (runs of 22 Dec 2026, 18:2x). Ranges are 95% intervals.

## 3. Data: what we found and what we took

| Data | What happened | What we use | Check |
|---|---|---|---|
| **MCX gold and silver futures** | MCX's site blocks scripts; a first public copy had only gold | The broker Samco openly republishes MCX's daily files: every contract from May 2015. Two public copies cover the nearest contract back to Jul 2013 (gold) and Jan 2014 (silver) (D-042, D-046) | Volumes equal the user's own official 2023 export on all 254 shared days, for four gold contracts |
| **Cost of trading Indian ETFs** | The usual estimate from daily prices was absurd (294 bps for GOLDBEES in 2021) | NSE's monthly impact-cost files, 41 months from 2010 to 2023: GOLDBEES 3 to 4 bps, other big gold funds 4 to 15, thin funds 40 to 250 (Rs 1 lakh, one way) | Predicts unseen months within about 18%; method tested on 17 US funds. Larger orders are extrapolated |
| **Taxes and fees** | The press disagreed about the 2026 tax rise | 183 dated rows. No securities tax on gold ETFs; the 2026 rise covers securities futures, not commodities. Taxes and fees are only about 2 bps a round trip | Budget texts and NSE circulars. Brokerage is our assumption (5 bps ETF, 2 bps futures, per side) |
| **Street gold and silver price (IBJA)** | IBJA sells its history | 12,433 prices from 2014 out of archived web pages; patchy 2020 to early 2025 | 99.9% of gold prices within 2% of MCX. Silver sits about 2% above MCX before mid-2017 |
| **MCX local spot price** | Found frozen: 12 days in Mar 2012, 22 in Mar-Apr 2016, 48 in Mar-Jun 2020, 20 in Apr-May 2021 | Frozen days count as missing (D-045) | Found by comparing with IBJA |
| **GOLDBEES NAV** | Missing before Nov 2016 because the fund changed owner twice | Joined through old AMFI codes: from Mar 2007 (D-037) | No false jump at the hand-overs |
| **Closed gold ETFs** | Three funds that shut down were left out | R*Shares, MOSt Gold and Canara Robeco added (D-044) | Avoids counting only survivors. Results barely changed when they were added |
| **Indian spot at the ETF's closing time** | The price labelled 15:30 was really polled at 13:00 | Interpolated between the 13:00 and 17:00 polls (D-047) | Noise of ETF against spot falls 22% (gold) and 40% (silver) |
| **Import duty 2007 to 2012** | Rupee amounts per 10 g, unverified until now | Confirmed in Finance Ministry notes; the price chain now starts in 2007 | Two official documents |
| **Festival and Budget dates** | | 42 festival dates and 24 Budget dates, checked in two sources; wedding season is an approximate rule | Gold ETF trading peaks on most of the festival days |
| **US silver spot** | London prices are blocked to scripts | SLV's NAV divided by ounces per share | Within about 3 bps of SEC filings |
| **US funds** | | Corn, wheat and soybean funds added; SIVR, PPLT, PALL stay out: no daily NAV history (D-041) | Issuer price equals the market close on 99.9% of days |
| **Rates, macro, positioning** | | Indian T-bill auctions since 1993; US rates, inflation, oil and gas spot; CFTC positions since 2006 | Each stamped with its real publication time |

Not usable: NSE bullion futures files (not found), FBIL MIBOR (behind reCAPTCHA; T-bill used instead). Full list: `reports/data/source_probe_matrix_v2.csv`.

## 4. What we learned about method

- **Measure profit in traded prices, never in the gap itself.** A gap can close because the NAV moves, which pays nobody.
- **Enter a day later.** The day's NAV is only known that night. The original plan sold at a price it could not have known (D-040).
- **Costs decide everything here.** The same trade looked like a clear profit or a loss depending on which cost estimate was used, until we found measured costs.
- **Count one trade at a time.** Overlapping trades made early averages look about twice as good.
- **Check every source against a second one.** That is how the frozen MCX price and three wrong CORN prices were found.
- **Look at who is mispriced.** An ETF can look cheap because its NAV is wrong. Compare it with what the metal costs locally.
- **Check the clock of every price.** Two "daily" prices can be hours apart; that alone made US premiums and most one-day futures signals.
- **Ask who can use it.** The best trade was worth nothing to a taxed person and a lot to a tax-exempt fund. Rules and tax decide as much as the return.
- **Ask how much money fits.** A trade that earns 43 bps on Rs 1 lakh and loses on Rs 10 lakh is a tip for small savers, not a business.
- **Check whether the test can succeed.** With under three held-out years, a true 2% a year passes in about 57 of 100 cases. We say so before the test, not after.
- **Quieter measures beat more data.** Averaging over months removed the clock noise between ETF and future, and halved the range of the gold result.
- **Closing is not earning.** The signals that tell whether a gap closes are not the ones that tell whether a trade pays.
- **Compare prices of the same hour.** The middle of the day's range of the future sits closer to the afternoon price of metal than the night settlement does. That alone made the gold signal more than twice as sharp.
- **Do not let a model learn what is normal from a crisis.** Trained on the 2013 shortage, it bet the wrong way for years. Fair value comes from arithmetic.
- **Refit slightly and look again.** A real effect survives a small change; two excellent trade results did not.
- **Use a contract the order can buy.** The 1 kg gold contract costs over Rs 60 lakh; a Rs 1 lakh order needs the 8 g one.
- **Judge a rule by the middle of all settings, not by the best one.**
- **Let somebody else check.** A fresh reviewer found six errors in the explanations that all our own tests had passed, one of them a look into the future by a day or two (I-014).
- **An explanation can only name what the model looks at.** The cards never look at blocked units, so their points could never name them.
- **A saving against gold is not a saving in rupees.** Waiting looked like Rs 1,900 saved; the buyers had in fact paid Rs 2,300 more.
- **Count episodes, not days.** 119 good days were 15 events, and two of them held most of the days.
- **The best test of a rule is a changed market.** The gold rule was built when futures were cheap. When they became dear, it left by itself.
- **A rule repaired after a bad result can fail the other way.** We dropped silver after it lost; then gold lost and silver won.
- **Rehearse the exam.** The first rehearsal on older years crashed, and an outside reviewer found it before the real years were opened. Afterwards both openings ran through at the first try.
- **One event is one event.** Twelve trades started by the same Budget day count as one piece of luck, not twelve.
- **A rule that sits at its own limit trades too much.** The gold rule went back and forth when the gap hovered around zero.
- **Fix the simple rule before looking at results.** The rule-based score the models must beat was written first (D-039, `config/b_rule_annex.md`).

## 5. Points for the final presentation

| Mirae asked | What we can say today |
|---|---|
| "Can I make money from this?" | Honest answer: no proven profit on unseen years. Two things that save money: a daily signal that kept a gold fund out of futures when they became dear (always holding them lost 6.4% a year), and "your gold ETF is dear today, buy that one instead", about Rs 1,000 on Rs 1 lakh per episode, still to be proven live (F55, F60) |
| Where does it work? | Not in US commodity premiums (clock effect). Forecasts are easier in other Indian funds (F52), but the money is in Indian gold through the future, not in silver (F48) |
| Will the premium come down? | A chance for 1, 3 and 5 days with the reasons in points. Said 70% or more: 82% came down. Said below 30%: 24% (F36) |
| Why should I trust a signal? | It shows its reasons, how often it was right before, a past case and what can go wrong (F40). Example: HIGH in India was followed by a breakdown on 17% of days, against 0.7% on normal days (F42) |
| Why not a rule-based score? | It is one: signals in groups, points per group, no black box. Decision trees were tried and never did better |
| Contra trade with futures | Built and tested with NSE's measured trading costs |
| Who benefits? | Buyers first (cheapest fund), then holders, in small sizes |
| Why did India move differently from the world? | The breakdown (world price, rupee, duty, Indian premium, ETF) adds up exactly; eight worked examples, best one 2013: world -27%, GOLDBEES -6% |
| "Spot against futures: can I use it?" | Yes, over months rather than days: comparing the gold futures curve with the T-bill yield at each contract change picks the cheaper way to own gold (F11) |

Good stories to show: the frozen spot price, the GOLDBEES history, and how measured costs overturned our own early profit figures.

Caution before any use outside internal research: IBJA asks users of its prices to subscribe, and the republished MCX data carry no licence for commercial use that we know of. Mirae would need its own data licences.

## 6. Open questions

- Silver (F10): owning the metal and selling the future earned about 1% a year above T-bills after costs, with a wide range; SILVERBEES has under two years of data. Not conclusive.
- F11: the rules allow a gold ETF to hold 50% in futures, but HDFC says it will do so only rarely. Would SEBI and Mirae's compliance accept it as a steady policy? What does a contract change really cost at size? To ask Mirae after the second presentation.
- Costs on days with a large premium and for orders above Rs 1 lakh (I-011).
- What do a futures contract change and a metal sale really cost at size (F35)? This decides whether F29 is worth 1% or nothing in recent years. A broker's order book in one contract-change week and two dealer quotes would settle it.
- No unseen month is left. F60 and the gold signal must prove themselves on live days (D-068).
