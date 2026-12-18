"""Live checks for the follow-on order. The original independent score stays frozen."""
import unittest

from wse.commerce import interface, server, service, service_examples, wire

HR, SEEK, HOLD = "human-review", "seek-evidence", "hold-proposal"
sample = service_examples.example


def record(p, key):
    return next(row for row in p["attestations"] if row["id"] == key)


class ServiceTest(unittest.TestCase):
    def test_terminal_local_and_visible_decisions(self):
        for name in service_examples.CASES:
            with self.subTest(name):
                packet = sample(name)
                result = service.review(packet)
                self.assertEqual(result, interface.run("service", name=name))
                # Browser posts this same wire format to a local loopback reviewer.
                request = dict(op="service-review",args=dict(packet=wire.canonical(packet).decode()))
                self.assertEqual(result, wire.decode(server.request(wire.canonical(request))))
                self.assertEqual(result["digest"], wire.sha({k:v for k,v in result.items() if k!="digest"}))
                self.assertFalse(any(result["permissions"].values()))
                self.assertFalse(any(result["prior"]["permissions"].values()))
                packet["attestations"].reverse()
                self.assertEqual(result, service.review(packet))

    def test_topics_are_distinct(self):
        for name, rights, use, handoff in [
            ("permitted","supported","supported",HR),
            ("idle-right","block","supported",HOLD),
            ("off-contract","supported","block",HOLD),
            ("amendment","conflict","supported",HOLD),
            ("activity","open","open",SEEK),
            ("use-only","open","supported",SEEK),
            ("other-slice","open","open",SEEK),
            ("echo","open","supported",SEEK),
            ("late","open","supported",SEEK),
            ("premature","open","supported",SEEK),
            ("interested","open","supported",SEEK),
            ("holder","supported","supported",HOLD),
            ("separate","supported","supported",HOLD),
        ]:
            with self.subTest(name):
                x=service.review(sample(name))
                a,b=(x["topics"][k] for k in ("rights","service"))
                self.assertEqual((a["state"],b["state"],x["handoff"]),(rights,use,handoff))
                for topic in (a,b):
                    self.assertEqual(bool(topic["nextRequests"]),topic["state"]!="supported")
                    self.assertEqual(len(topic["supportingPairs"])+len(topic["missingDays"]),8)

    def test_current_gate_never_uses_an_earlier_decision_to_authorize(self):
        p=sample("permitted")
        p["principal"]["roles"]["merchant"]["asOf"]="2026-12-16"
        record(p,"counterpart").update(known="2026-12-16",expires="2026-12-15")
        after=service.review(p)
        self.assertEqual(after["handoff"],"reassess")
        self.assertFalse(any(after["permissions"].values()))

    def test_visible_exceptions_survive_old_support_and_interested_parties(self):
        p=sample("amendment")
        entry=record(p,"amended")
        entry.update(role="reviewer",issuer="owner",expires="2026-12-12")
        t=service.review(p)["topics"]["rights"]
        self.assertEqual(t["state"],"conflict")
        self.assertTrue(t["exceptions"][0]["contradicted"])
        # The exception happened somewhere within an interval. A hole there
        # creates room for an exception even with support for all other days.
        record(p,"counterpart")["through"]="2026-12-06"
        t=service.review(p)["topics"]["rights"]
        self.assertEqual(t["state"],"block")
        self.assertFalse(t["exceptions"][0]["contradicted"])

    def test_future_and_withheld_produce_identical_output(self):
        p=sample("permitted")
        expected=wire.canonical(service.review(p))
        root=record(p,"counterpart")
        for i,delta in enumerate(({"access":"private"},{"known":"2026-12-15"})):
            p["attestations"].append(dict(root,**delta,id="SHADOW-"+str(i),finding="exception"))
            self.assertEqual(expected,wire.canonical(service.review(p)))

    def test_party_group_and_root_conflict(self):
        for field,party in (("issuer","customer"),("issuer","owner"),("issuer","reseller"),
                            ("issuer","affiliate"),("issuer","G-H"),("roots",["customer"]),
                            ("roots",["affiliate"]),("roots",["maker"]),("roots",["G-H"])):
            with self.subTest(field=field,party=party):
                p=sample("permitted")
                row=record(p,"assurance")
                alternative=dict(row,id="replacement")
                row[field]=party
                out=service.review(p)
                self.assertEqual(out["handoff"],SEEK)
                self.assertEqual(len(out["topics"]["service"]["checkInterestDays"]),8)
                self.assertEqual(out["topics"]["rights"]["state"],"supported")
                p["attestations"].append(alternative)
                self.assertEqual(service.review(p)["handoff"],HR)

    def test_deterministic_days_and_missing_one(self):
        p=sample("gap")
        t=service.review(p)["topics"]["rights"]
        self.assertEqual(t["missingDays"],["2026-12-04"])
        p["attestations"].extend(dict(record(p,"first"),id=key,
            **{"from":"2026-12-04","through":"2026-12-04"}) for key in ("z","a"))
        t=service.review(p)["topics"]["rights"]
        self.assertEqual(t["supportingPairs"][3]["reviewer"],"a")
        self.assertEqual(t["state"],"supported")

    def test_limits(self):
        p=sample("permitted")
        p["mandate"]["start"]="2026-11-08"
        self.assertEqual(service.review(p)["handoff"], SEEK)
        p["mandate"]["start"]="2026-11-07"
        with self.assertRaises(ValueError):
            service.review(p)
        for delta in ({"known":"not-a-date"},{"roots":["id","id"]},{"finding":"probably"},
                      {"access":"external"},{"id":"grant"},{"extra":"data"},{"through":"2026-11-30"}):
            p=sample("permitted")
            record(p,"assurance").update(delta)
            with self.assertRaises(ValueError):
                service.review(p)
        p=sample("permitted")
        p["attestations"].extend(dict(record(p,"counterpart"),id="add-"+str(i)) for i in range(124))
        with self.assertRaises(ValueError):
            service.review(p)

    def test_omission_cannot_be_detected_by_a_snapshot(self):
        p=sample("amendment")
        before=service.review(p)
        p["attestations"].remove(record(p,"amended"))
        after=service.review(p)
        self.assertEqual(before["reproducibility"]["binding"],after["reproducibility"]["binding"])
        self.assertNotEqual(before["digest"],after["digest"])
        self.assertEqual((before["handoff"],after["handoff"]),(HOLD,HR))
