# Baselines on the development years: every target, horizon and measure (P16)

*Model estimate for internal research. Not investment advice.* Run `20261222-165043_baselines_dev_v2`. Explanations: `baselines_dev_v2.md`. NYMEX is marked not usable because its spot prices are published about ten days late: the forecast window is over before the forecast can be made.

## 1. ROC-AUC (0.50 is a coin toss)

| target                                         | market   | pool                          |   horizon |   rows |   events | rate   | B0                  | B1                  | B2                  | B3                  | B-RULE              |
|:-----------------------------------------------|:---------|:------------------------------|----------:|-------:|---------:|:-------|:--------------------|:--------------------|:--------------------|:--------------------|:--------------------|
| Unusual premium closes by half                 | IN       | gold, silver, commodity funds |         1 |   1555 |      308 | 19.8%  | 0.37 (0.28 to 0.45) | 0.36 (0.28 to 0.45) | 0.67 (0.61 to 0.74) | 0.73 (0.67 to 0.78) | 0.58 (0.53 to 0.64) |
| Unusual premium closes by half                 | IN       | gold, silver, commodity funds |         3 |   1545 |      624 | 40.4%  | 0.33 (0.25 to 0.41) | 0.34 (0.26 to 0.42) | 0.66 (0.60 to 0.72) | 0.67 (0.62 to 0.73) | 0.58 (0.53 to 0.64) |
| Unusual premium closes by half                 | IN       | gold, silver, commodity funds |         5 |   1553 |      814 | 52.4%  | 0.32 (0.24 to 0.40) | 0.32 (0.25 to 0.41) | 0.65 (0.59 to 0.71) | 0.63 (0.56 to 0.70) | 0.58 (0.52 to 0.64) |
| Unusual premium closes by half                 | IN       | all other funds               |         1 |   1073 |      479 | 44.6%  | 0.65 (0.58 to 0.71) | 0.47 (0.42 to 0.53) | 0.69 (0.62 to 0.75) | 0.71 (0.65 to 0.76) | 0.58 (0.53 to 0.63) |
| Unusual premium closes by half                 | IN       | all other funds               |         3 |   1070 |      743 | 69.4%  | 0.69 (0.62 to 0.75) | 0.47 (0.39 to 0.54) | 0.75 (0.68 to 0.80) | 0.75 (0.70 to 0.79) | 0.59 (0.53 to 0.66) |
| Unusual premium closes by half                 | IN       | all other funds               |         5 |   1068 |      839 | 78.6%  | 0.74 (0.68 to 0.80) | 0.48 (0.40 to 0.57) | 0.79 (0.73 to 0.85) | 0.76 (0.70 to 0.81) | 0.57 (0.50 to 0.64) |
| Unusual premium closes by half                 | US       | gold, silver, commodity funds |         1 |   1897 |     1586 | 83.6%  | 0.55 (0.51 to 0.60) | 0.51 (0.47 to 0.56) | 0.59 (0.53 to 0.63) | 0.53 (0.49 to 0.57) | 0.54 (0.49 to 0.58) |
| Unusual premium closes by half                 | US       | gold, silver, commodity funds |         3 |   1898 |     1879 | 99.0%  | 0.75 (0.59 to 0.84) | 0.62 (0.46 to 0.73) | 0.65 (0.48 to 0.75) | 0.54 (0.30 to 0.67) | 0.71 (0.53 to 0.82) |
| Unusual premium closes by half                 | US       | gold, silver, commodity funds |         5 |   1895 |     1889 | 99.7%  | 0.83 (0.77 to 0.89) | 0.71 (0.62 to 0.79) | 0.69 (0.64 to 0.74) | 0.89 (0.87 to 0.91) | 0.69 (0.61 to 0.77) |
| Unusual premium closes by half                 | US       | all other funds               |         1 |   1860 |     1266 | 68.1%  | 0.63 (0.58 to 0.67) | 0.50 (0.44 to 0.55) | 0.66 (0.61 to 0.70) | 0.61 (0.57 to 0.65) | 0.60 (0.57 to 0.63) |
| Unusual premium closes by half                 | US       | all other funds               |         3 |   1858 |     1714 | 92.2%  | 0.75 (0.67 to 0.82) | 0.53 (0.46 to 0.61) | 0.77 (0.69 to 0.83) | 0.72 (0.63 to 0.79) | 0.63 (0.57 to 0.69) |
| Unusual premium closes by half                 | US       | all other funds               |         5 |   1857 |     1793 | 96.6%  | 0.81 (0.69 to 0.90) | 0.62 (0.50 to 0.76) | 0.83 (0.71 to 0.91) | 0.87 (0.77 to 0.94) | 0.69 (0.61 to 0.78) |
| Unusual premium returns to its normal range    | IN       | gold, silver, commodity funds |         1 |   1555 |      531 | 34.1%  | 0.42 (0.34 to 0.50) | 0.42 (0.34 to 0.50) | 0.63 (0.58 to 0.69) | 0.65 (0.60 to 0.71) | 0.52 (0.47 to 0.58) |
| Unusual premium returns to its normal range    | IN       | gold, silver, commodity funds |         3 |   1569 |      907 | 57.8%  | 0.44 (0.33 to 0.54) | 0.44 (0.33 to 0.54) | 0.64 (0.58 to 0.71) | 0.64 (0.57 to 0.71) | 0.53 (0.48 to 0.60) |
| Unusual premium returns to its normal range    | IN       | gold, silver, commodity funds |         5 |   1576 |     1073 | 68.1%  | 0.42 (0.32 to 0.53) | 0.42 (0.32 to 0.53) | 0.62 (0.56 to 0.69) | 0.61 (0.54 to 0.68) | 0.53 (0.48 to 0.59) |
| Unusual premium returns to its normal range    | IN       | all other funds               |         1 |   1073 |      617 | 57.5%  | 0.62 (0.53 to 0.71) | 0.46 (0.41 to 0.52) | 0.67 (0.60 to 0.74) | 0.69 (0.64 to 0.74) | 0.53 (0.48 to 0.58) |
| Unusual premium returns to its normal range    | IN       | all other funds               |         3 |   1077 |      889 | 82.5%  | 0.66 (0.53 to 0.77) | 0.41 (0.33 to 0.51) | 0.71 (0.61 to 0.80) | 0.67 (0.57 to 0.78) | 0.51 (0.45 to 0.59) |
| Unusual premium returns to its normal range    | IN       | all other funds               |         5 |   1084 |      969 | 89.4%  | 0.70 (0.58 to 0.78) | 0.42 (0.34 to 0.52) | 0.78 (0.67 to 0.86) | 0.70 (0.57 to 0.81) | 0.56 (0.49 to 0.65) |
| Unusual premium returns to its normal range    | US       | gold, silver, commodity funds |         1 |   1897 |     1584 | 83.5%  | 0.53 (0.48 to 0.58) | 0.49 (0.43 to 0.54) | 0.57 (0.52 to 0.62) | 0.58 (0.52 to 0.63) | 0.47 (0.42 to 0.53) |
| Unusual premium returns to its normal range    | US       | gold, silver, commodity funds |         3 |   1900 |     1886 | 99.3%  | 0.71 (0.61 to 0.80) | 0.59 (0.46 to 0.71) | 0.70 (0.54 to 0.83) | 0.56 (0.38 to 0.72) | 0.59 (0.44 to 0.72) |
| Unusual premium returns to its normal range    | US       | gold, silver, commodity funds |         5 |   1895 |     1893 | 99.9%  | 0.83 (0.77 to 0.89) | 0.74 (0.65 to 0.82) | 0.74 (0.70 to 0.79) | 0.93 (0.90 to 0.95) | 0.78 (0.70 to 0.85) |
| Unusual premium returns to its normal range    | US       | all other funds               |         1 |   1860 |     1383 | 74.4%  | 0.59 (0.53 to 0.66) | 0.54 (0.46 to 0.61) | 0.65 (0.61 to 0.70) | 0.66 (0.62 to 0.70) | 0.55 (0.49 to 0.61) |
| Unusual premium returns to its normal range    | US       | all other funds               |         3 |   1858 |     1764 | 94.9%  | 0.70 (0.57 to 0.83) | 0.64 (0.54 to 0.73) | 0.73 (0.62 to 0.83) | 0.68 (0.59 to 0.77) | 0.65 (0.55 to 0.75) |
| Unusual premium returns to its normal range    | US       | all other funds               |         5 |   1857 |     1823 | 98.2%  | 0.83 (0.73 to 0.91) | 0.68 (0.54 to 0.80) | 0.87 (0.78 to 0.93) | 0.79 (0.63 to 0.90) | 0.72 (0.61 to 0.83) |
| Same, without the clock effect                 | IN       | gold, silver, commodity funds |         1 |   1391 |      261 | 18.8%  | 0.34 (0.26 to 0.42) | 0.34 (0.26 to 0.42) | 0.70 (0.63 to 0.76) | 0.74 (0.67 to 0.78) | 0.58 (0.53 to 0.63) |
| Same, without the clock effect                 | IN       | gold, silver, commodity funds |         3 |   1363 |      534 | 39.2%  | 0.32 (0.24 to 0.40) | 0.32 (0.25 to 0.41) | 0.72 (0.66 to 0.76) | 0.68 (0.62 to 0.73) | 0.56 (0.52 to 0.61) |
| Same, without the clock effect                 | IN       | gold, silver, commodity funds |         5 |   1349 |      696 | 51.6%  | 0.32 (0.24 to 0.41) | 0.33 (0.25 to 0.41) | 0.68 (0.63 to 0.74) | 0.61 (0.55 to 0.67) | 0.55 (0.51 to 0.61) |
| Same, without the clock effect                 | US       | gold, silver, commodity funds |         1 |    399 |      342 | 85.7%  | 0.44 (0.34 to 0.54) | 0.59 (0.52 to 0.67) | 0.56 (0.47 to 0.64) | 0.66 (0.56 to 0.74) | 0.56 (0.48 to 0.64) |
| Same, without the clock effect                 | US       | gold, silver, commodity funds |         3 |    403 |      393 | 97.5%  | 0.24 (0.06 to 0.38) | 0.47 (0.29 to 0.71) | 0.41 (0.17 to 0.60) | 0.27 (0.07 to 0.44) | 0.26 (0.10 to 0.39) |
| Same, without the clock effect                 | US       | gold, silver, commodity funds |         5 |    403 |      395 | 98.0%  | 0.38 (0.11 to 0.64) | 0.49 (0.34 to 0.73) | 0.49 (0.17 to 0.74) | 0.77 (0.47 to 0.99) | 0.42 (0.16 to 0.66) |
| Lasting breakdown starts                       | IN       | all funds                     |         1 |  49262 |      136 | 0.3%   | 0.50 (0.44 to 0.57) | 0.81 (0.76 to 0.86) | 0.78 (0.72 to 0.84) | 0.82 (0.76 to 0.87) | 0.63 (0.56 to 0.69) |
| Lasting breakdown starts                       | IN       | all funds                     |         3 |  47669 |      399 | 0.8%   | 0.50 (0.45 to 0.57) | 0.77 (0.71 to 0.83) | 0.74 (0.67 to 0.81) | 0.82 (0.75 to 0.87) | 0.64 (0.57 to 0.70) |
| Lasting breakdown starts                       | IN       | all funds                     |         5 |  46212 |      632 | 1.4%   | 0.53 (0.47 to 0.59) | 0.74 (0.68 to 0.80) | 0.73 (0.66 to 0.80) | 0.80 (0.73 to 0.85) | 0.63 (0.57 to 0.68) |
| Lasting breakdown starts                       | US       | all funds                     |         1 |  86776 |       19 | 0.0%   | 0.62 (0.53 to 0.72) | 0.73 (0.56 to 0.86) | 0.71 (0.58 to 0.83) | 0.82 (0.70 to 0.91) | 0.67 (0.54 to 0.80) |
| Lasting breakdown starts                       | US       | all funds                     |         3 |  86684 |       55 | 0.1%   | 0.61 (0.53 to 0.70) | 0.74 (0.62 to 0.84) | 0.70 (0.59 to 0.81) | 0.81 (0.70 to 0.89) | 0.70 (0.61 to 0.79) |
| Lasting breakdown starts                       | US       | all funds                     |         5 |  86592 |       91 | 0.1%   | 0.61 (0.53 to 0.70) | 0.72 (0.61 to 0.81) | 0.71 (0.58 to 0.82) | 0.80 (0.71 to 0.89) | 0.70 (0.60 to 0.79) |
| Breakdown or creation stop                     | IN       | all funds                     |         1 |  49262 |      138 | 0.3%   | 0.51 (0.45 to 0.57) | 0.81 (0.75 to 0.86) | 0.78 (0.72 to 0.83) | 0.83 (0.77 to 0.87) | 0.63 (0.56 to 0.69) |
| Breakdown or creation stop                     | IN       | all funds                     |         3 |  47671 |      407 | 0.9%   | 0.51 (0.45 to 0.57) | 0.77 (0.71 to 0.83) | 0.74 (0.67 to 0.81) | 0.82 (0.76 to 0.87) | 0.63 (0.57 to 0.69) |
| Breakdown or creation stop                     | IN       | all funds                     |         5 |  46216 |      646 | 1.4%   | 0.53 (0.47 to 0.58) | 0.74 (0.68 to 0.80) | 0.73 (0.67 to 0.80) | 0.80 (0.74 to 0.85) | 0.62 (0.57 to 0.68) |
| Breakdown or creation stop                     | US       | all funds                     |         1 |  86776 |       19 | 0.0%   | 0.61 (0.52 to 0.72) | 0.72 (0.54 to 0.86) | 0.65 (0.50 to 0.80) | 0.82 (0.70 to 0.91) | 0.67 (0.54 to 0.80) |
| Breakdown or creation stop                     | US       | all funds                     |         3 |  86684 |       55 | 0.1%   | 0.60 (0.52 to 0.70) | 0.74 (0.62 to 0.84) | 0.70 (0.58 to 0.80) | 0.81 (0.70 to 0.89) | 0.70 (0.61 to 0.79) |
| Breakdown or creation stop                     | US       | all funds                     |         5 |  86592 |       91 | 0.1%   | 0.60 (0.51 to 0.69) | 0.72 (0.62 to 0.81) | 0.70 (0.58 to 0.82) | 0.80 (0.71 to 0.89) | 0.70 (0.60 to 0.79) |
| Indian premium over import cost closes by half | IN       | gold and silver               |         1 |    262 |        7 | 2.7%   | 0.58 (0.38 to 0.74) | 0.40 (0.21 to 0.59) | 0.42 (0.24 to 0.58) | 0.32 (0.15 to 0.49) | 0.22 (0.10 to 0.34) |
| Indian premium over import cost closes by half | IN       | gold and silver               |         3 |    262 |       45 | 17.2%  | 0.50 (0.38 to 0.62) | 0.45 (0.33 to 0.58) | 0.48 (0.36 to 0.61) | 0.43 (0.32 to 0.58) | 0.46 (0.34 to 0.60) |
| Indian premium over import cost closes by half | IN       | gold and silver               |         5 |    262 |       94 | 35.9%  | 0.47 (0.36 to 0.60) | 0.42 (0.31 to 0.55) | 0.52 (0.39 to 0.64) | 0.41 (0.29 to 0.56) | 0.39 (0.29 to 0.51) |
| Indian premium returns to its normal range     | IN       | gold and silver               |         1 |    262 |       38 | 14.5%  | 0.52 (0.43 to 0.61) | 0.42 (0.34 to 0.53) | 0.55 (0.44 to 0.65) | 0.53 (0.43 to 0.63) | 0.41 (0.32 to 0.51) |
| Indian premium returns to its normal range     | IN       | gold and silver               |         3 |    262 |      101 | 38.6%  | 0.49 (0.40 to 0.57) | 0.44 (0.34 to 0.54) | 0.52 (0.40 to 0.63) | 0.52 (0.41 to 0.62) | 0.42 (0.32 to 0.54) |
| Indian premium returns to its normal range     | IN       | gold and silver               |         5 |    262 |      145 | 55.3%  | 0.50 (0.42 to 0.60) | 0.45 (0.34 to 0.57) | 0.59 (0.47 to 0.70) | 0.58 (0.45 to 0.68) | 0.42 (0.31 to 0.55) |
| Futures mispricing closes by half              | IN       | MCX                           |         1 |    213 |      152 | 71.4%  | 0.63 (0.52 to 0.72) | 0.53 (0.44 to 0.62) | 0.62 (0.52 to 0.72) | 0.50 (0.40 to 0.59) | 0.58 (0.48 to 0.67) |
| Futures mispricing closes by half              | IN       | MCX                           |         3 |    220 |      208 | 94.5%  | 0.45 (0.31 to 0.65) | 0.48 (0.26 to 0.66) | 0.48 (0.32 to 0.70) | 0.61 (0.34 to 0.84) | 0.62 (0.39 to 0.85) |
| Futures mispricing closes by half              | IN       | MCX                           |         5 |    224 |      221 | 98.7%  | 0.34 (0.29 to 0.39) | 0.49 (0.31 to 0.81) | 0.34 (0.29 to 0.39) | 0.46 (0.23 to 0.84) | 0.47 (0.28 to 0.79) |
| Futures mispricing closes by half              | US       | COMEX                         |         1 |    229 |      201 | 87.8%  | 0.32 (0.22 to 0.43) | 0.41 (0.30 to 0.53) | 0.41 (0.30 to 0.51) | 0.34 (0.25 to 0.44) | 0.37 (0.27 to 0.48) |
| Futures mispricing closes by half              | US       | COMEX                         |         3 |    227 |      226 | 99.6%  | 0.26 (0.23 to 0.28) | 0.22 (0.19 to 0.27) | 0.26 (0.23 to 0.28) | 0.98 (0.95 to 0.99) | 0.34 (0.28 to 0.41) |
| Futures mispricing closes by half              | US       | COMEX                         |         5 |    227 |      227 | 100.0% | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    |
| Futures mispricing closes by half              | US       | NYMEX (not usable)            |         1 |    193 |       60 | 31.1%  | 0.48 (0.39 to 0.56) | 0.43 (0.34 to 0.52) | 0.48 (0.37 to 0.59) | 0.44 (0.36 to 0.54) | 0.44 (0.36 to 0.53) |
| Futures mispricing closes by half              | US       | NYMEX (not usable)            |         3 |    186 |      127 | 68.3%  | 0.32 (0.22 to 0.44) | 0.52 (0.42 to 0.63) | 0.33 (0.23 to 0.43) | 0.38 (0.28 to 0.49) | 0.51 (0.40 to 0.62) |
| Futures mispricing closes by half              | US       | NYMEX (not usable)            |         5 |    186 |      148 | 79.6%  | 0.21 (0.12 to 0.33) | 0.53 (0.39 to 0.65) | 0.33 (0.20 to 0.45) | 0.37 (0.25 to 0.51) | 0.55 (0.40 to 0.68) |
| Futures mispricing returns to its normal range | IN       | MCX                           |         1 |    213 |      175 | 82.2%  | 0.58 (0.46 to 0.70) | 0.48 (0.38 to 0.58) | 0.58 (0.46 to 0.69) | 0.41 (0.29 to 0.54) | 0.54 (0.42 to 0.65) |
| Futures mispricing returns to its normal range | IN       | MCX                           |         3 |    224 |      220 | 98.2%  | 0.34 (0.29 to 0.39) | 0.51 (0.31 to 0.76) | 0.34 (0.29 to 0.39) | 0.56 (0.28 to 0.90) | 0.52 (0.32 to 0.77) |
| Futures mispricing returns to its normal range | IN       | MCX                           |         5 |    226 |      226 | 100.0% | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    |
| Futures mispricing returns to its normal range | US       | COMEX                         |         1 |    229 |      202 | 88.2%  | 0.33 (0.23 to 0.43) | 0.37 (0.27 to 0.47) | 0.40 (0.29 to 0.51) | 0.61 (0.51 to 0.71) | 0.39 (0.29 to 0.50) |
| Futures mispricing returns to its normal range | US       | COMEX                         |         3 |    227 |      227 | 100.0% | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    |
| Futures mispricing returns to its normal range | US       | COMEX                         |         5 |    227 |      227 | 100.0% | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    | nan (nan to nan)    |
| Futures mispricing returns to its normal range | US       | NYMEX (not usable)            |         1 |    193 |       89 | 46.1%  | 0.50 (0.42 to 0.59) | 0.37 (0.29 to 0.47) | 0.57 (0.48 to 0.66) | 0.56 (0.48 to 0.65) | 0.36 (0.27 to 0.47) |
| Futures mispricing returns to its normal range | US       | NYMEX (not usable)            |         3 |    189 |      153 | 81.0%  | 0.29 (0.15 to 0.52) | 0.26 (0.18 to 0.39) | 0.37 (0.26 to 0.51) | 0.29 (0.17 to 0.49) | 0.23 (0.14 to 0.37) |
| Futures mispricing returns to its normal range | US       | NYMEX (not usable)            |         5 |    191 |      176 | 92.1%  | 0.25 (0.13 to 0.66) | 0.39 (0.25 to 0.51) | 0.30 (0.15 to 0.86) | 0.36 (0.11 to 0.55) | 0.18 (0.10 to 0.45) |

