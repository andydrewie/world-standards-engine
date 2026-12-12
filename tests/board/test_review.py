"""Separate release-review probes, after the fixed independent challenge.

Reproduce at e6245de70b37c21fac592cff03283873e9e5082e by copying this file
into that checkout. IDs below identify the original three unsupported results.
The proposed controls are intake safeguards. They add no statutory thresholds.
"""
from copy import deepcopy
import unittest

from wse.board import assess, evidence, example, reopen, step


def disposition(result, plan):
    row, = (r for r in result["alternatives"] if r["id"] == plan)
    return row["status"], {f["ruleId"]: f["evaluation"] for f in row["findings"]}


class ScopeReview(unittest.TestCase):
    def test_declared_major_change_cannot_evade_filing_by_reusing_an_id(self):
        # Board-22eb996a056e661dbae25232e38683467b6ab9119ff2315e301599fcdfefd7a0
        # Ready, filing not applicable. Under FL006484 Art 5 a positive major
        # policy-change assertion conflicts with the retained schedule premise.
        p = example("treasury")
        p["options"][2]["inputs"]["major"] = True
        a = assess(p)
        status, findings = disposition(a, "retain")
        self.assertIn(status, ["review-required", "conditional"])
        self.assertTrue(findings["boundary"] == "unresolved" or
                        findings["filing"] in ("unresolved", "condition-unmet"))
        self.assertNotIn("retain", a["recommendation"]["eligibleIds"])

    def test_specific_bank_mandate_must_be_reconfirmed(self):
        # Board-2339b60dd4398435cc52e88c128a4f39c6baa1b4b7fba222bdc517fa4f997f4b
        # Route and high together left archive ready under old delegation.
        # G0380200 Art 4 leaves the transaction approval route to bank rules.
        # These probes cannot establish what any bank actually delegated.
        for keys in (("route","high"), ("route",), ("owner",), ("low",), ("high",)):
            with self.subTest(fields=keys):
                p = example("bank")
                for key in keys:
                    if key == "route":
                        p[key] = "Submit to a different committee and obtain a different signature"
                    elif key == "owner":
                        p[key] = "A new decision owner"
                    else:
                        p["options"][2][key] = 840000000000 if key == "high" else 0
                a = assess(p)
                status, findings = disposition(a, "archive")
                self.assertEqual(status, "review-required")
                self.assertEqual(findings["delegation"], "unresolved")
                self.assertEqual(findings["policy"], "satisfied")
                self.assertNotIn("archive", a["recommendation"]["eligibleIds"])
                p["cutoff"] = "2026-12-13"
                p["records"].append(evidence(p, "archive", "delegation", "yes", "New simulated mandate"))
                self.assertEqual(disposition(assess(p), "archive")[0], "ready-within-assessed-scope")

    def test_new_record_with_orphan_plan_is_never_silently_ignored(self):
        # Board-33c5383d6e5998dc86d48d4e011ec726333f21ddb9172ba6c823b48339348c4d
        # A mistyped plan ID left phased recommended despite an attempted
        # withdrawal. Require correction of the target before assessing it.
        p = example("labor")
        start = step(None, {"type": "create", "proposal": p})
        p["cutoff"] = "2026-12-13"
        p["records"].append({**evidence(p, "phased", "roster", "withdrawn", "withdraw correction"),
                             "option": "phaseD"})
        with self.assertRaises(ValueError):
            step(None, {"type": "create", "proposal": p})
        with self.assertRaises(ValueError):
            step(start, {"type": "revise", "proposal": p, "reason": "Withdraw phased review"})
        p["records"][-1]["option"] = "phased"
        result = step(start, {"type": "revise", "proposal": p, "reason": "Correct withdrawal"})
        self.assertEqual(disposition(result["versions"][-1]["assessment"], "phased")[0], "review-required")
        retired = deepcopy(p)
        retired["options"].pop()
        saved = step(result, {"type": "revise", "proposal": retired, "reason": "Remove phased"})
        self.assertEqual(reopen(saved)["versions"][-1]["proposal"]["records"], p["records"])

    def test_zero_extension_does_not_trigger_overtime_consent(self):
        # Board-0f51f109f1d3ff4a7fa1827dbf57a9046ebb8eb6d6321ab9cc5a14f67ff2a1ab
        # Formerly review-required. In this screen LSA §32 and Rules art. 20
        # cannot on their own require consent or announcement for a normal
        # eight-hour day with no planned extension and no extended regime.
        p = example("labor")
        p["records"] = []
        p["options"][2]["inputs"].update(day=480, month=0, cycle=0)
        p["records"].append(evidence(p, "phased", "roster", "yes", "no overtime"))
        status, findings = disposition(assess(p), "phased")
        self.assertEqual(status, "ready-within-assessed-scope")
        self.assertEqual(findings["roster"], "satisfied")
        for key in ("unionConsent", "meetingConsent", "announcement", "filing"):
            self.assertEqual(findings[key], "not-applicable")
        # A missing roster leaves the no-extension premise uncorroborated.
        p["records"] = []
        self.assertEqual(disposition(assess(p), "phased")[0], "review-required")
