"""Offline tests for verify.py: every tool run is replaced with a made-up result."""

import contextlib
import io
import json
import subprocess
import unittest
from unittest import mock

import verify

CASES = {
    case["tool"]: case
    for case in json.loads((verify.HERE / "cases.json").read_text(encoding="utf-8"))["cases"]
}


class VerifyTest(unittest.TestCase):
    def verify(self, *argv, absent=(), change=None):
        """Run main() with fake tools that match cases.json, except for `change`."""
        self.commands = []

        def fake_run(command, **kwargs):
            self.commands.append(command)
            tool = command[1].split("==")[0]
            case = CASES[tool]
            code, stdout = case["exit_code"], "\n".join(case["contains"])
            if change and change[0] == tool:
                code, stdout = change[1](code, stdout)
            return subprocess.CompletedProcess(command, code, stdout, "")

        def fake_which(name):
            return None if name in absent else f"/bin/{name}"

        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(verify.subprocess, "run", fake_run), \
                mock.patch.object(verify.shutil, "which", fake_which), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = verify.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_all_cases_match(self):
        code, out, _ = self.verify()
        self.assertEqual(code, 0)
        self.assertIn("6 passed, 0 failed, 0 skipped", out)
        self.assertEqual(
            [command[:2] for command in self.commands],
            [["uvx", f"{case['tool']}=={case['version']}"] for case in CASES.values()],
        )

    def test_wrong_exit_code(self):
        code, out, _ = self.verify(change=("cron-twinread", lambda code, text: (0, text)))
        self.assertEqual(code, 1)
        self.assertIn("FAIL cron-twinread", out)
        self.assertIn("expected exit code: 1", out)
        self.assertIn("actual exit code:   0", out)
        self.assertIn("5 passed, 1 failed, 0 skipped", out)

    def test_missing_text(self):
        # uvx also exits 1 when it cannot install a package, so the text check matters.
        code, out, _ = self.verify(change=("slug-twinread", lambda code, text: (code, "made-up output")))
        self.assertEqual(code, 1)
        self.assertIn("FAIL slug-twinread", out)
        self.assertIn("expected text not found: ai-2026  <- django", out)
        self.assertIn("made-up output", out)

    def test_timeout(self):
        def time_out(code, text):
            raise subprocess.TimeoutExpired("uvx", verify.TIMEOUT)

        code, out, _ = self.verify(change=("csv-twinread", time_out))
        self.assertEqual(code, 1)
        self.assertIn("actual exit code:   timeout", out)

    def test_no_uv(self):
        code, _, err = self.verify(absent=["uvx"])
        self.assertEqual(code, 3)
        self.assertIn("uvx not found", err)
        self.assertEqual(self.commands, [])

    def test_no_node(self):
        code, out, _ = self.verify(absent=["node"])
        self.assertEqual(code, 0)
        self.assertIn("SKIP env-twinread: node not found", out)
        self.assertIn("5 passed, 0 failed, 1 skipped", out)

    def test_only(self):
        code, out, _ = self.verify("--only", "date-twinread")
        self.assertEqual(code, 0)
        self.assertEqual(len(self.commands), 1)
        self.assertIn("1 passed, 0 failed, 0 skipped", out)

    def test_list_runs_nothing(self):
        code, out, _ = self.verify("--list", absent=["uvx"])
        self.assertEqual(code, 0)
        self.assertEqual(self.commands, [])
        self.assertEqual(len(out.splitlines()), 6)


if __name__ == "__main__":
    unittest.main()
