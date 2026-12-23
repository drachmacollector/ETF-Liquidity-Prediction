# MI-15: Gold trading-cost screenshots

**Why:** the gold rule moves money between metal and MCX futures. Each move costs a little, because you buy at a slightly higher price than you can sell at. No public source gives this gap for MCX gold (F35), so our figures are assumptions.

**Your time:** about 5 minutes per round. **Cost:** nothing. Do not place any trade.

**Where the files go:** `data/manual_drop/trading_costs/`. Any image name works. The time must be visible in the picture or in the file name, e.g. `2026-12-23_1630_gold_feb.png`. Hide your name, client ID and balance.

## Part 1: MCX gold (the important one)

**Easiest way, no account needed:** open the GOLD quote page on mcxindia.com in a browser, choose the expiry date, and scroll to the table with Bid Price and Ask Price. A broker app works too:

1. Open a broker app you can log in to (Zerodha Kite, Groww, Upstox, Dhan, ...).
2. Search `GOLD` and add the two nearest contracts of the **1 kg gold contract** (not GOLDM, GOLDGUINEA, GOLDPETAL or GOLDTEN): **5 Feb 2027** and **5 Apr 2027**.
3. Open **Market Depth** for each: five buy prices and five sell prices with quantities. In Kite on the web, hover over the contract and click the depth icon, or press D. In the Kite app, tap the contract and scroll up.
4. Take one screenshot of each contract, within a minute of each other.

**When:** Monday to Friday, around 11:30, 15:30 and 19:00.
- Round 1: done on 23 Dec 2026 (F39).
- Round 2, the best one: 28 January to 4 February 2027, on two or three days. That is when holders move from the February to the April contract.

## Part 2: Dealer price of metal (useful, second)

1. Open https://agent.gfat.augmont.com/live-rates in a browser (or the home page of that site). If it shows a buy and a sell price for **Gold 995** without a login, take a screenshot. If it asks for a login, skip it.
2. Or phone or message one or two bullion dealers: "For a 1 kg gold bar, 995 purity, without GST: at what price do you sell, and at what price would you buy it back, right now?" Note both prices, the time and the dealer's city.

## Part 3: One question to a broker's commodity desk (optional)

"Can I move MCX gold from the February to the April contract in one calendar-spread order? If yes, what is the usual gap between buy and sell price in that order book?"

## How to read it

| Gap between best buy and best sell price, per 10 g | Meaning |
|---|---|
| Future: about Rs 25 | Far cheaper than we assumed |
| Future: about Rs 125 | What we assumed |
| Future: about Rs 250 or more | Our high-cost case |
| Metal: about Rs 250 | What we assumed |
| Metal: about Rs 620 or more | Our high-cost case |

(At a gold price of about Rs 1,24,000 per 10 g.)

## Afterwards

Tell the agent "MI-15 done". The agent logs the files, works out the cost for small and large orders, and shows what it does to the gold saving. The frozen cost assumptions change only with the user's approval and a new hash, before MI-11.
