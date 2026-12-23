# What it costs to switch between metal and the MCX gold future

Model estimate for internal research. Not investment advice.

Checked on 22 Dec 2026; section 3a added on 23 Dec. 1 bps = 0.01%, or Rs 1,000 on Rs 1 crore. Outside section 3a, no gold or fund price or return from 2024 on is used here.

## 1. Short answer

- **We found no official bid-ask spread for MCX gold.** Neither SEBI's required content for the exchanges' yearly contract reviews nor the studies we opened gives a level. Our 5 bps per futures leg is still an assumption. The little evidence there is says it looks careful for small orders and about right for large ones.
- **Rolling can be done in one order.** MCX opened a calendar-spread order book in April 2015. We could not confirm that it is still open. If it is, a roll pays roughly one spread, not two.
- **Metal: 10 bps per purchase or sale is still an assumption.** Fund documents say the dealer's price includes a spread, but none gives a number.
- **Holding metal costs a big fund about 6 to 8 bps a year** (custody plus insurance, GOLDBEES accounts). A very small fund paid about 25 bps for custody alone. This saving can be added to the futures side, if the fund's contracts let the cost fall.
- **T-bills as margin:** SEBI has allowed it since the 1 Oct 2015 framework, at a 10% haircut; 2% since Feb 2019. MCX's own list in Sept 2016 did not show them. So do not count interest on margin before 2019.

## 2. Evidence

"Read" means we opened the document. "Our sum" means we calculated it.

### Futures: spread and depth