## 2. PR-AUC (compare with `rate`)

| target                                         | market   | pool                          |   horizon |   rows |   events | rate   | B0                  | B1                  | B2                  | B3                  | B-RULE              |
|:-----------------------------------------------|:---------|:------------------------------|----------:|-------:|---------:|:-------|:--------------------|:--------------------|:--------------------|:--------------------|:--------------------|
| Unusual premium closes by half                 | IN       | gold, silver, commodity funds |         1 |   1555 |      308 | 19.8%  | 0.17 (0.12 to 0.24) | 0.17 (0.12 to 0.24) | 0.34 (0.28 to 0.42) | 0.37 (0.29 to 0.46) | 0.27 (0.21 to 0.36) |
| Unusual premium closes by half                 | IN       | gold, silver, commodity funds |         3 |   1545 |      624 | 40.4%  | 0.34 (0.26 to 0.45) | 0.34 (0.27 to 0.46) | 0.60 (0.51 to 0.70) | 0.58 (0.48 to 0.69) | 0.52 (0.41 to 0.65) |
| Unusual premium closes by half                 | IN       | gold, silver, commodity funds |         5 |   1553 |      814 | 52.4%  | 0.44 (0.36 to 0.57) | 0.45 (0.36 to 0.58) | 0.70 (0.61 to 0.79) | 0.66 (0.55 to 0.77) | 0.62 (0.52 to 0.75) |
| Unusual premium closes by half                 | IN       | all other funds               |         1 |   1073 |      479 | 44.6%  | 0.56 (0.51 to 0.65) | 0.43 (0.38 to 0.51) | 0.62 (0.57 to 0.69) | 0.61 (0.56 to 0.68) | 0.52 (0.46 to 0.60) |
| Unusual premium closes by half                 | IN       | all other funds               |         3 |   1070 |      743 | 69.4%  | 0.81 (0.76 to 0.86) | 0.69 (0.61 to 0.77) | 0.85 (0.80 to 0.89) | 0.84 (0.78 to 0.89) | 0.77 (0.71 to 0.83) |
| Unusual premium closes by half                 | IN       | all other funds               |         5 |   1068 |      839 | 78.6%  | 0.90 (0.86 to 0.93) | 0.79 (0.71 to 0.86) | 0.92 (0.88 to 0.95) | 0.91 (0.87 to 0.94) | 0.84 (0.79 to 0.89) |
| Unusual premium closes by half                 | US       | gold, silver, commodity funds |         1 |   1897 |     1586 | 83.6%  | 0.85 (0.82 to 0.88) | 0.84 (0.81 to 0.88) | 0.86 (0.84 to 0.89) | 0.85 (0.83 to 0.87) | 0.85 (0.82 to 0.87) |
| Unusual premium closes by half                 | US       | gold, silver, commodity funds |         3 |   1898 |     1879 | 99.0%  | 1.00 (0.99 to 1.00) | 0.99 (0.99 to 1.00) | 0.99 (0.99 to 1.00) | 0.99 (0.98 to 1.00) | 0.99 (0.99 to 1.00) |
| Unusual premium closes by half                 | US       | gold, silver, commodity funds |         5 |   1895 |     1889 | 99.7%  | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) |
| Unusual premium closes by half                 | US       | all other funds               |         1 |   1860 |     1266 | 68.1%  | 0.75 (0.71 to 0.78) | 0.67 (0.62 to 0.72) | 0.77 (0.74 to 0.81) | 0.74 (0.70 to 0.78) | 0.75 (0.71 to 0.79) |
| Unusual premium closes by half                 | US       | all other funds               |         3 |   1858 |     1714 | 92.2%  | 0.96 (0.94 to 0.98) | 0.94 (0.91 to 0.96) | 0.97 (0.95 to 0.98) | 0.96 (0.94 to 0.97) | 0.95 (0.93 to 0.97) |
| Unusual premium closes by half                 | US       | all other funds               |         5 |   1857 |     1793 | 96.6%  | 0.99 (0.97 to 1.00) | 0.98 (0.96 to 0.99) | 0.99 (0.97 to 1.00) | 0.99 (0.99 to 1.00) | 0.98 (0.97 to 0.99) |
| Unusual premium returns to its normal range    | IN       | gold, silver, commodity funds |         1 |   1555 |      531 | 34.1%  | 0.31 (0.24 to 0.41) | 0.31 (0.24 to 0.41) | 0.48 (0.40 to 0.58) | 0.49 (0.41 to 0.58) | 0.36 (0.29 to 0.47) |
| Unusual premium returns to its normal range    | IN       | gold, silver, commodity funds |         3 |   1569 |      907 | 57.8%  | 0.56 (0.44 to 0.70) | 0.56 (0.44 to 0.70) | 0.71 (0.61 to 0.81) | 0.72 (0.62 to 0.82) | 0.62 (0.51 to 0.75) |
| Unusual premium returns to its normal range    | IN       | gold, silver, commodity funds |         5 |   1576 |     1073 | 68.1%  | 0.65 (0.55 to 0.79) | 0.65 (0.55 to 0.79) | 0.76 (0.68 to 0.86) | 0.78 (0.69 to 0.87) | 0.72 (0.61 to 0.84) |
| Unusual premium returns to its normal range    | IN       | all other funds               |         1 |   1073 |      617 | 57.5%  | 0.65 (0.55 to 0.77) | 0.54 (0.48 to 0.63) | 0.72 (0.66 to 0.79) | 0.72 (0.67 to 0.79) | 0.59 (0.52 to 0.68) |
| Unusual premium returns to its normal range    | IN       | all other funds               |         3 |   1077 |      889 | 82.5%  | 0.88 (0.82 to 0.94) | 0.79 (0.74 to 0.85) | 0.91 (0.87 to 0.95) | 0.88 (0.84 to 0.93) | 0.83 (0.78 to 0.88) |
| Unusual premium returns to its normal range    | IN       | all other funds               |         5 |   1084 |      969 | 89.4%  | 0.94 (0.91 to 0.97) | 0.87 (0.83 to 0.92) | 0.96 (0.93 to 0.98) | 0.93 (0.90 to 0.97) | 0.92 (0.88 to 0.95) |
| Unusual premium returns to its normal range    | US       | gold, silver, commodity funds |         1 |   1897 |     1584 | 83.5%  | 0.84 (0.80 to 0.88) | 0.83 (0.79 to 0.88) | 0.86 (0.82 to 0.89) | 0.87 (0.84 to 0.90) | 0.82 (0.79 to 0.86) |
| Unusual premium returns to its normal range    | US       | gold, silver, commodity funds |         3 |   1900 |     1886 | 99.3%  | 1.00 (0.99 to 1.00) | 1.00 (0.99 to 1.00) | 1.00 (0.99 to 1.00) | 0.99 (0.99 to 1.00) | 0.99 (0.99 to 1.00) |
| Unusual premium returns to its normal range    | US       | gold, silver, commodity funds |         5 |   1895 |     1893 | 99.9%  | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) |
| Unusual premium returns to its normal range    | US       | all other funds               |         1 |   1860 |     1383 | 74.4%  | 0.77 (0.71 to 0.84) | 0.77 (0.70 to 0.83) | 0.83 (0.78 to 0.87) | 0.83 (0.80 to 0.87) | 0.77 (0.71 to 0.82) |
| Unusual premium returns to its normal range    | US       | all other funds               |         3 |   1858 |     1764 | 94.9%  | 0.97 (0.95 to 0.99) | 0.97 (0.95 to 0.98) | 0.98 (0.96 to 0.99) | 0.97 (0.96 to 0.99) | 0.97 (0.95 to 0.98) |
| Unusual premium returns to its normal range    | US       | all other funds               |         5 |   1857 |     1823 | 98.2%  | 0.99 (0.99 to 1.00) | 0.99 (0.98 to 1.00) | 1.00 (0.99 to 1.00) | 0.99 (0.99 to 1.00) | 0.99 (0.99 to 1.00) |
| Same, without the clock effect                 | IN       | gold, silver, commodity funds |         1 |   1391 |      261 | 18.8%  | 0.15 (0.11 to 0.22) | 0.15 (0.11 to 0.23) | 0.34 (0.27 to 0.44) | 0.33 (0.27 to 0.42) | 0.25 (0.19 to 0.36) |
| Same, without the clock effect                 | IN       | gold, silver, commodity funds |         3 |   1363 |      534 | 39.2%  | 0.32 (0.25 to 0.44) | 0.33 (0.25 to 0.44) | 0.63 (0.55 to 0.73) | 0.56 (0.47 to 0.67) | 0.48 (0.38 to 0.61) |
| Same, without the clock effect                 | IN       | gold, silver, commodity funds |         5 |   1349 |      696 | 51.6%  | 0.44 (0.35 to 0.56) | 0.44 (0.36 to 0.57) | 0.70 (0.62 to 0.80) | 0.62 (0.53 to 0.74) | 0.59 (0.50 to 0.72) |
| Same, without the clock effect                 | US       | gold, silver, commodity funds |         1 |    399 |      342 | 85.7%  | 0.83 (0.78 to 0.89) | 0.90 (0.85 to 0.94) | 0.87 (0.83 to 0.92) | 0.92 (0.88 to 0.95) | 0.90 (0.87 to 0.93) |
| Same, without the clock effect                 | US       | gold, silver, commodity funds |         3 |    403 |      393 | 97.5%  | 0.96 (0.93 to 0.98) | 0.98 (0.95 to 1.00) | 0.97 (0.93 to 0.99) | 0.96 (0.92 to 0.99) | 0.96 (0.93 to 0.99) |
| Same, without the clock effect                 | US       | gold, silver, commodity funds |         5 |    403 |      395 | 98.0%  | 0.97 (0.95 to 1.00) | 0.98 (0.97 to 1.00) | 0.98 (0.95 to 1.00) | 0.99 (0.98 to 1.00) | 0.98 (0.95 to 1.00) |
| Lasting breakdown starts                       | IN       | all funds                     |         1 |  49262 |      136 | 0.3%   | 0.00 (0.00 to 0.00) | 0.02 (0.01 to 0.03) | 0.01 (0.01 to 0.02) | 0.02 (0.01 to 0.04) | 0.01 (0.00 to 0.01) |
| Lasting breakdown starts                       | IN       | all funds                     |         3 |  47669 |      399 | 0.8%   | 0.01 (0.01 to 0.01) | 0.04 (0.02 to 0.06) | 0.04 (0.02 to 0.06) | 0.05 (0.03 to 0.08) | 0.02 (0.01 to 0.03) |
| Lasting breakdown starts                       | IN       | all funds                     |         5 |  46212 |      632 | 1.4%   | 0.02 (0.01 to 0.02) | 0.05 (0.03 to 0.07) | 0.05 (0.03 to 0.08) | 0.06 (0.03 to 0.11) | 0.03 (0.02 to 0.05) |
| Lasting breakdown starts                       | US       | all funds                     |         1 |  86776 |       19 | 0.0%   | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.01) | 0.00 (0.00 to 0.01) | 0.00 (0.00 to 0.00) |
| Lasting breakdown starts                       | US       | all funds                     |         3 |  86684 |       55 | 0.1%   | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.01) | 0.01 (0.00 to 0.02) | 0.00 (0.00 to 0.01) | 0.00 (0.00 to 0.00) |
| Lasting breakdown starts                       | US       | all funds                     |         5 |  86592 |       91 | 0.1%   | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.01) | 0.01 (0.00 to 0.02) | 0.01 (0.00 to 0.02) | 0.00 (0.00 to 0.01) |
| Breakdown or creation stop                     | IN       | all funds                     |         1 |  49262 |      138 | 0.3%   | 0.00 (0.00 to 0.00) | 0.02 (0.01 to 0.02) | 0.01 (0.01 to 0.02) | 0.02 (0.01 to 0.04) | 0.01 (0.00 to 0.01) |
| Breakdown or creation stop                     | IN       | all funds                     |         3 |  47671 |      407 | 0.9%   | 0.01 (0.01 to 0.01) | 0.04 (0.02 to 0.06) | 0.04 (0.02 to 0.06) | 0.05 (0.03 to 0.08) | 0.02 (0.01 to 0.03) |
| Breakdown or creation stop                     | IN       | all funds                     |         5 |  46216 |      646 | 1.4%   | 0.02 (0.01 to 0.02) | 0.05 (0.03 to 0.07) | 0.05 (0.03 to 0.09) | 0.06 (0.04 to 0.11) | 0.03 (0.02 to 0.05) |
| Breakdown or creation stop                     | US       | all funds                     |         1 |  86776 |       19 | 0.0%   | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.01) | 0.00 (0.00 to 0.01) | 0.00 (0.00 to 0.00) |
| Breakdown or creation stop                     | US       | all funds                     |         3 |  86684 |       55 | 0.1%   | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.01) | 0.01 (0.00 to 0.02) | 0.00 (0.00 to 0.01) | 0.00 (0.00 to 0.00) |
| Breakdown or creation stop                     | US       | all funds                     |         5 |  86592 |       91 | 0.1%   | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.01) | 0.01 (0.00 to 0.02) | 0.01 (0.00 to 0.02) | 0.00 (0.00 to 0.01) |
| Indian premium over import cost closes by half | IN       | gold and silver               |         1 |    262 |        7 | 2.7%   | 0.03 (0.01 to 0.07) | 0.02 (0.01 to 0.05) | 0.02 (0.01 to 0.05) | 0.02 (0.01 to 0.04) | 0.02 (0.01 to 0.04) |
| Indian premium over import cost closes by half | IN       | gold and silver               |         3 |    262 |       45 | 17.2%  | 0.17 (0.11 to 0.26) | 0.16 (0.11 to 0.24) | 0.16 (0.11 to 0.23) | 0.16 (0.11 to 0.25) | 0.16 (0.10 to 0.24) |
| Indian premium over import cost closes by half | IN       | gold and silver               |         5 |    262 |       94 | 35.9%  | 0.34 (0.23 to 0.52) | 0.33 (0.24 to 0.48) | 0.39 (0.28 to 0.54) | 0.34 (0.25 to 0.46) | 0.30 (0.23 to 0.43) |
| Indian premium returns to its normal range     | IN       | gold and silver               |         1 |    262 |       38 | 14.5%  | 0.15 (0.10 to 0.24) | 0.13 (0.09 to 0.19) | 0.16 (0.11 to 0.25) | 0.15 (0.12 to 0.24) | 0.12 (0.09 to 0.18) |
| Indian premium returns to its normal range     | IN       | gold and silver               |         3 |    262 |      101 | 38.6%  | 0.38 (0.30 to 0.50) | 0.36 (0.28 to 0.47) | 0.39 (0.31 to 0.50) | 0.41 (0.32 to 0.54) | 0.35 (0.27 to 0.48) |
| Indian premium returns to its normal range     | IN       | gold and silver               |         5 |    262 |      145 | 55.3%  | 0.56 (0.44 to 0.73) | 0.52 (0.40 to 0.69) | 0.61 (0.49 to 0.76) | 0.60 (0.49 to 0.72) | 0.51 (0.39 to 0.69) |
| Futures mispricing closes by half              | IN       | MCX                           |         1 |    213 |      152 | 71.4%  | 0.79 (0.70 to 0.87) | 0.75 (0.66 to 0.84) | 0.79 (0.70 to 0.87) | 0.71 (0.62 to 0.82) | 0.77 (0.69 to 0.84) |
| Futures mispricing closes by half              | IN       | MCX                           |         3 |    220 |      208 | 94.5%  | 0.94 (0.89 to 0.99) | 0.94 (0.90 to 0.98) | 0.95 (0.89 to 0.99) | 0.96 (0.93 to 0.99) | 0.96 (0.92 to 0.99) |
| Futures mispricing closes by half              | IN       | MCX                           |         5 |    224 |      221 | 98.7%  | 0.98 (0.96 to 1.00) | 0.99 (0.97 to 1.00) | 0.98 (0.96 to 1.00) | 0.98 (0.97 to 1.00) | 0.99 (0.97 to 1.00) |
| Futures mispricing closes by half              | US       | COMEX                         |         1 |    229 |      201 | 87.8%  | 0.82 (0.77 to 0.88) | 0.84 (0.79 to 0.90) | 0.86 (0.80 to 0.92) | 0.83 (0.78 to 0.89) | 0.84 (0.78 to 0.90) |
| Futures mispricing closes by half              | US       | COMEX                         |         3 |    227 |      226 | 99.6%  | 0.99 (0.98 to 1.00) | 0.99 (0.98 to 1.00) | 0.99 (0.98 to 1.00) | 1.00 (1.00 to 1.00) | 0.99 (0.98 to 1.00) |
| Futures mispricing closes by half              | US       | COMEX                         |         5 |    227 |      227 | 100.0% | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) |
| Futures mispricing closes by half              | US       | NYMEX (not usable)            |         1 |    193 |       60 | 31.1%  | 0.32 (0.25 to 0.45) | 0.27 (0.21 to 0.39) | 0.31 (0.22 to 0.47) | 0.29 (0.23 to 0.42) | 0.30 (0.22 to 0.44) |
| Futures mispricing closes by half              | US       | NYMEX (not usable)            |         3 |    186 |      127 | 68.3%  | 0.60 (0.48 to 0.75) | 0.73 (0.63 to 0.85) | 0.60 (0.48 to 0.76) | 0.64 (0.53 to 0.78) | 0.70 (0.59 to 0.83) |
| Futures mispricing closes by half              | US       | NYMEX (not usable)            |         5 |    186 |      148 | 79.6%  | 0.69 (0.57 to 0.84) | 0.83 (0.73 to 0.92) | 0.74 (0.62 to 0.88) | 0.76 (0.65 to 0.89) | 0.83 (0.74 to 0.92) |
| Futures mispricing returns to its normal range | IN       | MCX                           |         1 |    213 |      175 | 82.2%  | 0.86 (0.79 to 0.92) | 0.82 (0.75 to 0.91) | 0.87 (0.80 to 0.93) | 0.79 (0.69 to 0.90) | 0.85 (0.79 to 0.92) |
| Futures mispricing returns to its normal range | IN       | MCX                           |         3 |    224 |      220 | 98.2%  | 0.98 (0.95 to 1.00) | 0.98 (0.96 to 1.00) | 0.98 (0.95 to 1.00) | 0.98 (0.96 to 1.00) | 0.98 (0.96 to 1.00) |
| Futures mispricing returns to its normal range | IN       | MCX                           |         5 |    226 |      226 | 100.0% | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) |
| Futures mispricing returns to its normal range | US       | COMEX                         |         1 |    229 |      202 | 88.2%  | 0.83 (0.79 to 0.89) | 0.84 (0.80 to 0.90) | 0.84 (0.80 to 0.90) | 0.91 (0.86 to 0.95) | 0.85 (0.79 to 0.91) |
| Futures mispricing returns to its normal range | US       | COMEX                         |         3 |    227 |      227 | 100.0% | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) |
| Futures mispricing returns to its normal range | US       | COMEX                         |         5 |    227 |      227 | 100.0% | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) |
| Futures mispricing returns to its normal range | US       | NYMEX (not usable)            |         1 |    193 |       89 | 46.1%  | 0.47 (0.36 to 0.62) | 0.38 (0.30 to 0.52) | 0.51 (0.41 to 0.66) | 0.49 (0.38 to 0.67) | 0.38 (0.30 to 0.52) |
| Futures mispricing returns to its normal range | US       | NYMEX (not usable)            |         3 |    189 |      153 | 81.0%  | 0.70 (0.58 to 0.88) | 0.72 (0.60 to 0.87) | 0.76 (0.64 to 0.89) | 0.73 (0.63 to 0.89) | 0.70 (0.58 to 0.87) |
| Futures mispricing returns to its normal range | US       | NYMEX (not usable)            |         5 |    191 |      176 | 92.1%  | 0.87 (0.75 to 1.00) | 0.91 (0.83 to 0.99) | 0.87 (0.76 to 1.00) | 0.90 (0.82 to 0.99) | 0.85 (0.74 to 0.99) |

