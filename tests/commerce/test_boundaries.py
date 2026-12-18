"""Adjacent-file evidence integrity. Directed after the original independent trials."""
from copy import deepcopy
from pathlib import Path
from subprocess import run
from unittest import TestCase

from wse.commerce import engine, facility, profile, schema
from wse.commerce.examples import document, observation
from wse.commerce.facility_examples import fixture
from wse.commerce.library import case
from wse.commerce.wire import canonical, sha

READER = Path(__file__).resolve().parents[2] / "research/commerce/consumer/check.mjs"


def revise(a, b):
    b["proposal"]["revision"] = a["proposal"]["revision"] + 1
    return schema.report(engine.compare(a, b), True)


def roll(basis):
    a = case("advance")
    a["actionDate"] = "2026-12-19"
    a["finance"]["ladder"] = [dict(id="rent", on="2026-12-16", recordedOn="2026-12-14",
                                   kind="outflow", basis=basis, amountMinor=700000, source="landlord")]
    return document(a, issue=a["asOf"])


def owner_graph(owner, blocked=False):
    a = case("export")
    graph = a["regulatory"]["ownership"]
    graph["stakes"][0]["bps"] = 7000
    graph["stakes"].append(dict(owner=owner, entity="customer", bps=3000))
    if blocked:
        graph["blocked"].append(owner)
    return document(a, ["ownership","screening","license"])


class RevisedBalance(TestCase):
    def test_schedule_rolls_without_refresh(self):
        for basis in ("committed", "forecast"):
            a = roll(basis)
            for day in ("2026-12-16","2026-12-17"):
                with self.subTest(basis=basis,day=day):
                    b=deepcopy(a)
                    b["asOf"]=day
                    r=revise(a,b)
                    self.assertEqual("hold-proposal",r["handoff"])
                    if day.endswith("16"):
                        self.assertIn("capital-stress",r["current"]["blocking"])
                    else:
                        self.assertIn("capital-stress",r["unresolvedHistory"])
                        self.assertIn("liquidity", r["current"]["open"])
                        self.assertIsNone(r["current"]["calculations"]["maximumMinor"])
                        self.assertIsNone(r["current"]["calculations"]["reserveCeilingMinor"])
                        fresh=document(b, issue=day)
                        x=engine.compare(a, fresh)
                        self.assertEqual("human-review",x["handoff"])
                        self.assertEqual(x["current"]["calculations"]["reserveCeilingMinor"],3_500_000)

    def test_removed_cost_on_either_side_of_its_due_date(self):
        for basis in ("committed","forecast"):
            for day in ("2026-12-15","2026-12-17"):
                with self.subTest(basis=basis,day=day):
                    a,b=roll(basis),case("advance")
                    b.update(asOf=day,actionDate=a["actionDate"])
                    self.assertEqual("hold-proposal",revise(a,b)["handoff"])

    def test_earlier_claim_inconsistent_with_new_draw(self):
        for name in (*profile.PAY,"credit","guarantee"):
            a=case(name)
            a["proposal"]["amountMinor"]=2_500_000
            a["terms"]["paidMinor"]=1_500_001
            document(a, issue=a["asOf"])
            for amount,paid,expected in [(3_499_999,1_500_001,"hold-proposal" if name=="factor" else "human-review"),
                                         (3_500_000,1_500_001,"hold-proposal"),
                                         (3_500_000,0,"hold-proposal")]:
                with self.subTest(instrument=name,amount=amount,restored=not paid):
                    b=case(name)
                    b["proposal"]["amountMinor"]=amount
                    b["terms"]["paidMinor"]=paid
                    if paid:
                        document(b, issue=b["asOf"])
                    r=revise(a,b)
                    self.assertEqual("human-review",r["previous"]["handoff"])
                    self.assertEqual(r["handoff"],expected)
                    if paid and amount==3_499_999 and name=="factor":
                        # The first key overlooked the independent 15% haircut.
                        self.assertIn("security-limit",r["current"]["blocking"])
                        self.assertEqual(r["current"]["calculations"]["maximumMinor"],2_974_999)
                        a0,b0=deepcopy(a),deepcopy(b)
                        for packet in (a0,b0):
                            packet["terms"]["haircutBps"]=0
                            document(packet, issue=packet["asOf"])
                        self.assertEqual(revise(a0,b0)["handoff"],"human-review")
                    if not paid:
                        self.assertIn("invoice-balance" if name in profile.PAY else "presentation-match",
                                      r["unresolvedHistory"])
                        # Subsequent examination can substantiate a corrected balance.
                        b["actionDate"]=b["asOf"]="2026-12-16"
                        document(b, issue=b["asOf"])
                        self.assertEqual(engine.compare(a,b)["handoff"],"human-review")

    def test_latest_independent_opinion_must_be_about_the_same_issue(self):
        for name,changes,key in [
            ("reserve",dict(security="none"),"competing-claims"),
            ("factor",dict(security="first",seniorMinor=1),"competing-claims"),
            ("inventory",dict(security="disputed"),"competing-claims"),
            ("po",dict(security="none"),"competing-claims"),
            ("factor",dict(collectionBasis="denied"),"beneficiary-right"),
            ("advance",dict(collectionBasis="denied"),"beneficiary-right")]:
            with self.subTest(name=name,changes=changes):
                a,b=case(name),case(name)
                a["terms"].update(changes)
                document(a, issue=a["asOf"])
                self.assertIn(key,engine.evaluate(a)["blocking"])
                r=revise(a,b)
                self.assertIn(key,r["unresolvedHistory"])
                self.assertEqual("hold-proposal",r["handoff"])
                b["asOf"]=b["actionDate"]="2026-12-16"
                document(b, issue=b["asOf"])
                self.assertEqual(engine.compare(a,b)["handoff"],"human-review")


