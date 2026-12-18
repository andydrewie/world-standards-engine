"""Integration checks around the independent missed-participant challenge."""
import unittest
from wse.commerce import interface, parties, role_examples, wire, principal_examples, principal


class ParticipantTests(unittest.TestCase):
    def role(self, case, expected):
        q = interface.run("roles", name=case)
        self.assertEqual(q["handoff"], expected)
        self.assertEqual(q["merchantHandoff"], "human-review")
        self.assertFalse(any(q["permissions"].values()))
        self.assertEqual(q["digest"], wire.sha({k:v for k,v in q.items() if k!="digest"}))
        return q

    def test_bounded_participation(self):
        for case, expected in (("order",None),("minority",0),("tier",1),("below",None)):
            with self.subTest(case):
                q = self.role(case,"human-review" if expected is None else "hold-proposal")
                self.assertEqual(q["blocking"],[] if expected is None else ["work.processor"])
                self.assertEqual(q["merchant"]["regulation"]["ownership"]["threshold"], False)
                if expected is not None:
                    issue, = q["slots"]["work.processor"]["blocking"]
                    self.assertEqual((issue["alias"],issue["tier"],issue["code"]),
                                     ("package", expected, "separate-party-review"))
                    self.assertEqual(issue["owner"],"Sanctions counsel")

    def test_full_principal_still_stops_at_one_percent(self):
        q = principal.review(principal_examples.example("beneficiary"))
        self.assertEqual(q["merchantHandoff"], "human-review")
        self.assertEqual(q["handoff"],"hold-proposal")
        self.assertEqual(q["earlierIssues"]["roleStops"],["benefit.recipient"])
        self.assertEqual(q["earlierIssues"]["separateParties"][0]["alias"],"resource-client")
        self.assertEqual(q["blocking"],[])
        self.assertTrue(all(r["state"]=="supported" for r in q["checks"]))
        self.assertFalse(any(q["permissions"].values()))

    def test_no_premature_role_match(self):
        q = role_examples.fixture("minority")
        record = next(r for r in q["fields"] if r["field"]=="work.processor")
        review = next(r for r in q["reviews"] if r["target"]==record["id"])
        record["known"] = review["known"] = "2026-12-16"
        review["binding"] = wire.sha(record)
        x = parties.assess(q)
        self.assertEqual(x["open"],["work.processor"])
        self.assertFalse(x["blocking"])
        self.assertEqual(x["slots"]["work.processor"]["active"],[])
        q["merchant"]["asOf"] = "2026-12-16"
        self.assertEqual(parties.assess(q)["blocking"],["work.processor"])

    def test_same_name_without_alias_match(self):
        q = role_examples.fixture("minority")
        company = next(r for r in q["merchant"]["entities"] if r["id"]=="package")
        other = dict(company, id="different-company")
        q["merchant"]["entities"].append(other)
        record = next(r for r in q["fields"] if r["field"]=="work.processor")
        review = next(r for r in q["reviews"] if r["target"]==record["id"])
        record.update(party=other["id"],identity=wire.sha(other))
        review["binding"] = wire.sha(record)
        self.assertEqual(parties.assess(q)["handoff"],"human-review")
        record["party"]="package"
        self.assertEqual(parties.assess(q)["handoff"],"seek-evidence")

    def test_recorded_statement_vs_coverage(self):
        p = principal_examples.example("purchase")["roles"]
        finding = next(r for r in parties.assess(p)["merchant"]["checks"] if r["id"]=="license")
        self.assertIn("no matching license",finding["explanation"])
        self.assertEqual(finding["state"], "supported")
        result=interface.run("demo",name="changed-user")
        for r in result["checks"]:
            if r.get("unresolvedPremises") and r.get("conditionalState") in ("supported","outside"):
                self.assertEqual(r["state"],"open")
                self.assertIn("No conclusion", r["explanation"])
                self.assertNotIn("A reviewed license covers", r["explanation"])
