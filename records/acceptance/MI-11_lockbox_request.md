# MI-11: your sign-off for opening the held-out years

*Model estimate for internal research. Not investment advice.* Prepared 23 Dec 2026. Reading time about 15 minutes.

## 1. What you are deciding

We built everything on older years (US to 2019, India to 2023). The later years were locked away. Opening them is the exam: it shows whether the ideas also work on years they were not built on. An exam can be taken only once, so you decide when.

## 2. What will be judged

| Test | Question in plain words | Result on the older years | Our honest guess |
|---|---|---|---|
| **H-CARRY** (main) | Is gold through the future, with the cash in T-bills, cheaper than a gold ETF? | 1.8% a year; 0.8% from 2021. Rs 1 crore: Rs 1.8 lakh a year | Open; recent years were weaker |
| **H-TRADE** (main) | You hold a gold or silver ETF that is 2% dear: does changing to the future for 20 days pay? | Rs 730 on Rs 1 lakh per trade, 71 trades; Rs 180 on the 23 trades from 2021 | Open, few trades |
| **H-REV** (main) | Do we know better than a simple table which gaps will close? | Yes up to 2020, a little from 2021 | Open |
| **H-FUND** | Does a gold fund save money by the daily rule "metal or future"? | 2.2% a year from 2015, 1.5% from 2021. Careful figures: 1.8% and 1.0%. On Rs 500 crore, 1.0% is about Rs 5 crore a year | Our best lead |
| **H-SIMPLE** | Does trading every 2% gap pay, without choosing? | On the terms we propose: Rs 180 on Rs 1 lakh per trade, not clear of zero. On the old terms: Rs 430, clear of zero | We expect it to fail |
| **H-SELECT** | Does our rule choose better trades than "every 2% gap"? | Rs 730 against Rs 180 | Open |
| **H-EXPL** | Do our cause tags match the incident list? | 5 of 10, about luck | We expect it to fail |
| H-DPREM, H-BRK, H-WHERE, H-L1, H-BASIS | Size of the change, breakdown warnings, where it works, two side questions | See `config/pre_registration.md`, A6 | Mixed; H-WHERE should fail |

Every result will be reported, good or bad.

## 3. One step or two?

India has 34 locked months. You can open them all at once or in two parts: January 2024 to June 2025 first, July 2025 to November 2026 later.

| | All at once | Two parts (**our advice**) |
|---|---|---|
| What you gain | The final answer now | If part 1 looks bad, we can write a new rule and test it on part 2, months that decided nothing so far (section 4). The rules frozen now stay as they are |
| What you lose | If it fails, only new live data can test a better rule. That takes a year or more | The final answer comes later. Part 1 alone is short: a gold rule that truly earns 2% a year would pass there in only about 1 of 3 cases, against 7 of 10 with all months |
| The rules we have now | Judged on all 34 months | Also judged on all 34 months, after part 2. Nothing is lost for them |

Part 2 holds the wild months: silver in October 2025 and the crash of February 2026. Part 1 is calmer, so a good part 1 does not promise a good part 2.

The US years are opened once. No money rule depends on them.

## 4. What was already seen

- A few Indian values after 2023 were seen while checking files, among them silver ETF premiums of October 2025, funds stuck at their price limit on 1 February 2026, and a check of NAVs up to November 2026. All but a few lie in part 2. They never decided a rule (list: A8 of the pre-registration).
- The AI that did the work has read public news about these years. That cannot be undone. The live record kept since November 2026 does not have this weakness.
- Costs without a source are our own assumptions. A dealer's list price for metal was dearer than we assumed (F39).

## 5. State

| Item | Value |
|---|---|
| Part A and B | Frozen, `3f6ba5581f1b…` (D-P17-PREREG-B) |
| Appendix P18, terms of H-SIMPLE, opening | Draft: `config/pre_registration_appendix_draft.md`; frozen after your answer |
| Final hash | Added here after the freeze |

## 6. How to sign

First answer the two open questions (terms of H-SIMPLE, one step or two). Then we freeze the text, put the final number here, and you reply:

```
MI-11: I have read the pre-registration (hash <first 12 characters>) and authorise opening the held-out years: US, and India <part 1 / all>.
```

There is no hurry. Part of the work that follows (daily brief and dashboard, P21) can start without the sign-off.