class ReusedEvidence(TestCase):
    def test_unchanged_custody_identity_cannot_rewrite_a_conflict(self):
        for k,v in (("seal","OTHER"),("serialLast",30901)):
            with self.subTest(field=k):
                a,b=case("export"),case("export")
                a["asOf"]="2026-12-14"
                a["custody"]["events"][-1][k]=v
                r=revise(a,b)
                self.assertEqual("hold-proposal",r["handoff"])
                self.assertIn("custody-chain",r["unresolvedHistory"])

    def test_identity_beyond_the_immediate_parties(self):
        for member in ("owner","affiliate","other-bank"):
            with self.subTest(member=member):
                a=owner_graph("affiliate")
                b=deepcopy(a)
                next(e for e in b["entities"] if e["id"]==member).update(country="CN",label="New name")
                r=revise(a,b)
                if member=="other-bank":
                    self.assertEqual("human-review",r["handoff"])
                else:
                    self.assertEqual("seek-evidence",r["handoff"])
                    self.assertTrue({"ownership","license","screening"}<=set(r["current"]["open"]))

    def test_minor_owner_is_also_physical_custodian(self):
        self.assertEqual("human-review",engine.evaluate(owner_graph("affiliate",True))["handoff"])
        r=engine.evaluate(owner_graph("depot",True))
        self.assertIn("filing-scope",r["open"])
        self.assertNotIn("ofac.ownership",r["blocking"])

    def test_independent_change_of_scope(self):
        tests=[
            ("screening",dict(ofacDirect=True,ofacAuthorization=True),dict(amountMinor=35_000_000),{}),
            ("screening",dict(ofacDirect=True,ofacAuthorization=True),dict(use="cloud-service"),{}),
            ("screening",{},dict(use="commercial-cloud"),dict(dataCenter=True,groupAccess=True,aggregateTPP=12_000_001)),
            ("end-use",dict(licenseMatches=False,licenseFrom=None,licenseThrough=None,licenseConditions=None,
                            destination="JP"),dict(shipment="MOVE-2"),{}),
            ("end-use",dict(licenseMatches=False,licenseFrom=None,licenseThrough=None,licenseConditions=None,
                            destination="JP"),dict(),dict(origin="TW",leg="reexport"))]
        for keep,original,proposed,amendment in tests:
            with self.subTest(keep=keep,proposal=proposed,changes=amendment):
                a=case("export")
                a["regulatory"].update(original)
                a["proposal"]["route"]["destination"]=a["regulatory"]["destination"]
                document(a,issue=a["asOf"])
                self.assertEqual(engine.evaluate(a)["handoff"],"human-review")
                b=deepcopy(a)
                b["proposal"].update(proposed)
                b["regulatory"].update(amendment)
                b["proposal"]["route"].update({k:v for k,v in amendment.items() if k in ("origin","leg")})
                document(b, [k for k in profile.required("export") if k!=keep], issue=b["asOf"])
                self.assertIn(keep,revise(a,b)["current"]["open"])
                document(b,[keep],issue=b["asOf"])
                self.assertEqual("human-review",engine.evaluate(b)["handoff"])


