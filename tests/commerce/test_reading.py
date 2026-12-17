"""Independent legal profile inputs still have to describe the same parties on the same date."""
from unittest import TestCase
from wse.commerce import engine, examples, library, schema


def run(q):
    return schema.report(engine.evaluate(examples.document(q,issue=q["asOf"])))


class SameParticipant(TestCase):
    def test_a_duplicated_role_does_not_select_the_most_favourable_answer(self):
        for left,right in (("userHQ","consigneeHQ"),("parentHQ","consigneeParentHQ")):
            for a,b in (("US","CN"),("CN","US"),("US","JP")):
                q=library.case("export")
                q["proposal"]["roles"]["consignee"]="customer"
                f=q["regulatory"]
                f[left],f[right]=a,b
                self.assertIn("filing-scope",run(q)["blocking"])
        q["regulatory"][right]=a
        self.assertNotIn("filing-scope",run(q)["blocking"])

    def test_unresolved_edition_cannot_erase_adverse_facts(self):
        for field in ("knownViolation","licenseDenied","ofacDirect","listedRestriction"):
            with self.subTest(field=field):
                q=library.case("rule-after")
                q["asOf"]="2026-11-18"
                q["regulatory"][field]=True
                r=run(q)
                self.assertIn("filing-scope",r["blocking"])
                self.assertIn("scope.date",r["open"])

    def test_blocked_owner_also_a_named_participant(self):
        for owner in ("unrelated","reseller"):
            q=library.case("export")
            q["regulatory"]["ownership"].update(blocked=[owner],stakes=[
                dict(owner=owner,entity="customer",bps=4900),dict(owner="owner",entity="customer",bps=5100)])
            r=run(q)
            self.assertEqual("filing-scope" in r["blocking"],owner=="reseller")
            self.assertNotIn("ofac.ownership",r["blocking"])
        self.assertFalse(any(r["permissions"].values()))

    def test_later_report_cannot_manufacture_historical_knowledge(self):
        q=library.case("export")
        q["actionDate"]="2026-12-14"
        q["regulatory"]["knownViolation"]=True
        examples.document(q,issue="2026-12-14")
        examples.document(q,["screening"],issue="2026-12-15")
        r=engine.evaluate(q)
        self.assertIn("ear.gp10",r["blocking"])
        self.assertIn("screening",r["historical"]["open"])
        self.assertNotIn("ear.gp10",r["historical"]["blocking"])
        self.assertEqual("seek-evidence",r["historical"]["handoff"])
        q["asOf"]="2026-12-14"
        # A separate fully dated file can establish a contrary earlier fact.
        r=run(q)
        self.assertIn("ear.gp10",r["blocking"])
