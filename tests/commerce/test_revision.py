"""An earlier, easier proposal cannot resolve a later claim or adverse report."""
from copy import deepcopy
from unittest import TestCase

from wse.commerce import components,engine,examples,facility,facility_examples,library,schema
from tests.commerce.test_second_review import renew


class Revision(TestCase):
    def test_wrong_release_and_right_release(self):
        a=library.case("duplicate")
        for delta in ({"facility":"other"},{"amountMinor":1},{"effective":"2026-12-11"},
                      {"verified":False},{}):
            with self.subTest(change=delta):
                b=deepcopy(a)
                b["terms"]["claims"][0].update(state="released",recordedOn="2026-12-15",**delta)
                examples.document(b,issue=b["asOf"])
                r=schema.report(engine.compare(a,b),True)
                self.assertEqual(r["handoff"],"hold-proposal" if delta else "human-review")
                self.assertEqual(bool(delta),bool(r["unresolvedHistory"]))

    def test_do_not_restore_an_older_favorable_packet(self):
        for part,field,val,key in [
            ("terms","dispute",True,"performance"),("terms","restriction","barred","legal-direction"),
            ("finance","distress","insolvent","continuity"),
            ("finance","ladder",[dict(id="rent",on="2026-12-16",recordedOn="2026-12-14",kind="outflow",
             basis="committed",amountMinor=700000,source="landlord")],"capital-stress")]:
            with self.subTest(check=key):
                a=library.case("advance")
                a[part][field]=val
                examples.document(a,issue=a["asOf"])
                b=library.case("advance")
                result=engine.compare(a,b)
                self.assertIn(key,result["unresolvedHistory"])
                self.assertEqual("hold-proposal",result["handoff"])
                b["proposal"]["revision"]+=1
                b["asOf"]=b["actionDate"]="2026-12-16"
                examples.document(b,issue=b["asOf"])
                self.assertNotIn(key,engine.compare(a,b)["unresolvedHistory"])

    def test_rewriting_count_is_not_an_amendment(self):
        original=library.case("one-stack")
        edit=deepcopy(original)
        for field in ("count","declaration"):
            edit["components"]["lots"][1][field]["received"]+=1
        result=engine.compare(original,edit)
        self.assertIn("component-stack",result["unresolvedHistory"])
        self.assertEqual("hold-proposal",result["handoff"])

    def test_ancestry_includes_the_report_behind_a_report(self):
        for case,link in (("advance","account"),("credit","undertaking"),("factor","priority"),
                          ("reserve","reservation"),("inventory","warehouse")):
            with self.subTest(k=case):
                q=library.case(case)
                a=examples.observation(q,link,"claimant")
                b=examples.observation(q,link)
                b["roots"]=[a["source"]]
                c=deepcopy(b)
                c.update(id="third",issuer="outside",source="report",origin="witness",roots=[b["source"]])
                q["evidence"].append(c)
                self.assertIn(link,engine.evaluate(q)["open"])
                for changes in (dict(validThrough="2026-12-14"),dict(withdrawnOn="2026-12-15"),
                                dict(method="declaration")):
                    older=deepcopy(q)
                    examples.observation(older,link).update(changes)
                    self.assertIn(link,engine.evaluate(older)["open"])
                b["roots"]=[c["source"]]
                self.assertIn(link,engine.evaluate(q)["open"])
                # A derivative report citing two independent records does not
                # make those inputs dependent on each other.
                b["roots"]=["independent-task"]
                c["roots"]=[a["id"],b["id"]]
                self.assertEqual("human-review",engine.evaluate(q)["handoff"])


class Aggregation(TestCase):
    def test_known_reasons_outrank_missing_reserve_fields(self):
        for changes,flag in [
            (dict(faceMinor=4500000),None),(dict(faceMinor=None),False),
            (dict(faceMinor=None,bankRole="adviser"),True),(dict(paidMinor=4000001),None),
            (dict(faceMinor=None,independent=False),True)]:
            with self.subTest(terms=changes):
                q=facility_examples.fixture("balanced")
                q["packets"]["credit"]["terms"].update(changes)
                q["review"]["creditReserved"]=flag
                r=renew(q,"credit")
                self.assertEqual("block",r["tests"]["credit-reserve"])
                self.assertEqual("hold-proposal",r["proposedFundingHandoff"])
                self.assertTrue(r["independentInstrument"]["preserveExamination"])

    def test_preliminary_opinion_does_not_cover_later_supplement(self):
        q=facility_examples.fixture("balanced")
        for packet in q["packets"].values():
            examples.document(packet,issue="2026-11-19")
        q["review"]["issued"]="2026-11-19"
        p=q["packets"]["inventory"]
        p["components"]=components.sample()
        for lot in p["components"]["lots"]:
            lot["count"]["recordedOn"]="2026-11-20"
        r=renew(q)
        self.assertEqual("predates-file",r["reviewState"])
        self.assertEqual("seek-evidence",r["proposedFundingHandoff"])
