# P23 to P28: plan for better results

| Field | Value |
|---|---|
| Written | 23 December 2026, at the end of P22, for a fresh chat that knows nothing of this one |
| Decisions behind it | D-082 (reopen the project for better results), D-083 (only the ETFs the Head of ETF Products named; fallback first), D-084 (this plan) |
| Findings behind it | F88 to F94 in [`records/FINDINGS.md`](../../../records/FINDINGS.md); scratch studies in [`notebooks/p23_exploration/`](../../../notebooks/p23_exploration/README.md) |
| Way back | [`docs/operations/FALLBACK.md`](../../operations/FALLBACK.md): tag `fallback-2026-12-23` and a checked copy of the tables |
| State | **P23 is built and tested** (F95 to F101); five live afternoons are still to come. **P24 is done** (24 December 2026, F102 to F109, `reports/contra/contra_tests.md`): the contra trade fails its main test. **P26 is done** (24 December 2026, F110 to F115, `reports/oilgas/oilgas_tests.md`): exact split, forecast works for gas, no pair pays. **P25 is done** (24 December 2026, F116 to F121, `reports/screen/screen_tests.md`): no mark met; HIGH counts only in a tense market. **P27 is built and reviewed** (24 December 2026, F122 to F124, D-097, D-098); it is VERIFIED when the user calls the project finished. P28 waits |

*Model estimate for internal research. Not investment advice.*

**How to use this file.** Read sections 1 to 5 once. Then work on one phase per chat, in the order of section 6. Each phase says what to build, how it is judged, and what happens if it fails. A plan is a starting point (D-034): if something better turns up, write it down as a decision and do that instead.

---

## 1. The idea in one page

The system speaks at 11:30 PM. Whoever listens can act at the next day's close. By then most of the premium is gone, and with it most of the money. **The delay costs more than any weakness of the models.** So the next step is not a cleverer model but earlier and better-timed prices.

| # | Phase | Question it answers | Mirae's question | Chance of a good result |
|---|---|---|---|---|
| P23 | The afternoon signal | What if we say it at 2:30 PM, while one can still act? | G1, G3 | Good: first look about twice the saving |
| P24 | Same-clock contra trade, and creating units | Does "sell the dear ETF, buy the future" earn money when both prices are of the same hour? What can the fund house or a market maker earn? | G3, G5 | Open. This is their main question and was never tested fairly |
| P25 | Risk screen and alarm, second version | Right-sized chances for gold and silver, fewer false alarms | G2 | Small: only two silver storms exist |
| P26 | US oil and gas ETFs: spot against future | Why does an oil ETF fall behind oil, how much next month, and can a pair earn it? | "Should work in the US" (28:17), "the disconnect is spot against futures" (34:44) | Open, not looked at yet |
| P27 | Put it together and check it | Dashboard, brief, scorecard, independent review, closing the project | G6, G7 | |
| P28 | Move the runs off the laptop | Cloud (MI-16) | | |

After that, only when the user asks: material for the second presentation (D-078, D-082).

**What this plan cannot do.** Large gaps have become rare since India changed the NAV rule on 1 April 2026: 1 of the 16 episodes of the first look lies after that date. The system is a smoke alarm. It is quiet most of the time and worth its money in a storm. No plan changes that, and nobody may be promised otherwise.

---

## 2. Rules that hold in every phase

**From the user**
1. **Funds:** Indian gold and silver ETFs, Mirae's GOLDETF and SILVERAG first; US commodity ETFs. No overseas ETFs of Indian fund houses, no funds of other countries, not in the product, not in a model, not as a test (D-083).
2. **Nothing for Mirae** (deck, notes, summary, report, PDF, sign-off request) until the user asks (D-078, D-082). Documents that keep context for later chats are welcome.
3. **Fallback:** build beside the old system. The three live signals, their log `outputs/forward_log/monitors.csv` and the frozen files (hashes in `config/pre_registration.md` B6) are not changed.
4. The daily run stays on the laptop until the user says "start the cloud move" (D-077).
5. Plain words, rupee examples, no statistics terms in questions to the user. Times with AM and PM. Say "less dear", not "cheaper". Never "guaranteed" or "risk-free".
6. Commit and push to `main` after each piece of work, two to three lines, no attribution lines.

