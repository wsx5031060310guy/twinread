# Examples

Each folder has one small input file with made-up data, the problem it causes in practice, and how to fix it.

| Example | Input | What differs |
| --- | --- | --- |
| [csv-twinread](csv-twinread/README.md) | `02134` and `NA` in a CSV file | pandas reads `2134` and a missing value; DuckDB keeps the text |
| [env-twinread](env-twinread/README.md) | a URL with `#` in a `.env` file | Node stops at `#`; python-dotenv keeps the whole URL |
| [cron-twinread](cron-twinread/README.md) | `0 0 1 * MON` | croniter runs every Monday and every 1st; APScheduler only on a 1st that is a Monday |
| [date-twinread](date-twinread/README.md) | `03/04/2026` | dateutil and pandas read March 4; `fromisoformat` rejects it |
| [email-twinread](email-twinread/README.md) | `user@localhost` | Django accepts it; email-validator and pydantic reject it |
| [slug-twinread](slug-twinread/README.md) | `台灣 AI 工具 2026` | python-slugify and Django give different URLs |

## Run them all

You need Python 3.9 or newer and [uv](https://docs.astral.sh/uv/). The env-twinread example also needs Node.js 20.12 or newer, and is skipped when `node` is not found. The first run downloads the tools.

```bash
python3 examples/verify.py
python3 examples/verify.py --only csv-twinread
python3 examples/verify.py --list
```

`verify.py` runs each case in [`cases.json`](cases.json) with a pinned tool version, then checks the exit code and a few texts that must appear in the output. It does not compare the whole output, because details change when the compared libraries are upgraded.

| Exit code | Meaning |
| --- | --- |
| 0 | Every case matched. Skipped cases are listed. |
| 1 | At least one case did not match. The expected and actual results are printed. |
| 2 | Bad arguments. |
| 3 | uv is not installed. |

All six examples expect the tool itself to exit with 1, because each one shows a difference.

To check `verify.py` without a network connection, run `python3 -m unittest discover -s examples`.

To run a check like this on your own files, see [Run twinread in CI](../docs/ci.md).
