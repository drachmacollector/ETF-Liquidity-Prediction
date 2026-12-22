# Run 20261222-191932_models_dev

- Phase: P17
- Purpose: forecast models on development folds
- Started (UTC): 2026-12-22T19:19:32Z
- Ended (UTC): 2026-12-22T19:27:46Z
- Status: failed
- Git commit: 7d96c005b5f2580f960bb83d8a8f6a0e8637a333+dirty
- Metric keys: (none)

## Notes

_(agent notes go here)_

## Error

```
Traceback (most recent call last):
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\cli.py", line 685, in models_dev_cmd
    out = write_report(settings, r.dir, settings.path("reports") / "models", r.run_id)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\models\report.py", line 179, in write_report
    {_example(T["examples"])}
     ^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\models\report.py", line 94, in _example
    t = pd.DataFrame({"signal": x["signal"].map(meaning), "value": x["value"].map("{:.3g}".format), "group": x["bin"],
                                ^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\series.py", line 5187, in map
    new_values = self._map_values(func, na_action=na_action)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\base.py", line 1076, in _map_values
    return arr.map(mapper, na_action=na_action)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\arrays\base.py", line 3006, in map
    result = map_array(self, mapper, na_action=na_action)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\algorithms.py", line 2007, in map_array
    return lib.map_infer(values, mapper)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "pandas/_libs/lib.pyx", line 3390, in pandas._libs.lib.map_infer
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\models\report.py", line 25, in meaning
    return f"{REGISTRY[full].description} (in the direction of the gap)" if full else signal
              ~~~~~~~~^^^^^^
KeyError: 'f6_lp_z'
```
