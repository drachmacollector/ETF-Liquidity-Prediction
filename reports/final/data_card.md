# Data card

*What the system reads, since when, and what may be done with it. Checks and gaps in detail: `reports/data/`, `records/FINDINGS.md` section 3.*

*Model estimate for internal research. Not investment advice.*

| Data | Source | From | Used for | Terms, as we read them |
|---|---|---|---|---|
| Prices, units and money traded of Indian ETFs | NSE daily files | 2007 | Everything | Exchange data. No passing on of raw files |
| NAV of Indian ETFs | AMFI, mirror mfapi.in | 2007 | Everything | Public |
| Gold and silver in India | MCX spot price, exported by hand (last: 22 December 2026) | 2005 | Price chain, alarm | No scripts on their site |
| The same, every day since 23 December 2026 | IBJA, moved to MCX's level | live | Price chain, alarm | **Free for research only**; IBJA asks users to subscribe |
| MCX gold and silver futures | Daily files republished by the broker Samco; before May 2015 public copies | 2013 | Metal or future | **No licence for commercial use known to us** |
| World price | COMEX, London, SLV's NAV | 2007 or earlier | Price chain, US | Free feeds, personal use |
| Rupee, volatility, US credit | FRED, Yahoo | 2007 or earlier | Signs of the cards | Public; some series licensed |
| T-bill yields | RBI auctions | 1993 | Metal or future | Public |
| Import duty | Budget papers, customs notifications | 2007 | Price chain | Public. Kept by hand in `reference/duty_india.csv` |
| Trading costs | NSE impact cost, 41 months | 2010 to 2023 | Another fund, trades | Public. Estimated after 2023 |
| US ETF prices and NAVs | Tiingo, issuers' files | 2004 | Background | Personal, non-commercial use |

**For use beyond this prototype Mirae needs its own licences**, first of all for Indian metal prices and MCX futures.

## Rules

- Raw files are never changed. Each one has a checksum in `data/manifests/ingest_log.jsonl`; all 8,383 were compared on 23 December 2026 and are unchanged.
- Raw data are not in the project on GitHub (`.gitignore`), and the project is private.
- Every value carries the moment it became known, and the signs of the forecasts use only what was known that evening. The NAV of the day itself sometimes comes after 8:00 AM of the next trading day (9 of the 368 premium calls of the test years; all 9 were right).
- Research data end on 16 November 2026 and stay as they are. Everything later comes from the live store.

## Known gaps

- No daily number of units for Indian ETFs exists in public.
- Days on which NAVs were not renewed (London closed until 31 March 2026, holidays) are left out of calls and rupees.
- MCX's spot price was frozen on some days of 2012, 2016, 2020 and 2021: treated as missing.
- One MCX file (30 January 2026) comes from a second source.
- The surcharge of 2018 to 2021 is missing in the duty table the cards were fitted with; the price chain shows the right duty (I-029).
- SIVR, PPLT, PALL, EGPT, ASHR and VOO are not covered: no free daily NAV history.
