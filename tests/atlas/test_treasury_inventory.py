"""Check the retained capabilities with synthetic facts and the actual local executables."""
from copy import deepcopy
import unittest

from research.treasury.inventory import PLAN, inventory, trace_rule
from wse import atlas, coverage, route
from wse.atlas_advance import revise
from wse.records import ROOT, digest, load


class TreasuryInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.observed = inventory(full_routes=True)
        cls.entries = atlas.catalog()
        cls.first = load(ROOT / "research/atlas/advance-reviewed.json")

    def test_distinct_denominators_and_versioned_sources(self):
        self.assertEqual(self.observed["catalogDate"], PLAN["catalogDate"])
        self.assertEqual(self.observed["directory"], dict(
            entries=957, templates=21, entriesWithChecks=344, lookupOnly=613, checks=744))
        self.assertEqual(self.observed["registry"], dict(
            rules=59, sourceVersions=48, readingVersions=58, readingsWithNamedPractitioner=0))
        snapshot = coverage.load_validated()
        self.assertEqual(coverage.desired_domains(snapshot), snapshot["document"]["domains"])
        memberships = [r for d in snapshot["domains"].values() for r in d["executableRuleIds"]]
        self.assertEqual(len(memberships), 113)
        self.assertEqual(set(memberships), snapshot["rules"].keys())
        for rule in set(memberships):
            with self.subTest(rule=rule):
                trace = trace_rule(snapshot, rule)
                self.assertTrue(trace["reading"]["version"] and trace["reading"]["proposition"])
                self.assertTrue(trace["sources"])
                for src in trace["sources"]:
                    self.assertTrue(src["issuer"] and src["authority"] and src["url"] and src["sourceVersion"])

    def test_registered_declarations_respond_to_evidence(self):
        domains = self.observed["domains"]
        self.assertEqual(PLAN["domains"].keys(), domains.keys())
        self.assertEqual(len(domains), 17)
        self.assertEqual(sum("registeredProbe" in d for d in domains.values()), 14)
        for key, row in domains.items():
            with self.subTest(domain=key):
                probe = PLAN["domains"][key]
                self.assertEqual([row[k] for k in PLAN["countFields"]], probe["counts"])
                if row["registeredRuleMemberships"]:
                    result = row["registeredProbe"]
                    self.assertIn(key, result["rule"]["domains"])
                    self.assertEqual(result["evaluations"], dict(
                        support="satisfied", missing="unresolved", adverse=probe["adverse"]))
                else:
                    source = row["directoryWitness"]["id"]
                    self.assertEqual(self.entries[source]["domain"], key)

    def test_directory_questions_use_recorded_judgments_and_grant_no_access(self):
        # Assign one negative answer for each topic and leave the other prompts unresolved.
        # Agent permission is a privacy template. It does not execute a registered AI rule.
        keys = ["digital-nist-ai-rmf.intended-use", "us-ear-732.end-use", "wse-agent-access.purpose"]
        ctx = dict(proposal="Simulated record review", entity="Example", site="Site-1",
                   period="2027", actionDate="2027-01-15")
        packet = atlas.start(ctx, [key.split(".")[0] for key in keys], self.entries)
        for key in keys:
            for lane, state in (("scope", "yes"), ("evidence", "no")):
                packet = atlas.record(packet, self.entries, key=key, lane=lane, state=state,
                                      recorded=PLAN["catalogDate"], reviewer="Test reviewer", ref="Fixture " + key)
        actual = route.evaluate(dict(version=route.REQUEST, expectedWorkflow="sources",
                                     packet=packet, cutoff=PLAN["catalogDate"]))
        self.assertEqual(set(actual["blocking"]), set(keys))
        self.assertIn("wse-agent-access.environment", actual["open"])
        self.assertEqual(actual["handoff"], "hold-proposal")
        self.assertFalse(any(actual["permissions"].values()))

    def test_all_native_examples_retain_action_owner_and_specific_reason(self):
        schema = load(ROOT / "docs/decision-route-v1.json")
        self.assertCountEqual(PLAN["routes"], schema["$defs"]["name"]["enum"])
        self.assertEqual({r["handoff"] for r in self.observed["routes"].values()},
                         {"reassess", "hold-proposal", "seek-evidence", "human-review"})
        for name, probe in PLAN["routes"].items():
            with self.subTest(route=name):
                raw = load(ROOT / probe["file"])
                packet = raw.get("packet", raw)
                self.assertEqual(packet.get("schema", packet.get("version")), probe["binding"])
                self.assertTrue((ROOT / probe["basis"]).is_file())
                result = self.observed["routes"][name]
                self.assertEqual(result["workflow"], name)
                for key in ("status", "handoff", "cutoff"):
                    self.assertEqual(result[key], probe[key])
                self.assertEqual(result["owner"][0], probe["owner"])
                self.assertEqual(result["permissions"], dict(approve=False, execute=False, publish=False))
                if result["status"] == "human-review":
                    self.assertFalse(result["open"] or result["blocking"] or result["manualSources"])
                else:
                    self.assertIn(probe["evidence"], result["blocking"] + result["open"])
                self.check_basis(name, probe["evidence"], result["native"], packet)

    def check_basis(self, name, key, native, packet):
        # A plausible handoff for the wrong reason still fails the audit.
        if name in {"supply", "decision"}:
            row, = [e for e in native["evidence"] if e["id"] == key]
            self.assertTrue(row["refs"] and row["sources"] and row["scope"])
            self.assertEqual((row["fit"], row["state"]),
                             ("matched", "no") if name == "supply" else ("withdrawn", "unknown"))
        elif name == "advance":
            amounts = native["advanceReview"]["exposure"]
            self.assertEqual((amounts["minimumExcessMinor"], amounts["guaranteeCreditedMinor"]), (1_000_000, 0))
            self.assertEqual(native["sources"][0]["sha256"], packet["sources"][0]["sha256"])
        elif name in {"acquisition", "bond", "capacity"}:
            source = {"acquisition": "waiver", "bond": "facilityDraw", "capacity": "cash"}[name]
            record = native["evidence"][source]
            latest, = record["latest"]
            self.assertIn(latest, packet["records"])
            self.assertEqual(record["fit"], "matched" if name == "capacity" else "withdrawn")
            if name == "capacity":
                self.assertEqual(native["policy"]["id"], "family-board/1")
                plan, = [r for r in native["alternatives"] if r["id"] == native["requestedAction"]]
                self.assertEqual(plan["shortfall"], 4)
            else:
                self.assertEqual(native["coverage"], "single-assumption-only")
        else:
            finding, = [r for r in native["findings"] if r["ruleId"] == key]
            if name == "match":
                self.assertEqual((native["policy"]["id"], finding["fit"]), ("scope-review/1", "matched"))
                row, = [r for r in finding["records"] if r["disposition"] == "current"]
                self.assertEqual(row["scope"]["purpose"], "model-training")
            else:
                self.assertEqual(finding["evidenceReview"]["fit"], "wrong-site")
                self.assertEqual(native["excludedLater"], 2)

    def test_buyer_source_identity_and_all_twelve_questions(self):
        entry = self.entries["wse-advance"]
        self.assertEqual(self.first["sources"], [atlas.pin(entry)])
        receipt, = load(ROOT / "research/atlas/advance-receipts.json")["observations"]
        source = (ROOT / receipt["path"]).read_bytes()
        self.assertEqual(digest(source), receipt["sha256"])
        for key in ("url", "edition"):
            self.assertEqual(entry[key], receipt[key])
        self.assertEqual(len(entry["checks"]), 12)
        mapped = {q for item in PLAN["layers"].values() for q in item["checks"]}
        self.assertEqual(mapped, {q["id"] for q in entry["checks"]})
        for check in entry["checks"]:
            self.assertIn("## " + check["locator"], source.decode())
        self.assertEqual(set(PLAN["layers"]), {
            "identity", "jurisdiction", "payment", "contract", "finance",
            "operations", "governance", "strategy", "evidence", "intent"})
        self.assertEqual(set(PLAN["families"]), {
            "supplier-advances", "capex", "supplier-qualification", "acquisition", "corporate-credit",
            "ai-agent-permission", "reporting", "strategy", "continuity", "family-succession"})
        for family in PLAN["families"].values():
            self.assertTrue(family["owner"] and family["gap"])
            self.assertTrue(set(family["relatedRoutes"]) <= PLAN["routes"].keys())

    def test_mandate_cannot_substitute_for_advance_evidence(self):
        # A sponsor declaration can identify shared dependencies. Rebinding the
        # original assertions to a changed mandate must fail.
        intent = load(ROOT / "research/atlas/intent.json")
        ctx = dict(self.first["context"], intent=intent)
        packet = atlas.start(ctx, [], self.entries)
        req = dict(version=route.REQUEST, expectedWorkflow="advance", packet=packet, cutoff=PLAN["catalogDate"])
        result = route.evaluate(req)
        self.assertEqual((result["handoff"], len(result["open"])), ("seek-evidence", 12))
        brief = result["native"]["decisionBrief"]
        self.assertEqual(brief["resilience"]["sharedDependencies"][0]["resource"], "fab-07")
        self.assertFalse(brief["resilience"]["independenceEstablished"])
        self.assertFalse(brief["authority"]["executionAuthorized"])
        packet["records"] = self.first["records"]
        with self.assertRaisesRegex(route.RouteError, "packet"):
            route.evaluate(req)

    def test_single_field_changes_reopen_the_exact_record_pairs(self):
        # Exercise ten independent replacements, including a guarantee-only change
        # that reopens the whole exposure group while gross exposure is unchanged.
        all_ids = {q["id"] for q in self.entries["wse-advance"]["checks"]}
        first = self.first["context"]["advances"][0]
        self.assertEqual(set(PLAN["reopenOn"]), first.keys() - {"recordedOn"})
        for field, keys in PLAN["reopenOn"].items():
            with self.subTest(field=field):
                replacement = deepcopy(first)
                replacement["recordedOn"] = "2026-12-15"
                if field == "exposure":
                    replacement["exposure"]["guaranteeRef"] = "changed-only"
                else:
                    replacement[field] = "changed-only"
                packet = revise(self.first, self.entries, replacement)
                report = atlas.assess(packet, self.entries, "2026-12-15", "2026-12-14")
                expected = all_ids if keys == "all" else set(keys)
                changed = {row["key"].split(".")[1] for row in report["comparison"]["changed"]}
                self.assertEqual(changed, expected)
                self.assertEqual(report["advanceReview"]["exposure"]["grossMinor"], 8_500_000)
                self.assertEqual(set(report["advanceReview"]["open"]), {"wse-advance." + k for k in expected})
                for finding in report["findings"]:
                    stale = finding["ruleId"].split(".")[1] in expected
                    self.assertEqual(finding["evaluation"], "unresolved" if stale else "satisfied")
                    for lane in ("scope", "evidence"):
                        review = finding[lane + "Review"]
                        self.assertEqual(review["fit"], "wrong-scope" if stale else "matched")
                        self.assertEqual(review["latest"], [r for r in self.first["records"]
                                                             if r["key"] == finding["ruleId"] and r["lane"] == lane])
