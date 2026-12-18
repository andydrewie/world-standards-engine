"""A favorable intervening review is not a history.

Initial holder controls. Separate from the independent chronology exercise.
"""
import copy
import json
import unittest

from wse.commerce import engine, history_review as h, interface, library, server, terminal, wire


def pins(value):
    return list(map(wire.sha,value["packets"]))


def revised(*packets):
    result = {"version": h.VERSION, "packets": [library.case(v) for v in packets]}
    for i,v in enumerate(result["packets"],1):
        v["proposal"]["revision"] = i
    return result


class HolderReview(unittest.TestCase):
    def test_two_clear_adjacent_files_still_hide_spent_funds(self):
        f = h.fixture("gap")
        a, b, c = f["packets"]
        self.assertEqual(["human-review"]*2,[engine.compare(*pair)["handoff"] for pair in ((a,b),(b,c))])
        reviewed = h.assess(f,pins(f))
        self.assertEqual((reviewed["latestPair"],reviewed["handoff"]),("human-review","hold-proposal"))
        self.assertTrue(reviewed["historyChangedRoute"])
        self.assertEqual(reviewed["blockingHistory"],["invoice-balance"])
        self.assertEqual(reviewed["comparisons"][0]["prior"]["unpaidMinor"],3_499_999)
        self.assertEqual(reviewed["current"]["proposal"]["amountMinor"],3_500_000)
        self.assertFalse(any(reviewed["permissions"].values()))

    def test_avoid_permanently_stopping_later_satisfied_or_new_cases(self):
        for name in ("trim","correction"):
            f = h.fixture(name)
            seen = h.assess(f,pins(f))
            self.assertFalse(seen["unresolvedHistory"])
            self.assertEqual(seen["handoff"],"human-review")
        for label in ("advance","changed-user","denied","expired","opposed"):
            f = revised(label)
            seen = h.assess(f,pins(f))
            self.assertEqual(seen["current"]["handoff"],seen["handoff"])
            self.assertFalse(seen["comparisons"])
            self.assertFalse(any(seen["permissions"].values()))
        f = revised("export","new-use","cloud")
        cloud = h.assess(f,pins(f))
        # The account review leaves a separate license restriction.
        self.assertEqual(cloud["handoff"],"hold-proposal")
        self.assertIn("ear.cloud",cloud["current"]["blocking"])
        payee = revised("advance","payee","payee-mandate","payee-verified")
        self.assertEqual(h.assess(payee,pins(payee))["handoff"],"human-review")

    def test_expiry_discovered_after_the_supporting_file(self):
        from wse.commerce.examples import document
        f = revised("export","expired","export")
        rev = h.assess(f,pins(f))
        self.assertEqual(rev["handoff"], "seek-evidence")
        self.assertIn("license",rev["openHistory"])
        # Use separate dates for new factual support. Use the prior day for
        # the first two orders so all trading dates are inside the profile.
        for packet in f["packets"][:2]:
            packet["asOf"]=packet["actionDate"]="2026-12-14"
            if packet["proposal"]["revision"] == 2:
                packet["regulatory"]["licenseThrough"]="2026-12-13"
            document(packet,issue=packet["asOf"])
        for e in f["packets"][1]["evidence"]:
            if e["link"]=="license":
                e["validThrough"]="2026-12-13"
        document(f["packets"][2], issue="2026-12-15")
        now = h.assess(f,pins(f))
        self.assertEqual(now["handoff"],"human-review")
        self.assertFalse(now["unresolvedHistory"])

    def test_ordered_external_register(self):
        a = h.fixture("gap")
        g = pins(a)
        for wrong in ([],g[:-1],g[1:],sorted(g,reverse=(g==sorted(g))),g+[g[-1]],["G"*64,*g[1:]],
                      [True,*g[1:]],"string",{},None):
            with self.assertRaises(ValueError):
                h.assess(a,wrong)
        for path, v in [(("proposal","id"),"DIFFERENT"),(("proposal","revision"),1),(("asOf",),"2026-12-13")]:
            r = copy.deepcopy(a)
            row = r["packets"][1]
            for field in path[:-1]:
                row=row[field]
            row[path[-1]]=v
            with self.assertRaises(ValueError):
                h.assess(r,pins(r))
        with self.assertRaises(ValueError):
            h.assess(dict(a, trust=True),g)

    def test_register_can_lie(self):
        f = h.fixture("gap")
        only_last_two = dict(f,packets=f["packets"][1:])
        with self.assertRaises(ValueError):
            h.assess(only_last_two,pins(f))
        # Explicitly retain the failure when BOTH books and the purported anchor change.
        self.assertEqual(h.assess(only_last_two,pins(only_last_two))["handoff"],"human-review")

    def test_local_reader_and_empty_damaged_record(self):
        f = h.fixture("gap")
        params = dict(packet=json.dumps(f),register=json.dumps(pins(f)))
        x = interface.run("reconcile",**params)
        self.assertEqual(x,interface.run("sequence",name="gap"))
        req = dict(op="reconcile",args=params)
        self.assertEqual(wire.decode(server.request(wire.canonical(req))),x)
        for lang in ("en","zh"):
            self.assertIn("34,999.99","\n".join(terminal.brief("reconcile",x,lang)))
        for field in ("packet","register"):
            broken = dict(params)
            broken[field] = '{"bad":1,"bad":2}'
            with self.assertRaises(ValueError):
                interface.run("reconcile",**broken)
        for bad in ([],[{}],[{}]*(h.MAX_REVISIONS+1)):
            with self.assertRaises(ValueError):
                h.assess(dict(f,packets=bad),list(map(wire.sha,bad)))
