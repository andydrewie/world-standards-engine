"""Adversarial regressions outside the original 14, including two missed blockers."""
import unittest

from wse.commitment import assess, evidence, example
from wse.followthrough import start, step


def relay(a):
    opt, = (o for o in a["alternatives"] if o["id"] == "relay")
    return opt, {f["ruleId"]: f for f in opt["findings"]}


def supported():
    p = example()
    p["cutoff"] = "2026-12-14"
    p["records"].append(evidence(p, "relay", "customer", "yes", "SYN / signed scope"))
    return p


class Review(unittest.TestCase):
    def test_partial_dates(self):
        # Start 15 Jan. The 5 Feb target is 21 elapsed days away, inclusive.
        # We know a miss when either prerequisite runs late. Exact lateness
        # still cannot be known without the other completion date.
        for days, water, status, slack in (
            (None, "2027-02-06", "blocked", None),
            (50, None, "blocked", None),
            (None, "2027-02-05", "unresolved", None),
            (21, None, "unresolved", None),
            (None, None, "unresolved", None),
            (21, "2027-02-05", "satisfied", 0),
            (22, "2027-02-04", "blocked", -1),
            (20, "2027-02-06", "blocked", -1),
        ):
            with self.subTest(days=days, water=water):
                p = example()
                partner = next(o for o in p["options"] if o["id"] == "relay")
                partner["days"] = days
                partner["environment"]["completion"] = water
                o, f = relay(assess(p))
                self.assertEqual(f["delivery"]["evaluation"], status)
                self.assertEqual(o["slack"], slack)
                if slack is None:
                    self.assertIsNone(o["finish"])
                if status == "blocked":
                    self.assertEqual(o["status"], "blocked-under-assessed-rules")

    def test_new_recipient(self):
        p = supported()
        initial = start(p)
        partner = next(o for o in p["options"] if o["id"] == "relay")
        partner["grant"] = "P7 rev C · Partner J, Taiwan site 8 · pilot batches 1–2 · 15 Jan–5 Feb 2027"
        revised = step(initial, dict(type="revise", proposal=p, reason="Change the sublicense recipient"))
        _, before = relay(initial["versions"][0]["assessment"])
        _, after = relay(revised["versions"][1]["assessment"])
        for key in ("rights.provenance", "rights.license", "rights.ownerConsent", "customer", "governance"):
            self.assertEqual(before[key]["evaluation"], "satisfied")
            self.assertEqual(after[key]["evaluation"], "unresolved")
            self.assertEqual(after[key]["support"][0]["fit"], "wrong-scope")
        for key in ("labor.roster", "funding", "environment.deadline"):
            self.assertEqual(before[key], after[key])

    def test_wrong_body_or_unreviewed_route(self):
        p = supported()
        event = dict(type="resolve", option="relay", body="manager", state="conditional",
                     text="Reserve the partner line.", condition="Recheck the retest slot.",
                     owner="SYN reviewer", due="2027-01-10")
        # A manager cannot record a board resolution. Merely editing the route
        # to fit the speaker invalidates the earlier governance review.
        with self.assertRaisesRegex(ValueError, "body"):
            step(start(p), event)
        p["route"] = "manager"
        with self.assertRaisesRegex(ValueError, "route"):
            step(start(p), event)

    def test_earliest_possible_delivery(self):
        p = example()
        p["target"] = "2027-01-14"  # Before the 15 Jan start.
        partner = next(o for o in p["options"] if o["id"] == "relay")
        partner["days"] = partner["environment"]["completion"] = None
        o, f = relay(assess(p))
        self.assertEqual(f["delivery"]["evaluation"], "blocked")
        self.assertIsNone(o["slack"])
        self.assertIsNone(o["finish"])

    def test_unsupported_and_unknown_are_distinct(self):
        for family in ("labor", "environment"):
            for ordinary, expected in ((False, "outside"), (None, "missing")):
                with self.subTest(family=family, ordinary=ordinary):
                    p = supported()
                    partner = next(o for o in p["options"] if o["id"] == "relay")
                    partner[family]["ordinary"] = ordinary
                    o, f = relay(assess(p))
                    self.assertEqual(o["status"], "review-required")
                    self.assertEqual(f[family + ".boundary"]["coverage"], expected)
                    self.assertEqual(f["funding"]["evaluation"], "satisfied")
        p = supported()
        p["entity"] = "47217677"  # Supported employer, outside the EIA actor list.
        _, f = relay(assess(p))
        self.assertEqual(f["environment.boundary"]["coverage"], "outside")
        self.assertEqual(f["labor.boundary"]["evaluation"], "satisfied")
        self.assertEqual(f["funding"]["coverage"], "missing")
