# Run twinread in CI

The script below checks CSV and `.env` files. The [GitHub Actions](#github-actions), [GitLab CI](#gitlab-ci) and [pre-commit](#pre-commit) setups all call it, so the versions are pinned in one place.

- [Shell script](#shell-script)
- [Exit codes](#exit-codes)
- [Too many differences in old files](#too-many-differences-in-old-files)

## Shell script

You need [uv](https://docs.astral.sh/uv/), and Node.js 20.12 or newer for `.env` files. Save this as `scripts/twinread.sh`:

```bash
#!/usr/bin/env bash
# Check CSV and .env files, given as arguments or as a NUL-separated list on stdin.

csv_tool=(uvx --with pandas==3.1.2 --with duckdb==2.0.1 csv-twinread==0.2.1)
env_tool=(uvx --with python-dotenv==1.2.4 env-twinread==0.2.1 --libs python-dotenv,node)

files=("$@")
if [ "$#" -eq 0 ]; then
  while IFS= read -r -d '' file; do files+=("$file"); done
fi

# uvx also exits 1 when it cannot install a tool, so rule that out first.
"${csv_tool[@]}" --version && "${env_tool[@]}" --version || exit 3

# Check every file, then exit with the highest code seen.
worst=0
for file in "${files[@]}"; do
  case "$file" in
    *.csv) "${csv_tool[@]}" "$file" ;;
    *) "${env_tool[@]}" "$file" ;;
  esac
  code=$?
  [ "$code" -eq 0 ] || echo "twinread: $file: exit code $code"
  [ "$code" -le "$worst" ] || worst=$code
done
echo "twinread: ${#files[@]} files checked, highest exit code $worst"
exit "$worst"
```

csv-twinread and env-twinread take one file per run, so the script loops over the files. Run it on some files, or on every tracked one:

```bash
bash scripts/twinread.sh data/stores.csv config/service.env
git ls-files -z -- '*.csv' '*.env' '*.env.*' | bash scripts/twinread.sh
```

**Change the versions to match your project.** `csv-twinread==0.2.1` pins only the tool. The `--with` options of `uvx` pin the libraries it compares, and those decide the result. In `--libs`, name the parsers your project uses.

The other four tools read a whole list with `--file`, so they need no loop:

```bash
uvx cron-twinread==0.3.1 --libs croniter,apscheduler --from 2026-01-01T00:00:00Z --file schedules.txt
uvx date-twinread==0.2.2 --libs fromisoformat,dateutil,pandas --file dates.txt
uvx email-twinread==0.2.1 --libs email-validator,pydantic,django --file emails.txt
uvx slug-twinread==0.1.2 --libs python-slugify,django --file titles.txt
```

Pin the compared libraries here too, for example `uvx --with croniter==8.0.1 --with apscheduler==3.11.4 cron-twinread==0.3.1`.

Keep `--from` for cron-twinread. Without it the comparison starts from the current time, and the result can change from day to day.

**Private data in logs:** env-twinread prints key names but no values, unless you add `--show-values`; do not use that option in CI. The other five tools print the text they read, such as a CSV cell or an email address.

## GitHub Actions

Save this as `.github/workflows/twinread.yml`:

```yaml
name: twinread
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
jobs:
  twinread:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 24
      - uses: astral-sh/setup-uv@v10.4.2
        with:
          version: 0.13.13
      - name: Check CSV and .env files
        shell: bash
        run: git ls-files -z -- '*.csv' '*.env' '*.env.*' | bash scripts/twinread.sh
```

## GitLab CI

Add this job to `.gitlab-ci.yml`:

```yaml
twinread:
  image: ghcr.io/astral-sh/uv:0.13.13-python3.13-trixie
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
  before_script:
    - apt-get update
    - apt-get install -y --no-install-recommends nodejs
  script:
    - set -o pipefail
    - git ls-files -z -- '*.csv' '*.env' '*.env.*' | bash scripts/twinread.sh
```

## pre-commit

Add this local hook to `.pre-commit-config.yaml`. uv and Node.js must be installed on each developer's machine.

```yaml
repos:
  - repo: local
    hooks:
      - id: twinread
        name: twinread
        entry: bash scripts/twinread.sh
        language: system
        files: '(\.csv|\.env(\.[^/]+)?)$'
        require_serial: true
```

pre-commit passes only the staged files that match `files`. It exits with 1 for any failure; the last line of the script's output shows the real code.

## Exit codes

| Code | Meaning | What to do |
| --- | --- | --- |
| 0 | The readers that ran agree. | Pass. Check the `skipped:` line once, because a reader that is not installed is not compared. |
| 1 | The readers disagree. env-twinread also returns 1 when one parser cannot read the file, and slug-twinread for an empty slug or a collision. | Fail. Fix the input, or set the types in your own code and [exclude the file](#too-many-differences-in-old-files). |
| 2 | Nothing was compared: fewer than two readers were available. For csv-twinread, one engine could not read the file, or the row or column counts differ. | Fail, and do not treat it as a pass. Install the missing reader, or repair the CSV file. |
| 3 | A usage or setup error, such as a missing file, a wrong option or a failed `--install-js`. The script above also returns 3 when `uvx` cannot install a tool. | Fail. Fix the job, not the data. |

csv-twinread can also return 4 when it cannot write its report. Treat it like 3.

To report differences without blocking a merge, let only code 1 through. In GitLab CI, add this to the job:

```yaml
allow_failure:
  exit_codes: 1
```

In a shell step, such as `run` in GitHub Actions:

```bash
code=0
git ls-files -z -- '*.csv' '*.env' '*.env.*' | bash scripts/twinread.sh || code=$?
[ "$code" -le 1 ] || exit "$code"
```

## Too many differences in old files

Start by checking only the files that a branch adds. Fix the old files later, then go back to the full list.

In GitHub Actions, get the full history in the checkout step and replace the last step. On a push to `main` there is no base branch, so this step runs on pull requests only:

```yaml
steps:
  - uses: actions/checkout@v7
    with:
      fetch-depth: 0
  # Keep the setup-node and setup-uv steps here.
  - name: Check new CSV and .env files
    if: github.event_name == 'pull_request'
    shell: bash
    env:
      BASE: origin/${{ github.base_ref }}
    run: |
      git diff -z --name-only --diff-filter=A "$BASE"...HEAD -- '*.csv' '*.env' '*.env.*' |
        bash scripts/twinread.sh
```

In GitLab CI, change these keys of the job, so that it runs in merge requests only:

```yaml
twinread:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
  variables:
    GIT_DEPTH: 0
  script:
    - set -o pipefail
    - git diff -z --name-only --diff-filter=A "$CI_MERGE_REQUEST_DIFF_BASE_SHA" HEAD -- '*.csv' '*.env' '*.env.*' | bash scripts/twinread.sh
```

Keep `pipefail` (`shell: bash` turns it on in GitHub Actions). Without it, a failed `git diff` looks like an empty list and the job passes.

`--diff-filter=A` selects added files only, so a new problem in an old file is not found. Use `--diff-filter=AM` to include changed files too.

pre-commit already skips files that are not staged. To skip old files that are edited, list them in the hook:

```yaml
exclude: '^data/(stores|regions)\.csv$'
```

csv-twinread compares default reads, so it keeps reporting a file after you set the types in your code. Exclude such a file from the full list by name:

```bash
git ls-files -z -- '*.csv' '*.env' '*.env.*' ':!data/stores.csv' | bash scripts/twinread.sh
```
