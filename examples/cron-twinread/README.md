# cron: day of month and weekday together

[`schedules.txt`](schedules.txt) has `0 0 1 * MON`. From this folder:

```bash
uvx cron-twinread==0.3.1 --libs croniter,apscheduler --from 2026-01-01T00:00:00Z --file schedules.txt
```

`--from` fixes the start time. Without it the listed runs change with the current date.

**What differs:** croniter runs on every 1st and every Monday. APScheduler runs only when the 1st is a Monday.

**What goes wrong:** after moving this job from croniter to APScheduler, it runs a few times a year instead of about five times a month. In the other direction, a job such as monthly billing runs every week.

**Fix:** do not restrict both fields in one expression. Both libraries read each of these the same way:

- For "the 1st or any Monday", use two schedules: `0 0 1 * *` and `0 0 * * MON`. The job is started twice when the 1st is a Monday.
- For "a 1st that is a Monday", use `0 0 1 * *` and check the weekday at the start of the job.
