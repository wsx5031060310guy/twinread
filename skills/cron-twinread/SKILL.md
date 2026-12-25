---
name: cron-twinread
description: Compare how six Python and Node scheduler libraries (croniter, APScheduler, Celery, cron-parser, croner, node cron) read the same cron expression. Use before moving a schedule from one library to another or sharing it between them.
---

# Cron Twinread

Use this when a schedule is written for one library but will run in another, such as moving from Airflow to Celery beat or APScheduler to BullMQ. Check expressions that restrict both day of month and day of week, use numeric weekdays, use `L`, `W`, `#`, `?`, or `@` aliases, or run near 01:00–03:00 in a time zone with daylight saving transitions.

```bash
uvx cron-twinread '<expr>' --tz <IANA time zone>
```

To compare Node libraries, first run `uvx cron-twinread --install-js`, or run from a project directory where those packages are installed. Use `--from` for a reproducible starting time, `--count` for 1–20 results, `--libs` to select libraries (names: `croniter`, `apscheduler`, `celery`, `cron-parser`, `croner`, `cron`), `--file` to read one expression per line (`--file -` for stdin), and `--json` for structured output.

## Supported input and limits

- **Readers compared:** `croniter`, `apscheduler`, `celery`, `cron-parser`, `croner`, `cron`
- **Input:** One or more cron expressions, as arguments or one per line with `--file`.
- **Limits:** At most 20 runs per library (`--count`). Only cron-parser 5.x is supported; 4.x is skipped. Kubernetes CronJob, GitHub Actions `schedule`, systemd timers and Vixie cron are not compared.

## Reading the result

The report groups identical UTC run sequences. `SAME` means all available libraries agree, including unanimous rejection. `DIFF` lists groups in size and library order, with differences and a first differing run when runs can be compared. Check `skipped` in the text report before interpreting a result. In JSON, check `libraries[].status` for skipped libraries and `expressions[].groups[].first_diff` for the first differing run (`null` for group `A` and for rejection-only groups). Exit code 0 means agreement, 1 means disagreement, 2 means fewer than two available libraries (the text report says `INCONCLUSIVE` and the JSON `expressions` list is empty), and 3 means invalid input or JavaScript install failure.

Use the behavior of the library that actually executes the schedule as the authority. For portable expressions, prefer weekday names such as `MON-FRI`, avoid restricting day of month and weekday together, avoid weekday `7`, and avoid the daylight saving transition hour. Do not rewrite a schedule just to force all six libraries to agree.
