# MI-13 — Manual Download of MCX Futures History and IBJA Rates (fallback)

| Field | Value |
|---|---|
| Needed by phase | P12 (only if automation cannot reach the full history) |
| Required or optional | Conditional: requested only for the gaps listed in `records/MANUAL_ACTIONS.md` under MI-13 |
| Estimated user time | 30–90 minutes |

## Why this might need you

The spot–futures basis module (asked for by Mirae's Head of ETF Products) needs daily prices of MCX gold and silver futures for as many years as possible. MCX publishes a date-wise bhavcopy, but automated access to older dates may be limited. IBJA reference rates (the "street" price) may also be published only for recent periods. If the agent cannot reach the history automatically (D-010 allows browser-like access), it will ask you for exactly the missing pieces.

## Step-by-step (only for the items the agent lists)

1. **MCX bhavcopy.** Go to https://www.mcxindia.com → Market Data → Bhavcopy. Choose the date range or date the agent lists, segment "Commodity Futures", and download (CSV/Excel). If the site offers a commodity-wise historical download (Market Data → Historical Data), select GOLD, GOLDM, SILVER, SILVERM (and the others the agent lists), the longest range offered, and download.
2. **IBJA.** Go to https://ibjarates.com (or the IBJA site the agent names) and download the historical rates for gold 999/995 and silver 999 for the range offered.
3. **Vendor file (alternative).** If you have access to a data vendor or broker export (e.g. a broker's historical data tool) with daily MCX futures data by contract, that works too: export date, contract (symbol + expiry), open, high, low, close, settlement price, volume, open interest.
4. Save the files **without opening and re-saving them in Excel** into:
   - `data/manual_drop/in_mcx_fut/` named `MCX_<symbol-or-ALL>_<from>_<to>.<ext>`
   - `data/manual_drop/in_spot_street/` named `IBJA_<metal>_<from>_<to>.<ext>`
5. Tell the agent which items you completed and the earliest date you could get.

## What the agent does next

Runs `esw manual-register` (logs every file with its checksum), parses the files with tested parsers, cross-checks overlapping dates against the automated data, and records the achieved coverage in the P12 walkthrough. If history is still missing, the basis module starts where the data start, and that is stated in every report.