class Attribution(TestCase):
    @staticmethod
    def link(p,key):
        r=engine.evaluate(document(p, issue=p["asOf"]))
        return next(e for e in r["model"]["edges"] if e["relation"]==key)

    def test_invoice_and_collateral_are_different_rights(self):
        for name in profile.PAY:
            with self.subTest(name=name):
                p=case(name)
                p["terms"]["claims"]=[dict(id="C-1",creditor="other-bank",asset=p["proposal"]["invoice"],
                    facility="LINE-2",amountMinor=1000000,state="filed",source="registry",
                    recordedOn="2026-12-13",effective="2026-12-12",verified=True)]
                edge=self.link(p,"claims-against")
                self.assertIn("beneficiary-right",edge["checkedBy"])
                self.assertIn(edge["states"]["beneficiary-right"],("conflict","block"))
                if p["terms"]["asset"]!=p["proposal"]["invoice"]:
                    self.assertNotIn("competing-claims",edge["checkedBy"])

    def test_bank_is_only_advising(self):
        for name in ("credit","guarantee"):
            with self.subTest(name=name):
                p=case(name)
                p["terms"]["bankRole"]="adviser"
                edge=self.link(p,"undertaking-in-favour-of")
                self.assertEqual(edge["states"].get("bank-role"),"block")
                self.assertNotEqual("issues",next(e for e in p["links"] if e["id"]=="undertaking")["relation"])

    def test_shared_collateral_is_visible_even_without_an_opinion(self):
        for access in ("review","private",None):
            with self.subTest(access=access):
                b=fixture("balanced")
                c=fixture("other-claim")["packets"]["inventory"]["terms"]["claims"][0]
                c["asset"]=b["pool"]["origin"]
                b["packets"]["credit"]["terms"]["claims"]=[c]
                if access:
                    b["review"]["access"]=access
                    b["review"]["subject"]=facility.common_basis(b["packets"],b["pool"],b["review"])
                else:
                    b["review"]=None
                r=facility.review(b)
                self.assertEqual("conflict",r["tests"]["shared-claims"])
                self.assertEqual("hold-proposal",r["proposedFundingHandoff"])

    def test_dependent_reviewer_receipt(self):
        for access,ok in (("review",False),("private",True)):
            with self.subTest(access=access):
                q=fixture("separate")
                p=q["packets"]["export"]
                r=deepcopy(observation(p,"contract"))
                r.update(id="derived",source=q["review"]["front"],issuer=q["review"]["verifier"],
                         origin="register",roots=[q["review"]["origin"]],access=access)
                p["evidence"].append(r)
                q["review"]["subject"]=facility.common_basis(q["packets"],q["pool"],q["review"])
                result=facility.review(q)
                self.assertEqual("usable" if ok else "uncorroborated",result["reviewState"])


class ReviewEnvelope(TestCase):
    def test_two_consumers_follow_history_when_each_file_is_eligible_alone(self):
        from wse.commerce.library import sample_pair
        for name, decision in (("older-invoice", "hold-proposal"),
                               ("reduced-draw", "human-review"),
                               ("reconciled-draw", "human-review"),
                               ("past-due", "hold-proposal")):
            with self.subTest(name=name):
                r = schema.report(engine.compare(*sample_pair(name)), True)
                self.assertEqual(decision, r["handoff"])
                if name == "older-invoice":
                    self.assertEqual(r["unresolvedHistory"], ["invoice-balance"])
                    self.assertEqual(r["previous"]["handoff"], "human-review")
                    self.assertEqual(r["current"]["handoff"], "human-review")
                    self.assertEqual(r["previous"]["calculations"]["ceilingComponents"]["unpaid"], 3499999)
                    self.assertEqual(r["current"]["calculations"]["requestMinor"], 3500000)
                p = run(["node", READER, "-"], input=canonical(r), capture_output=True)
                self.assertEqual(p.returncode, 0, p.stderr)
                if decision == "hold-proposal":
                    r["handoff"] = "human-review"
                    r.pop("digest")
                    r["digest"] = sha(r)
                    with self.assertRaisesRegex(ValueError, "handoff"):
                        schema.report(r, True)
                    p = run(["node", READER, "-"], input=canonical(r), capture_output=True)
                    self.assertNotEqual(p.returncode, 0)