**For honest results**
7. **The Indian years 2024 to 2026 are used up.** A result found there is an idea, not proof. Never adjust a rule until an old failed test passes on them.
8. **Write the rule down, then look.** Before a test opens any outcome: rule, data, pass mark and expected result go into one file, committed first; its hash goes into `records/DECISIONS.md`. Afterwards the test runs once.
9. **Count episodes, not days.** Signals of one metal within 5 trading days are one episode (`esw.value.metals.event_id`).
10. **Always show** the simple alternative, the result without October 2025 and January to February 2026, gold and silver apart, and the number of cases since April 2026.
11. Every figure from code, with its file. An independent reviewer with own code before a phase is called VERIFIED.
12. A signal and a purchase never use the same price.

**For the laptop** (16 GB of memory): at most 4 workers with 2 threads each, `OMP_NUM_THREADS=2`. Scripts that finish in about a minute; long tests in parts side by side. Nothing that writes to `data/live` or the log between 11:30 and 11:45 PM or 7:15 and 7:30 AM.

---

## 3. What we know already

Read F67 to F94 for the full text. The points that shape this plan:

| Fact | Figure | Where |
|---|---|---|
| A dear gold or silver ETF is less dear 5 days later | 94% of 368 calls since 2024; after 1 day already 75% | F67 |
| But its price is lower in only | 43% of the cases, because metal rose meanwhile | F67 |
| Buying another gold ETF, signal in the evening, purchase at the next close | +Rs 1,060 on Rs 1 lakh, 11 of 11 episodes; a day later still +Rs 460 | F72 |
| **First look: the same idea in the same afternoon**, real hourly prices, after costs, 2025 and 2026 | **+Rs 1,980, 14 of 16 episodes** (gold 9 of 9, silver 5 of 7). The same signals at the next close: +Rs 960, 11 of 16 | F88 |
| The contra trade ETF against future (H-TRADE), 2024 to 2026 | +99 bps a trade (-114 to 499), 90 trades; without two months -34. Not met | F57, `reports/evaluation/lockbox_report_v2.md` |
| Its weakness | ETF price of 3:00 to 3:30 PM against a future settled at about 11:30 PM. In wild weeks eight hours of metal price are larger than the gap | F57, `src/esw/trading/dear_etf.py` |
| Creating units and selling them a day later | On average +1.4% (gold) and +1.2% (silver) before costs, but in money silver lost, because the storms' premiums were gone the next day | F90 |
| Risk screen at HIGH, silver | a breakdown followed in 47 of 123 cases in the two storms, in 3 of 124 outside them; in gold 9 of 236, where the card said about 22% | F82, F74 |
| Within the day in calm months | almost nothing: about Rs 1 per lakh since April 2026 | F91 |

**Weak points of the first look F88. The new chat must repair or test them, not trust the figure:**
- Only 2025 and 2026, because Yahoo's hourly prices of most funds begin in 2025 (SILVERAG on 15 September 2025) and four funds are needed.
- Three limits were tried (1%, 1.5%, 2%); all three were positive: 15 of 18, 14 of 16, 10 of 11 episodes.
- The purchase price is the middle of high, low and last price of the hour, not a price one certainly gets.
- Days with an old NAV were not taken out. The comparison between funds hardly suffers, but if some funds had a new NAV and others not, a false signal appears.
- The replacement is the fund with the lowest level, also when it is always a little lower than the others.
- The 5-minute file contains a fault in gold (49% of fund-days "dear at some moment", hourly prices say 1%). Not looked into.

---

## 4. Data for the new phases

Tested on 23 December 2026 unless it says otherwise.

