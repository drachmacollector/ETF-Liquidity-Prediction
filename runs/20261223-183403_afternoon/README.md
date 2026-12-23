# Run 20261223-183403_afternoon

- Phase: P23
- Purpose: evaluate
- Started (UTC): 2026-12-23T18:34:03Z
- Ended (UTC): 2026-12-23T18:34:23Z
- Status: failed
- Git commit: 556f5d477d1747046e76b28a7d07d5cb61e78a7e+dirty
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
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\process.py", line 210, in _process_chunk
    return [fn(*args) for args in chunk]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\process.py", line 210, in <listcomp>
    return [fn(*args) for args in chunk]
            ^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\afternoon\run.py", line 55, in part
    o = S.first_look(m, price, buy, *span, drift_guard="nothing" not in what)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: first_look() got an unexpected keyword argument 'drift_guard'
"""

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\afternoon\run.py", line 92, in main
    o = pd.concat(pool.map(part, *zip(*PARTS, strict=True)), ignore_index=True)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\reshape\concat.py", line 426, in concat
    objs, keys, ndims = _clean_keys_and_objs(objs, keys)
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\reshape\concat.py", line 839, in _clean_keys_and_objs
    objs = list(objs)
           ^^^^^^^^^^
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\process.py", line 620, in _chain_from_iterable_of_lists
    for element in iterable:
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\_base.py", line 619, in result_iterator
    yield _result_or_cancel(fs.pop())
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\_base.py", line 317, in _result_or_cancel
    return fut.result(timeout)
           ^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\_base.py", line 449, in result
    return self.__get_result()
           ^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Nakul\AppData\Local\Programs\Python\Python311\Lib\concurrent\futures\_base.py", line 401, in __get_result
    raise self._exception
TypeError: first_look() got an unexpected keyword argument 'drift_guard'
```
