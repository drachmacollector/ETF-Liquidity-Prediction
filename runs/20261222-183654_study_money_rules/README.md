# Run 20261222-183654_study_money_rules

- Phase: P17
- Purpose: money-rules study, dev only
- Started (UTC): 2026-12-22T18:36:54Z
- Ended (UTC): 2026-12-22T18:37:49Z
- Status: failed
- Git commit: cfc73b5502be85cbdd9c45d67d314b69f3c9361f+dirty
- Metric keys: (none)

## Notes

_(agent notes go here)_

## Error

```
concurrent.futures.process._RemoteTraceback: 
"""
Traceback (most recent call last):
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\process.py", line 261, in _process_worker
    r = call_item.fn(*call_item.args, **call_item.kwargs)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\trading\money_rules.py", line 83, in _buyer_job
    x = buyers.waiting(w, spot, dear, hold)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\trading\buyers.py", line 72, in waiting
    return pd.concat(rows).dropna().sort_values("date", ignore_index=True)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\frame.py", line 9330, in sort_values
    k = self._get_label_or_level_values(by[0], axis=axis)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\generic.py", line 1701, in _get_label_or_level_values
    self._check_label_or_level_ambiguity(key, axis=axis)
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\generic.py", line 1661, in _check_label_or_level_ambiguity
    raise ValueError(msg)
ValueError: 'date' is both an index level and a column label, which is ambiguous.
"""

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\cli.py", line 340, in study_cmd
    mod.run(st, r.dir)
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\trading\money_rules.py", line 166, in run
    r = study(settings)
        ^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\trading\money_rules.py", line 93, in study
    out = b.result()
          ^^^^^^^^^^
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\_base.py", line 449, in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\_base.py", line 401, in __get_result
    raise self._exception
ValueError: 'date' is both an index level and a column label, which is ambiguous.
```