| Item | Figure | Year | Source | How sure |
|---|---|---|---|---|
| Official spread or impact cost | None found. SEBI's list of what exchanges must publish each year has volume, open interest and delivery, but no spread or impact cost | 2020 rule, in 2023 circular | [SEBI Master Circular, para 2.5 and Annexure H](https://www.sebi.gov.in/sebi_data/attachdocs/aug-2023/1691151096694.pdf) | High, read. The MCX reviews themselves were blocked |
| Smallest price step | Re 1 per 10 g: 0.2 to 0.4 bps at 2015-2023 prices. Largest single order 10 kg | 2019 | [MCX gold specification, broker copy](https://www.ventura1.com/Commodity/ContractPDF/Gold.pdf) | High, read |
| Practitioner's view | "Liquid enough" for 100 lots, "but be prepared for a 15-20 spread hit". If this means rupees per 10 g, it is about 3 bps on roughly Rs 60 crore | May 2023 | [Zerodha Varsity, reader comments](https://zerodha.com/varsity/chapter/gold-part-1/) | Low: one remark, unit not stated |
| Hobby project's cost model | About 16 bps a round trip in a pair of the small gold contracts, 2022-24; about 5 bps in 2025-26 | 2026 | [GitHub project](https://github.com/luckypant10307-coder/GOLD-MCX) | Low: modelled, not real fills, and not the 1 kg contract |
| Effect of the July 2013 tax | Impact cost of a Rs 1 crore gold order rose 34% between two sample days. No level given | 2013 | [ICRIER paper 272, table 4](https://www.icrier.org/pdf/working_paper_272.pdf) | Medium: two days only |
| Same, second source | Best bid-ask gap about Rs 48 wider, unit not stated | 2013 | [IIM Bangalore professor's note](https://indiafa.org/topic/time-ctt-done-away/) | Low |
| Trading per day, 6 to 13 calendar days before expiry | Near month 5,064 lots, next month 3,322 lots (1 lot = 1 kg), about Rs 2,000 crore in the next month | 2023 | Our sum, project's MCX daily file | High |
| Same, thinnest year | Next month 896 lots, about Rs 260 crore a day | 2017 | Our sum | High |
| Next month at other times | 527 lots a day; third month almost nothing | 2023 | Our sum | High |

**What size does.** This is a rule of thumb (daily price move times the square root of our share of the day's volume), not a measurement. A Rs 100 crore order was 5% of a day's next-month volume in 2023.

- *A roll:* only the gap between the two months matters. It moved about 15 bps a day, so the extra cost is about 3 bps.
- *A one-way trade:* the gold price itself moves about 66 bps a day, so the extra cost could reach 15 bps if done in one day without the opposite metal trade.
- In 2017 the same order was nearly 40% of a day. Large orders then needed several days.

### Calendar spread and margin

| Item | Figure | Year | Source | How sure |
|---|---|---|---|---|
| One-order roll | From 1 Apr 2015: near/second, near/third and second/third month; example symbol is gold | 2015 | [Marketcalls on the MCX circular](https://www.marketcalls.in/commodities/mcx-enabling-ltp-based-calendar-spread-trading-facility.html) | High that it started |
| How it works | Separate order book. You quote only the gap. The near leg is booked at its last traded price, the far leg at that price plus the gap. These trades do not count in the day's open, high, low or close | 2021 | [Broker FAQ](https://www.aiwinmoney.com/ltp-based-calendar-spread-facility/) | Medium |
| Still open? | MCX's 62-page trading master circular of April 2026 never uses the word "spread" | 2026 | [MCX circular copy](https://avantiscdnprodstorage.blob.core.windows.net/legalupdatedocs/56398/MCX-notified-regarding-the-Master-Circular-Market-Operations-2026-Apr302026.pdf) | Unknown. Ask a broker |
| Margin relief for holding both months | Up to 75% off initial margin; ends by the start of the delivery window | 2015-2023 | SEBI Master Circular, para 9.1.3 | High for the rule. Users say gold did not get it on one broker's calculator |

We found no gap or tick figure for this book, and nothing on how large users actually roll.

### Metal: buying, selling, holding

| Item | Figure | Year | Source | How sure |
|---|---|---|---|---|
| Dealer spread | The price "will include a spread", differs by dealer, and is mostly passed to the investor creating or redeeming units. No number | 2025 | [Mirae Gold ETF SID](https://www.miraeassetmf.co.in/docs/default-source/sid/21-sid-mirae-asset-gold-etf-14082025.pdf) | High that it exists |
| Local price against import cost | Discount of $14-15 an ounce at end-Feb 2022, $60 in March, $12 by mid-April | 2022 | [World Gold Council](https://www.gold.org/goldhub/gold-focus/2022/04/indias-gold-market-march-retail-demand-sluggish-and-imports-tumbled) | High. $60 was about 3% of the price |
| Same | Discount of $20-25 for most of Nov 2022, $15 in early Dec | 2022 | [World Gold Council](https://www.gold.org/goldhub/gold-focus/2022/12/indias-gold-market-november-retail-demand-soft-and-imports-declined) | High |
| GOLDBEES custody fee | Rs 1.12, 1.57, 1.91 and 1.90 crore = 4.2, 3.2, 3.1 and 2.8 bps | FY20 to FY23 | Annual reports [2020-21](https://mf.nipponindiaim.com/UploadMarketDoc/MarketingMailerDoc/05_Nippon-Conso-ETF-GOLD-BeES_2020-21.pdf), [2022-23](https://mf.nipponindiaim.com/UploadMarketDoc/MarketingMailerDoc/05-Nippon-Conso-ETF-GOLD-BeES-2022-23.pdf) | High for rupees; bps are our sum |
| GOLDBEES insurance | Rs 1.09, 2.29, 1.65 and 3.15 crore = 4.1, 4.7, 2.7 and 4.6 bps | FY20 to FY23 | Same reports | High |
| Both together | 8.3, 7.9, 5.8 and 7.4 bps a year | FY20 to FY23 | Our sum | High |
| Small fund's custody fee | Invesco Gold ETF: Rs 14.0 lakh on about Rs 57 crore = about 25 bps | FY22 | [Invesco annual report](https://invescomutualfund.com/docs/default-source/default-document-library/annual-report-2021-2022.pdf?sfvrsn=fce28cc2_0) | Medium: average size is the mean of two year-ends |
| Who pays insurance | Mirae's SID says the custodian does. GOLDBEES pays its own | 2025 / FY23 | As above | High. It differs by fund |
| GST | Futures prices exclude GST. HDFC's NAV example has a "GST receivables" line; Quantum values its gold excluding GST | 2019-2026 | MCX specification; [HDFC SID](https://files.hdfcfund.com/s3fs-public/SID/2026-04/SID%20-%20HDFC%20Gold%20ETF%20dated%20April%2022%2C%202026.pdf); [Quantum SID](https://www.quantumamc.com/FileCDN/ImportantDocuments/Scheme-Information-Document/Quantum-Gold-Fund-ETF.pdf) | Medium: suggests funds get the 3% back. No rule or ruling found |

**Does the holding cost fall when metal becomes futures?** Probably yes. GOLDBEES' custody fee rose with fund size, but more slowly (assets up 2.6 times, fee up 1.7 times), so part of it looks fixed. No document we read states how much it would fall. The investor gains only if the fund house passes the saving on.

### Delivery as a cheap bridge

| Item | Figure | Year | Source | How sure |
|---|---|---|---|---|
| Exchange-for-physical trade | Not found in SEBI's 2023 commodity circular or MCX's 2026 trading circular | 2023, 2026 | Links above | Medium: a word search |
| Can a fund deliver its own bars? | The rules allow it in principle: 1 kg, 995 or finer, numbered, from an LBMA or MCX-approved supplier, with certificate, already in an MCXCCL vault, by a GST-registered seller. 999 earns 999/995 of the price | 2019 | MCX specification | High for the rule. No fund found doing it |
| Indian refiners' bars | Seven Indian refiners accepted from 13 July 2026 | 2026 | [BW Businessworld](https://www.businessworld.in/article/the-gold-monetisation-scheme-everyone-is-waiting-for-already-happened-it-was-an-mcx-circular-613433) | Medium |
| Vault rent | Rs 35 per kg a day, Rs 45 from 1 May 2026, plus tax. At about Rs 59 lakh per kg (2023), Rs 35 is about 0.06 bps a day or 22 bps a year | 2026 | [TeamLease on the MCX notice](https://teamleaseregtech.com/updates/article/54876/mcx-revised-the-vault-storage-charges-for-precious-metals-effective-ma/) | High |
| Taking delivery | The buyer cannot refuse, pays the next working day, and pays for any assay | 2019 | MCX specification | High |
| Seller fails to deliver | 3% of the price plus replacement cost | 2019 | MCX specification | High |

Delivery is cheap for a few days and dear for storage. It could avoid the dealer's spread, but moving and re-checking bars costs something we could not find.

### T-bills as margin

| Item | Figure | Year | Source | How sure |
|---|---|---|---|---|
| SEBI permission | Central government securities count as cash equivalents, 10% haircut, no limit | 1 Oct 2015 | [SEBI circular](https://www.sebi.gov.in/sebi_data/attachdocs/1443700933819.pdf) | High |
| MCX practice then | Cash equivalents listed: bank sureties and fixed deposits only | Sept 2016 | [MCX/C&S/328/2016, broker copy](https://www.ventura1.com/Commodity/Circular/636108261532073530_Circular%20328-2016.pdf) | High. One form in it does mention treasury bills |
| Haircut cut to 2% | T-bills and liquid government bonds under 3 years | 21 Feb 2019 | [SEBI circular](https://www.sebi.gov.in/sebi_data/attachdocs/feb-2019/1550749495553.pdf) | High. SEBI's 2023 commodity circular still prints 10% |
| In use at MCX's clearing house | Government securities counted in members' collateral | Feb 2022 | [MCXCCL/088/2022, broker copy](https://www.ventura1.com/Commodity/Circular/637807729604795807_circular---088--2022.pdf) | High. Start date not found |

## 3. Recommended cost cases

These are our judgement, guided by the evidence above. They are not measurements. Exchange charges and tax come on top.

| Cost | Low | Middle | High |
|---|---|---|---|
| (a) One futures leg, order under Rs 10 crore | 1 bps | 3 bps | 6 bps |
| (a) One futures leg, Rs 100-500 crore over several days | 3 bps | 5 bps | 10 bps |
| (b) One purchase or sale of metal | 5 bps | 10 bps | 25 bps |
| (c) Yearly custody and insurance saved, on the part moved to futures, big fund | 3 bps | 7 bps | 10 bps |

- **Rolls:** two legs at these costs. If the calendar-spread book is confirmed, test one leg's cost for the whole roll.
- **2015-2018:** use the high case for large orders, because the next month was thin.
- **Small funds** (under about Rs 100 crore): the custody saving could be up to about 25 bps, or nothing if the fee is a fixed minimum.
- **Interest on margin:** none before 2019; from 2019 test with and without.

**In rupees**
- Rolling Rs 5 crore, middle case: 2 legs x 3 bps = Rs 30,000.
- Rolling Rs 100 crore, middle case: 2 legs x 5 bps = Rs 10 lakh.
- Selling Rs 100 crore of metal and buying the future: 10 + 5 bps = Rs 15 lakh, and about the same to come back.
- A Rs 1,000 crore fund with half in futures: 7 bps on Rs 500 crore = Rs 35 lakh a year saved on custody and insurance.

## 3a. First real quotes (23 Dec 2026, about 11:00 IST)

From the user's screenshots (MI-15): MCX's own quote page, 1 kg contract, and Augmont's published bulk rates excluding GST.

| Quote | Best buy / sell price, Rs per 10 g | Gap | One way, 1 kg | One way, 5 kg |
|---|---|---:|---:|---:|
| MCX February 2027 | 1,23,753 / 1,23,777 | Rs 24 | 1.0 bps | 1.6 bps |
| MCX April 2027 | 1,25,281 / 1,25,358 | Rs 77 | 3.1 bps | 3.4 bps |
| Augmont, gold 995 | 1,22,366 / 1,23,066 | Rs 700 | 28 bps | not shown |

- The five visible levels hold 9 to 10 kg in February and 5 to 6 kg in April (about Rs 1.2 crore and Rs 0.7 crore). They say nothing about orders of Rs 100 crore.
- April had traded only 30 lots that morning. It should be easier to trade when holders move there around the end of January.
- Augmont's figure is a list price. A fund that buys from bullion banks may pay less; we have no figure for that.
- One moment on one day. The cost cases above and the frozen rule are unchanged. What these quotes do to the result: `notebooks/p17_exploration/gold_switch_quotes.py`.

## 4. Not found, and how to close the gaps

- **The real MCX bid-ask gap and depth in kg.** Record a broker's order-book screen for the near month, next month and spread book during one roll window. This would replace the weakest number here.
- **MCX's own site refused our downloads.** Its gold page lists "Bullion Performance Review" files for 2019-20 to 2025-26. They can be downloaded by hand, but SEBI's content list suggests they hold no spread.
- **Whether the calendar-spread book is open for gold today**, and its usual gap. Ask a broker's commodity desk.
- **Dealer quotes for 1 kg 995 bars.** Not public. Two or three quotes from bullion banks or refiners would settle it.
- **Custody contract terms**, GST credit for funds, and the date MCX first took T-bills. Fund operations, a tax adviser and the clearing house can answer these.
- **Mutual fund limits on metal received by delivery** (sale within 180 days, see `futures_route_rules_tax_margin.md`): check with compliance before using delivery as a way into metal.

A few documents we opened also print 2024+ gold values. We did not use or record them.
