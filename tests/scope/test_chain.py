"""Adverse controls for research/chain/acceptance.md and packaging-control.md."""

from copy import deepcopy
import unittest

from research.chain.scenarios import CASE, baseline, cases, change, event
from wse import chain
from wse.records import ROOT, canonical, decode_json, digest, load


READY = "ready-within-assessed-scope"
REVIEW = "review-required"
BLOCKED = "blocked-under-assessed-rules"


def last(review):
    return review["history"][-1]


def gaps(result):
    return {request["id"] for request in result["requests"]}


def reseal(packet):
    """A new transport checksum must not bypass historical evaluation."""
    packet["checksum"] = digest(canonical({k: v for k, v in packet.items() if k != "checksum"}))
    return packet


class ChainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = cases()
        cls.base = cls.runs["base"]["packet"]

    def test_neutral_blank_order_requests_evidence_without_inheriting_source_facts(self):
        config = dict(feed="Lot D", processor="Refiner 32", equipment="Line 3", pack="Box 9",
                      adhesive="Mix 3", route="Lane 4", service="Region 9")
        order = dict(entity="workshop:77", buyer="shop:21", site="Factory G", item="Handset K",
                     market="US · outlet 51", order="PO-51", terms="Test supply agreement", date="2027-06-01",
                     current=config, commitments=["material", "delivery"], example=False)
        step = dict(proposal=config, cutoff="2027-05-31", mode="auto", extra=[], freight=None, add=[])
        review = chain.submit(dict(case=order, step=step))
        current = last(review)
        self.assertEqual(review["ledger"], [])
        self.assertEqual(review["packet"]["case"], order)
        self.assertEqual(current["requiredStatus"], REVIEW)
        self.assertEqual(gaps(current), {"terms", "origin", "processor", "part", "lane", "arrival"})
        for request in current["requests"]:
            self.assertEqual(request["fit"], "missing")
            self.assertTrue(request["basis"] and request["owner"] and request["ask"] and request["sources"])
            for key in request["sources"]:
                source = review["sources"][key]
                self.assertTrue(source["url"] and source["locator"] and source["limit"])
                self.assertEqual(review["model"]["sourceBindings"][key], digest(canonical(source)))
        self.assertEqual(current["promises"]["footprint"]["scope"], "outside-review")
        self.assertEqual(current["promises"]["footprint"]["evaluation"], "not-applicable")

    def test_handoff_and_replay_are_never_authority(self):
        self.assertEqual(last(self.runs["base"])["requiredStatus"], READY)
        for name, review in self.runs.items():
            with self.subTest(name):
                for result in review["history"]:
                    self.assertIs(result["executionAuthorized"], False)
                    self.assertIs(result["publicationAuthorized"], False)
                    self.assertEqual(result["execution"]["inputSha256"], digest(canonical(result["wire"])))
                    for key in ("evidenceBinarySha256", "binarySha256"):
                        self.assertRegex(result["execution"][key], "^[0-9a-f]{64}$")
        saved = decode_json(canonical(self.runs["written"]["packet"]))
        self.assertEqual(chain.submit(dict(packet=saved)), self.runs["written"])

    def test_dependencies_do_not_pool_or_erase_independent_findings(self):
        source = {"processor", "part", "claim", "formula", "test", "notice", "consent"}
        route = {"lane", "arrival", "transport", "claim"}
        for name, lost, reopen, intact in (
            ("source", source, {"material", "footprint"}, {"lane", "arrival", "transport"}),
            ("air", route, {"delivery", "footprint"}, {"origin", "processor", "part"}),
            ("combined", source | route, {"material", "delivery", "footprint"}, {"origin", "pack"}),
        ):
            with self.subTest(name):
                result = last(self.runs[name])
                self.assertEqual(result["status"], REVIEW)
                self.assertEqual(gaps(result), lost)
                self.assertEqual(set(result["delta"]["reopened"]), reopen)
                self.assertTrue(intact <= set(result["delta"]["preserved"]))
                for key in lost:
                    self.assertEqual(result["checks"][key]["fit"], "wrong-scope")
        self.assertEqual(last(self.runs["air"])["freight"], dict(currentKg="220", proposalKg="4810",
                         deltaKg="4590", deltaCost="4500", daysSaved=20))

    def test_replacement_cannot_revive_a_superseded_approval_on_reversal(self):
        step = change("source")
        step["add"] = [event("processor", recorded=step["cutoff"])]
        replaced = chain.review(self.base, step)
        self.assertEqual(gaps(last(replaced)), {"part", "claim", "formula", "test", "notice", "consent"})
        back = dict(baseline(), cutoff="2027-01-12", add=[])
        reverse = last(chain.review(replaced["packet"], back))
        self.assertEqual(gaps(reverse), {"processor"})
        self.assertEqual(reverse["checks"]["processor"]["fit"], "wrong-scope")
        self.assertEqual(reverse["checks"]["processor"]["refs"], [replaced["ledger"][-1]["id"]])

    def test_conflict_is_order_independent_and_cutoff_is_inclusive(self):
        step = dict(baseline(), cutoff="2027-01-07")
        records = [event("processor", state, step["cutoff"], state) for state in ("yes", "no")]
        for pair in (records, records[::-1]):
            result = last(chain.review(self.base, dict(step, add=pair)))
            self.assertEqual(result["checks"]["processor"]["fit"], "conflict")
            self.assertEqual(len(result["checks"]["processor"]["refs"]), 2)
            self.assertEqual(result["status"], REVIEW)
        withdrawal = self.runs["withdraw"]
        self.assertEqual(last(withdrawal)["checks"]["processor"]["fit"], "withdrawn")
        self.assertEqual(set(last(withdrawal)["delta"]["reopened"]), {"material", "footprint"})
        historical = chain.review(withdrawal["packet"], dict(baseline(), add=[]))
        self.assertEqual(last(historical)["checks"], last(self.runs["base"])["checks"])
        self.assertEqual(last(historical)["excluded"], [withdrawal["ledger"][-1]["id"]])
        restored = chain.review(historical["packet"], dict(change("withdraw"), add=[]))
        self.assertEqual(last(restored)["checks"]["processor"]["fit"], "withdrawn")
        self.assertEqual(restored["history"][:2], withdrawal["history"])

    def test_open_terms_reopen_all_commitments_without_erasing_other_evidence(self):
        step = dict(baseline(), cutoff="2027-01-11", add=[event("terms", "unknown", "2027-01-11")])
        updated = last(chain.review(self.base, step))
        self.assertEqual(updated["requiredStatus"], REVIEW)
        self.assertEqual(gaps(updated), {"terms"})
        self.assertEqual(updated["checks"]["terms"]["fit"], "unknown")
        self.assertEqual(updated["delta"]["changedChecks"], ["terms"])
        self.assertEqual(set(updated["delta"]["reopened"]), {"material", "delivery", "footprint", "fiber"})

    def test_optional_checks_widen_scope_without_rewriting_required_results(self):
        for mode, additional, missing in (("auto", [], set()), ("all", [], {"collection", "tool"}),
                                          ("custom", ["returns"], {"collection"})):
            result = last(chain.start(CASE, dict(baseline(), mode=mode, extra=additional)))
            self.assertEqual(result["requiredStatus"], READY)
            self.assertEqual(result["status"], REVIEW if missing else READY)
            self.assertEqual(gaps(result), missing)
        optional = dict(baseline(), mode="all", add=[event("collection", "no")])
        result = last(chain.review(self.base, optional))
        self.assertEqual(result["status"], BLOCKED)
        self.assertEqual(result["requiredStatus"], READY)
        self.assertFalse(result["promises"]["returns"]["required"])
        self.assertEqual(result["promises"]["returns"]["evaluation"], "blocked")

    def test_manual_focus_cannot_hide_a_changed_activity(self):
        for field, key in (("equipment", "equipment"), ("service", "returns"), ("processor", "material"),
                           ("route", "delivery"), ("adhesive", "chemistry"), ("feed", "material")):
            step = dict(baseline(), mode="custom", extra=["fiber"])
            step["proposal"][field] += " replacement"
            step["add"] = [event("terms"), event("pack")]
            result = last(chain.start(dict(CASE, commitments=["fiber"]), step))
            self.assertTrue(result["promises"][key]["required"])
            self.assertEqual(result["requiredStatus"], REVIEW)
            self.assertEqual(result["promises"]["fiber"]["evaluation"], "satisfied")

    def test_fiber_method_exclusion_cannot_be_used_for_chemical_consent(self):
        result = last(self.runs["glue"])
        self.assertEqual(gaps(result), {"formula", "test", "notice", "consent", "claim"})
        for key in ("delivery", "fiber"):
            self.assertEqual(result["promises"][key]["evaluation"], "satisfied")
        step = dict(change("glue"), add=[event("test", recorded="2027-01-11")])
        self.assertIn("consent", gaps(last(chain.review(self.base, step))))
        self.assertEqual(gaps(last(self.runs["tested"])), {"consent"})
        self.assertEqual(last(self.runs["refused"])["requiredStatus"], BLOCKED)
        self.assertEqual(last(self.runs["written"])["requiredStatus"], READY)

    def test_tool_approval_does_not_requalify_a_new_line(self):
        repro = load(ROOT / "research/chain/regressions/line.json")
        self.assertEqual(repro["observed"]["status"], READY)
        starting = chain.start(repro["case"], repro["initial"])
        result = last(chain.review(starting["packet"], repro["step"]))
        self.assertEqual(result["promises"]["equipment"]["evaluation"], "satisfied")
        self.assertEqual(result["delta"]["reopened"], ["chemistry"])
        self.assertEqual(gaps(result), {"formula", "test", "notice", "consent"})
        for key in gaps(result):
            self.assertEqual(result["checks"][key]["fit"], "wrong-scope")
        for field in ("feed", "processor", "equipment"):
            step = dict(baseline(), mode="custom", extra=["fiber"])
            step["proposal"][field] += " v2"
            step["add"].append(event("consent", "no", ref="Declined for this change"))
            step["add"] = [e for e in step["add"] if e["check"] != "consent" or e["state"] == "no"]
            result = last(chain.start(dict(CASE, commitments=["delivery"]), step))
            self.assertEqual(result["promises"]["delivery"]["evaluation"], "satisfied")
            self.assertEqual(result["promises"]["fiber"]["evaluation"], "satisfied")
            self.assertEqual(result["promises"]["chemistry"]["evaluation"], "blocked")
            self.assertEqual(result["requiredStatus"], BLOCKED)

    def test_last_digest_commits_to_intermediate_quote(self):
        repro = load(ROOT / "research/chain/regressions/line.json")["historyTest"]
        first, quote, end = repro["steps"]
        a = chain.start(repro["case"], first)
        b = chain.review(a["packet"], quote)
        c = chain.review(b["packet"], end)
        shorter = chain.review(a["packet"], end)
        self.assertEqual(last(c)["previousDigest"], last(b)["digest"])
        self.assertNotEqual(last(c)["digest"], last(shorter)["digest"])
        del c["packet"]["steps"][1]
        with self.assertRaisesRegex(ValueError, "reproduce"):
            chain.review(reseal(c["packet"]))

    def test_carton_refusal_survives_manual_selection(self):
        repro = load(ROOT / "research/chain/regressions/carton.json")
        self.assertEqual(repro["observed"]["status"], READY)
        # The reproducer predates the required market field. Preserve its US carton and old result.
        order = dict(repro["case"], market=CASE["market"])
        for mode in ("auto", "custom", "all"):
            step = dict(repro["step"], mode=mode, extra=["fiber"] if mode == "custom" else [])
            result = last(chain.start(order, step))
            self.assertEqual(result["promises"]["fiber"]["evaluation"], "satisfied")
            self.assertEqual(result["promises"]["chemistry"]["evaluation"], "blocked")
            self.assertEqual(result["requiredStatus"], BLOCKED)

    def test_quote_change_is_independent_but_missing_factor_is_not_zero(self):
        step = dict(baseline(), add=[])
        step["freight"]["proposal"]["cost"] = "2700"
        updated = last(chain.review(self.base, step))
        self.assertEqual(updated["checks"], last(self.runs["base"])["checks"])
        self.assertEqual(updated["delta"]["changedPromises"], [])
        self.assertEqual(updated["freight"]["deltaCost"], "1800")
        step["freight"]["proposal"]["legs"][0]["intensity"] = None
        step["cutoff"] = "2027-01-09"
        step["add"] = [event(key, recorded=step["cutoff"]) for key in ("transport", "claim")]
        pending = last(chain.review(self.base, step))
        self.assertEqual(gaps(pending), {"figures"})
        self.assertIsNone(pending["freight"]["proposalKg"])
        self.assertIsNone(pending["freight"]["deltaKg"])
        self.assertEqual(pending["delta"]["reopened"], ["footprint"])
        self.assertEqual(pending["requiredStatus"], REVIEW)
        step["add"].append(event("figures"))
        with self.assertRaises(ValueError):
            chain.review(self.base, step)

    def test_common_comparison_basis_stays_fixed(self):
        for field, value in (("basis", "Incompatible method"), ("massKg", "2"), ("currency", "TWD"),
                             ("current", change("air")["freight"]["proposal"])):
            step = change("air")
            step["freight"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                chain.review(self.base, step)

    def test_joint_change_survives_json_object_key_reordering(self):
        step = change("glue")
        step["proposal"]["pack"] = "US carton v2"
        # JSON object member order has no meaning. Both fields trigger chemistry.
        proposal = chain.start(CASE, step)
        self.assertIn("change.pack", last(proposal)["promises"]["chemistry"]["triggeredBy"])
        self.assertIn("change.adhesive", last(proposal)["promises"]["chemistry"]["triggeredBy"])
        serialized = decode_json(canonical(proposal["packet"]))
        self.assertEqual(chain.review(serialized), proposal)

    def test_tamper_unknown_policy_and_malformed_history(self):
        for key, value in (("version", "future/7"), ("policy", "a" * 64), ("steps", [{"digest": "x"}]),
                           ("steps", [{"input": {}, "digest": "x"}]),
                           ("steps", [{"input": {"freight": {}}, "digest": "x"}])):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                chain.review(reseal(dict(self.base, **{key: value})))
        for mutate in (lambda p: p["case"].update(buyer="another buyer"),
                       lambda p: p["case"].update(market="CA"),
                       lambda p: p["steps"][0]["input"]["add"][0].update(ref="Substitute"),
                       lambda p: p["steps"].pop(-2)):
            prior = deepcopy(self.runs["written"]["packet"])
            mutate(prior)
            with self.assertRaises(ValueError):
                chain.review(reseal(prior))

    def test_input_boundaries(self):
        for invalid in (dict(extra=["returns"]), dict(mode="custom", extra=["bogus"]),
                        dict(cutoff="2026-12-11"), dict(cutoff="2027-02-16"),
                        dict(add=[event("pack", recorded="2027-01-05")]),
                        dict(add=[event("pack"), event("pack")])):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                chain.start(CASE, dict(baseline(), **invalid))
