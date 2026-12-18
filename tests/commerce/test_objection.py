"""Advisory retention status, two-file input and visible clock boundaries."""
from copy import deepcopy
import io
import unittest

from wse.commerce import interface, objection, objection_examples, server, wire
from wse.commerce.__main__ import parser, execute
from tempfile import TemporaryDirectory
from pathlib import Path


class CustodianTests(unittest.TestCase):
    def test_scenes_equal_terminal_and_local_desk(self):
        records = {}
        for name in objection_examples.CASES:
            p,a = objection_examples.example(name)
            result = objection.review(p,a)
            records[name] = result
            self.assertEqual(interface.run("objection",name=name),result)
            request = dict(op="objection",args=dict(name=name))
            self.assertEqual(wire.decode(server.request(wire.canonical(request))),result)
            self.assertFalse(result["disclosure"]["onward"])
            self.assertFalse(any(result["permissions"].values()))
            self.assertEqual(set(result["history"]), {"stop","state"})
        digest=lambda key: records[key]["reproducibility"]["currentReviewSha256"]
        self.assertEqual(len({digest(x) for x in ("pending","resolved","reopened","removed","empty")}),1)
        self.assertEqual([r["handoff"] for r in records.values()].count("human-review"),2)
        self.assertEqual(records["removed"],records["other-scope"])
        self.assertEqual(records["pending"],records["another"])
        self.assertEqual(records["no-access"]["handoff"],"seek-evidence")
        self.assertEqual(records["incomplete"]["handoff"],"seek-evidence")
        self.assertEqual(records["unchanged"]["handoff"],"hold-proposal")
        self.assertEqual(records["empty"],records["resolved"])

    def test_custodian_never_shares_the_journal(self):
        p,a = objection_examples.example("removed")
        decision = wire.canonical(objection.review(p,a))
        for item in [a["digest"],a["case"],a["reviewer"],p["journal"]["events"][0]["ticket"]]:
            self.assertNotIn(item.encode(),decision)
        public = deepcopy(p)
        public["journal"] = None
        denied = objection.review(public,None)
        for key, value in [
            ("permit",False),("case","b"*32),("order","PO-EARLIER"),
            ("on","2026-12-13"),("on","2026-12-15"),("through","2026-12-14"),
            ("owner",a["reviewer"]),("recorder",a["reviewer"]),("digest","8"*64),
        ]:
            self.assertEqual(denied,objection.review(p,dict(a,**{key:value})))
        for op in ("objection-example","objection-anchor","objection-review"):
            with self.assertRaises(ValueError):
                server.request(wire.canonical({"op":op,"args":{"name":"visible"}}))

    def test_reopening_and_prior_approval(self):
        p,a = objection_examples.example("resolved")
        rows = p["journal"]["events"]
        def evaluate():
            a["digest"] = wire.sha(p["journal"])
            return objection.review(p,a)["history"]
        rows.extend([dict(rows[1],seq=4),dict(rows[2],seq=5,target=4)])
        self.assertEqual(evaluate(),{"state":"clear","stop":False})
        rows[-1]["target"] = 2
        self.assertEqual(evaluate(),{"state":"defective","stop":True})
        rows.pop()
        self.assertEqual(evaluate(),{"state":"outstanding","stop":True})
        # A fresh open after an earlier defect remains a stopping signal.
        rows.insert(0,dict(rows[0],day="2026-12-12",act="challenge",seq=1,ticket="1"*32))
        self.assertEqual(evaluate(),{"state":"defective","stop":True})
        del rows[1:]
        self.assertEqual(evaluate(),{"state":"defective","stop":False})

    def test_authority_is_separate_even_at_opening(self):
        p,a = objection_examples.example("visible")
        original = deepcopy(p)
        with self.assertRaises(ValueError):
            objection.open_ticket(p,dict(a, permit=False))
        e = objection.open_ticket(p,a)
        self.assertEqual(original,p)
        self.assertEqual(len(e["ticket"]),32)
        self.assertIsNone(e["binding"])
        self.assertEqual(e["act"],"object")
        self.assertEqual(e["actor"],a["recorder"])
        with self.assertRaises(ValueError):
            objection.open_ticket(*objection_examples.example("empty"))

    def test_wire_traps_and_two_distinct_paths(self):
        p,a = objection_examples.example("pending")
        for extras in (dict(seq=True),dict(target=0),dict(day="2026-02-29"),dict(actor=[]),
                       dict(ticket="00"*15),dict(act=["resolve"]),dict(binding="9"*63),
                       dict(sourceId="prohibited")):
            other=deepcopy(p)
            other["journal"]["events"][1].update(extras)
            with self.assertRaises(ValueError):
                objection.review(other,a)
        with self.assertRaises(ValueError):
            objection.review(p,dict(a,permit=1))
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"anchor"
            path.write_bytes(wire.canonical(a))
            args=parser().parse_args(["objection-review","-",str(path)])
            self.assertEqual(execute(args,io.BytesIO(wire.canonical(p))),wire.canonical(objection.review(p,a)))
            args=parser().parse_args(["objection-review","-","-"])
            with self.assertRaises(ValueError):
                execute(args,io.BytesIO(wire.canonical(p)))
