import copy
import unittest

from wse.commerce import draw, interface, server, wire
from wse.commerce.draw_examples import CASES, example


def get(p,key):
    return next(row for row in p["evidence"] if row["field"]==key)


class ClusterDraw(unittest.TestCase):
    def test_modes(self):
        for name in CASES:
            packet=example(name)
            result=draw.review(packet)
            self.assertFalse(any(result["permissions"].values()))
            request=dict(op="draw-review", args=dict(packet=wire.canonical(packet).decode()))
            self.assertEqual(result,wire.decode(server.request(wire.canonical(request))))
            self.assertEqual(result,interface.run("draw",name=name))
            self.assertEqual(result["digest"],wire.sha({k:v for k,v in result.items() if k!="digest"}))
            packet["clusters"].reverse()
            packet["evidence"].reverse()
            self.assertEqual(result,draw.review(packet))

    def test_opposing_facts_and_earlier_views(self):
        p=example("conflict")
        original=draw.review(p)["original"]
        self.assertEqual(original["handoff"],"human-review")
        q=copy.deepcopy(p)
        q["asOf"]="2026-06-09"
        q["evidence"].pop()
        p["asOf"]=q["asOf"]
        self.assertEqual(draw.review(p),draw.review(q))
        p["asOf"]="2026-06-10"
        r=draw.review(p)
        self.assertEqual("hold-proposal",r["reconstructed"]["handoff"])
        self.assertEqual(original,r["original"])
        self.assertIn("acceptance.A",r["reconsidered"])
        p["evidence"][-1]["happened"]="2026-06-10"
        self.assertEqual(draw.review(p)["reconstructed"]["handoff"],"human-review")

    def test_other_terms_and_agreement(self):
        for name in ("lien","insurance","power"):
            p=example(name)
            self.assertEqual(draw.review(p)["original"]["handoff"],"seek-evidence")
        for name in ("partial","ordinary"):
            p=example(name)
            get(p,"insurance-file")["state"]="no"
            self.assertEqual(draw.review(p)["original"]["blocking"],["insurance-file"])
            self.assertEqual(draw.review(p)["original"]["handoff"],"hold-proposal")
        p=example("partial")
        p["evidence"].append(dict(get(p,"title"),field="power",state="no",id="I1"))
        self.assertEqual(draw.review(p)["original"]["handoff"],"human-review")

    def test_bounds(self):
        p=example("unread")
        first=draw.review(p)
        self.assertEqual(first["original"]["handoff"],"seek-evidence")
        self.assertEqual(first["original"]["possibleMinor"],144000000)
        row=get(p,"acceptance.B")
        row.update(state="yes",id="HIDDEN")
        self.assertEqual(first,draw.review(p))
        row["access"]="review"
        self.assertEqual(draw.review(p)["original"]["handoff"],"human-review")
        p["amountMinor"]=144000001
        p["clusters"][0]["priceMinor"]+=1
        self.assertEqual(draw.review(p)["original"]["certainExcessMinor"],1)
        self.assertEqual(draw.review(p)["original"]["handoff"],"hold-proposal")

    def test_delivery_windows(self):
        p=example("confirmed")
        for d,state in [("05","pending"),("06","due"),("07","overdue"),("08","timely")]:
            p["asOf"]="2026-07-"+d
            r=draw.review(p)["filings"][0]
            self.assertEqual(r["dueOn"],"2026-07-06")
            self.assertEqual(r["state"],state)
            self.assertEqual(r["knownAfterDue"],True if d=="08" else None)
        p["evidence"].append(dict(get(p,"report"),state="no",id="FOUR"))
        r=draw.review(p)["filings"][0]
        self.assertEqual(r["state"],"conflict")
        self.assertIsNone(r["knownAfterDue"])
        p["drawn"]=False
        self.assertFalse(draw.review(p)["filings"])
        p=example("ordinary")
        r,=draw.review(p)["filings"]
        self.assertEqual((r["id"],r["state"],r["dueOn"]),("rack","late","2026-08-03"))

    def test_malformed(self):
        for change in (dict(drawn=1),dict(version=0),dict(amountMinor=True),
                       dict(asOf="2026-001-40"),dict(authorization=True),dict(route="direct")):
            with self.assertRaises(ValueError):
                draw.review(dict(example("partial"),**change))
        p=example("partial")
        p["evidence"].append(dict(get(p,"title"),id="Z",field="acceptance.UNKNOWN"))
        with self.assertRaises(ValueError):
            draw.review(p)
        with self.assertRaises(ValueError):
            interface.run("draw-review",packet='{"id":"I","id":"I"}')
