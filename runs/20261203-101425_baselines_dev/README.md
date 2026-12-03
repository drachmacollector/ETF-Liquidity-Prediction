# Run 20261203-101425_baselines_dev

- Phase: P11
- Purpose: baselines on development folds
- Started (UTC): 2026-12-03T10:14:25Z
- Ended (UTC): 2026-12-03T10:14:26Z
- Status: failed
- Git commit: 8bbc2e0218f5629f527491f8e605d7f01680c53d+dirty
- Metric keys: (none)

## Notes

_(agent notes go here)_

## Error

```
Traceback (most recent call last):
  File "D:\Code\Mirae\src\esw\cli.py", line 375, in evaluate_baselines_cmd
    res = run(settings, r.dir, settings.path("reports") / "evaluation", r.run_id)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\src\esw\evaluation\report.py", line 259, in run
    oof, info = run_oof(df, settings)
                ^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\src\esw\evaluation\report.py", line 43, in run_oof
    rep = leakage.check(tr, feats)  # raises LeakageError before any fit
          ^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\src\esw\evaluation\leakage.py", line 35, in check
    bad = rep[(rep["ap"] > AP_MAX) | rep["separates"]]
               ~~~^^^^^^
  File "D:\Code\Mirae\.venv\Lib\site-packages\pandas\core\frame.py", line 4330, in __getitem__
    indexer = self.columns.get_loc(key)
              ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\.venv\Lib\site-packages\pandas\core\indexes\range.py", line 549, in get_loc
    raise KeyError(key)
KeyError: 'ap'
```
