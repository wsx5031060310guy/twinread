# twinread

Two libraries can read the same input, get different values, and neither raises an error. Each twinread tool reads one input with several popular readers on their default settings, and shows where they disagree next to the original text.

| Tool | Reads one... with | A real case it catches |
| --- | --- | --- |
| [csv-twinread](https://github.com/wsx5031060310guy/csv-twinread) | CSV file: pandas, DuckDB | pandas reads the text `NA` as missing, so 39,935 airports in the public airport-codes dataset lose their continent (North America). |
| [env-twinread](https://github.com/wsx5031060310guy/env-twinread) | `.env` file: python-dotenv, Node `--env-file`, npm `dotenv`, docker compose, kubectl | Node and `dotenv` stop a `DATABASE_URL` value at `#`; the other three keep the full value. |
| [cron-twinread](https://github.com/wsx5031060310guy/cron-twinread) | cron expression: croniter, APScheduler, Celery, cron-parser, croner, node `cron` | `0 0 1 * MON` runs on the 1st or any Monday in four libraries, but only on a 1st that is a Monday in APScheduler and Celery. |
| [date-twinread](https://github.com/wsx5031060310guy/date-twinread) | date string: Python `fromisoformat`, dateutil, pandas; JavaScript `Date`, dayjs, luxon, date-fns | `2026-03-08` is UTC midnight in `Date`, which is the evening before in New York; the others read local midnight or no time zone. |
| [email-twinread](https://github.com/wsx5031060310guy/email-twinread) | email address: email-validator, pydantic `EmailStr`, Django; validator.js, zod, yup, joi; the HTML `type=email` rule | `a..b@example.com` passes yup and the browser's `type=email` check, but email-validator, pydantic, Django, validator.js, zod and joi reject it: the form accepts it and the server refuses it. |
| [slug-twinread](https://github.com/wsx5031060310guy/slug-twinread) | title: python-slugify, Django, npm `slugify`, `@sindresorhus/slugify`; the heading-anchor generators of MkDocs, GitHub, Docusaurus and VitePress | `台灣 AI 工具 2026` becomes `tai-wan-ai-gong-ju-2026` in python-slugify but `ai-2026` in Django and both npm libraries; `日本語のタイトル` becomes an empty slug in those three. |

Each tool is on PyPI. Run one without installing it:

```bash
uvx csv-twinread data.csv
uvx env-twinread .env
uvx cron-twinread '0 0 1 * MON'
uvx date-twinread 2026-03-08
uvx email-twinread 'a..b@example.com'
uvx slug-twinread '台灣 AI 工具 2026'
```

Exit code 1 means the readers disagree, so the tools work as CI checks; `--json` gives a machine-readable report. See each tool's README for the other exit codes, options and limits.

## Agent skills

Each tool ships an agent skill: it tells a coding agent when to run the check (before switching CSV readers, sharing a `.env` between services, moving a schedule, passing dates between Python and JavaScript, validating email addresses on both the frontend and the backend, or moving pages and docs to a new slug or anchor function) and how to read the result. This repo collects all six.

In Claude Code:

```text
/plugin marketplace add wsx5031060310guy/twinread
/plugin install twinread@twinread
```

For other agents, copy a folder from [`skills/`](skills) into the skills directory your agent reads.

The skills run the tools with `uvx` when they are not installed, so they need [uv](https://docs.astral.sh/uv/). Readers that are not on your machine are skipped and named in the report: env-twinread uses Node.js, docker compose and kubectl when present, and cron-twinread, date-twinread, email-twinread and slug-twinread need Node.js for the JavaScript libraries.

The files in `skills/` are copies of `skills/<tool>/SKILL.md` from each tool's repo.

## License

MIT
