# Scorecard of the live log

The live test began with the evening of 23 December 2026. Up to 24 December 2026: 2 evenings written in time, 0 late, 0 missing.

## Written before the outcome: the evidence

| signal              | said   | judged   | right   | open   | result                                            | enough to judge   |
|:--------------------|:-------|:---------|:--------|:-------|:--------------------------------------------------|:------------------|
| Premium call        | 0      | 0        | 0       | 0      |                                                   | too early         |
| Market alarm*       | 0      | 0        | 0       | 0      |                                                   | too early         |
| Another gold ETF*   | 0      | 0        | 0       | 0      |                                                   | too early         |
| Another silver ETF* | 0      | 0        | 0       | 0      |                                                   | too early         |
| Metal or future     | 1      | 0        | 0       | 0      | no change: 1 (evenings); judged once per contract | too early         |

"Said": calls, times on, episodes or evenings. "Judged": the outcome is known. How each signal is judged: `src/esw/brief/scorecard.py`. First judgement after 20 calls in 5 events, 5 times on, 10 episodes; until then these are counts, not results.

## Written late: what the system would have said since 17 November 2026

No evidence, because the outcome could have been known. Rules were not chosen on these days.

| signal              | said   | judged   | right   | open   | result                                                       | enough to judge   |
|:--------------------|:-------|:---------|:--------|:-------|:-------------------------------------------------------------|:------------------|
| Premium call        | 15     | 15       | 15      | 0      | 1.9% dearer, 1.9 said, 2.5 gone after 5 days                 | too early         |
| Market alarm*       | 2      | 2        | 0       | 0      | 2 false, 0 with or after a break                             | too early         |
| Another gold ETF*   | 0      | 0        | 0       | 0      |                                                              | too early         |
| Another silver ETF* | 1      | 0        | 0       | 1      |                                                              | too early         |
| Metal or future     | 26     | 0        | 0       | 0      | metal: 24, no change: 2 (evenings); judged once per contract | too early         |

## Every premium call of the log

| evening     | fund       | written   | dearer, %   | said 1 day   | said 3   | said 5   | gone 1 day   | gone 3   | gone 5   |
|:------------|:-----------|:----------|:------------|:-------------|:---------|:---------|:-------------|:---------|:---------|
| 25 Nov 2026 | SBISILVER  | late      | 1.9         | 1.9          | 1.9      | 1.9      | 0.3          | 1.9      | 1.7      |
| 25 Nov 2026 | SILVER     | late      | 2.0         | 1.8          | 2.0      | 2.0      | 0.6          | 2.1      | 1.9      |
| 25 Nov 2026 | MOSILVER   | late      | 4.5         | 3.4          | 4.2      | 4.5      | 2.9          | 4.5      | 4.3      |
| 25 Nov 2026 | BBNPPGOLD  | late      | 3.4         | 3.1          | 3.4      | 3.4      | 2.9          | 3.3      | 3.1      |
| 25 Nov 2026 | SILVER360  | late      | 1.8         | 1.8          | 1.8      | 1.8      | 0.7          | 1.9      | 1.3      |
| 26 Nov 2026 | SILVERIETF | late      | 1.3         | 1.2          | 1.3      | 1.3      | 0.8          | 1.3      | 2.6      |
| 26 Nov 2026 | SILVER1    | late      | 1.3         | 1.2          | 1.3      | 1.3      | 0.8          | 1.4      | 2.4      |
| 26 Nov 2026 | HDFCSILVER | late      | 1.8         | 1.1          | 1.4      | 1.6      | 1.1          | 1.7      | 3.0      |
| 26 Nov 2026 | SBISILVER  | late      | 1.6         | 1.0          | 1.5      | 1.6      | 0.9          | 1.5      | 2.8      |
| 26 Nov 2026 | SILVER     | late      | 1.4         | 0.9          | 1.3      | 1.4      | 0.9          | 1.2      | 2.6      |
| 26 Nov 2026 | TATSILV    | late      | 1.2         | 0.7          | 1.1      | 1.2      | 0.5          | 1.1      | 2.4      |
| 26 Nov 2026 | ESILVER    | late      | 1.2         | 0.8          | 1.2      | 1.2      | 0.8          | 1.2      | 2.2      |
| 26 Nov 2026 | SILVERAG   | late      | 2.7         | 2.0          | 2.5      | 2.5      | 2.0          | 2.7      | 3.8      |
| 26 Nov 2026 | SILVERAXIS | late      | 1.2         | 1.1          | 1.2      | 1.2      | 0.6          | 1.4      | 2.4      |
| 27 Nov 2026 | EGOLD      | late      | 1.2         | 1.1          | 1.2      | 1.2      | 1.7          | 1.2      | 1.5      |

\* Rule found after 2024 to 2026 had been looked at.

Model estimate for internal research. Not investment advice.
