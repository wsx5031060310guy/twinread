# twinread

Two libraries can read the same input, get different values, and neither raises an error. Each twinread tool reads one input with several popular readers on their default settings, and shows where they disagree next to the original text.

| Tool | Reads one... with | A real case it catches |
| --- | --- | --- |
| [csv-twinread](https://github.com/wsx5031060310guy/csv-twinread) | CSV file: pandas, DuckDB | pandas reads the text `NA` as missing, so 39,935 airports in the public airport-codes dataset lose their continent (North America). |
| [env-twinread](https://github.com/wsx5031060310guy/env-twinread) | `.env` file: python-dotenv, Node `--env-file`, npm `dotenv`, docker compose, kubectl | Node and `dotenv` stop a `DATABASE_URL` value at `#`; the other three keep the full value. |
| [cron-twinread](https://github.com/wsx5031060310guy/cron-twinread) | cron expression: croniter, APScheduler, Celery, cron-parser, croner, node `cron` | `0 0 1 * MON` runs on the 1st or any Monday in four libraries, but only on a 1st that is a Monday in APScheduler and Celery. |
| [date-twinread](https://github.com/wsx5031060310guy/date-twinread) | date string: Python `fromisoformat`, dateutil, pandas; JavaScript `Date`, dayjs, luxon, date-fns | `2026-03-08` is UTC midnight in `Date`, which is the evening before in New York; the others read local midnight or no time zone. |
| [email-twinread](https://github.com/wsx5031060310guy/email-twinread) | email address: email-validator, pydantic `EmailStr`, Django; validator.js, zod, yup, joi; the HTML `type=email` rule | `a..b@example.com` passes yup and the browser's `type=email` check, but email-validator, pydantic, Django, validator.js, zod and joi reject it: the form accepts it and the server refuses it. |
| [slug-twinread](https://github.com/wsx5031060310guy/slug-twinread) | title: python-slugify, Django, npm `slugify`, `@sindresorhus/slugify`; the heading-anchor generators of MkDocs (Python-Markdown, pymdownx), GitHub, Docusaurus, markdown-it-anchor and VitePress | `台灣 AI 工具 2026` becomes `tai-wan-ai-gong-ju-2026` in python-slugify but `ai-2026` in Django and both npm libraries; `日本語のタイトル` becomes an empty slug in those three. |

Each tool is on PyPI. Run one without installing it:

```bash
uvx csv-twinread data.csv
uvx env-twinread .env
uvx cron-twinread '0 0 1 * MON'
uvx date-twinread 2026-03-08
uvx email-twinread 'a..b@example.com'
uvx slug-twinread '台灣 AI 工具 2026'
```

[`examples/`](examples/) has a small input file for each tool, with the problem it causes and the fix. `python3 examples/verify.py` runs all six and checks the results.

[Run twinread in CI](docs/ci.md) has pinned setups for GitHub Actions, GitLab CI, pre-commit and a plain shell script.

Exit code 1 means the readers disagree, so the tools work as CI checks; `--json` gives a machine-readable report. Three details: csv-twinread does not count type-only differences, env-twinread also exits 1 when a parser fails on the file but at least two others read it, and slug-twinread also exits 1 for an empty slug or a collision, even if every library agrees. See each tool's README for the other exit codes, options and limits.

## Supported input and limits

Except for csv-twinread, which always compares both engines, the reader names are the ones `--libs` accepts.

| Tool | Readers compared | Input | Limits |
| --- | --- | --- | --- |
| csv-twinread | `pandas`, `duckdb` | One CSV file per run: UTF-8, comma-separated, with a header row. | Default reads only, not your own `read_csv` arguments. Other delimiters or uneven rows may only be reported as a structure problem. Both engines are required, and each loads the whole file into memory. |
| env-twinread | `python-dotenv`, `node`, `dotenv`, `compose`, `kubectl` | One `.env` file per run. | Parsers that are not installed are skipped; npm `dotenv` can be added with `--install-js`. `docker run --env-file` and the shell's `source .env` are not run. |
| cron-twinread | `croniter`, `apscheduler`, `celery`, `cron-parser`, `croner`, `cron` | One or more cron expressions, as arguments or one per line with `--file`. | At most 20 runs per library (`--count`). Only cron-parser 5.x is supported; 4.x is skipped. Kubernetes CronJob, GitHub Actions `schedule`, systemd timers and Vixie cron are not compared. |
| date-twinread | `fromisoformat`, `dateutil`, `pandas`, `Date`, `dayjs`, `luxon`, `date-fns` | One or more date strings, as arguments or one per line with `--file`. | Default parsing only, no format strings. A time without a date in HH:MM form, such as `10:30`, is a usage error (exit code 3). |
| email-twinread | `email-validator`, `pydantic`, `django`, `validator`, `zod`, `yup`, `joi`, `html5` | One or more email addresses, as arguments or one per line with `--file`. | Syntax only: no DNS, MX or SMTP checks. Default settings only. `html5` is the rule from the HTML standard, not a real browser. A CSV column must be extracted first. |
| slug-twinread | URL slugs: `python-slugify`, `django`, `django-unicode`, `slugify`, `slugify-strict`, `@sindresorhus/slugify`. Heading anchors: `python-markdown`, `python-markdown-unicode`, `pymdownx`, `pymdownx-lower`, `github-slugger`, `markdown-it-anchor`, `mdit-vue` | One or more titles, as arguments or one per line with `--file`, or the ATX headings of one Markdown file with `--markdown`. | URL slugs and heading anchors cannot be mixed in one run. Default settings and the listed variants only. Setext headings, HTML headings and custom ids (`{#id}`) are not supported. GitHub, Docusaurus and VitePress anchors are approximations, not full builds. |

## Agent skills

Each tool ships an agent skill: it tells a coding agent when to run the check (before switching CSV readers, sharing a `.env` between services, moving a schedule, passing dates between Python and JavaScript, validating email addresses on both the frontend and the backend, or moving pages and docs to a new slug or anchor function) and how to read the result. This repo collects all six.

In Claude Code:

```text
/plugin marketplace add wsx5031060310guy/twinread
/plugin install twinread@twinread
```

For other agents, copy a folder from [`skills/`](skills) into the skills directory your agent reads.

The skills run the tools with `uvx` (for csv-twinread and env-twinread, only when the command is not installed), so they need [uv](https://docs.astral.sh/uv/). Readers that are not on your machine are skipped and named in the report: env-twinread uses Node.js, npm `dotenv`, docker compose and kubectl when present, and cron-twinread, date-twinread, email-twinread and slug-twinread need Node.js and the JavaScript libraries themselves (`--install-js` installs them). csv-twinread skips nothing: it needs both pandas and DuckDB, which are installed with it.

The files in `skills/` are based on `skills/<tool>/SKILL.md` in each tool's repo; the wording can differ between the two.

## License

MIT
