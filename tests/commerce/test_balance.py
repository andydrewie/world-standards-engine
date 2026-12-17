"""The line check is evidence about a single submitted balance. No grant, reservation or identity service."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from wse.commerce import allocations, balance, interface, server, wire
from tests.commerce.test_terminal import call


def receipt(data):
    return dict(version="holder-receipt/1",digest=wire.sha(data))


def submit(data):
    return allocations.review(data,receipt(data))


class Batch(TestCase):
    def test_choices(self):
        routes={
            "seek-evidence":"stale unconfirmed unverified-value restricted",
            "hold-proposal":"quantity value shared converted returned overlap denied second-limit new-user",
            "human-review":"alone released",
        }
        self.assertEqual(set(allocations.CHOICES),{i for rows in routes.values() for i in rows.split()})
        for method,names in routes.items():
            for name in names.split():
                with self.subTest(name):
                    obj=allocations.example(name)
                    prior=wire.canonical(obj)
                    report=submit(obj)
                    self.assertEqual(report["handoff"],method)
                    self.assertEqual(report["digest"],wire.sha({k:v for k,v in report.items() if k!="digest"}))
                    self.assertFalse(report["reservedByReview"] or report["priorityAssigned"])
                    self.assertFalse(any(report["permissions"].values()))
                    self.assertFalse(any(report["balance"]["permissions"].values()))
                    self.assertEqual(prior,wire.canonical(obj))

    def test_boundaries(self):
        report=submit(allocations.example("shared"))
        self.assertEqual(["human-review"]*2,[r["handoff"] for r in report["orders"]])
        self.assertTrue(all(m["fitsBoth"] for m in report["balance"]["individually"]))
        self.assertEqual(dict(units=800,cents=400_000_000),report["balance"]["supportedRemaining"])
        self.assertEqual(dict(units=801,cents=400_500_000),report["balance"]["requested"])
        cents=submit(allocations.example("value"))
        self.assertEqual(["limit.grant.cents"],cents["blocking"])
        self.assertEqual(cents["balance"]["limits"][0]["cents"]["over"],1)
        units=submit(allocations.example("quantity"))
        self.assertEqual(["limit.grant.units"],units["blocking"])
        self.assertEqual(units["balance"]["limits"][0]["units"]["over"],1)
        for mode in ("converted","returned"):
            self.assertEqual(report["balance"]["used"],submit(allocations.example(mode))["balance"]["used"])
        self.assertEqual(submit(allocations.example("released"))["balance"]["used"],dict(units=399,cents=199_500_000))

    def test_independent_book_and_omissions(self):
        original=allocations.example("shared")
        omitted=deepcopy(original)
        omitted["schedule"]["entries"]=[]
        with self.assertRaisesRegex(ValueError,"receipt mismatch"):
            allocations.review(omitted,receipt(original))
        # Defeats the control. A rewritten receipt can agree with an incomplete history.
        self.assertEqual("human-review",submit(omitted)["handoff"])
        omitted["schedule"]["complete"]=False
        self.assertEqual("seek-evidence",submit(omitted)["handoff"])
        original["examiner"]=original["holder"]
        result=submit(original)
        self.assertIn("independent-check",result["open"])
        self.assertEqual("hold-proposal",result["handoff"])

    def test_known_dates_and_decrement_basis(self):
        original=allocations.example("shared")
        s=original["schedule"]
        row=s["entries"].pop()
        first=balance.check(s)
        s["entries"]=[dict(row,known="2026-12-16")]
        self.assertEqual(balance.check(s),first)
        with self.assertRaisesRegex(ValueError,"cutoff snapshot"):
            submit(original)
        s["entries"]=[row]
        s["asOf"]="2026-12-16"
        with self.assertRaisesRegex(ValueError,"single current"):
            submit(original)
        s["asOf"]="2026-12-15"
        s["entries"][0]["day"]="2026-10-31"
        checked=submit(original)
        self.assertIn("shipment-outside-term.EN-1",checked["blocking"])
        self.assertIsNone(checked["balance"]["supportedRemaining"])
        fresh=allocations.example("alone")
        p=fresh["orders"][0]["proposal"]
        fresh["schedule"]["batch"][0]["cents"]=p["amountMinor"]+1
        outcome=submit(fresh)
        self.assertEqual(outcome["orders"][0]["invoiceAmountMinor"],400_000_000)
        self.assertEqual(outcome["orders"][0]["allocatedValueMinor"],400_000_001)
        self.assertEqual(outcome["blocking"],["limit.grant.cents"])

    def test_preserve_scope(self):
        fresh=allocations.example("alone")
        for path,value,expected in (
                ("schedule.batch", [dict(move="MOVE-18",units=799,cents=400_000_000)],"MOVE-18.quantity"),
                ("line.product","different","MOVE-18.scope"),("schedule.effective","2026-11-02","MOVE-18.licenseFrom")):
            obj=deepcopy(fresh)
            first,last=path.split(".")
            obj[first][last]=value
            self.assertIn(expected,submit(obj)["blocking"])
        x=submit(allocations.example("overlap"))
        self.assertEqual(x["blocking"],["MOVE-18.MOVE-19.serials"])
        self.assertEqual(submit(allocations.example("denied"))["handoff"],"hold-proposal")

    def test_malformed(self):
        for key,value in (("limits",[]),("asOf","2026-11-31"),("current",1),("complete",None)):
            obj=allocations.example("shared")
            obj["schedule"][key]=value
            with self.assertRaises(ValueError):
                submit(obj)
        for key in ("limits","entries","batch"):
            obj=allocations.example("alone")
            rows=obj["schedule"][key]
            rows.append(deepcopy(rows[0]))
            with self.assertRaises(ValueError):
                submit(obj)
        for key in ("units","cents"):
            for value in (0,True,10**12+1,0.01,"25"):
                s=allocations.example("alone")["schedule"]
                s["limits"][0][key]=value
                with self.assertRaises(ValueError):
                    balance.check(s)

    def test_shared_protocol(self):
        case="shared"
        packet=call("batch-example",case)
        saved=call("batch-register",case)
        cli=call("batch",case)
        with TemporaryDirectory() as d:
            r=Path(d)/"receipt.json"
            r.write_bytes(saved)
            self.assertEqual(cli,call("balance","-",str(r),raw=packet))
        p=json.dumps(wire.decode(packet),indent=2)
        reg=json.dumps(wire.decode(saved),indent=2)
        body=wire.canonical(dict(op="balance",args=dict(packet=p,register=reg)))
        self.assertEqual(cli.rstrip(),server.request(body))
        self.assertEqual(json.loads(cli),interface.run("balance",packet=p,register=reg))
        for lang,text in (("en","Hold this proposal"),("zh","暫停此提案")):
            self.assertIn(text,call("batch",case,"--brief",lang).decode())
        with self.assertRaisesRegex(ValueError,"duplicate"):
            interface.run("balance",packet=p,register='{"version":1,"version":1}')


if __name__=="__main__":
    from unittest import main
    main()
