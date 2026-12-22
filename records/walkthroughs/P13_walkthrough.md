# P13 Walkthrough — Price Chain, Basis, Fair NAV, Monitors

| Field | Value |
|---|---|
| Phase | P13 |
| Status at time of writing | See `records/STATUS.md` and `records/acceptance/P13_acceptance.md` |
| Period | 2026-12-22 (one session, with helpers for the fair NAV and the monitors) |
| Author | Claude Code |

## 1. Entry conditions

- [x] P12 VERIFIED.

## 2. What was completed

| Task | State | In short |
|---|---|---|
| T13.1 Waterfall | Done | Every link from the world price to the ETF price, 2007 to date; adds up exactly on 95% of Indian gold and silver fund-days |
| T13.2 Basis | Done | Six underlyings, COMEX gold and silver added |
| T13.3 Fair NAV | Done | Works for US gold and silver; changes little in India; not possible for US futures funds |
| T13.4 Street, MCX spot, MCX future | Done | `reports/pricing/waterfall_report.md` §4 |
| T13.5 Known facts | Done | 7 of 8 as expected; the miss is a finding (§4 below) |
| T13.6 "Why did India move differently" | Done | Eight worked examples and a table for every year since 2008 |
| T13.7 Monitors, forward log | Done | `esw monitors`; 24 trading days logged since 17 Nov 2026 |

## 3. How it was built

- **Better spot price (D-047).** The "15:30" MCX price was really the 13:00 poll. It is now interpolated to 15:15. On days when MCX was frozen, the IBJA street price stands in.
- **Four more years.** The rupee duties of 2007 to 2012 are confirmed in Finance Ministry notes, so the chain starts in 2007 instead of 2012.
- **Live store.** The frozen data end on 16 Nov 2026. The monitors use a separate store (`data/live/`) and never touch the frozen one (file hashes checked).
- **Commands:** `esw build chain`, `esw report chain`, `esw monitors`.

## 4. Findings

- **2013 in one line:** world gold fell 27%, GOLDBEES fell 6%. The rupee gave back 11 points, duty 6 and scarcity in India 10.
- **Why ETFs stood 2 to 3% below NAV in 2015 and 2016:** the NAV followed import cost and the ETF price followed gold in India. Indian gold lost its premium over import cost after 2014; the NAV formula did not notice. The discount was no bargain.
- **Futures are cheap to hold in gold and dear in silver.** The gold curve rises about 3 points a year less than the T-bill yield. This is the lead behind the owner's trade in P14.
- **US gold and silver premiums are mostly clock.** The fair NAV removes 46% (gold) and 57% (silver) of the noise. 3 of 4 suspected clock episodes disappear. The apparent 7% SLV discount of March 2008 was no discount.
- **Indian gaps are not clock effects.** 0 of 37 suspected episodes disappear.
- **Negative result:** using "ETF against Indian gold" instead of "premium to NAV" as the trade signal does not improve the futures trade (`notebooks/p13_exploration/local_gap_trade.py`). It stays as a feature.

## 5. Monitor firings in the development period

| Monitor | Where | Firings | Share of days |
|---|---|---:|---:|
| Futures mispricing | MCX gold / silver | 8 / 5 | 0.3% / 0.2% |
| | COMEX gold / silver | 13 / 3 | 0.4% / 0.1% |
| | WTI / natural gas | 304 / 81 | 9.2% / 2.7% |
| Backwardation | MCX gold | 54 | 2.2% |
| Indian premium over import cost | Gold | 253 | 6.2% |
| Unusual premium | Indian gold / silver | 2,830 / 113 | 6.9% / 6.1% |
| | US metal / futures funds | 698 / 1,534 | 6.4% / 4.9% |
| Fund dearer than the cheapest one by 50 bps | Indian gold / silver | 13,451 / 1,023 | 33% / 55% |

The last one fires too often to be an alert. Read it as a daily "cheapest fund" list.

## 6. Decisions

D-047.

## 7. Deviations from the plan

| Planned | Actual | Effect |
|---|---|---|
| Term slope for every underlying | None for COMEX | Only the front month is free; needed for nothing later |
| `gap_IN_US` as a yearly rate | In bps of price | The yearly rate explodes near expiry |
| Fair NAV for US futures funds | Null | Our futures closes are the settlements the NAV uses |
| MCX spot in the live log | Inferred from ETF NAVs after 17 Nov | MCX has no scripted download; a manual export replaces it |

## 8. Better alternatives considered (D-034)

| Alternative | Outcome |
|---|---|
| Signal on the ETF against Indian gold instead of NAV | Tested, not better after costs |
| Premium against the median of peer funds | Built (`prem_peer_bps`), removes about half of the daily noise in Indian gold; used as a feature |
| Own gold through futures and T-bills | Strong lead; tested in P14 |

## 9. Requirements advanced

R04, R05, P03, B01 delivered at the level of this phase; see `docs/stakeholder/Requirements_Traceability.md` §4.

## 10. How to reproduce

`esw curate` → `esw build pricing` → `esw build chain` → `esw report chain`, about 3 minutes. Live log: `esw monitors`, then commit `outputs/forward_log/monitors.csv` before 08:00 IST for it to count as a forecast made in advance.

## 11. Handoff

P14 uses `pricing_panel`, `fairnav_daily`, `layer1_daily` and `basis_daily`. All carry the usual level, spread and band of the gap, computed from earlier days only. P15 joins the basis and Layer 1 by `known_at`.
