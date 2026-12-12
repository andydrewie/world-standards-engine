"""Exercise the CTBC OBU schedule against the independent pre-score set in 86d10e3."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import unittest

from wse.board import assess, evidence
from wse.records import canonical, decode_json


FILE = Path(__file__).resolve().parents[2] / "research/board/treasury-challenges.json"
PIN = "6fd34361822a1908ee5f501443d37f908fcff4dd07e74a51bb99acd618cc53a0"


def prepare(lock, row):
    proposal = deepcopy(lock["proposal"])
    proposal.update(row.get("proposal", {}))
    option, = proposal["options"]
    inputs = option["inputs"]
    inputs.update(row.get("inputs", {}))
    seed = {**lock["seed"], **row.get("replace", {})}
    for key, state in seed.items():
        if state is None:
            continue
        source = proposal
        if key == row.get("oldRecord"):
            source = deepcopy(proposal)
            source["options"][0]["inputs"]["candidate"] = inputs["previous"]
        record = evidence(source, option["id"], key, state, f"SIM/{key}", lock["initialDate"])
        record.update(row.get("recordPatch", {}).get(key, {}))
        proposal["records"].append(record)

    # An event records knowledge. The filing assertion itself covers prior delivery
    # to the FSC, including the copy to the Central Bank.
    for key, state, recorded in row.get("events", []):
        record = evidence(proposal, option["id"], key, state, f"SIM/{key}/{recorded}", recorded)
        proposal["records"].append(record)
    inputs.update(row.get("afterInputs", {}))
    return proposal


class Treasury(unittest.TestCase):
    def test_frozen_schedule_decisions(self):
        raw = FILE.read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), PIN)
        lock = json.loads(raw)
        self.assertEqual(len(lock["cases"]), 33)
        self.assertEqual(len({row["id"] for row in lock["cases"]}), 33)
        for row in lock["cases"]:
            with self.subTest(case=row["id"], rationale=row["why"]):
                proposal = prepare(lock, row)
                snapshot = canonical(proposal)
                result = assess(proposal)
                option, = result["alternatives"]
                self.assertEqual(option["status"], lock["statuses"][row["status"]])
                self.assertEqual(len(option["findings"]), len(row["expected"]))
                findings = {f["ruleId"]: f["evaluation"] for f in option["findings"]}
                self.assertEqual(findings, row["expected"])
                expected = [option["id"]] if row["status"] == "ready" else []
                self.assertEqual(result["recommendation"]["eligibleIds"], expected)
                self.assertFalse(result["executionAuthorized"])
                self.assertEqual(set(result["sources"]), {"bank-obu"})
                self.assertEqual(canonical(proposal), snapshot)
                self.assertEqual(result, assess(decode_json(snapshot)))