## 3. Changes in bps

| target                                         | market   | pool                          |   horizon |   rows | skill of B-AR over no change   | coverage   | direction   |   error B-PERS (bps) |   error B-AR (bps) |
|:-----------------------------------------------|:---------|:------------------------------|----------:|-------:|:-------------------------------|:-----------|:------------|---------------------:|-------------------:|
| Change of the futures mispricing, all days     | IN       | MCX                           |         1 |   4068 | 0.19 (0.17 to 0.21)            | 73%        | 70%         |                28.16 |              22.77 |
| Change of the futures mispricing, unusual days | IN       | MCX                           |         1 |    213 | 0.51 (0.42 to 0.59)            | 70%        | 92%         |                62.08 |              30.49 |
| Change of the futures mispricing, all days     | IN       | MCX                           |         3 |   3871 | 0.19 (0.17 to 0.21)            | 74%        | 68%         |                28.62 |              23.15 |
| Change of the futures mispricing, unusual days | IN       | MCX                           |         3 |    204 | 0.54 (0.45 to 0.61)            | 68%        | 95%         |                64.09 |              29.67 |
| Change of the futures mispricing, all days     | IN       | MCX                           |         5 |   3684 | 0.20 (0.17 to 0.22)            | 74%        | 70%         |                29.20 |              23.47 |
| Change of the futures mispricing, unusual days | IN       | MCX                           |         5 |    205 | 0.51 (0.43 to 0.59)            | 76%        | 96%         |                64.44 |              31.35 |
| Change of the futures mispricing, all days     | US       | COMEX                         |         1 |   4105 | 0.29 (0.27 to 0.31)            | 81%        | 75%         |                31.74 |              22.58 |
| Change of the futures mispricing, unusual days | US       | COMEX                         |         1 |    229 | 0.58 (0.52 to 0.62)            | 80%        | 96%         |                72.87 |              30.79 |
| Change of the futures mispricing, all days     | US       | NYMEX (not usable)            |         1 |   3948 | 0.12 (0.09 to 0.14)            | 79%        | 65%         |                51.24 |              45.26 |
| Change of the futures mispricing, unusual days | US       | NYMEX (not usable)            |         1 |    193 | -0.00 (-0.18 to 0.11)          | 75%        | 66%         |               133.29 |             133.37 |
| Change of the futures mispricing, all days     | US       | COMEX                         |         3 |   3623 | 0.29 (0.27 to 0.31)            | 82%        | 75%         |                31.23 |              22.14 |
| Change of the futures mispricing, unusual days | US       | COMEX                         |         3 |    205 | 0.65 (0.62 to 0.68)            | 83%        | 98%         |                68.83 |              24.35 |
| Change of the futures mispricing, all days     | US       | NYMEX (not usable)            |         3 |   3486 | 0.20 (0.15 to 0.24)            | 78%        | 68%         |                67.16 |              53.99 |
| Change of the futures mispricing, unusual days | US       | NYMEX (not usable)            |         3 |    183 | 0.35 (0.13 to 0.52)            | 76%        | 87%         |               211.94 |             137.40 |
| Change of the futures mispricing, all days     | US       | COMEX                         |         5 |   3143 | 0.30 (0.27 to 0.33)            | 82%        | 75%         |                31.12 |              21.69 |
| Change of the futures mispricing, unusual days | US       | COMEX                         |         5 |    185 | 0.66 (0.62 to 0.70)            | 83%        | 98%         |                72.88 |              24.49 |
| Change of the futures mispricing, all days     | US       | NYMEX (not usable)            |         5 |   3031 | 0.26 (0.19 to 0.33)            | 77%        | 70%         |                70.18 |              51.72 |
| Change of the futures mispricing, unusual days | US       | NYMEX (not usable)            |         5 |    176 | 0.56 (0.36 to 0.67)            | 70%        | 93%         |               248.59 |             110.52 |
| Change of the premium, all days                | IN       | gold, silver, commodity funds |         1 |  29879 | 0.07 (0.04 to 0.09)            | 85%        | 60%         |                19.42 |              18.15 |
| Change of the premium, all days                | IN       | all other funds               |         1 |  26275 | 0.07 (0.05 to 0.09)            | 81%        | 65%         |                22.22 |              20.68 |
| Change of the premium, unusual days            | IN       | gold, silver, commodity funds |         1 |   1555 | 0.08 (0.03 to 0.12)            | 84%        | 66%         |                32.98 |              30.49 |
| Change of the premium, unusual days            | IN       | all other funds               |         1 |   1073 | 0.09 (-0.02 to 0.20)           | 76%        | 81%         |                56.87 |              51.71 |
| Change of the premium, all days                | IN       | gold, silver, commodity funds |         3 |  29809 | 0.09 (0.06 to 0.11)            | 85%        | 61%         |                24.57 |              22.43 |
| Change of the premium, all days                | IN       | all other funds               |         3 |  26211 | 0.10 (0.08 to 0.12)            | 81%        | 68%         |                26.91 |              24.17 |
| Change of the premium, unusual days            | IN       | gold, silver, commodity funds |         3 |   1559 | 0.14 (0.08 to 0.19)            | 83%        | 71%         |                44.65 |              38.48 |
| Change of the premium, unusual days            | IN       | all other funds               |         3 |   1076 | 0.15 (0.06 to 0.25)            | 76%        | 83%         |                70.76 |              60.16 |
| Change of the premium, all days                | IN       | gold, silver, commodity funds |         5 |  29762 | 0.10 (0.07 to 0.13)            | 84%        | 62%         |                27.67 |              24.91 |
| Change of the premium, all days                | IN       | all other funds               |         5 |  26168 | 0.11 (0.09 to 0.13)            | 80%        | 68%         |                29.46 |              26.12 |
| Change of the premium, unusual days            | IN       | gold, silver, commodity funds |         5 |   1564 | 0.17 (0.11 to 0.23)            | 84%        | 72%         |                49.70 |              41.27 |
| Change of the premium, unusual days            | IN       | all other funds               |         5 |   1071 | 0.15 (0.03 to 0.27)            | 71%        | 83%         |                76.92 |              65.34 |
| Change of the premium, all days                | US       | gold, silver, commodity funds |         1 |  37536 | 0.26 (0.25 to 0.27)            | 80%        | 73%         |                14.61 |              10.80 |
| Change of the premium, all days                | US       | all other funds               |         1 |  49595 | 0.22 (0.21 to 0.23)            | 82%        | 70%         |                12.63 |               9.85 |
| Change of the premium, unusual days            | US       | gold, silver, commodity funds |         1 |   1897 | 0.49 (0.46 to 0.51)            | 79%        | 95%         |                39.24 |              20.18 |
| Change of the premium, unusual days            | US       | all other funds               |         1 |   1860 | 0.45 (0.41 to 0.48)            | 81%        | 90%         |                40.77 |              22.55 |
| Change of the premium, all days                | US       | gold, silver, commodity funds |         3 |  37498 | 0.27 (0.26 to 0.27)            | 80%        | 73%         |                14.91 |              10.96 |
| Change of the premium, all days                | US       | all other funds               |         3 |  49551 | 0.25 (0.23 to 0.26)            | 82%        | 72%         |                13.55 |              10.22 |
| Change of the premium, unusual days            | US       | gold, silver, commodity funds |         3 |   1898 | 0.50 (0.47 to 0.53)            | 77%        | 96%         |                40.73 |              20.26 |
| Change of the premium, unusual days            | US       | all other funds               |         3 |   1858 | 0.50 (0.48 to 0.53)            | 83%        | 93%         |                43.23 |              21.47 |
| Change of the premium, all days                | US       | gold, silver, commodity funds |         5 |  37460 | 0.27 (0.26 to 0.28)            | 80%        | 73%         |                15.07 |              11.01 |
| Change of the premium, all days                | US       | all other funds               |         5 |  49506 | 0.26 (0.25 to 0.28)            | 82%        | 73%         |                14.12 |              10.41 |
| Change of the premium, unusual days            | US       | gold, silver, commodity funds |         5 |   1894 | 0.49 (0.46 to 0.53)            | 77%        | 97%         |                41.36 |              20.89 |
| Change of the premium, unusual days            | US       | all other funds               |         5 |   1857 | 0.56 (0.53 to 0.59)            | 86%        | 95%         |                44.94 |              19.75 |
| Change of the Indian premium, all days         | IN       | gold and silver               |         1 |   4889 | 0.02 (-0.00 to 0.04)           | 86%        | 54%         |                 9.04 |               8.85 |
| Change of the Indian premium, unusual days     | IN       | gold and silver               |         1 |    262 | -0.01 (-0.05 to 0.02)          | 87%        | 61%         |                14.60 |              14.80 |
| Change of the Indian premium, all days         | IN       | gold and silver               |         3 |   4875 | 0.05 (0.02 to 0.08)            | 87%        | 56%         |                17.80 |              16.87 |
| Change of the Indian premium, unusual days     | IN       | gold and silver               |         3 |    262 | 0.07 (-0.02 to 0.14)           | 87%        | 70%         |                28.71 |              26.57 |
| Change of the Indian premium, all days         | IN       | gold and silver               |         5 |   4863 | 0.07 (0.04 to 0.10)            | 85%        | 59%         |                23.71 |              21.95 |
| Change of the Indian premium, unusual days     | IN       | gold and silver               |         5 |    262 | 0.16 (0.00 to 0.28)            | 87%        | 76%         |                36.55 |              30.59 |