| Source | What | Reach | Delay | Notes |
|---|---|---|---|---|
| Yahoo, hourly bars, `GOLDBEES.NS` and so on | Price and volume of Indian ETFs | about 730 trading days back, at the earliest 9 January 2024; **old days disappear**, one each day | 15 minutes for NSE | Bars start at 9:15, 10:15 … 15:15. `period="730d"` fails for younger funds: use `start=`. No bid and ask |
| Yahoo, 5-minute bars | same | 60 days only | same | First copy holds 28 September to 23 December 2026. Must be saved regularly or it is lost |
| Yahoo `GC=F`, `SI=F` hourly | COMEX gold, silver | from August 2024 | 10 minutes | |
| Yahoo `INR=X` hourly | Rupee per dollar | from March 2024 | none stated | |
| **Dukascopy**, `https://datafeed.dukascopy.com/datafeed/XAUUSD/2018/04/16/BID_candles_min_1.bi5` | World gold and silver by the minute | answered for days in 2013 (silver), 2018 (gold), October 2025 (gold) and January 2026 (silver) | not checked, probably next day | **The month counts from 0** (04 = May). LZMA, rows of 24 bytes `>5if`: seconds of the day in UTC, open, close, low, high (divide by 1,000), volume. Answers 503 when asked fast: 6 seconds between requests, up to 3 tries. `USDINR` gave no answer: unknown |
| MCX polled spot, `data/curated/in_spot_polls.parquet` | Metal in India, usually at about 1:00 PM and 5:00 PM, rarely in between | 2005 to 17 November 2026 | | From the user's export (MI-05). After that date the live store derives spot from NAVs and IBJA |
| MCX futures, `data/curated/futures_daily.parquet` | Open (about 9:00 AM), high, low, settlement at night, every contract | May 2015 on; live after 16 November 2026 | next morning | Small contracts: GOLDGUINEA (8 g), GOLDM (100 g), SILVERMIC (1 kg), SILVERM (5 kg) |
| NSE day file, `data/curated/px_daily.parquet` | Open, high, low, close, volume, money traded | 2007 on | evening | The close is the average of 3:00 to 3:30 PM. Money divided by units = average price of the day (`avg` in `fund_days`) |
| NSE website, live fund value (iNAV) | would give the absolute premium at 2:15 PM | live only | | **Not tested.** `https://www.nseindia.com/api/etf` answered 301 without cookies. Try during market hours with `PoliteSession(browser=True)` |
| FYERS account (free plan) | Live quotes with bid and ask; candles | ETFs: last year only; past MCX contracts: 2 years, 10 requests a day | | See the box below |

Saved from tonight: `data/raw/in_yf_intraday/first_look_2026-12-23/` (hourly and 5-minute prices of 30 funds, hourly COMEX and rupee), with checksums in `data/manifests/ingest_log.jsonl`.

> **FYERS, corrected.** Earlier in the chat it was said that its documents list MCX prices back to October 2018. True, but only with the Prime plan (Rs 499 a month plus GST, with a waiting list). The free plan reaches back one year for ETFs and two for past MCX contracts. The login expires every day at 6:30 AM. Their [API terms](https://fyers.in/terms-and-conditions-api) say the data are for trading through FYERS and may not be copied into databases. **So the plan does not depend on it.** Everything below works with the free sources. An account would help only with real bid and ask prices; the user decides, after reading the terms.

**Code to reuse**

| Need | Code |
|---|---|
| All funds, one row per day, with usual premium, average price, old-NAV flag | `esw.value.metals.fund_days(settings, start)`; `wide`, `event_id` |
| Tables including 2024 to 2026 | `esw.evaluation.held_out.settings_for(esw.value.study.STORE, get_settings())` |
| Trading costs of an ETF, measured by NSE | `esw.trading.spread.load_model(settings).estimate(ids, dates, size_inr)["central"]` (bps, one way); charges in `esw.trading.costs` |
| Another fund, evening version | `esw.value.overpaid.other_fund(..., delay=1)` |
| Contra trade, night version | `esw.trading.dear_etf` (**frozen, hash in the pre-registration: copy, do not edit**) |
| Ranges over events | `esw.trading.backtest.mean_ci`, `esw.evaluation.bootstrap` |
| Downloads | `esw.ingest.http.PoliteSession`, `esw.runlog.append_ingest_log`, `sha256_file` |
| Runs | `esw.runlog.RunContext(phase=, purpose=, slug=)` |
| Unattended run, notification, commit, push | `scripts/daily_log.py`, `scripts/install_daily_task.ps1` (copy the pattern) |

---

## 5. Order, gates and what to tell the user

```
P23 afternoon signal ──┬─→ P25 risk screen v2 ─┐
                       ├─→ P24 contra, units ──┼─→ P27 put together, review ─→ P28 cloud (user's word) ─→ presentation (user's word)
                       └─→ P26 US oil and gas ─┘
```

- P23 first: P24 and P25 use its price store. P24, P25 and P26 do not depend on each other. If time is short: P23, P24, P27.
- **After each phase** ask one question in plain words: "This is what came out. Go on with the next one?"
- **Stop rule.** If P23 and P24 both fail, do not search on. Say so, go to P27 with what works today (F67 to F75) and the better-timed answers, also the negative ones. "We tested the contra trade fairly and it does not pay after costs" is an answer Mirae's quant can use.

**Questions for the user at the start of P23** (defaults in brackets, work goes on without an answer):
1. Is the laptop usually awake and online at about 2:30 PM on working days? [Assume not always. The run then writes nothing for that day, and the scorecard counts it as missed.]
2. Is a purchase of a second fund realistic for the people Mirae has in mind, or do they only buy Mirae's own? [Show both: Mirae's fund first, the other fund as information.]

