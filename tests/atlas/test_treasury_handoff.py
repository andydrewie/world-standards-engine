"""Rerun the independent receiver cases. Preserve the original expectations."""
import gzip
import json
from copy import deepcopy
from unittest import TestCase

from apps.treasury import lab
from wse import treasury
from wse.records import ROOT, canonical, digest

FOLDER = ROOT / "research/treasury/receiver"
EXPECTED = "1b39d2d51bd77782abd01f3a97873c41d7fa1b8fb52c6d2514451be9c17b2aa4"
INPUTS = "38433c93aa1932b9e798279e3fb6033b7fee53599a9fb77f760999c9e1c0a830"


def altered(result, edit):
    candidate = deepcopy(result)
    if edit is None:
        return candidate
    if edit == "nested-right":
        candidate["base"]["permissions"]["approve"] = True
    elif edit == "drop-followup":
        candidate["followUp"]["matters"].pop(0)
    elif edit == "gross-link":
        reasons = (r for task in candidate["followUp"]["matters"] for r in task["reasons"])
        next(r for r in reasons if r["id"] == "gross-limit")["pointer"] = "/exposure/claimedGuaranteeMinor"
    elif edit == "module":
        candidate["execution"]["buyerModules"]["treasury_capital"] = "1" * 64
    else:
        raise AssertionError(edit)
    del candidate["digest"]
    candidate["digest"] = treasury.sha(candidate)
    return candidate


class ReceiverCases(TestCase):
    def test_fixed_receivers(self):
        predictions = (FOLDER / "expected.json").read_bytes()
        self.assertEqual(digest(predictions), EXPECTED)
        fixed = json.loads(predictions)
        packed = (FOLDER / "requests.json.gz").read_bytes()
        self.assertEqual(digest(packed), INPUTS)
        requests = json.loads(gzip.decompress(packed))
        self.assertEqual({k: digest(canonical(v)) for k, v in requests.items()}, fixed["requestFingerprints"])
        originals = {name: treasury.evaluate(data) for name, data in requests.items()}
        self.assertEqual(len(fixed["cases"]), 40)
        for case in fixed["cases"]:
            with self.subTest(case=case["id"], basis=case["why"]):
                expected = case["expected"]
                request = requests[case["request"]]
                saved = altered(originals[case["saved"]], case["editSaved"])
                missing = case["statement"] is None and not case["statementNullFile"]
                body = dict(op="receive", on=case["on"], request=canonical(request).decode(),
                            saved=canonical(saved).decode(),
                            statement=None if missing else canonical(case["statement"]).decode())
                if expected["handoff"] == "reject":
                    with self.assertRaises(treasury.TreasuryError) as error:
                        lab.receive(body)
                    if expected["error"]:
                        self.assertEqual(error.exception.code, expected["error"])
                    self.assertIn(error.exception.code, {"terms", "controls", "input", "file", "receipt"})
                    continue
                checked = lab.receive(body)
                self.assertEqual(checked["handoff"], expected["handoff"])
                self.assertCountEqual(checked["staleReasons"], expected["reasons"])
                self.assertEqual(checked["permissions"], dict(approve=False, execute=False, publish=False))
                self.assertEqual(checked["blocking"], saved["blocking"])
                self.assertEqual(checked["savedResultSha256"], saved["digest"])
                payment = checked["savedPayment"]
                active = [a for a in request["request"]["packet"]["context"]["advances"]
                          if a["recordedOn"] <= checked["cutoff"]][-1]
                for key in ("beneficiaryId", "accountToken", "instructionRef", "recordedOn"):
                    self.assertEqual(payment[key], active[key])
                self.assertEqual(payment["advanceMinor"], active["exposure"]["advanceMinor"])
                self.assertEqual(payment["minimumExcessMinor"], saved["exposure"]["minimumExcessMinor"])
