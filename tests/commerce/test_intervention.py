"""Developer controls for the trial. These are separate from the assessor's sealed work."""
from unittest import TestCase

from wse.commerce import intervention as trial
from wse.commerce.wire import sha

DAY = "2025-04-09"


def event(identifier, key, kind, value, channel="local", **kw):
    record = dict(id=identifier, key=key, kind=kind, value=value, channel=channel,
                  revision=0 if channel == "public" else 1, roots=["source-" + identifier],
                  readers=["exporter"], source="issuer-" + identifier, known="2025-04-01",
                  **{"from": "2025-04-01"}, through="2025-04-30", revoked=None)
    record.update(kw)
    return record


def sample():
    proposal = {k: "claimed-" + k for k in trial.TERMS}
    events = [event(k + v, k, v, proposal[k]) for k in proposal for v in ("statement", "independent")]
    events += [event("lic", "permission", "independent", "granted"),
               event("scope", "restriction", "independent", "clear")]
    return dict(version=trial.VERSION, id="LOT-22", proposal=proposal, revision=1, events=events,
                lastChangeOn="2025-03-30", optionThrough=DAY, riskLimitMinor=350_000,
                commitMinor=600_000, recoverableMinor=250_000, releasedMinor=80_000)


class DeveloperControls(TestCase):
    def scan(self, p, actor="exporter", condition="A", date=DAY):
        before = sha(p)
        result = trial.assess(p, date, actor, condition)
        self.assertEqual(sha(p), before)
        self.assertFalse(any(result["permissions"].values()))
        self.assertEqual(sha({k: v for k,v in result.items() if k != "digest"}), result["digest"])
        return result

    def test_local_equal_to_extended_if_same_inputs(self):
        p = sample()
        reports = [self.scan(p, condition=channel) for channel in "ABCD"]
        self.assertEqual([q["handoff"] for q in reports], [
            "human-review", "seek-evidence", "human-review", "human-review"])
        self.assertEqual(reports[0]["checks"], reports[3]["checks"])
        self.assertEqual(reports[1]["visible"], [])
        self.assertEqual(self.scan(p, "observer", "D")["visible"], [])
        p["events"][-1]["channel"] = "network"
        self.assertEqual(self.scan(p, condition="C")["open"], ["restriction"])
        self.assertFalse(self.scan(p, condition="D")["open"])

    def test_facts_that_cannot_be_seen_do_not_change_output(self):
        p = sample()
        v = self.scan(p)
        p["events"][-1]["revoked"] = "2025-04-10"
        p["events"].append(event("stop", "permission", "independent", "denied", known="2025-04-10"))
        p["events"].append(event("opp", "serial", "independent", "elsewhere", readers=["supplier"]))
        self.assertEqual(self.scan(p), v)
        later = self.scan(p, date="2025-04-10")
        self.assertEqual(later["blocking"], ["permission"])
        self.assertEqual(later["open"], ["restriction"])
        self.assertEqual(later["option"], "elapsed")
        self.assertEqual(self.scan(p, actor="supplier")["blocking"], ["serial"])
        p["events"][-1]["revision"] = 2
        self.assertEqual(self.scan(p, actor="supplier")["blocking"], [])

    def test_change_and_effort(self):
        p = sample()
        p["events"].append(event("rev", "watch", "independent", "change", "public",
                                 **{"from": "2025-04-09"}))
        self.assertEqual(self.scan(p)["open"], ["permission","restriction"])
        p["events"][-2]["known"] = DAY
        self.assertEqual(self.scan(p)["open"], ["permission"])
        p["events"][-3]["known"] = DAY
        p["events"].append(event("a", "alert", "statement", "reported", "public"))
        self.assertEqual(self.scan(p)["open"], ["alert"])
        p["events"][-1]["revoked"] = DAY
        self.assertEqual(self.scan(p)["handoff"], "human-review")
        p["events"][-2].update(key="restriction", value="barred")
        self.assertEqual(self.scan(p, actor="observer", condition="B")["blocking"], ["restriction"])

    def test_independence_opposition_and_unknown_proposal(self):
        for k in trial.TERMS:
            p = sample()
            def pair():
                return [e for e in p["events"] if e["key"] == k]
            a, b = pair()
            b["roots"].append(a["source"])
            self.assertEqual(self.scan(p)["open"], [k])
            a["value"] = "other"
            self.assertEqual(self.scan(p)["open"], [k])
            b["value"] = "other"
            self.assertEqual(self.scan(p)["blocking"], [k])
            p["proposal"][k] = None
            self.assertEqual(self.scan(p)["open"], [k])
            p["events"].append(event("diff", k, "independent", "different"))
            self.assertEqual(self.scan(p)["blocking"], [k])

    def test_premise_is_not_a_discovery(self):
        p = sample()
        self.assertEqual(self.scan(p)["roomMinor"], 0)
        p["recoverableMinor"] -= 1
        self.assertEqual(self.scan(p, condition="B")["blocking"], ["exposure"])
        p["recoverableMinor"] = None
        self.assertEqual(self.scan(p)["open"], ["exposure"])
        self.assertIsNone(self.scan(p)["exposureMinor"])

    def test_invalid_or_unknown_reviewer(self):
        for k, value in (("revision", True), ("recoverableMinor", 600_001), ("commitMinor", 0),
                         ("events", [False]), ("riskLimitMinor", 0.0), ("proposal", {})):
            with self.assertRaises(ValueError):
                self.scan({**sample(), k: value})
        with self.assertRaises(ValueError):
            self.scan(sample(), "unknown")
        with self.assertRaises(ValueError):
            self.scan(sample(), date="2024-10-25")
        for k, value in (("channel", {}),("key", []),("through","2025-02-29"),("revision",False),
                         ("readers",["exporter","exporter"]),("value",True),("source","!!")):
            p = sample()
            p["events"][0][k] = value
            with self.assertRaises(ValueError):
                self.scan(p)
