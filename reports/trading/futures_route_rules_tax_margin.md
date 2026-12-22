# Who can own gold through the MCX future, and what it costs them

Model estimate for internal research. Not investment advice. Checked on 22 Dec 2026. Rules, tax and margins only; no market data was used. Not legal or tax advice: Mirae's compliance and tax teams must confirm.

**The question.** Our study (`reports/trading/carry_dev.md`) found that the near MCX gold future plus T-bills beat holding a gold ETF by about 2% a year, 2015-2023, after trading costs and before tax (95% range 0.4 to 3.6). It was smaller in recent years, about 1% from 2021.

**Short answer.** The best fit is a tax-exempt fund that may use the route: a gold ETF, up to half its assets. Companies keep part of the gain. Individuals in the 30% slab who hold for years lose most or all of it to tax.

## 1. Who can use it

| User | Allowed? | Limit on gold futures | Tax on the futures route | Does the ~2% survive? |
|---|---|---|---|---|
| Gold ETF (scheme) | Yes | 50% of NAV (all gold-related instruments together) | None inside the fund | Yes, on the futures part. Our estimate: up to ~0.6% a year for the whole fund (note a) |
| Silver ETF | Yes | 10% of NAV; no cap if delivery is intended and the position is not rolled | None inside the fund | Hardly: rolling is capped at 10%, and silver was not shown to gain |
| Gold / silver fund-of-funds | Not directly: 95% must be in the underlying fund | 0 in practice | None inside the fund | Only through the ETF it holds |
| Multi-asset fund | Yes | 10% of NAV in one commodity, 30% in all | None inside the fund | Yes, on at most 10%: about 0.2% a year for the fund |
| Other hybrid funds | Yes | 10% of NAV | None inside the fund | Same as above |
| SIF (Active Asset Allocator strategy) | Commodity derivatives are named | 25% of net assets for non-hedging derivatives (note b) | None inside the fund | Yes, on at most 25% |
| PMS client | Yes, if the agreement allows it | Client position limit | The client's own tax | Depends on the client |
| Category III AIF | Yes | 10% of investable funds in one commodity | Fund pays, often quoted at ~42.7% | No |
| Company treasury | No SEBI cap found; board policy decides | 5 tonnes (client limit) | ~25.2% every year | Partly |
| Individual, 30% slab | Yes | 5 tonnes | 31.2% to 39% every year | Mostly no, if the ETF would be held over 12 months |

(a) Inside a fund the gain is smaller than 2%, because the fund still charges its own expenses. Taking the 0.8% ETF cost assumed in `carry.py`: (2.1 - 0.8) x 50% = about 0.6%. This is our arithmetic. Measured from quoted prices without the ETF cost, the future was 1.0% a year cheaper than holding metal (0.1 to 1.9), so about 0.5% for the whole fund. From 2021 to 2023 that figure was zero (always using futures); see F28 in `records/FINDINGS.md`.
(b) We could not settle whether the 10% single-commodity cap also binds a SIF.

## 2. Fund rules

