"""The frozen routing policy, real binary boundary and failure handling."""

from hashlib import file_digest
import subprocess
import unittest
from unittest.mock import patch

from wse import treasury_guard as guard
from wse.service import EngineUnavailable


class TreasuryGuard(unittest.TestCase):
    def test_all_eight_handoffs_through_lean(self):
        # Historical review takes precedence. A current restriction survives
        # unresolved questions. Only a complete current review goes to a person.
        cases = (
            (False, False, False, "human-review"),
            (False, False, True, "seek-evidence"),
            (False, True, False, "hold-proposal"),
            (False, True, True, "hold-proposal"),
            (True, False, False, "reassess"),
            (True, False, True, "reassess"),
            (True, True, False, "reassess"),
            (True, True, True, "reassess"),
        )
        for h, b, i, expected in cases:
            with self.subTest(flags=(h, b, i)):
                self.assertEqual(guard.decide(h, b, i), expected)

    def test_receipt_identifies_the_actual_executable_and_frozen_targets(self):
        with guard.BIN.open("rb") as binary:
            expected = file_digest(binary, "sha256").hexdigest()
        self.assertEqual(guard.provenance(), {
            "ruleSemantics": "treasury-handoff/1",
            "targetLockSha256": "43dcc1fcf830aa76255297e0d39f408757b8406007e6d75b36caa71bd7cee1b8",
            "binarySha256": expected,
        })

    def test_no_coercion_or_disclosure(self):
        with patch.object(subprocess, "run") as run:
            for position in range(3):
                for invalid in (None, 0, 1, "true", "private", [], {}):
                    flags = [False] * 3
                    flags[position] = invalid
                    with self.assertRaisesRegex(ValueError, "^Treasury routing requires three booleans[.]$"):
                        guard.decide(*flags)
            run.assert_not_called()

    def test_executable_rejects_wrong_arity_and_malformed_flags_without_echo(self):
        for flags in ([], ["false"] * 2, ["false"] * 4, ["private", "false", "false"],
                      ["false", "0", "true"], ["true", "true", "False"]):
            with self.subTest(flags=flags):
                result = subprocess.run([guard.BIN, *flags], capture_output=True, timeout=5)
                self.assertEqual((result.returncode, result.stdout, result.stderr),
                                 (2, b"", b"error: expected three boolean flags\n"))

    def test_no_fallback_on_failure_or_ambiguous_response(self):
        for error in (OSError("private"), subprocess.TimeoutExpired("private", 1)):
            with patch.object(subprocess, "run", side_effect=error):
                with self.assertRaisesRegex(EngineUnavailable, "^Cannot run the Lean treasury guard[.]$"):
                    guard.decide(False, False, False)
        for status, out, err in (
            (1, b"human-review\n", b""), (0, b"human-review\n", b"private"),
            (0, b"approved\n", b""), (0, b"", b""), (0, b"\xff", b""),
            (0, b"hold-proposal\nhuman-review\n", b""),
        ):
            result = subprocess.CompletedProcess([], status, out, err)
            with patch.object(subprocess, "run", return_value=result):
                with self.assertRaisesRegex(EngineUnavailable, "^Invalid Lean treasury guard response[.]$"):
                    guard.decide(False, False, False)
