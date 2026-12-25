#!/usr/bin/env python3
"""Run every example in cases.json with uvx and check its exit code and key text.

Exit codes: 0 all cases match (or were skipped), 1 a case does not match,
2 bad arguments, 3 uv is not installed.
"""

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIMEOUT = 300  # seconds per case; the first run downloads packages


def command(case):
    return ["uvx", f"{case['tool']}=={case['version']}", *case["args"]]


def run(case):
    """Return (exit code, stdout, stderr); the exit code is None on a timeout."""
    try:
        result = subprocess.run(
            command(case),
            cwd=HERE,
            env={**os.environ, "PYTHONUTF8": "1"},
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            encoding="utf-8",
            errors="replace",
            timeout=TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return None, "", f"no result after {TIMEOUT} seconds"
    return result.returncode, result.stdout, result.stderr


def main(argv=None):
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))["cases"]
    parser = argparse.ArgumentParser(description="Run the twinread examples and check their results.")
    parser.add_argument("--only", metavar="TOOL", choices=[case["tool"] for case in cases],
                        help="run one tool, for example csv-twinread")
    parser.add_argument("--list", action="store_true", help="list the cases without running them")
    options = parser.parse_args(argv)
    if options.only:
        cases = [case for case in cases if case["tool"] == options.only]

    if options.list:
        for case in cases:
            print(f"{case['tool']}  exit {case['exit_code']}  {shlex.join(command(case))}")
        return 0

    if shutil.which("uvx") is None:
        print("uvx not found. Install uv first: https://docs.astral.sh/uv/", file=sys.stderr)
        return 3

    passed = failed = skipped = 0
    for case in cases:
        needed = case.get("requires")
        if needed and shutil.which(needed) is None:
            print(f"SKIP {case['tool']}: {needed} not found")
            skipped += 1
            continue

        code, stdout, stderr = run(case)
        missing = [text for text in case["contains"] if text not in stdout]
        if code == case["exit_code"] and not missing:
            print(f"PASS {case['tool']}: exit {code}, all {len(case['contains'])} key texts found")
            passed += 1
            continue

        failed += 1
        print(f"FAIL {case['tool']}: {shlex.join(command(case))}")
        print(f"  expected exit code: {case['exit_code']}")
        print(f"  actual exit code:   {'timeout' if code is None else code}")
        for text in missing:
            print(f"  expected text not found: {text}")
        print("  actual output:")
        for line in (stdout + stderr).splitlines():
            print(f"    {line}")

    print(f"{passed} passed, {failed} failed, {skipped} skipped")
    return 1 if failed else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")
    sys.exit(main())
