from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from research.replay.trial.run import HERE, _write, freeze, reveal
from wse.records import canonical, digest, load


class BlindedComparison(unittest.TestCase):
    def setUp(self):
        self.plan = load(HERE / "plan.json")
        self.after = load(HERE / "outcome.json")
        self.original = freeze(self.plan)
        self.mark = digest(canonical(self.original))

    def test_synthetic_packet_integrity_and_bounds(self):
        self.assertEqual(digest((HERE / "initial.txt").read_bytes()), self.plan["packet"]["sha256"])
        self.assertEqual(digest((HERE / "later.txt").read_bytes()), self.after["outcome"]["sha256"])
        result = reveal(self.original, self.after, self.mark)
        self.assertTrue(result["proposedActionDiffers"])
        scenario = result["hypothetical"]
        self.assertEqual((scenario["netLow"], scenario["netHigh"], scenario["breakEven"]),
                         ("-7000", "8000", "3/25"))
        self.assertFalse(result["executionAuthorized"])
        self.assertFalse(result["adoptionVerified"])

    def test_no_hindsight_or_attribution(self):
        for amount in (None, 0, 80_000, 1_000_000):
            result = reveal(self.original, dict(self.after, observedLoss=amount), self.mark)
            self.assertEqual(result["hypothetical"], self.original["hypothetical"])
            self.assertIsNone(result["wseSavings"])
            self.assertEqual(digest(canonical(self.original)), self.mark)
        with self.assertRaises(ValueError):
            freeze(dict(self.plan, observedLoss=0))
        with self.assertRaises(ValueError):
            reveal(self.original, dict(self.after, wseSavings=1), self.mark)

    def test_changed_assumptions_and_old_digest(self):
        self.plan["scenario"]["cost"] = 0
        with self.assertRaises(ValueError):
            reveal(freeze(self.plan), self.after, self.mark)
        mutated = deepcopy(self.original)
        mutated["hypothetical"]["grossHigh"] = "1"
        with self.assertRaises(ValueError):
            reveal(mutated, self.after, digest(canonical(mutated)))

    def test_uncertainty_and_identical_actions(self):
        self.plan["scenario"]["cost"] = None
        self.plan["assisted"] = self.plan["usual"]
        before = freeze(self.plan)
        result = reveal(before, dict(self.after, followUp=None, action=None), digest(canonical(before)))
        self.assertIsNone(result["hypothetical"]["netHigh"])
        self.assertFalse(result["proposedActionDiffers"])

    def test_scope_dates_and_reused_packets(self):
        self.plan["packet"]["known"] = "2026-07-01"
        with self.assertRaises(ValueError):
            freeze(self.plan)
        for change in (dict(case="R18"), dict(currency="USD"), dict(horizon="2026-08-31"),
                       dict(kind="authorized"), dict(revealedAt=self.plan["frozenAt"]),
                       dict(outcome=dict(self.after["outcome"], known="2026-09-29")),
                       dict(outcome=dict(self.after["outcome"], sha256=self.plan["packet"]["sha256"])),
                       dict(followUp=dict(self.after["followUp"], at=self.plan["frozenAt"])),
                       dict(followUp=dict(self.after["followUp"], secondPacket=self.plan["case"]))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                reveal(self.original, dict(self.after, **change), self.mark)

    def test_existing_file_is_never_overwritten(self):
        with TemporaryDirectory() as local:
            path = Path(local) / "before.json"
            path.write_bytes(canonical(self.original))
            with self.assertRaises(FileExistsError):
                _write(path, self.after)
            self.assertEqual(digest(path.read_bytes()), self.mark)


if __name__ == "__main__":
    unittest.main()
