"""Independent decision challenges from 7daad1e. Run at repository root."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from wse.commitment import assess, evidence, example
from wse.followthrough import reopen, start, step

FROZEN = "1117d7c1b0254e9db0292928024551f92f989c511eb5d6afe1ae6c98c298aebb"


def one(items, key, value):
    row, = (x for x in items if x[key] == value)
    return row


def plan(a, option="relay"):
    return one(a["alternatives"], "id", option)


def finding(a, key, option="relay"):
    return one(plan(a, option)["findings"], "ruleId", key)


def latest(doc):
    return doc["versions"][-1]["assessment"]


def exercise(body="board", *, community=False, day=690, completion="2027-02-03"):
    """Issue a hypothetical contingency package with newly scoped simulated records."""
    p = example()
    basis = {"manager": "Written delegation, only within Annex D",
             "board": "Operating schedule B, ordinary board matter",
             "shareholders": "Reserved by the assumed articles, clause R"}
    p.update(id="SYN-AIR", action="Activate an existing standby packaging module under the approved operating envelope.",
             owner="Facilities lead", objectives="Deliver the sample batch before commissioning ends.",
             date="2027-01-15", target="2027-02-03", route=body, basis="SYN " + basis[body],
             preference="cost", records=[])
    o = one(p["options"], "id", "relay")
    o.update(label="Standby module", days=19, low=4_000_000, high=4_400_000,
             transfer=False, grant=None, community=community)
    o["labor"].update(day=day, month=2600, staff=100)
    o["environment"].update(deadline="2027-02-08", revised=None, completion=completion)
    for key in ("demand", "funding", "utilities", "safety", "customer", "governance",
                "labor.roster", "labor.unionConsent", "labor.announcement", "environment.baseline"):
        p["records"].append(evidence(p, "relay", key, "yes", "SYN review " + key))
    return p


def consent(p, state="yes", date="2026-12-14"):
    new = deepcopy(p)
    new["cutoff"] = date
    new["records"].append(evidence(new, "relay", "customer", state, "SYN buyer rider " + date))
    return new


def revise(doc, p):
    return step(doc, {"type": "revise", "proposal": p, "reason": "Recheck the buyer delivery rider"})


DISSENT = dict(type="challenge", target="relay/customer", kind="dissent", author="Cost lead",
               text="Reserve shifts are irreversible if the buyer moves the order.")
CHOICE = dict(type="resolve", option="relay", body="board", state="conditional", owner="Contracts lead",
              text="Reserve the second crew subject to buyer sign-off.",
              condition="Check the acceptance rider against the signed order.", due="2027-01-10")
DONE = dict(type="fulfill", ref="SYN order comparison", recorded="2027-01-01")


class Expansion(unittest.TestCase):
    def test_C01_scope(self):
        a = assess(example())
        self.assertCountEqual([o["id"] for o in a["alternatives"]], ["rush", "relay", "phased"])
        self.assertEqual(len({o["slack"] for o in a["alternatives"]}), 3)
        states = set()
        for o in a["alternatives"]:
            self.assertEqual({f["area"] for f in o["findings"]},
                             {"commercial", "finance", "people", "operations", "environment",
                              "technology", "customers", "authority"})
            for f in o["findings"]:
                states.add(f["coverage"])
                if f["coverage"] == "excluded":
                    self.assertEqual(len(f["why"]), 2)
                    self.assertTrue(all(t.strip() for t in f["why"]))
                if f["coverage"] == "outside":
                    self.assertNotIn(o["id"], a["recommendation"]["eligibleIds"])
        self.assertTrue({"assessed", "outside", "excluded"} <= states, states)
        self.assertIn("relay", assess(exercise())["recommendation"]["eligibleIds"])
        self.assertNotIn("relay", assess(exercise(community=True))["recommendation"]["eligibleIds"])

    def test_C02_inclusive_deadline(self):
        on_time = assess(exercise())
        self.assertEqual(plan(on_time)["slack"], 0)
        self.assertEqual(finding(on_time, "delivery")["evaluation"], "satisfied")
        # Nominal delivery is 19 days after 15 Jan, but a mandatory milestone slips.
        late = assess(exercise("manager", completion="2027-02-04"))
        self.assertEqual(plan(late)["slack"], -1)
        self.assertEqual(finding(late, "delivery")["evaluation"], "blocked")
        self.assertNotIn("relay", late["recommendation"]["eligibleIds"])

    def test_C03_funding(self):
        p = consent(example())
        p["records"] = [r for r in p["records"] if (r["option"], r["key"]) != ("relay", "funding")]
        a = assess(p)
        self.assertEqual(a["finance"]["assets"]["value"], "7932842500000")
        self.assertEqual(a["finance"]["assets"]["boundary"], "FY2025 consolidated group")
        self.assertEqual(finding(a, "funding")["coverage"], "missing")
        self.assertEqual(finding(a, "funding")["evaluation"], "unresolved")
        self.assertNotIn("relay", a["recommendation"]["eligibleIds"])

    def test_C04_contradiction(self):
        p = consent(example())
        p["records"].append(evidence(p, "relay", "customer", "no", "SYN contrary rider"))
        a = assess(p)
        self.assertEqual(finding(a, "customer")["coverage"], "conflict")
        self.assertNotIn("relay", a["recommendation"]["eligibleIds"])
        self.assertNotEqual(a["recommendation"]["alternativeId"], "relay")

    def test_C05_scope(self):
        for mismatch in ({"site": "Other site"}, {"entity": "47217677"}):
            with self.subTest(**mismatch):
                p = consent(example())
                p["records"][-1].update(mismatch)
                try:
                    a = assess(p)
                except ValueError:
                    continue
                self.assertEqual(finding(a, "customer")["coverage"], "missing")
                self.assertNotIn("relay", a["recommendation"]["eligibleIds"])

    def test_C06_day_limit(self):
        self.assertEqual(assess(exercise(day=720))["recommendation"]["alternativeId"], "relay")
        a = assess(exercise(day=721))
        self.assertEqual(finding(a, "labor.day")["evaluation"], "blocked")
        self.assertNotIn("relay", a["recommendation"]["eligibleIds"])
        self.assertNotEqual(a["recommendation"]["alternativeId"], "relay")

    def test_C07_route(self):
        for body in ("manager", "board", "shareholders"):
            with self.subTest(body=body):
                p = exercise(body)
                a = assess(p)
                self.assertEqual(a["route"]["body"], body)
                self.assertEqual(finding(a, "governance")["evaluation"], "satisfied")
                self.assertIs(a["executionAuthorized"], False)
                p["basis"] = "SYN replacement articles and changed authority matrix"
                self.assertEqual(finding(assess(p), "governance")["evaluation"], "unresolved")

    def test_C08_consent(self):
        d = step(start(example()), CHOICE)
        self.assertEqual(finding(latest(d), "environment.deadline")["evaluation"], "satisfied")
        self.assertEqual(finding(latest(d), "customer")["coverage"], "missing")
        self.assertNotIn("relay", latest(d)["recommendation"]["eligibleIds"])
        self.assertIs(d["executionAuthorized"], False)
        # Checking a rider and receiving consent are separate assertions.
        self.assertEqual(finding(latest(step(d, DONE)), "customer")["coverage"], "missing")

    def test_C09_qualified_support(self):
        p = example()
        a = assess(p)
        b = assess(consent(p))
        self.assertEqual(finding(a, "customer")["coverage"], "missing")
        self.assertEqual(finding(b, "customer")["evaluation"], "satisfied")
        self.assertIn("relay", b["recommendation"]["eligibleIds"])
        self.assertEqual(b["recommendation"]["alternativeId"], "relay")
        for other in ("rush", "phased"):
            self.assertEqual(plan(a, other)["findings"], plan(b, other)["findings"])
        self.assertIs(b["executionAuthorized"], False)

    def test_C10_record(self):
        original = example()
        d = step(step(start(original), DISSENT), CHOICE)
        revised = deepcopy(original)
        revised["cutoff"] = "2026-12-14"
        revised["target"] = "2027-01-31"
        after = reopen(revise(d, revised))
        self.assertEqual(after["versions"][0], d["versions"][0])
        self.assertEqual(after["versions"][1]["proposal"]["target"], "2027-01-31")
        self.assertEqual(after["decision"]["version"], 1)
        for k in ("text", "condition", "body", "option", "owner", "due"):
            self.assertEqual(after["decision"][k], CHOICE[k])
        self.assertIn(DISSENT, after["events"])
        self.assertIn("relay/delivery", after["reopen"])

    def test_C11_withdrawal(self):
        p = consent(example())
        d = step(start(p), CHOICE)
        a = latest(d)
        self.assertIn("relay", a["recommendation"]["eligibleIds"])
        after = revise(d, consent(p, "withdrawn", "2026-12-15"))
        b = latest(after)
        self.assertNotIn("relay", b["recommendation"]["eligibleIds"])
        self.assertEqual(finding(b, "customer")["coverage"], "missing")
        self.assertEqual(after["reopen"], ["relay/customer"])
        self.assertIs(after["needsReview"], True)
        self.assertEqual(after["versions"][0], d["versions"][0])
        for other in ("rush", "phased"):
            self.assertEqual(plan(a, other)["findings"], plan(b, other)["findings"])
            self.assertFalse(any(k.startswith(other + "/") for k in after["reopen"]))

    def test_C12_observation(self):
        d = step(step(start(consent(example())), CHOICE), DONE)
        v = deepcopy(d["versions"])
        after = step(d, {"type": "observe", "ref": "SYN receiving log", "recorded": "2027-03-01",
                         "delivered": "2027-02-22", "spent": 800_000_000})
        self.assertEqual(after["versions"], v)
        self.assertEqual(after["observations"][-1]["spent"], 800_000_000)
        self.assertEqual(after["observations"][-1]["delivered"], "2027-02-22")
        self.assertEqual(after["observations"][-1]["aboveHigh"], 90_000_000)
        self.assertEqual(after["observations"][-1]["vsTarget"], 17)
        self.assertEqual(after["observations"][-1]["vsPlan"], 18)
        self.assertIs(after["needsReview"], True)
        self.assertIn("relay/delivery", after["reopen"])
        self.assertIn("relay/funding", after["reopen"])
        self.assertNotIn("relay/labor.day", after["reopen"])

    def test_C13_replay(self):
        initial = start(example())
        first = deepcopy(initial)
        later = consent(example())
        d = revise(initial, later)
        earlier = dict(later, cutoff="2026-12-12")
        self.assertEqual(finding(assess(earlier), "customer")["coverage"], "missing")
        self.assertEqual(finding(latest(d), "customer")["evaluation"], "satisfied")
        self.assertEqual(reopen(initial), first)
        self.assertEqual(d["versions"][0], first["versions"][0])
        self.assertEqual(reopen(deepcopy(d)), d)
        tampered = deepcopy(d)
        finding(tampered["versions"][0]["assessment"], "customer")["evaluation"] = "satisfied"
        with self.assertRaises(ValueError):
            reopen(tampered)

    def test_C14_boundary(self):
        d = step(step(start(consent(example())), CHOICE), DONE)
        self.assertEqual(d["decision"]["receipt"]["ref"], "SYN order comparison")
        self.assertFalse(d["decision"]["openAtMeeting"])
        self.assertIn("relay", latest(d)["recommendation"]["eligibleIds"])
        self.assertIs(d["executionAuthorized"], False)
        self.assertIs(latest(d)["executionAuthorized"], False)


if __name__ == "__main__":
    if sha256((HERE / "challenges.md").read_bytes()).hexdigest() != FROZEN:
        sys.exit("Challenge definition changed")
    cases = unittest.defaultTestLoader.getTestCaseNames(Expansion)
    if [s.split("_")[1] for s in cases] != [f"C{i:02}" for i in range(1, 15)]:
        sys.exit("Expected C01–C14 exactly once")
    unittest.main(verbosity=2)
