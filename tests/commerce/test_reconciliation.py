"""Checks designed after the four-file trial. Different goods, times and operations."""
from copy import deepcopy
import unittest

from wse.commerce import components, engine, examples, facility, facility_examples, library


def sample():
    return facility_examples.fixture("balanced")


def seal(b):
    r=b["review"]
    r["subject"]=facility.common_basis(b["packets"],b["pool"],r)
    return b


def adverse(packet, key, identifier="negative"):
    row=examples.observation(packet,key)
    return {**deepcopy(row),"id":identifier,"source":identifier+"-src","issuer":identifier+"-checker",
            "reviewer":identifier+"-desk","origin":identifier+"-origin","value":False}


class Challenge(unittest.TestCase):
    def assess(self,b,funding="human-review",bank="human-review"):
        r=facility.review(seal(b))
        self.assertEqual((funding,bank),(r["proposedFundingHandoff"],r["independentInstrument"]["handoff"]))
        self.assertFalse(any(r["permissions"].values()))
        self.assertTrue(r["independentInstrument"]["preserveExamination"])
        self.assertIsNone(r["independentInstrument"]["honorDetermination"])
        return r

    def test_direction_matters(self):
        for location, target in (("credit","inventory"),("po","credit"),("inventory","export"),("export","po")):
            with self.subTest(location=location):
                b=sample()
                docs=b["packets"]
                row=adverse(docs[target],"identity")
                docs[location]["evidence"].append(row)
                term="hold-proposal"
                if target=="credit":
                    r=self.assess(b,bank=term)
                    self.assertTrue(r["independentInstrument"]["urgent"])
                else:
                    r=self.assess(b,term)
                self.assertEqual("human-review",r["components"][target]["handoff"])
                row["recordedOn"]="2026-11-21"
                self.assess(b)
                row["recordedOn"]="2026-11-20"
                row["access"]="private"
                self.assess(b)
                row["access"]="review"
                row["scope"]["case"]="irrelevant"
                self.assess(b)

    def test_verifier_correction_requires_independent_review(self):
        for mode in ("separate","own","copy","different-scope"):
            q=library.case("advance")
            d=examples.observation(q,"account","claimant")
            v=adverse(q,"account")
            v["recordedOn"]="2026-12-13"
            revision={**deepcopy(v),"source":"amended","id":"fresh","value":True,"recordedOn":"2026-12-15",
                      "supersedes":[v["id"]]}
            if mode=="own":
                revision["reviewer"]=d["issuer"]
            if mode=="copy":
                revision["roots"]=[d["origin"]]
            if mode=="different-scope":
                v["scope"]["terms"]["account"]="elsewhere"
                revision["scope"]=deepcopy(v["scope"])
            q["evidence"].extend([v,revision])
            handoff=engine.evaluate(q)["handoff"]
            self.assertEqual("hold-proposal" if mode in ("own","copy") else "human-review",handoff,mode)

    def test_loan_to_bank_to_warehouse(self):
        for pattern in ("separate","ancestor","descendant","withdrawn","future","hidden","cycle","second","independent-second","reverse"):
            with self.subTest(pattern=pattern):
                b=sample()
                a=b["packets"]["inventory"]
                v=examples.observation(a,"account")
                c=examples.observation(a,"account","claimant")
                for name,lane in (("x","credit"),("y","po")):
                    extra=adverse(b["packets"][lane],"identity",name)
                    extra["value"]=True
                    b["packets"][lane]["evidence"].append(extra)
                parent=b["packets"]["credit"]["evidence"][-1]
                bridge=b["packets"]["po"]["evidence"][-1]
                v["roots"]=[bridge["source"]]
                bridge["roots"]=[parent["id"]]
                if pattern=="descendant":
                    parent["roots"]=[v["source"],c["source"]]
                    v["roots"]=["third-party"]
                elif pattern!="separate":
                    parent["roots"]=[c["source"]]
                if pattern=="hidden":
                    parent["access"]="private"
                if pattern=="withdrawn":
                    parent["withdrawnOn"]="2026-11-20"
                if pattern=="future":
                    parent["recordedOn"]="2026-11-21"
                if pattern=="cycle":
                    parent["roots"]=[bridge["id"]]
                if pattern=="second":
                    a["evidence"].append({**adverse(a,"account","other"),"value":True})
                if pattern=="independent-second":
                    v["source"]="inventory-only"
                    a["evidence"].append({**adverse(a,"account","fresh"),"roots":["another-check"],"value":True})
                if pattern=="reverse":
                    for packet in b["packets"].values():
                        packet["evidence"].reverse()
                # The original second copy both inherits the same parent AND leaves
                # the PO relying on that source. The independent control splits both.
                gap=pattern in ("ancestor","withdrawn","cycle","second","reverse")
                self.assess(b,"seek-evidence" if gap else "human-review")

    def test_an_incompatible_record_cannot_be_offset(self):
        for change in ("same","day","different-waste","independent"):
            b=sample()
            for k in ("inventory","po"):
                b["packets"][k]["components"]=components.sample()
            p=b["packets"]["inventory"]["components"]
            if change=="day":
                p["producedOn"]="2026-10-29"
            elif change=="different-waste":
                for k in ("count","declaration"):
                    p["lots"][0][k]["priorAllocation"]+=2
                    p["lots"][0][k]["rejected"]-=2
            elif change=="independent":
                p["lots"][0]["count"].update(id="second",source="other-source",roots=["other-system"])
            self.assess(b,"hold-proposal" if change in ("day","different-waste") else "human-review")
