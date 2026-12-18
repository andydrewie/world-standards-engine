"""Local journal tests. Independent, separately frozen clients live in research."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import sqlite3

from wse.commerce import lender, lender_examples, pending as db, pending_demo as demo, wire

class ReviewQueue(TestCase):
    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name)/"queue.sqlite"
        self.items=demo.example("shared")
        self.anchor=db.create(self.path,self.items)

    def test_compare_and_retry(self):
        first,second=self.items
        a=db.submit(self.path,self.anchor,first,expected_head=self.anchor)
        self.assertEqual(a["handoff"],"human-review")
        self.assertEqual(a["debit"],dict(units=800,cents=400_000_000))
        self.assertFalse(a["operationalReservation"])
        self.assertRaises(ValueError,db.submit,self.path,self.anchor,second,expected_head=self.anchor)
        b=db.submit(self.path,self.anchor,second,expected_head=a["digest"])
        self.assertEqual(b["previous"],a["digest"])
        self.assertEqual((b["individualHandoff"],b["handoff"]),("human-review","hold-proposal"))
        self.assertEqual(set(b["blocking"]),{"joint.grant.units","joint.grant.cents"})
        self.assertEqual(b["debit"],db.EMPTY)
        self.assertEqual(a,db.submit(self.path,self.anchor,first))
        trail=db.audit(self.path,self.anchor,b["digest"])
        self.assertEqual(trail["pending"],a["debit"])
        self.assertEqual(trail["entries"],[a,b])
        self.assertFalse(any(any(x["permissions"].values()) for x in [a,b,trail]))

    def test_sealed_population(self):
        rejected=deepcopy(self.items[0])
        rejected["packet"]["schedule"]["limits"][0]["units"]+=2
        rejected["receipt"]["digest"]=wire.sha(rejected["packet"])
        self.assertRaises(ValueError, db.submit,self.path,self.anchor,rejected)
        self.assertRaises(ValueError, db.create,self.path.with_name("different"),[rejected,self.items[1]])
        self.assertRaises(ValueError, db.submit,self.path,"b"*64,self.items[0])
        self.assertRaises(FileExistsError, db.create,self.path,self.items)
        self.assertEqual(db.audit(self.path,self.anchor)["entries"],[])

    def test_integrity_and_rollback(self):
        a=db.submit(self.path,self.anchor,self.items[0])
        b=db.submit(self.path,self.anchor,self.items[1])
        with sqlite3.connect(self.path) as sql:
            sql.execute("DELETE FROM history WHERE seq=2")
        # A valid earlier prefix is indistinguishable from deletion to an unanchored observer.
        self.assertEqual(db.audit(self.path,self.anchor)["entries"],[a])
        self.assertRaises(ValueError,db.audit,self.path,self.anchor,b["digest"])
        with sqlite3.connect(self.path) as sql:
            sql.execute("UPDATE history SET body=X'0001'")
        self.assertRaises(ValueError,db.audit,self.path,self.anchor)
        self.assertRaises(ValueError,db.submit,self.path,self.anchor,self.items[1])

    def test_roll_back_when_writer_fails(self):
        # The only inserted row in this transaction is never committed.
        with self.assertRaises(InterruptedError):
            with db._session(self.path,True) as sql:
                sql.execute("INSERT INTO history VALUES(1,'A',X'0001')")
                raise InterruptedError()
        self.assertEqual(db.audit(self.path,self.anchor)["head"],self.anchor)
        self.assertEqual(db.submit(self.path,self.anchor,self.items[1])["sequence"],1)

    def test_cost_of_priority_and_remaining_boundaries(self):
        for name in demo.CASES:
            with self.subTest(name=name):
                r=demo.compare(name)
                self.assertEqual(r["digest"],wire.sha({k:v for k,v in r.items() if k!="digest"}))
                self.assertIsNone(r["selection"])
                self.assertFalse(any(r["permissions"].values()))
                for run in r["serial"]:
                    self.assertEqual(len(run["admitted"]),2 if name=="released" else 1)
                    self.assertEqual(run["admitted"][0],"B" if name=="copied" else run["order"][0])
                    self.assertFalse(run["retryChanged"])
                if name=="shared":
                    self.assertEqual([p["byOrderMinor"]["AB"]-p["byOrderMinor"]["BA"] for p in
                                       r["sensitivity"]],[1_850_000,-3_000_000])
                if name=="duplicate":
                    self.assertIn("duplicate.shipment",r["serial"][0]["entries"][1]["blocking"])
                if name=="overlap":
                    self.assertIn("duplicate.serial",r["serial"][0]["entries"][1]["blocking"])
                if name=="value":
                    self.assertEqual(r["stale"]["limits"][0]["excess"],dict(units=0,cents=1))

    def test_two_minutes_apart(self):
        before,after=(lender_examples.example(n,"12:01") for n in ("minute-before","minute-after"))
        for case in before,after:
            t=lender.review(case)
            self.assertFalse(t["settlementKnown"])
            self.assertEqual((t["minutesToDeadline"],t["handoff"]),(59,"hold-proposal"))
            self.assertEqual(lender.review(dict(case,at="13:10"))["settlement"]["wire"],"12:00")
        self.assertEqual([lender.review(dict(case,at="11:59"))["handoff"] for case in (before,after)],
                         ["hold-proposal","human-review"])
