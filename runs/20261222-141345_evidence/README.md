# Run 20261222-141345_evidence

- Phase: P15
- Purpose: feature evidence
- Started (UTC): 2026-12-22T14:13:45Z
- Ended (UTC): 2026-12-22T14:13:48Z
- Status: failed
- Git commit: 7b4dd5cd7fb43203b2a4d718693c800e3387cc26+dirty
- Metric keys: (none)

## Notes

_(agent notes go here)_

## Error

```
Traceback (most recent call last):
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\cli.py", line 560, in report_evidence_cmd
    res = evidence_report(settings)
          ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\evaluation\evidence.py", line 168, in evidence_report
    res[f"closes: {name}"] = evidence(signed(d), feats, "rev_h5", seed)
                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\evaluation\evidence.py", line 105, in evidence
    return out.reindex(out["corr"].abs().sort_values(ascending=False).index).reset_index(drop=True)
                       ~~~^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\frame.py", line 4330, in __getitem__
    indexer = self.columns.get_loc(key)
              ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\.venv\Lib\site-packages\pandas\core\indexes\range.py", line 549, in get_loc
    raise KeyError(key)
KeyError: 'corr'
```
