# Recovering the missing GOLDBEES NAV history (I-003, D-037)

18 December 2026 · cloud session · *Model estimate for internal research. Not investment advice.*

## The problem

GOLDBEES (Nippon India ETF Gold BeES, the largest Indian gold ETF) had NSE prices from March 2007 but NAV only from 7 November 2016. The same was true for the IDBI/LIC gold ETF (prices from 2011, NAV only from July 2023) and for the BeES control funds. Without NAV there is no premium, so these years were missing from the India development period.

## Why it was missing

These funds changed fund house: Benchmark → Goldman Sachs (August 2011) → Reliance/Nippon (November 2016), and IDBI → LIC (July 2023). Each time, AMFI gave the scheme a **new scheme code**, and the project only knew the current one. The old codes were not in AMFI's 2010 snapshot, so P02–P05 could not find them.

## How it was found

AMFI publishes a daily NAV report with every scheme for one date (`portal.amfiindia.com/DownloadNAVHistoryReport_Po.aspx?frmdt=<date>`). A public GitHub project keeps every one of these daily files since April 2006, unmodified (`github.com/captn3m0/historical-mf-data`). The cloud session cannot reach AMFI itself, but it can reach GitHub, so all 7,558 daily files were read there and searched for the old codes.

## What was found

| Fund | Codes over time | NAV-days added in the India development period (≤ 2023) |
|---|---|---|
| GOLDBEES | 105085 Benchmark (16 Mar 2007 → 18 Aug 2011) → 115744 Goldman Sachs (22 Aug 2011 → 3 Nov 2016) → 140088 Nippon | 2,367 (2007–2016) |
| LICMFGOLD (formerly IDBIGOLD) | 115939 IDBI (16 Nov 2011 → 28 Jul 2023) → 151961 LIC | 2,829 (2011–2023) |
| NIFTYBEES, BANKBEES, JUNIORBEES | Benchmark → Goldman Sachs → Nippon | 2,418 each (2007–2016) |
| HNGSNGBEES | Benchmark → Goldman Sachs → Nippon | 1,636 (2010–2016) |

Indian gold ETFs gain about 15% more development NAV-days. In 2013, the year of the domestic gold premium, the number of gold ETFs with NAV goes from 9 to 11, including the largest.

## How each link was checked

- **Same fund, same identifier.** The Goldman Sachs and IDBI codes carry the ISIN that NSE used for GOLDBEES and IDBIGOLD in those years (`symbol_history`).
- **Moves like its peers across the change.** At each hand-over, the NAV change of the joined series is compared with other gold ETFs over the same days:

  | Hand-over | Joined series | Other gold ETFs |
  |---|---|---|
  | Goldman Sachs → Nippon (3 → 7 Nov 2016) | −0.41% | −0.39% |
  | IDBI → LIC (28 → 31 Jul 2023) | +0.24% | +0.17% to +0.24% |
  | Benchmark → Goldman Sachs (18 → 22 Aug 2011) | +4.88% | +5.33% (see the next section) |

- **Independent check.** The NAV of 20 Sep 2012 in the files (₹3,053.5886) is exactly the value the AMC reported to the exchange.
- **A trap avoided.** R*Shares Gold ETF also stopped in November 2016, because it merged into Gold BeES, and its NAV level is close. But its NAV change into the Nippon code is +2.36% against −0.39% for peers, so it is not the predecessor. It stays a separate, excluded fund.

## One thing to know about the data

On 22 Aug 2011, the first day under Goldman Sachs, Gold BeES's official NAV drops by about 0.43% against other gold ETFs and stays at that lower level for well over a year. That is in AMFI's published numbers, not a joining error. It most likely reflects a change in how the new fund house valued the gold. The ETF's premium therefore jumps by about +0.4% on that day. That is far below the 2% dislocation floor, so it cannot create a false episode, but it is worth knowing when reading 2011 charts.

## How it gets into the pipeline (run on the laptop)

```
python -m esw ingest-in-nav-history      # old codes via the AMFI API (2010+) and mfapi; AMFI daily reports for 2007-2009
python -m esw curate
python -m esw build pricing
python -m esw build labels
python -m esw build features
```

- `--mirror` reads the 2007–2009 daily files from the GitHub mirror if AMFI's report page refuses scripts.
- The download is about 780 daily files (about 0.3 GB), at one request per second.
- Each old code is used only between its own start and end dates, and every downloaded file is logged in the ingest log.
- After the rebuild, set the four Benchmark → Goldman Sachs links of NIFTYBEES, BANKBEES, JUNIORBEES and HNGSNGBEES to `verified = y` once their premium shows no jump in August 2011. They have no ISIN in 2011, so they could not be fully checked here.

## Also found (not acted on)

Three closed Indian gold ETFs have full NAV histories in the same files:
- R*Shares Gold ETF, 2007–2016;
- Canara Robeco Gold ETF, 2012–2019;
- Motilal Oswal MOSt Gold Shares, 2012–2015.

Adding them would put more gold ETFs into the India development period and reduce survivorship bias. It is a universe change, so it waits for the user's decision.
