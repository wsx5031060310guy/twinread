# date: `03/04/2026`

[`dates.txt`](dates.txt) has one slash date. From this folder:

```bash
uvx date-twinread==0.2.2 --libs fromisoformat,dateutil,pandas --file dates.txt
```

**What differs:** dateutil and pandas read March 4, 2026. Python's `fromisoformat` rejects the string.

**What goes wrong:** one service returns an error for a date that another one accepts. The accepted value may also be wrong: someone who writes the day first meant April 3, and nothing warns about it. Two parsers agreeing does not make the date right.

**Fix:** send dates as `YYYY-MM-DD`; all three parsers read `2026-04-03` the same way. When you must read slash dates, state the format:

```python
datetime.strptime("03/04/2026", "%d/%m/%Y")  # April 3, 2026
```
