"""Prior capacity evidence. The frozen external panel is separately reproduced."""
from copy import deepcopy
from itertools import product
import unittest

from wse.commerce import continuation as pool, continuation_examples as samples, interface, server, wire

HOLD, ASK, REFER = "hold-proposal", "seek-evidence", "human-review"


class PriorCapacityTests(unittest.TestCase):
    def test_review_and_transport(self):
        expected = {n: route for route, names in [
            (ASK, "withdrawn quiet missing origin delayed limited"),
            (HOLD, "continuing attached last separate objection"),
            (REFER, "cleared permission-only"),
        ] for n in names.split()}
        self.assertEqual(samples.CASES.keys(), expected.keys())
        for name, handoff in expected.items():
            with self.subTest(name=name):
                packet = interface.run("continuation-example", name=name)
                original = deepcopy(packet)
                result = pool.review(packet)
                self.assertEqual(packet, original)
                self.assertEqual(handoff, result["handoff"])
                self.assertEqual(result, interface.run("continuation", name=name))
                request = dict(op="continuation-review", args=dict(packet=wire.canonical(packet).decode()))
                self.assertEqual(result, wire.decode(server.request(wire.canonical(request))))
                self.assertEqual(result["digest"], wire.sha({k:v for k,v in result.items() if k!="digest"}))
                self.assertFalse(result["disclosure"]["onward"])
                for r in (result, result["review"], result["review"]["prior"]):
                    self.assertFalse(any(r["permissions"].values()))
                packet["observations"].reverse()
                packet["service"]["attestations"].reverse()
                self.assertEqual(result, pool.review(packet))

    def test_access_is_not_occupancy_and_endpoints_are_insufficient(self):
        for profile in product(pool.VALUES, repeat=5):
            fixed = dict(zip(("opening","launches","attachments","other","closing"), profile))
            answers = {pool.assess(dict(fixed,launchAccess=x)) for x in pool.VALUES}
            expected = ("exception" if "present" in profile else
                        "unknown" if "unknown" in profile[:4] else "confirmed")
            self.assertEqual(answers, {expected})
        report = pool.review(samples.example("last"))
        self.assertEqual([r["id"] for r in report["observations"] if r["inconsistent"]],
                         ["coverage-reviewer"])
        self.assertEqual(report["review"]["topics"]["service"]["state"], "block")

    def test_no_private_or_future_side_channel_in_a_valid_snapshot(self):
        p = samples.example("cleared")
        baseline = pool.review(p)
        for fields in (dict(access="private"), dict(known="2026-12-31")):
            s = deepcopy(p)
            s["observations"].append(dict(s["observations"][0],id="hidden",opening="present", **fields))
            self.assertEqual(baseline, pool.review(s))
            s["service"]["mandate"]["site"] = "a-different-site"
            result = pool.review(s)
            self.assertEqual(result["handoff"], ASK)
            self.assertFalse(result["review"]["aligned"])
            self.assertFalse(result["review"]["records"])
            self.assertEqual(["mandate-mismatch"]*2, [r["admission"] for r in result["observations"]])
            s["observations"].pop()
            self.assertEqual(result, pool.review(s))

    def test_adverse_reports_survive_role_and_expiry_errors(self):
        p = samples.example("cleared")
        row = next(r for r in p["observations"] if r["role"]=="operator")
        row.update(role="reviewer", attachments="present", expires="2026-12-09")
        assessment = pool.review(p)["review"]
        self.assertEqual(assessment["operatorRoleDisputes"], [row["id"]])
        self.assertEqual(assessment["knownAfterExpiry"], [row["id"]])
        self.assertEqual(assessment["handoff"], HOLD)
        row["attachments"] = "absent"
        self.assertEqual(pool.review(p)["handoff"], ASK)
        row["role"] = "operator"
        self.assertEqual(pool.review(p)["handoff"], ASK)

    def test_one_complete_pair_required_and_one_objection_suffices(self):
        p = samples.example("cleared")
        reviewer = next(r for r in p["observations"] if r["role"]=="reviewer")
        other = dict(reviewer, id="supplement", other="unknown")
        reviewer.update(opening="unknown")
        p["observations"].append(other)
        self.assertEqual(pool.review(p)["handoff"], ASK)
        other.update(other="present")
        self.assertEqual(pool.review(p)["handoff"], HOLD)
        other.update(binding="0"*64)
        self.assertEqual(pool.review(p)["handoff"], ASK)
        reviewer.update(opening="absent")
        self.assertEqual(pool.review(p)["handoff"], REFER)

    def test_two_sources_one_record_id_and_ambiguous_inputs_rejected(self):
        for update in (dict(launches=False), dict(other=None), dict(launchAccess="disabled"),
                       dict(person="unsolicited"), dict(opening=1), dict(through="2026-02-29")):
            p = samples.example("withdrawn")
            p["observations"][0].update(update)
            with self.assertRaises(ValueError):
                pool.review(p)
        p = samples.example("withdrawn")
        p["observations"][0]["id"] = p["service"]["attestations"][0]["id"]
        with self.assertRaises(ValueError):
            pool.review(p)