## 4. Best simple method per question

Fixed in the pre-registration; not chosen again on held-out data.

| target       | market   | pool                          |   horizon | brier   | log_loss   | pinball   | pr_auc   | roc_auc   |
|:-------------|:---------|:------------------------------|----------:|:--------|:-----------|:----------|:---------|:----------|
| bas_rev      | IN       | MCX                           |         1 | B0      | B3         |           | B0       | B0        |
| bas_rev      | IN       | MCX                           |         3 | B-RULE  | B3         |           | B3       | B-RULE    |
| bas_rev      | IN       | MCX                           |         5 | B-RULE  | B1         |           | B1       | B1        |
| bas_rev      | US       | COMEX                         |         1 | B3      | B3         |           | B2       | B1        |
| bas_rev      | US       | COMEX                         |         3 | B3      | B3         |           | B3       | B3        |
| bas_rev      | US       | COMEX                         |         5 | B0      | B0         |           | B0       |           |
| bas_rev      | US       | NYMEX (not usable)            |         1 | B3      | B3         |           | B0       | B2        |
| bas_rev      | US       | NYMEX (not usable)            |         3 | B1      | B-RULE     |           | B1       | B1        |
| bas_rev      | US       | NYMEX (not usable)            |         5 | B1      | B-RULE     |           | B-RULE   | B-RULE    |
| bas_rev_full | IN       | MCX                           |         1 | B3      | B3         |           | B2       | B0        |
| bas_rev_full | IN       | MCX                           |         3 | B-RULE  | B-RULE     |           | B3       | B3        |
| bas_rev_full | IN       | MCX                           |         5 | B0      | B0         |           | B0       |           |
| bas_rev_full | US       | COMEX                         |         1 | B0      | B3         |           | B3       | B3        |
| bas_rev_full | US       | COMEX                         |         3 | B0      | B0         |           | B0       |           |
| bas_rev_full | US       | COMEX                         |         5 | B0      | B0         |           | B0       |           |
| bas_rev_full | US       | NYMEX (not usable)            |         1 | B2      | B2         |           | B2       | B2        |
| bas_rev_full | US       | NYMEX (not usable)            |         3 | B3      | B3         |           | B2       | B2        |
| bas_rev_full | US       | NYMEX (not usable)            |         5 | B-RULE  | B-RULE     |           | B1       | B1        |
| dlp          | IN       | gold and silver               |         1 |         |            | B-AR      |          |           |
| dlp          | IN       | gold and silver               |         3 |         |            | B-AR      |          |           |
| dlp          | IN       | gold and silver               |         5 |         |            | B-AR      |          |           |
| dlp_e        | IN       | gold and silver               |         1 |         |            | B-PERS    |          |           |
| dlp_e        | IN       | gold and silver               |         3 |         |            | B-AR      |          |           |
| dlp_e        | IN       | gold and silver               |         5 |         |            | B-AR      |          |           |
| dmispr       | IN       | MCX                           |         1 |         |            | B-AR      |          |           |
| dmispr       | IN       | MCX                           |         3 |         |            | B-AR      |          |           |
| dmispr       | IN       | MCX                           |         5 |         |            | B-AR      |          |           |
| dmispr       | US       | COMEX                         |         1 |         |            | B-AR      |          |           |
| dmispr       | US       | COMEX                         |         3 |         |            | B-AR      |          |           |
| dmispr       | US       | COMEX                         |         5 |         |            | B-AR      |          |           |
| dmispr       | US       | NYMEX (not usable)            |         1 |         |            | B-AR      |          |           |
| dmispr       | US       | NYMEX (not usable)            |         3 |         |            | B-AR      |          |           |
| dmispr       | US       | NYMEX (not usable)            |         5 |         |            | B-AR      |          |           |
| dmispr_e     | IN       | MCX                           |         1 |         |            | B-AR      |          |           |
| dmispr_e     | IN       | MCX                           |         3 |         |            | B-AR      |          |           |
| dmispr_e     | IN       | MCX                           |         5 |         |            | B-AR      |          |           |
| dmispr_e     | US       | COMEX                         |         1 |         |            | B-AR      |          |           |
| dmispr_e     | US       | COMEX                         |         3 |         |            | B-AR      |          |           |
| dmispr_e     | US       | COMEX                         |         5 |         |            | B-AR      |          |           |
| dmispr_e     | US       | NYMEX (not usable)            |         1 |         |            | B-PERS    |          |           |
| dmispr_e     | US       | NYMEX (not usable)            |         3 |         |            | B-AR      |          |           |
| dmispr_e     | US       | NYMEX (not usable)            |         5 |         |            | B-AR      |          |           |
| dprem        | IN       | gold, silver, commodity funds |         1 |         |            | B-AR      |          |           |
| dprem        | IN       | gold, silver, commodity funds |         3 |         |            | B-AR      |          |           |
| dprem        | IN       | gold, silver, commodity funds |         5 |         |            | B-AR      |          |           |
| dprem        | IN       | all other funds               |         1 |         |            | B-AR      |          |           |
| dprem        | IN       | all other funds               |         3 |         |            | B-AR      |          |           |
| dprem        | IN       | all other funds               |         5 |         |            | B-AR      |          |           |
| dprem        | US       | gold, silver, commodity funds |         1 |         |            | B-AR      |          |           |
| dprem        | US       | gold, silver, commodity funds |         3 |         |            | B-AR      |          |           |
| dprem        | US       | gold, silver, commodity funds |         5 |         |            | B-AR      |          |           |
| dprem        | US       | all other funds               |         1 |         |            | B-AR      |          |           |
| dprem        | US       | all other funds               |         3 |         |            | B-AR      |          |           |
| dprem        | US       | all other funds               |         5 |         |            | B-AR      |          |           |
| dprem_e      | IN       | gold, silver, commodity funds |         1 |         |            | B-AR      |          |           |
| dprem_e      | IN       | gold, silver, commodity funds |         3 |         |            | B-AR      |          |           |
| dprem_e      | IN       | gold, silver, commodity funds |         5 |         |            | B-AR      |          |           |
| dprem_e      | IN       | all other funds               |         1 |         |            | B-AR      |          |           |
| dprem_e      | IN       | all other funds               |         3 |         |            | B-AR      |          |           |
| dprem_e      | IN       | all other funds               |         5 |         |            | B-AR      |          |           |
| dprem_e      | US       | gold, silver, commodity funds |         1 |         |            | B-AR      |          |           |
| dprem_e      | US       | gold, silver, commodity funds |         3 |         |            | B-AR      |          |           |
| dprem_e      | US       | gold, silver, commodity funds |         5 |         |            | B-AR      |          |           |
| dprem_e      | US       | all other funds               |         1 |         |            | B-AR      |          |           |
| dprem_e      | US       | all other funds               |         3 |         |            | B-AR      |          |           |
| dprem_e      | US       | all other funds               |         5 |         |            | B-AR      |          |           |
| lp_rev       | IN       | gold and silver               |         1 | B0      | B0         |           | B0       | B0        |
| lp_rev       | IN       | gold and silver               |         3 | B-RULE  | B-RULE     |           | B0       | B0        |
| lp_rev       | IN       | gold and silver               |         5 | B0      | B0         |           | B2       | B2        |
| lp_rev_full  | IN       | gold and silver               |         1 | B1      | B2         |           | B2       | B2        |
| lp_rev_full  | IN       | gold and silver               |         3 | B3      | B3         |           | B3       | B2        |
| lp_rev_full  | IN       | gold and silver               |         5 | B2      | B2         |           | B2       | B2        |
| rev          | IN       | gold, silver, commodity funds |         1 | B3      | B3         |           | B3       | B3        |
| rev          | IN       | gold, silver, commodity funds |         3 | B2      | B2         |           | B2       | B3        |
| rev          | IN       | gold, silver, commodity funds |         5 | B2      | B2         |           | B2       | B2        |
| rev          | IN       | all other funds               |         1 | B3      | B2         |           | B2       | B3        |
| rev          | IN       | all other funds               |         3 | B2      | B3         |           | B2       | B3        |
| rev          | IN       | all other funds               |         5 | B2      | B3         |           | B2       | B2        |
| rev          | US       | gold, silver, commodity funds |         1 | B3      | B3         |           | B2       | B2        |
| rev          | US       | gold, silver, commodity funds |         3 | B3      | B3         |           | B0       | B0        |
| rev          | US       | gold, silver, commodity funds |         5 | B3      | B3         |           | B3       | B3        |
| rev          | US       | all other funds               |         1 | B2      | B2         |           | B2       | B2        |
| rev          | US       | all other funds               |         3 | B3      | B3         |           | B2       | B2        |
| rev          | US       | all other funds               |         5 | B3      | B3         |           | B3       | B3        |
| rev_adj      | IN       | gold, silver, commodity funds |         1 | B2      | B2         |           | B2       | B3        |
| rev_adj      | IN       | gold, silver, commodity funds |         3 | B2      | B2         |           | B2       | B2        |
| rev_adj      | IN       | gold, silver, commodity funds |         5 | B2      | B2         |           | B2       | B2        |
| rev_adj      | US       | gold, silver, commodity funds |         1 | B3      | B3         |           | B3       | B3        |
| rev_adj      | US       | gold, silver, commodity funds |         3 | B3      | B1         |           | B1       | B1        |
| rev_adj      | US       | gold, silver, commodity funds |         5 | B3      | B3         |           | B3       | B3        |
| rev_full     | IN       | gold, silver, commodity funds |         1 | B3      | B3         |           | B3       | B3        |
| rev_full     | IN       | gold, silver, commodity funds |         3 | B2      | B2         |           | B3       | B2        |
| rev_full     | IN       | gold, silver, commodity funds |         5 | B2      | B2         |           | B3       | B2        |
| rev_full     | IN       | all other funds               |         1 | B3      | B3         |           | B3       | B3        |
| rev_full     | IN       | all other funds               |         3 | B2      | B3         |           | B2       | B2        |
| rev_full     | IN       | all other funds               |         5 | B2      | B2         |           | B2       | B2        |
| rev_full     | US       | gold, silver, commodity funds |         1 | B3      | B3         |           | B3       | B3        |
| rev_full     | US       | gold, silver, commodity funds |         3 | B3      | B3         |           | B0       | B0        |
| rev_full     | US       | gold, silver, commodity funds |         5 | B3      | B3         |           | B3       | B3        |
| rev_full     | US       | all other funds               |         1 | B3      | B3         |           | B3       | B3        |
| rev_full     | US       | all other funds               |         3 | B3      | B3         |           | B2       | B2        |
| rev_full     | US       | all other funds               |         5 | B3      | B3         |           | B2       | B2        |
| y            | IN       | all funds                     |         1 | B1      | B1         |           | B3       | B3        |
| y            | IN       | all funds                     |         3 | B1      | B3         |           | B3       | B3        |
| y            | IN       | all funds                     |         5 | B3      | B3         |           | B3       | B3        |
| y            | US       | all funds                     |         1 | B0      | B3         |           | B3       | B3        |
| y            | US       | all funds                     |         3 | B0      | B3         |           | B2       | B3        |
| y            | US       | all funds                     |         5 | B0      | B3         |           | B2       | B3        |
| y_comp       | IN       | all funds                     |         1 | B1      | B1         |           | B3       | B3        |
| y_comp       | IN       | all funds                     |         3 | B1      | B3         |           | B3       | B3        |
| y_comp       | IN       | all funds                     |         5 | B3      | B3         |           | B3       | B3        |
| y_comp       | US       | all funds                     |         1 | B0      | B3         |           | B3       | B3        |
| y_comp       | US       | all funds                     |         3 | B0      | B3         |           | B2       | B3        |
| y_comp       | US       | all funds                     |         5 | B0      | B3         |           | B2       | B3        |
