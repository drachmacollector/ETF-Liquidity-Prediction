"""D-061: chance to confirm the gold rule with part of the held-out months. The noise is set so that 34 months give the chance
stated in Part A for a true gain of 2% a year, then scaled to fewer months (Student's t, blocks of three months)."""

from scipy.optimize import brentq
from scipy.stats import nct, t


def chance(true: float, se: float, months: float) -> float:
    df = max(2, round(months / 3) - 1)
    return 1 - nct.cdf(t.ppf(0.975, df), df, true / se)


for name, stated in (("H-FUND", 0.70), ("H-CARRY", 0.57)):
    se = brentq(lambda s, p=stated: chance(2, s, 34) - p, 0.2, 5)
    for part, months in (("all", 34), ("Jan 2024 to Jun 2025", 18), ("Jul 2025 to Nov 2026", 16.5)):
        s = se * (34 / months) ** 0.5
        print(
            f"{name}, {part}: true 2% a year {chance(2, s, months):.0%}, true 1% {chance(1, s, months):.0%}"
        )
