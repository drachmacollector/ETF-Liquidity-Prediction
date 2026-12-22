# Findings: what we found, what we made of it, what we decided

The project's story in plain language, for new sessions and for the final presentation. Update it in every phase; never delete an entry, mark it as replaced. Details live in the files named in each row. All results are on **development data** (US to 2019, India to 2023), exploratory unless stated, and not yet confirmed on the held-out years.

*Model estimate for internal research. Not investment advice.*

## 1. Where things stand (22 Dec 2026, after P16)

1. **ETF price gaps are real and do close**, but how, and whether anyone can earn from it, differs a lot by market.
2. **US commodity ETFs:** big gaps are mostly a clock effect. Nothing left to earn a day later.
3. **Indian gold ETFs:** gaps last for days and close in traded prices. Before costs the trade is clearly positive; after real costs only big gaps in small orders are (point 6).
4. **The strongest money lead (F11, F19 to F21):** from 2015 to 2023, owning gold through the MCX future with the cash in T-bills was about 2% a year better than owning a gold ETF, after trading costs and before tax. It survived a hard stress test, but it was smaller in recent years (about 1% from 2021).
5. **Who can use it.** A saver gives up a fund that costs 0.8% a year, so most of the gain is that fee; tax takes it all from a person in the 30% bracket. A gold ETF may hold up to half its assets in gold futures and pays no tax, but it saves no fee: always using futures gave it about 1.0% a year on that half from 2014, and **nothing from 2021 to 2023**. Using futures **only when they were quoted cheaper than holding metal** did better: in real traded prices +1.75% a year on that half from 2015, but only +0.9% from 2018 and +0.2% from 2021 (F28). On a fund of Rs 1,000 crore with half able to switch, that is about Rs 9 crore, Rs 4.5 crore and Rs 1 crore a year. Strong over the whole period, unproven for today.
6. **The second lead is real but small (F22):** trading every Indian gap of 2% or more earned +43 bps a trade after costs at Rs 1 lakh, and lost money at Rs 10 lakh. In ten years that adds up to about Rs 57,000 on orders of Rs 1 lakh.
7. **Other clear uses:** telling a buyer which gold ETF is cheapest today (F6), warning a buyer to wait when the ETF is dear (F24), and explaining why India moved differently from the world (F12).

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
| F28 | A gold fund that swaps metal for futures only when they were quoted cheaper the day before, all changes at that day's prices | On the money that may switch: +1.75% a year from 2015 (0.6 to 2.9), 8 of 9 years; +0.9 from 2018 (-0.4 to 2.2); +0.2 from 2021 (-1.3 to 1.8). Always futures: 1.3, 0.8, 0.1. In futures 73% of the time | `reports/trading/carry_dev.md` §11, `esw.trading.carry.fund_switch` | Lead idea, in the final exam as H-FUND. Replaces a first look of the same day that gave 1.1 and 0.7 for the later periods because it did not trade the switch at real prices |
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
- **Fix the simple rule before looking at results.** The rule-based score the models must beat was written first (D-039, `config/b_rule_annex.md`).

## 5. Points for the final presentation

| Mirae asked | What we can say today |
|---|---|
| "Can I make money from this?" | Yes, in two ways, both still to be confirmed on held-out years. For a fund: swapping metal for gold futures and T-bills whenever the futures are quoted cheaper, for up to half a gold ETF (F28). For small orders: gaps of 2% or more, about 0.4% a trade after costs |
| Where does it work? | Not in US commodity premiums (clock effect). Indian gold is where gaps last and pay |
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
- Does a model that weighs expected gain against known cost turn F4 positive at a useful size? The simplest version does at Rs 10 lakh (+19 bps), but its range includes zero (F22).
- Everything here must still be confirmed on the held-out years (US from 2020, India from 2024).
