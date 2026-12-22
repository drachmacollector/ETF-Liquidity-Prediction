# P12 exploration scripts

First looks behind the numbers in `records/FINDINGS.md`. Development data only. They are not backtests; confirmed results come from run folders (P19, P20).

| Script | Question |
|---|---|
| `gap_closing_first_look.py` | Do big gaps close, and can someone acting a day later capture it? |
| `nav_timing_and_yearly_premium.py` | How large were gold ETF premiums and volumes each year? |
| `buyer_picks_cheapest_fund.py` | What does a buyer gain by picking the cheapest liquid fund? |
| `hedged_by_trading_cost.py` | Does the futures trade work better in funds that are cheap to trade? |

Run from the repository root, for example `python notebooks/p12_exploration/gap_closing_first_look.py`. The two trade studies are `esw study switching` and `esw study hedged`.
