"""Exercise the local CLI and challenge what a caller accepts as its response."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
import subprocess
import sys
import unittest
from unittest.mock import patch

from research.route import replay
from wse.records import ROOT, canonical, digest, load
from wse.route import RouteError, evaluate


class ReplayContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.request = load(ROOT / "cases/route/advance.json")
        cls.reply = load(ROOT / "runs/route/advance.json")

    def test_documented_run_uses_the_real_cli(self):
        run = subprocess.run([sys.executable, "-B", "-m", "research.route.replay"], cwd=ROOT,
                             capture_output=True, timeout=120)
        self.assertEqual((run.returncode, run.stderr), (0, b""))
        doc = (ROOT / "docs/REPLAY-CONTRACT.md").read_text(encoding="utf-8")
        expected = doc.split("~~~text\n", 1)[1].split("~~~", 1)[0]
        self.assertEqual(run.stdout.decode("utf-8"), expected)
        for private in (b"vault-02", b"affiliate-39", b"Simulated reviewer", b"payment-v2"):
            self.assertNotIn(private, run.stdout)

    def test_same_packet_and_cutoff_can_answer_a_different_request(self):
        raw = canonical(self.reply)
        self.assertEqual(replay.receive(self.request, raw)["handoff"], "hold-proposal")
        other = dict(self.request, previous="2026-12-14")
        with self.assertRaisesRegex(replay.Stop, "request mismatch"):
            replay.receive(other, raw)
        # Editing a valid result without updating its digest also fails.
        changed = dict(self.reply, owner=["Another reviewer", "其他審查者"])
        with self.assertRaisesRegex(replay.Stop, "result digest mismatch"):
            replay.receive(self.request, canonical(changed))

    def test_recomputed_hash_cannot_override_the_contract(self):
        for fault in ("grant", "prior", "conflict", "missing", "wrong-workflow"):
            with self.subTest(fault=fault):
                changed = deepcopy(self.reply)
                native = changed["native"]
                if fault == "grant":
                    changed["permissions"]["approve"] = True
                elif fault == "prior":
                    native["comparison"]["previousAdvanceReview"]["executionAuthorized"] = True
                elif fault == "conflict":
                    native["advanceReview"]["blocking"] = []
                elif fault == "missing":
                    del native["executionAuthorized"]
                else:
                    changed["workflow"] = "sources"
                del changed["digest"]
                changed["digest"] = digest(canonical(changed))
                with self.assertRaises(replay.Stop):
                    replay.receive(self.request, canonical(changed))

    def test_faults_stop_without_printing_a_payload_or_retrying(self):
        first = dict(self.request, cutoff="2026-12-14")
        del first["previous"]
        prior = subprocess.CompletedProcess([], 0, canonical(evaluate(first)), b"")
        private = b"PRIVATE-REFERENCE"
        engine = RouteError("engine").response()
        engine["message"][0] = private.decode()
        duplicate = b'{"handoff":"PRIVATE-REFERENCE",' + canonical(self.reply)[1:]
        faults = [
            (subprocess.CompletedProcess([], 1, b"", canonical(engine)), "engine"),
            (subprocess.CompletedProcess([], 0, canonical(engine), b""), "missing decision"),
            (subprocess.CompletedProcess([], 2, b"", canonical(engine)), "unexpected exit"),
            (subprocess.CompletedProcess([], 0, canonical(self.reply), private), "unexpected output"),
            (subprocess.CompletedProcess([], 0, duplicate, b""), "invalid response"),
            (subprocess.TimeoutExpired([], 60, output=private, stderr=private), "timed out"),
        ]
        for fault, reason in faults:
            with self.subTest(reason=reason):
                out, err = StringIO(), StringIO()
                with (patch.object(replay.subprocess, "run", side_effect=[prior, fault]) as send,
                      redirect_stdout(out), redirect_stderr(err)):
                    self.assertEqual(replay.main(), 1)
                self.assertEqual(send.call_count, 2)
                self.assertEqual(out.getvalue(), "")
                self.assertIn(reason, err.getvalue())
                self.assertNotIn(private.decode(), err.getvalue())
