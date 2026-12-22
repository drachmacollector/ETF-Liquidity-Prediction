# Run 20261222-131038_study_hedged_silver

- Phase: P13
- Purpose: exploratory hedged study, silver, dev only
- Started (UTC): 2026-12-22T13:10:38Z
- Ended (UTC): 2026-12-22T13:10:40Z
- Status: failed
- Git commit: eaa0aed5beb0587a802f13c1e866cb9761cf9866+dirty
- Metric keys: (none)

## Notes

_(agent notes go here)_

## Error

```
Traceback (most recent call last):
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\cli.py", line 329, in study_cmd
    o, s = mod.study(f"IN_{metal.upper()}", floor_inr=floor_lakh * 1e5, settings=settings, **extra)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\trading\hedged.py", line 99, in study
    o = outcomes(group, symbol, settings, CostModel.from_settings(sched, settings), floor_inr=floor_inr)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\trading\hedged.py", line 43, in outcomes
    fut = _future(symbol, settings, end)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\trading\hedged.py", line 32, in _future
    return held_contract_index(near, fut.pivot(index="date", columns="contract_id", values="settle"))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\trading\trades.py", line 133, in held_contract_index
    raise ValueError(
ValueError: MCX:SILVER:2014-03-05: no usable price on a roll day (2014-01-01 or next roll)
```