**Gold ETF**
- Gold futures have counted as a "gold related instrument" since **21 May 2019**, with the 50% cap from the same day ([SEBI circular 2019/65](https://www.sebi.gov.in/sebi_data/attachdocs/may-2019/1558436411890.pdf)).
- Today's rule is the same: at least 95% in gold and gold-related instruments; gold deposits, monetisation schemes and futures together at most 50% of NAV; deposits and monetisation at most 20% ([SEBI Master Circular, 20 Mar 2026](https://www.sebi.gov.in/sebi_data/attachdocs/mar-2026/1774024028162.pdf), paras 4.2.2 and 4.2.13, in force 1 Apr 2026).
- **Delivery makes no difference for gold.** The exception for intended delivery is written only for silver ETFs (para 4.2.14).
- No net short position; total exposure at most 100% of NAV; metal received through a futures contract must be sold within 180 days (paras 13.16.2, 13.16.3).
- A fund starting this must treat it as a change of fundamental attributes: 30 days' free exit, board-approved policy (paras 13.16.5, 13.16.6).

**The cash behind the futures**
- A gold ETF may hold other assets only for redemptions, and may park undeployed money in bank deposits ([Mutual Funds Regulations 2026](https://taxguru.in/sebi/sebi-mutual-funds-regulations-2026.html), reg. 41(4), in force 1 Apr 2026). In practice this is a 0-5% bucket.
- Cash backing a future is treated separately. HDFC Gold ETF's notice says the leftover cash goes into cash and cash equivalents and does **not** count in the 0-5% ([notice, effective 22 Apr 2026](https://files.hdfcfund.com/s3fs-public/2026-03/1338-Addendum-%20Change%20in%20Fundamental%20attributes%20-%20HDFC%20Gold%20ETF-%20ETCD-w.e.f-%20April%2022,%202026.pdf)). SEBI "noted" the change by email on 28 Jan 2026.
- T-bills, government bonds and repo on them count as cash equivalents if **less than 91 days** remain ([SEBI letters to AMFI](https://www.sebi.gov.in/sebi_data/commondocs/mar-2026/Policy%20related%20Letters%20and%20Emails%20issued%20by%20SEBI%20as%20on%20March%2020%202026_p.pdf), item 67, 3 Nov 2021). A new 91-day bill therefore fits one day after issue.
- Caution: HDFC says it will use futures only in rare cases, when physical gold is scarce ([Cafemutual, 24 Mar 2026](https://cafemutual.com/news/passives/37307-hdfc-gold-etfs-allow-commodity-derivatives-investment-due-to-scarcity-of-physical-gold)). We found no Indian gold ETF that runs the route as a steady strategy.

**Others**
- Silver ETF: 10% rule, from the SEBI circular of 24 Nov 2021, now para 4.2.14. Fund-of-funds: 95% in the underlying fund (para 3.8.5).
- Multi-asset 30%, other hybrids 10%, single commodity 10%: para 13.16.9, unchanged since May 2019.
- SIF: framework from 1 Apr 2025 ([circular, 27 Feb 2025](https://www.sebi.gov.in/sebi_data/attachdocs/feb-2025/1740659043547.pdf)); now Chapter 21 of the Master Circular (25% rule in para 21.6.1).
- PMS and Category III AIF: [Commodity Master Circular, 4 Aug 2023](https://www.sebi.gov.in/sebi_data/attachdocs/aug-2023/1691151096694.pdf), paras 4.3 and 4.1. The AIF 10% rule dates from 21 Jun 2017.

**What changed in 2024-2026.** New regulations and Master Circular from 1 Apr 2026 (limits above unchanged); a dedicated commodity fund manager became optional (30 Apr 2024); physical metal is valued at the exchanges' polled Indian spot price from 1 Apr 2026 ([SEBI, 26 Feb 2026](https://www.sebi.gov.in/sebi_data/attachdocs/feb-2026/1772102397057.pdf)). We found no proposal to raise the 50% cap.

## 3. Tax

**Gold ETF units (individuals and companies)**

| When | Long-term after | Long-term rate | Before that |
|---|---|---|---|
| Bought before 1 Apr 2023, sold up to 22 Jul 2024 | 36 months | 20% with indexation | Slab / company rate |
| Bought before 1 Apr 2023, sold 23 Jul 2024 to 31 Mar 2025 | 12 months | 12.5%, no indexation | Slab / company rate |
| Bought from 1 Apr 2023, sold up to 31 Mar 2025 | Never (section 50AA) | - | Slab / company rate |
| Sold from 1 Apr 2025 (today) | 12 months | 12.5%, no indexation | Slab / company rate |

Gold fund-of-funds and multi-asset funds need 24 months today. Surcharge and 4% cess are extra. Sources: [DSP tax note, Jul 2024](https://www.dspim.com/latest-literature/dsp-note-budget-2024.pdf); [Finance Bill (No. 2) 2024, clause 21](https://www.indiabudget.gov.in/budget2024-25/doc/Finance_Bill.pdf); from 1 Apr 2026 sections [76](https://www.taxsutra.com/lsi/act/section/print/146619) and [197](https://www.aubsp.com/income-tax-act-2025-section-197/) of the Income-tax Act 2025.

**MCX futures**
- Exchange-traded gold futures that pay commodities transaction tax (CTT) are **not speculative**: section 43(5) proviso (e) of the 1961 Act ([tribunal order listing the conditions](https://indiankanoon.org/doc/19274268/)); now [section 66](https://eztax.in/income-tax-act-2025/section-66) of the 2025 Act.
- Gains are normally business income, taxed every year at slab or company rate. There is no long-term rate, however long the position is rolled.
- CTT is 0.01% on the sale, since 1 Jul 2013. It is deductible against business income: [Finance Bill 2013 memorandum](https://www.indiabudget.gov.in/budget2013-2014/ub2013-14/mem/mem1.pdf); now [section 32(k)](https://www.aubsp.com/income-tax-act-2025-section-32/). The 2026 rise in transaction tax was for securities futures, not commodities.
- T-bill income is taxed at slab or company rate.

**Rates today.** Individuals: 30% above Rs 24 lakh, 31.2% with cess, up to 39% with the highest new-regime surcharge; surcharge on long-term gains stops at 15% ([PwC, reviewed 18 Dec 2026](https://taxsummaries.pwc.com/india/individual/taxes-on-personal-income)). Companies on the 22% option: about 25.17% ([PwC, 14 Dec 2026](https://taxsummaries.pwc.com/india/corporate/taxes-on-corporate-income)).

**Inside a mutual fund.** The fund's income is exempt: section 10(23D) of the 1961 Act, now [Schedule VII, item 20](https://www.taxheal.com/schedule-vii-income-tax-act-2025.html). The investor pays only on selling units, as in the first table. One trap: a fund with **more than 65% in debt and money-market instruments** is a "specified mutual fund", and its gains are always taxed at slab rate. A gold ETF at the 50% cap stays below this; a pure futures-plus-T-bills fund would probably not.

**What is left of a 2% edge after tax** (today's rates, 3-year holding, our arithmetic; the gold growth rates are assumptions, not forecasts or data)

| Investor | Gold +4% a year | +8% | +12% | Edge needed to break even at +8% |
|---|---|---|---|---|
| Company, 25.17% | +1.0 | +0.6 | 0.0 | 1.3 |
| Individual, 31.2% | +0.6 | -0.1 | -1.0 | 2.2 |
| Individual, 39% | +0.2 | -0.8 | -1.8 | 3.3 |
| Category III AIF, 42.7% | 0.0 | -1.2 | -2.4 | 4.0 |

Figures are % a year, futures route minus ETF. The more gold rises, the more the ETF's lower, later tax matters. If the ETF would be sold within 12 months, both routes pay the same rate and about 1.4 to 1.5 of the 2 points stay. Under the pre-2023 rules (20% with indexation) long holders of the ETF were usually taxed even less.

## 4. Margin

| Period | Minimum for gold: initial + extreme loss | Source |
|---|---|---|
| 2018-2019 | 4% + 1% | [MCX gold specification, 2019 (broker copy)](https://www.ventura1.com/Commodity/ContractPDF/Gold.pdf) |
| 2022-2025 | 6% + 1% | [MCX/PMT/342/2022](https://www.ventura1.com/Commodity/Circular/637908819682006479_circular-342-2022.pdf), [MCX/TRD/456/2025](https://www.steelcitynettrade.com/Circulars/Modification%20in%20Launch%20Calendar%20of%20Gold%20Mini,%20Gold%20Ten,%20Gold%20Guinea.pdf) |
| From 14 Oct 2025 | 7% + 1% (silver 11.5% + 1%) | [Broker notice](https://zerodha.com/marketintel/bulletin/430635/revision-of-initial-margin-in-gold-silver) |
| From 2 Dec 2026 | 1% more on gold and silver | [Broker notice of MCX 679/2026](https://tradingqna.com/t/mcx-and-nse-increase-margins-on-gold-and-silver-futures/199792) |

- These are floors; the SPAN model can ask for more. SEBI's floor since the Jan 2020 circular depends on volatility: 6%, 8% or 10% for non-farm commodities (Commodity Master Circular, para 9.1.3).
- Extra margins can arrive overnight: 5 to 18 Feb 2026, up to 3% more on gold and 7% on silver ([Business Standard](https://www.business-standard.com/markets/news/mcx-nse-remove-additional-margins-on-gold-silver-future-contracts-126021900198_1.html)).
- **Margin can earn interest.** The clearing house takes T-bills as *cash* collateral at a 2% haircut ([MCXCCL list, from 1 Oct 2026, broker copy](https://kunvarjiwealth.com/uploads/resources/ApprovedCashCollateral-Commodity-MCX.pdf)). Overnight and liquid funds: mostly 5% to 10%. Gold ETF units: *non-cash*, the higher of VaR or 9%, and all commodity collateral at most 30% of the member's liquid assets.
- At least 50% of a member's collateral must be cash or cash equivalents. T-bills count, so they can cover the whole initial margin at clearing-house level.
- **Daily losses are paid in cash**, before trading starts the next day (para 9.1.3, VI). So a cash buffer is needed: a 5% fall in gold needs cash equal to 5% of the position the next morning.
- `carry.py` assumes margin earns nothing. That is cautious: at 7% margin and an assumed 6.5% T-bill yield it leaves out up to about 0.45% a year. The cash buffer takes some of that back.

## 5. Practical points

| Contract | Size | Contract | Size |
|---|---|---|---|
| GOLD | 1 kg | SILVER | 30 kg |
| GOLDM | 100 g | SILVERM | 5 kg |
| GOLDTEN | 10 g | SILVERMIC | 1 kg |
| GOLDGUINEA | 8 g | SILVER100 | 100 g |
| GOLDPETAL | 1 g | | |

- **Position limits.** One client: 5 tonnes of gold (all gold contracts together) or 5% of open interest, whichever is higher; silver 100 tonnes or 5%. A fund scheme counts as a client. A whole fund house has the member limit: 50 tonnes of gold or 20% of open interest (Commodity Master Circular, para 3.6 and Annexure M; MCX/TRD/456/2025). The September 2026 increase in limits was for farm commodities only.
- **When to roll.** Delivery is compulsory. The delivery window was the last 5 trading days, and is at least 3 since 1 Jul 2024 ([SEBI circular 2024/57, broker copy](https://www.steelcitynettrade.com/Circulars/SEBI%20Circular%20on%20Modification%20in%20Staggered%20Delivery%20Period%20in%20Commodity%20Futures.pdf)). In the window a buyer can be handed metal on any day, and margin rises (5% extra in the MCX procedures we read). Roll **before the window opens**: at the latest 5 trading days before expiry on the old rule, 3 on the new one. Our `ROLL_DAYS: 5` meets both.
- **If delivery happens.** Delivery margin is at least 25%, and full payment is due within one or two working days. GST of 3% is added to the price and paid by the buyer. A buyer who cannot claim it back loses more than a year's advantage.
- **Foreign funds (FPIs)** cannot use MCX gold futures today: only cash-settled contracts are open to them. From 1 Jun 2027 they may, if they close or roll before the delivery window (SEBI circular of 27 Nov 2026, read in [a press summary](https://www.marketcalls.in/market-regulations/sebi-opens-physically-settled-commodity-futures-to-fpis.html)). Their tax was not studied.

## 6. Not verified

- **Actual margins charged in 2015-2023.** We have the floors, not the daily SPAN values. The 4% floor before 2018 is assumed; the exact date gold moved to 6% (2020-2022) was not found.
- **MCX's own website** blocked our downloads. MCX papers above are broker-hosted copies; the current GOLD 1 kg and SILVER sheets were seen only in search summaries. Silver sizes come from [ICICI Direct](https://www.icicidirect.com/ilearn/commodity/articles/know-your-commodity-before-you-trade-silver) and similar pages.
- **Tax Acts:** several sections were read on third-party sites, because the tax department's site refused our requests. Loss set-off and audit rules were not checked.
- **AIF tax of 42.7%** comes from advisers' articles; the right rate under the new regime is disputed. We did not check whether the 2026 AIF circular changed the 10% rule.
- **Broker practice:** the haircuts are between the clearing house and its members. What a broker or custodian passes on to a client or a fund was not confirmed.
- **GST** on delivery (3%, credit, registration) rests on broker pages and search summaries.
- **SEBI's view** of a gold ETF holding futures at 50% permanently, to earn the T-bill yield. The text allows it; the one fund we found promises rare use only. Ask SEBI or compliance before building on it.
