# MI-09 India duty and regulatory verification

Reviewed: 2026-12-17. Decision record: D-035. The P02 duty and band rows were audited against official government/exchange records where available. A `verified = n` row remains excluded from Layer 1 or lock classification as specified by the reference-table rules.

## Duty items

| Item | Result | Evidence and disposition |
|---|---|---|
| D1 | Could not confirm in full | Government PIB confirms Rs 300/10 g gold and Rs 1,500/kg silver immediately before 17 Jan 2012, but this review did not find primary evidence for the earlier Rs 100/Rs 200 transitions and their dates. The row remains unverified. [PIB duty history](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=99424) |
| D2 | Confirmed | PIB confirms 2% gold and 6% silver from 17 Jan 2012; Notification 02/2012-Customs is dated 16 Jan and effective 17 Jan. [PIB](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=99424) |
| D3 | Confirmed | Gold 6% from 21 Jan 2013; Notification 01/2013-Customs. [PIB](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=99424) |
| D4 | Confirmed | Gold 8% from 5 Jun 2013; Notification 31/2013-Customs. [PIB](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=99424) |
| D5 | Could not confirm in full | The 10% gold/silver duty from 13 Aug 2013 is confirmed by PIB. The item also asks whether education cess or Social Welfare Surcharge altered the effective rate during 2013-2019; that sub-question remains unresolved, so both rows remain unverified. [PIB](https://www.pib.gov.in/newsite/PrintRelease.aspx?lang=2&reg=48&relid=99424) |
| D6 | Confirmed | Notification 33/2022-Customs is dated and effective 30 Jun 2022; gold BCD became 12.5%. Combined with 2.5% AIDC and nil SWS, total is 15%. [CBIC notification](https://taxinformation.cbic.gov.in/view-pdf/1009482/ENG/Notifications23/2022) |
| D7 | Corrected and confirmed | Effective 13 May 2026. The table previously attributed both rates to Notification 16/2026-Customs. BCD is set by Notification 15/2026-Customs; Notification 16/2026-Customs revises AIDC. Gold and silver bars are 10% BCD + 5% AIDC, nil SWS = 15%. [Gazette, Notification 15/2026](https://egazette.gov.in/WriteReadData/2026/272489.pdf) |

## Price-band items

| Item | Result | Evidence and disposition |
|---|---|---|
| B1 | Could not confirm in full | SEBI's June 2026 circular describes the then-current ETF rule as fixed +/-20% on T-2 NAV (except overnight ETFs at +/-5%). NSE gold/silver rows from July 2020 are independently confirmed from price-band hits in the data. Commencement dates and the full historical rule for all exchanges/groups back to 2007 remain unconfirmed; those older rows remain `n`. [SEBI circular](https://www.sebi.gov.in/legal/circulars/jun-2026/norms-for-base-price-price-bands-call-auction-in-pre-open-session-and-close-out-procedure-for-exchange-traded-funds-etfs-_102121.html) |
| B2 | Could not confirm | NSE Circular 122/2026 separates commodity ETFs from other/equity/debt ETFs, but does not name overseas-equity ETFs. A plain reading suggests the equity rule; specific applicability was not explicitly confirmed. The row remains `n`. [NSE Circular 122/2026](https://nsearchives.nseindia.com/content/circulars/CMTR76101.pdf) |
| B3 | Confirmed and corrected | BSE used T-1 NAV on 1 Feb, the 1 Feb ETF closing price on 2 Feb, and latest available 2 Feb NAV (closing price fallback) on 3 Feb. NSE Circulars 74/2026, 79/2026, and 85/2026 set session-specific bases for 1, 2, and 3 Feb respectively. Both exchanges returned to the standard T-2 regime from 4 Feb. The reference rows are split by session. [NSE 74/2026](https://nsearchives.nseindia.com/content/circulars/SURV72554.pdf), [NSE 79/2026](https://nsearchives.nseindia.com/content/circulars/SURV72566.pdf), [NSE 85/2026](https://nsearchives.nseindia.com/content/circulars/SURV72591.pdf), [BSE 1 Feb](https://www.bseindia.com/markets/MarketInfo/NoticesCirculars.aspx?noticeno=20260201-1), [BSE 2 Feb](https://www.bseindia.com/markets/MarketInfo/NoticesCirculars.aspx?noticeno=20260201-21), [BSE 3 Feb](https://www.bseindia.com/markets/MarketInfo/NoticesCirculars.aspx?noticeno=20260202-50) |
| B4 | Confirmed | BSE Notice 20260904-19 implements the new ETF framework from 7 Sep 2026: T-1 last-30-minute VWAP base, commodity ETF initial +/-6% band with 3% flex step. The BSE row now links to the BSE notice record. [BSE notice 20260904-19](https://www.bseindia.com/markets/MarketInfo/NoticesCirculars.aspx?noticeno=20260904-19); [SEBI circular](https://www.sebi.gov.in/legal/circulars/jun-2026/norms-for-base-price-price-bands-call-auction-in-pre-open-session-and-close-out-procedure-for-exchange-traded-funds-etfs-_102121.html) |

## Regulatory primary text and trading costs

The SEBI 26 Feb 2026 valuation method and Mirae Silver ETF direct-redemption triggers were already transcribed from the primary documents in [`primary_text_notes.md`](primary_text_notes.md), including the effective date 1 Apr 2026 and the stated 1%/7-day, no-quotes/3-day, and bid-size/7-day triggers. No correction was identified in this review.

Trading-cost C-items are not yet actionable: `reference/cost_schedule.csv` and the C-item list do not exist in this checkout. Verify them when P12 creates and flags them; this does not block the completed P02 item review.

## Follow-up (17 Dec 2026, D-036)

- **D5 resolved by a documented assumption.** The 10% rate from 13 Aug 2013 is confirmed (PIB). A Lok Sabha answer states that the 3% education cess applies to these customs duties ([Lok Sabha](https://eparlib.nic.in/bitstream/123456789/587332/1/91305.pdf)); the cess on imports was abolished from 2 Feb 2018. The rows now carry the cess from 17 Jan 2012 to 1 Feb 2018 (e.g. 10.30% total from 13 Aug 2013) and 10% from 2 Feb 2018 to 5 Jul 2019, all `verified = y` with the assumption stated (at most 1 percentage point). Layer 1 is now computed for 2012 onwards.
- **Still unverified:** D1 (per-unit duties before 17 Jan 2012; Layer 1 needs per-unit duty support, a P13 option), B1 (band rules before Jul 2020 on NSE and before Feb 2026 on BSE), B2 (international ETFs from 7 Sep 2026). None blocks P12.