---

## 6. The phases

### P23. The afternoon signal

*Built and tested. The frozen rule is `config/afternoon_rule.md`; it differs from the text below (price per gram, choice of the other fund, D-085).*

**Purpose.** Say at about 2:35 PM which gold or silver ETF is dear right now, which fund of the same metal is less dear, and how much that has been worth, while the market is open until 3:30 PM.

**Tasks**

| ID | Task |
|---|---|
| T23.1 | **Price store.** `src/esw/ingest/yf_hours.py`: hourly bars of all Indian gold and silver ETFs, `GC=F`, `SI=F`, `INR=X`; 5-minute bars as well. Raw files under `data/raw/in_yf_intraday/<day>/`, logged with checksum, added to and never overwritten. One tidy table `data/curated_hours/in_hours.parquet` (new folder; add it to `.gitignore`) |
| T23.2 | **Check the source.** Against NSE's day file: last hourly price against the close, highest and lowest, volume, for every fund and day. Report how often they differ by more than 0.2%. Bad days are left out by a written rule. Find the fault in the 5-minute gold prices |
| T23.3 | **Write the rule down** (`config/afternoon_rule.md`, text below) with pass marks and what we expect. Commit, hash into DECISIONS. Only then T23.4 |
| T23.4 | **Tests** E1 to E3 below, code `src/esw/afternoon/study.py`, run inside `RunContext` |
| T23.5 | **Premium call at 2:15 PM.** Estimate the fund's value now: yesterday's NAV × (world metal × rupee now ÷ the same at yesterday's NAV time). Measure on 2024 to 2026 how far this estimate is from the true gap at the close. If NSE's live fund value can be read, compare both. Use it in the signal only if the typical error is below 0.5%; else show only the comparison between funds, which needs no such estimate |
| T23.6 | **Live run.** Windows task "ESW afternoon", 2:32 PM Monday to Friday, `scripts/afternoon_log.py`: read prices (15 minutes old, so those of about 2:15 PM), apply the rule, append to `outputs/forward_log/afternoon.csv`, commit, push, notify. Also on days without a signal: one line "nothing dear", so that silence is proof too. Aim: done by 2:40 PM |
| T23.7 | **Scorecard** for these lines: what the purchase would have cost between 2:45 and 3:30 PM, result after 20 trading days, evenings missed |
| T23.8 | Tests, records, independent review, acceptance report, walkthrough |

**The rule to start from** (exactly the first look, script `same_afternoon.py`). The new chat may improve it, but before T23.4 and in writing.

1. Funds of one metal whose middle daily trading of the last 20 days, known the day before, is at least Rs 1 crore; at least 4 of them must have traded.
2. `r` = price at 2:15 PM against the fund's own NAV of the day before, in bps. Metal moves all funds alike, so only differences between funds count.
3. `usual` = middle closing premium of the fund's last 20 trading days, known the day before.
4. `dev` = (`r` minus the middle fund's `r`) minus (`usual` minus the middle fund's `usual`).
5. **Dear:** `dev` at least 150 bps. **Take instead:** the fund with the lowest `r`, if it is at least 150 bps below.
6. Both prices between 2:15 and 3:15 PM. Compare after 20 trading days at the close; the difference in trading costs of a Rs 1 lakh order is taken off.
7. Guards: price against yesterday's close between 0.7 and 1.4 (unit splits); the two funds' NAVs may not drift apart by more than 300 bps over the 20 days.

Improvements worth weighing before the freeze: leave out days on which only some funds have a new NAV; choose the replacement by `dev` and level together; an exit when the gap has closed instead of a fixed 20 days (compare 1, 5, 20).

**Tests**

| Test | Data | What it tells | Pass mark (proposal) |
|---|---|---|---|
| E1 | Day files 2010 to 2023, funds with at least Rs 10 lakh a day. Signal from the day's average price, purchase at the close (3:00 to 3:30 PM) | Does it work in years in which it was not found? Counted by closing prices there are about 68 gold and 7 silver episodes. The result was not computed | Average per episode after costs above 0 with the whole 95% range above 0, and at least 60% of the episodes better |
| E2 | Same days, purchase at the next close instead | Is speed really the point? | Same day better than next day, range of the difference above 0 |
| E3 | Hourly prices 2024 to 2026, own code of the reviewer | Is F88 computed correctly? | Same episodes, sums within 10% |
| Live | From the first run on | The only blind proof | First judgement after 10 episodes. At today's pace that can take years; say so |

Honest label for E1: the neighbouring evening rule was seen on these years (+Rs 700, 16 of 19), so it is a confirmation, not a blind exam. The average price of the day contains the last half hour: say so, and repeat with the opening price as a check (openings are noisy, about 150 episodes).

**Acceptance.** AC-23.1 price store rebuilt twice with the same result, difference to NSE reported. AC-23.2 rule committed before any outcome of E1. AC-23.3 E1 to E3 reported whatever they are. AC-23.4 five afternoons in a row written and pushed before 3:30 PM (or the reason for each miss). AC-23.5 `monitors.csv` and the hashes of the frozen files unchanged. AC-23.6 independent review done, must-fix points closed.

**If E1 fails:** the afternoon signal is still shown as information ("this fund is 1.8% dearer than the others now"), without a promise of rupees. That alone answers G1 better than a message at night.

---

### P24. Same-clock contra trade, and creating units

*Done. The frozen rule is `config/contra_rule.md`, the result `reports/contra/contra_tests.md`.*

**Purpose.** Answer Mirae's central question (37:54: "this is trading at a premium, futures are available, I take a contra position: what is my possible earning?") with prices of the same hour. And answer it for the only ones who can do the real arbitrage: the fund house and its market makers.

**Part A: the contra trade**

| ID | Task |
|---|---|
| T24.1 | **World metal by the minute** from Dukascopy, gold and silver, May 2015 to today, only the hours needed: 3:00 to 3:30 PM and the last half hour of MCX (check MCX's settlement rule and closing time, which moves between 11:30 and 11:55 PM with US summer time). About 2,900 days and two metals at 6 seconds each is roughly 10 hours: run it in the background over some nights, or look for a source with monthly files (HistData offers some; not tested) |
| T24.2 | **Future at 3:15 PM** = settlement of the night × (world metal at 3:15 PM ÷ world metal at settlement time) × rupee correction (hourly from March 2024; before that none: measure the error). Second way, independent of the first: metal in India at 3:15 PM (`domestic_spot_inr`, already read between the 1 PM and 5 PM polls, D-047) × (future ÷ spot, middle of the last days). The first misses a change of the premium in India during the evening, the second a move between the polls. Where the two disagree by more than 0.5%, look at the day |
| T24.3 | **Prove the estimate:** compute MCX's opening price of 9:00 AM the same way from the night before and compare with the true one; compare the two ways of T24.2 with each other. Report the typical error, in calm weeks and in storms apart. Go on only if it is clearly below the gaps we trade (target: under 0.3% typical) |
| T24.4 | **Write the rules down**, then test. (a) H-TRADE unchanged in everything except the clock. (b) The same with entry on the day of the signal, at 3:15 PM. (c) The same with an exit when half of the gap is gone, at most 20 days. Gold and silver apart; Rs 1 lakh and Rs 10 lakh |
| T24.5 | Choose on 2015 to 2023. Then open 2024 to 2026 once and call it what it is: a second look at seen years with better prices |

What to expect: better clocks do not raise the average by themselves, they shrink the range. (a) will most likely become a clear yes or a clear no. (b) can also raise the average, because the premium falls fastest on the first day. Futures often cost more than interest: in silver the next contract stood 7 to 9% a year above the near one while T-bills paid 3 to 8% (F10), in gold 10 to 20% from December 2025 (F56). Whoever sells the ETF and buys the future pays that. Count it in every trade.

Pass mark (proposal): on 2015 to 2023 average per episode above 0 after costs with the whole range above 0, and in 2024 to 2026 the same sign without October 2025 and January to February 2026.

**Part B: creating units**

| ID | Task |
|---|---|
| T24.6 | **Rules of the game** from the scheme documents of [GOLDETF](https://www.miraeassetmf.co.in/docs/default-source/sid/21-sid-mirae-asset-gold-etf-may2025.pdf) and SILVERAG: size of a creation unit, charges, cut-off time, when the units arrive, metal or cash, GST on the metal. Known: market makers deal directly in creation units on every business day; others only above Rs 25 crore. Every row with page and date into `reference/creation_rules_in.csv` |
| T24.7 | **Earning of a market maker** on every day since 2015: sells units at the premium of the hour, buys metal or the future at the same hour. Costs: metal 10 and 28 bps (F39), charges, delivery time, 5% and 10% of the day's trading. Rs crore a year, storms apart |
| T24.8 | **What the fund house needs:** how many units (kg of metal, Rs crore) would have brought the premium of GOLDETF and SILVERAG back to 0.5% on each dear day? A figure a product head can use the same afternoon |
| T24.9 | **When it was impossible:** metal was scarce in October 2025, and the silver funds of funds of Kotak, SBI, Tata and UTI took no new money from 10 to 14 October on (`data/curated/operational_event.parquet`; most reopened on 23 to 27 October). Whether market makers could still get units is not known: look for it. Days without proof that it was possible are shown apart, not as profit |

The result of Part B is an earning on paper for a professional. Label it so. The first look (F90) used the next day's average price; its loss in silver shows what one day of waiting costs.

**Acceptance.** AC-24.1 error of the 3:15 PM estimate reported. AC-24.2 rules committed before outcomes. AC-24.3 one table "contra position: average earning, cases, worst case, without the storms", for both metals. AC-24.4 creation rules with sources. AC-24.5 independent review.

**If Part A fails:** the answer is "the contra trade with futures does not pay; the money is in the choice of the fund and, for Mirae, in creating units in time". Do not try further versions.

---

### P25. Risk screen and alarm, second version

*Done. The frozen rule is `config/screen_rule.md`, the result `reports/screen/screen_tests.md`.*

**Purpose.** Chances that mean what they say. Today HIGH means about 20% in the text and in truth 38% in a silver storm, 2% outside one and 4% in gold.

**Be modest here.** All Indian silver breakdowns: 39 cases of single funds, 31 of them in October 2025 and January 2026. That is two events. No method can prove an improvement in silver on such data, and a model trained on both storms will look perfect on them. Success is honest chances and fewer false alarms, not a higher score.

| ID | Task |
|---|---|
| T25.1 | Table of the exam forecasts by metal, storm or calm, WATCH or HIGH (start: `esw.brief.exam.high_evenings`, F82) |
| T25.2 | **Correct the chances per metal** without touching the card: the share that really followed among earlier cases of the same metal and the same market state (calm, PRESSURE, ALARM), pulled towards the metal's average when cases are few. Year by year, only with what was known |
| T25.3 | **Relearn the card** with gold and silver apart and with 2024 to 2026 among the lessons, tested by leaving out one storm at a time (learn without October 2025, test on it, and the other way round). Against today's card and a plain table by size and age of the gap |
| T25.4 | **Alarm:** today's rule stays as it is in the live log. Beside it, count how the false alarms change if ALARM or PRESSURE must hold for two evenings, or if both metals are looked at together. No new inputs were found useful before (D-072: rejected list) |
| T25.5 | If T25.2 or T25.3 is better in the leave-one-out test: show it on the dashboard as "corrected chance" beside the frozen one, log both |

**Judged by:** said chance against what happened, per metal and state (within 5 points); false HIGH evenings in calm markets at least halved; breakdowns warned in the two storms not fewer than today. **If nothing beats the plain correction of T25.2, take T25.2.** It is probably enough.

---

### P26. US oil and gas ETFs: the gap between spot and future

*Done. The frozen rule is `config/oilgas_rule.md`, the result `reports/oilgas/oilgas_tests.md`.*

**Purpose.** The Head of ETF Products expects results in the US (28:17, 31:39) and named crude-oil ETFs and "the spot and futures disconnect" (34:44). Our US result so far is dull: premiums there are a matter of the clock (F1, F15). But an oil ETF has another gap, far larger than any premium: it holds futures, changes them every month, and falls behind the oil price when the next contract is dearer.

**Not looked at yet. General knowledge, no result of ours.** Start with a data check, then rules, then tests.

| Question | How |
|---|---|
| "Oil rose 10%, why did USO rise only 4%?" | Same table as the Indian price chain: oil, change of contracts, fee, rest. USO, UNG, BNO |
| How much will it fall behind in the next 20 trading days? | From the distance between the first contracts today. EIA has contracts 1 to 4 daily until 5 April 2024 (in the project); later single contracts from Yahoo (`esw.ingest.market.fetch_contracts`) or the ETFs' own holdings |
| Can one earn it with a contra position? | Two US ETFs on the same oil at the same closing time: USO (near contracts) against USL (12 contracts), UNG against UNL. When the curve is steep, sell the near one, buy the far one. Prices reach back to December 2007 (USL) and January 2010 (UNL) |

- Learn on years to 2019. The years 2020 to 2026 have not been opened for this question: open them once, after the rule is written.
- Traps: USO changed what it holds in spring 2020; USO and UNG had reverse splits; USL and UNL trade little, so their spread decides; borrowing fees for selling short; the 2020 oil crash is one event.
- Mispricing against the official spot price cannot be forecast in time, because EIA prices come ten days late (F27). Use futures, not spot.
- USL and UNL may be used (D-092, on the user's general word of 24 December 2026).

**If it fails:** the explanation (first row) is still worth a page, because it is exact arithmetic.

---

### P27. Put together, checked, closed

| ID | Task |
|---|---|
| T27.1 | Dashboard: a first page "Now" (afternoon signal, age of the prices in minutes), the contra answer with its table, corrected chances, page on creating units, US page. Old pages stay |
| T27.2 | Brief at night unchanged, with one new block: what the afternoon said and what became of it |
| T27.3 | Scorecard with both logs |
| T27.4 | Everything rebuilt in a clean copy; all tests; two independent reviewers (figures, sentences), as in P22 |
| T27.5 | `esw report final` updated as internal memory; requirement table (`docs/stakeholder/Requirements_Traceability.md`) with the new states |
| T27.6 | Ask the user whether the project is finished. If yes: MI-12, P22 and P27 to VERIFIED, tag `v3.0-research-complete` |

### P28. Off the laptop

Only when the user says "start the cloud move". Guide: [`docs/operations/CLOUD_MOVE.md`](../../operations/CLOUD_MOVE.md) (MI-16). New since it was written: the 2:32 PM run. GitHub's timer can start many minutes late, which matters in the afternoon and not at night; test it for two weeks beside the laptop, or use a small always-on computer for the afternoon run.

---

## 7. What was looked at and dropped (do not start again without new data)

| Idea | Why not |
|---|---|
| Overseas ETFs (MAFANG, MASPTOP50, MAHKTECH) | User (D-083). Smaller premium 5 days later in 58 to 61% of cases, hardly better than a coin (F94) |
| Japan, China, Korea | User (D-083). Only dear days were counted; what followed was not looked at (F92) |
| US metal trusts (Sprott) against plain ETFs | Nothing left after costs in 2015 to 2019 (F93) |
| Searching gaps within the day in calm months | About Rs 1 per lakh (F91) |
| Waiting instead of buying, always holding futures, rotation between funds, trading every 2% gap | F59, F56, F62, F57 |
| More signals for the alarm, large night moves of the world price | D-072, F77 |
| Changing frozen tests until they pass | It would be found, and it would not hold live |

## 8. Risks

| Risk | What to do |
|---|---|
| Yahoo changes or blocks the prices | Keep every raw file. Second way: NSE's live page. The night log does not depend on it |
| The laptop sleeps at 2:32 PM | Miss is written down; P28 solves it |
| 1 February 2027, Union Budget: duty may change | One row in `reference/duty_india.csv` the same evening; the afternoon rule compares funds only and is not affected |
| Too few new cases before the second presentation | Say it. Show E1, the hourly years and the live lines apart |
| A good result that is too good | Look for one price used twice, an old NAV, a unit split, one event counted many times |
| Prices are free for research only (Yahoo, Dukascopy, IBJA, republished MCX files) | Mirae needs its own licences for anything more |

## 9. When a phase is done

Acceptance report and walkthrough from `docs/process/templates/`, STATUS, DECISIONS, ISSUES, FINDINGS, PROGRESS_LOG, HANDOFF with a new prompt, commit and push. Then stop and hand over: one phase per chat.
