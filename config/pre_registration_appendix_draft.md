# DRAFT: appendix P18 and two changes to Part A (waiting for the user's approval)

*Model estimate for internal research. Not investment advice.*

## Changes to Part A

| ID | Claim | Measured on the held-out years | Pass |
|---|---|---|---|
| H-SIMPLE | Trading every Indian gap of 200 bps or more earns money after costs, without a model (B-BIG) | Both sides, on the terms of B3: same contracts, costs, interest, dates and 20 trading days, but no limit on the cost of the trade; Rs 1 lakh. The terms of P16 (1 kg contract, no interest, exit when half the gap has closed) are shown beside it | Lower end above 0 |

Expectation, replaces the old line on H-SIMPLE: H-SIMPLE: on the terms of B3 the development figure is +18 bps at Rs 1 lakh (-51 to 74, 157 trades) and 0 at Rs 10 lakh; on those of P16 it was +43 (10 to 75). We expect it to fail. H-SELECT uses the same B-BIG trades.

Opening, proposed (A3, and a line in A9):

- **Opening (P18):** the US years are opened once. The Indian years are opened in two parts: 2024-01-01 to 2025-06-30 first, the rest later, only after the user's written go-ahead. The verdict on every test uses all held-out months and the rules frozen here, whatever part 1 shows. A rule changed after part 1 is a new rule: it is written down before part 2 is opened, judged on part 2 alone and shown beside the frozen one, never in its place.
- With the opening in two parts (A3) this commitment stands for every rule, model and level frozen here. A new rule written after part 1 is an addition: it has its own name, is judged on part 2 only, and replaces no verdict.

Opening, if the user prefers one step:

- **Opening (P18):** the US and the Indian held-out years are opened once, together.

## Appendix: Explainability rules (P18)

### E1. Reasons, records, cases
- Every signal shows: signal, up to three reasons, its record, the closest past case, the main risk. All sentences come from `templates.yaml`.
- Forecast cards: signals with the most points, one per group of signals; below 0.5 points only the first is shown.
- Records and past cases use only forecasts, trades and contracts that had ended before the day. Below 20 forecasts or 5 trades or contracts, no figure.
- Closest past day of a gap: smallest sum of differences in points, same side, at least 20 trading days back; also how many of the 20 closest closed.

### E2. Cause tags
- Not the points of the card, as first planned: the cards hold no signal for blocked units, and that rule agreed with 0 of 10 development incidents.
- Rarity of a cause: share of all earlier fund-days of the market (before 1 January of the year) on which its indicator was at least as high, times the number of its indicators. A documented stop of new units or unplanned market closing counts as 0.001. Tag: the rarest cause if at most 0.05, else none; second cause by the same limit.
- Indicators, chosen by reasoning before the comparison with the incident list:
  - CRE: `f3_constraint_active`, `f2_prem_no_creation5`
  - STL: `f5_unsched_closure_active`, `f5_absdiv_mean5_z`
  - UND: `f6_lp_z`, `f6_und_rv20_z`
  - LIQ: `f4_edge_spread21_z`, `f4_amihud20_z`
  - DEM: `f7_turnover_surge5`, `f13_cot_mm_net_z`
  - MKT: `f8_global_vix_z`, `f8_local_vol_z`
  - BAS: `f11_mispr_z`, `f11_backw_run`

### E3. Closest incident
- Signature: strength of the evidence per cause, average of the last 5 trading days; for an incident, its funds in its first 5 trading days. Cosine distance, +0.5 for the other side, +0.25 for another kind of fund. Only incidents the public knew before the day. Above 0.5: "not really similar".

### E4. H-EXPL on the held-out years
- Incidents: all in `reference/incidents.csv` marked for checking that began in the held-out years and whose funds have data (11 in the list). Listed cause against the tag over the first 5 trading days, all its funds together.
- Mark to beat: always naming the most common listed cause among these same incidents (3 of 11). To pass, 7 of 11 must agree.
- Development: 5 of 10, against 4 of 10; not better than luck. **We expect H-EXPL to fail.** The tags are shown as a hint.
- Reported beside it: the 5 days before the incident, the first or second cause, the points rule, the largest-swing rule.

### E5. Code at the freeze (SHA-256, LF line ends)
  - `src/esw/explain/templates.yaml`: `fc3467c229853ebf5d29d20d85113f0a5cf19c86b1cdbe321babc0229c87aa3f`
  - `src/esw/explain/reasons.py`: `1571df19118fcf9cba580d011cebf0620f99ec38690c1fc2bc00c024619defbe`
  - `src/esw/explain/tags.py`: `1a6595cb937ba8ba3f1bfff4e53241fae5f602dff4338dd42413172a41283069`
  - `src/esw/explain/analogues.py`: `506d512282332b0cc34502bb2ccb09a73c5cd109f35bc77dc656af3efe429cca`
  - `src/esw/explain/points.py`: `e46068337568a03d864ac4af38beae9cad7d3e79d6322ed3f5159b0962b07407`
  - `src/esw/explain/forecasts.py`: `ec91b06fdc8552da7a121aa0d42ab83d19d016397854d47541f34398dabb1f0d`
  - `src/esw/explain/money.py`: `ce706b92433cf7390ef047a80b0d3f905272a814330305827344f3c4102b4370`
  - `src/esw/explain/narratives.py`: `a5a852d6985d8c1f0aee5497e2ab028e38e9767c7674993fe8a107cbd727b947`
  - `src/esw/explain/validate.py`: `4f8aaf94149e65186bdbb9e79efd8eeaf7c95bdae38e701780805f3b74f1ce3c`
  - `src/esw/explain/build.py`: `95c41ef5115574d396dea1152b544deb29d3fa1fe199782057879d25d68826c7`
