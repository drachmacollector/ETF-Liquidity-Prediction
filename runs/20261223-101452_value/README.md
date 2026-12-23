# Run 20261223-101452_value

- Phase: P20
- Purpose: business value
- Started (UTC): 2026-12-23T10:14:52Z
- Ended (UTC): 2026-12-23T10:15:18Z
- Status: failed
- Git commit: 9e48c3cfaf15fb2f7d8073165bb07079d2b85446+dirty
- Metric keys: (none)

## Notes

_(agent notes go here)_

## Error

```
Traceback (most recent call last):
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\cli.py", line 908, in value_build_cmd
    out = report.write(t, settings, r.dir, r.run_id)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\value\report.py", line 422, in write
    for name, text in (("value_one_page.md", one_page(t)), ("value_annex.md", annex(t, run_id))):
                                             ^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\value\report.py", line 183, in one_page
    | **What is it worth?** | Buyers paid **Rs {_n(f["overpaid"], -1)} crore too much** on dear days, sellers gave away Rs {_n(f["given"], -1)} crore on cheap days. {100 * f["known"] / f["overpaid"]:.0f}% of the overpayment fell on days when the fund was already 1% dear the evening before. |
                                                ^^^^^^^^^^^^^^^^^^^^^
  File "D:\Code\Mirae\ETF Arbitrage-Stress Prediction\src\esw\value\report.py", line 18, in _n
    return f"{x:,.{d}f}"
           ^^^^^^^^^^^^^
ValueError: Format specifier missing precision
```
