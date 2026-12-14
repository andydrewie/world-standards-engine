"""Independent expectations for the three fictional scope-review/1 packets."""

from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch

from wse.board import resolve_groups
from wse.records import canonical, digest, load
from wse.scope_match import EXAMPLES, review
from wse.service import EngineUnavailable, evaluate


FIRST, ADVERSE, SUPPORTED, WITHDRAWN, RESTORED, ACTION = (
    "2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18", "2026-12-21")


def example(name):
    return load(EXAMPLES / (name + ".json"))


def by_id(result, key):
    return next(f for f in result["findings"] if f["id"] == key)


def latest(packet, key):
    return max((r for r in packet["records"] if r["key"] == key), key=lambda r: r["recorded"])


class ScopeMatch(TestCase):
    def test_dated_requests_then_adverse_then_supported_then_withdrawn_then_corrected(self):
        # Read directly from each simulated record set, before running either evaluator.
        for case, gaps, blockers, withdrawn, excluded in (
            ("lot", ["coa", "buyer"], ["buyer"], "buyer", [5, 3, 2, 1, 0]),
            ("purpose", ["controller"], ["controller"], "destination", [4, 3, 2, 1, 0]),
            ("pool", ["balance", "availability"], ["balance", "availability"], "availability", [6, 4, 2, 1, 0]),
        ):
            packet = example(case)
            for i, (when, status, hold, missing) in enumerate((
                (FIRST, "investigate", [], gaps),
                (ADVERSE, "hold", blockers, []),
                (SUPPORTED, "human-review", [], []),
                (WITHDRAWN, "investigate", [], [withdrawn]),
                (RESTORED, "human-review", [], []),
            )):
                with self.subTest(case=case, cutoff=when):
                    result = review(packet, when)
                    self.assertEqual((result["status"], result["blocking"], result["open"]), (status, hold, missing))
                    self.assertEqual(result["excludedLater"], excluded[i])
                    self.assertEqual(result["handoff"], "reassess" if excluded[i] else "human-review")
                    self.assertIs(result["executionAuthorized"], False)
                    self.assertEqual(result["permissions"], dict(approve=False, execute=False, publish=False))
                    self.assertTrue(result["simulated"])
                    if hold or missing:
                        primary = by_id(result, (hold or missing)[0])
                        self.assertEqual((result["owner"], result["nextStep"]), (primary["owner"], primary["nextStep"]))
                    if when == WITHDRAWN:
                        f = by_id(result, withdrawn)
                        self.assertEqual(f["reason"], "withdrawn")
                        self.assertEqual(f["records"][-1]["state"], "withdrawn")
                        self.assertEqual(f["records"][-2]["disposition"], "superseded")

    def test_no_backfill_of_future_evidence_or_future_references(self):
        for name in ("lot", "purpose", "pool"):
            packet = example(name)
            visible = [r for r in packet["records"] if r["recorded"] <= ADVERSE]
            prefix = dict(packet, records=visible)
            old = review(prefix, ADVERSE)
            self.assertEqual(old["handoff"], "hold-proposal")
            self.assertEqual(old["visiblePacketSha256"], digest(canonical(prefix)))
            self.assertEqual(review(packet, ADVERSE), dict(
                old, historicalOnly=True, handoff="reassess", excludedLater=len(packet["records"]) - len(visible)))
            for field in ("binarySha256", "evidenceBinarySha256", "inputSha256", "evidenceInputSha256"):
                self.assertRegex(old["engine"][field], "^[0-9a-f]{64}$")

    def test_wrong_scope_absence_and_refusal_are_distinct(self):
        packet = example("lot")
        first = review(packet, FIRST)
        coa = by_id(first, "coa")
        self.assertEqual(coa["reason"], "wrong-scope")
        self.assertEqual(coa["expected"]["lot"], "L-42")
        self.assertEqual(coa["records"][0]["scope"]["lot"], "L-41")
        self.assertEqual(coa["records"][0]["differences"], ["lot"])
        self.assertEqual(by_id(first, "buyer")["reason"], "missing")
        self.assertEqual(by_id(review(packet, ADVERSE), "buyer")["reason"], "rejected")
        # An irrelevant refusal cannot prove a blocker, even if received most recently.
        latest(packet, "buyer").update(state="no")
        latest(packet, "buyer")["scope"]["revision"] = "B"
        result = review(packet, RESTORED)
        self.assertEqual((result["status"], by_id(result, "buyer")["reason"]), ("investigate", "wrong-scope"))

    def test_changed_scope_reopens_only_dependent_reviews(self):
        for case, key, value, expected in (
            ("lot", "lot", "L-43", ["coa", "buyer"]),
            ("lot", "tool", "ETCH-08", ["qualification", "buyer"]),
            ("lot", "site", "FAB-3", ["qualification", "coa", "buyer"]),
            ("lot", "revision", "D", ["qualification", "coa", "buyer"]),
            ("lot", "buyer", "SIM-B", ["buyer"]),
            ("purpose", "destination", "ZONE-C", ["clause", "controller", "destination"]),
            ("purpose", "processor", "SIM-OTHER", ["clause", "controller", "processor", "destination"]),
            ("pool", "amount", 7_000_000, ["authority", "availability"]),
            ("pool", "account", "ACCT-9", ["balance", "authority", "availability"]),
        ):
            with self.subTest(case=case, field=key):
                packet = example(case)
                packet["subject"][key] = value
                self.assertEqual(review(packet, RESTORED)["open"], expected)
        for key, value in (("proposalId", "NEW"), ("actionDate", "2026-12-20")):
            packet = example("lot")
            packet["context"][key] = value
            result = review(packet, RESTORED)
            self.assertEqual(result["open"], ["qualification", "coa", "buyer"])
            for finding in result["findings"]:
                self.assertEqual(finding["records"][-1]["differences"], [key])

    def test_consent_for_support_is_not_training_consent(self):
        p = example("purpose")
        controller = by_id(review(p, FIRST), "controller")
        self.assertEqual(controller["records"][0]["differences"], ["purpose"])
        self.assertEqual(controller["reason"], "wrong-scope")
        self.assertEqual(by_id(review(p, ADVERSE), "controller")["reason"], "rejected")
        for state in ("unknown", "withdrawn", "conflict"):
            latest(p, "clause")["state"] = state
            result = review(p, RESTORED)
            self.assertEqual(result["open"], ["clause"])
            self.assertEqual(by_id(result, "clause")["applicability"], "unresolved")
        latest(p, "clause")["state"] = "no"
        result = review(p, FIRST)
        self.assertEqual(result["open"], ["controller"])
        self.assertEqual(by_id(result, "clause")["evaluation"], "not-applicable")
        self.assertEqual(by_id(result, "controller")["applicability"], "applicable")
        self.assertEqual(review(p, ADVERSE)["blocking"], ["controller"])
        self.assertEqual(review(p, WITHDRAWN)["open"], ["destination"])

    def test_restricted_amount_and_funding_date_are_independent(self):
        packet = example("pool")
        first = review(packet, FIRST)
        self.assertEqual(by_id(first, "balance")["records"][0]["differences"], ["entity"])
        self.assertTrue(all(v is None for v in first["funds"].values()))
        hold = review(packet, ADVERSE)
        self.assertEqual(hold["funds"], dict(gross=11_000_000, restricted=5_000_000,
                                              net=6_000_000, shortfall=2_000_000, availableOn="2026-12-22"))
        self.assertEqual(by_id(hold, "balance")["reason"], "shortfall")
        self.assertEqual(by_id(hold, "availability")["reason"], "late")
        self.assertEqual(review(packet, SUPPORTED)["funds"]["shortfall"], 0)
        self.assertIsNone(review(packet, WITHDRAWN)["funds"]["availableOn"])
        latest(packet, "balance")["restricted"] += 1
        self.assertEqual(review(packet, RESTORED)["funds"]["shortfall"], 1)
        latest(packet, "authority")["state"] = "withdrawn"
        result = review(packet, RESTORED)
        self.assertEqual((result["blocking"], result["open"]), (["balance"], ["authority"]))

    def test_validity_boundaries_and_no_fallback_to_earlier_approval(self):
        for changes, reason in (
            (dict(validFrom=ACTION, validThrough=ACTION), "matched"),
            (dict(validThrough="2026-12-20"), "outside-validity"),
            (dict(validFrom="2026-12-22", validThrough="2026-12-22"), "outside-validity"),
            (dict(state="withdrawn", validThrough="2026-12-20"), "withdrawn"),
            (dict(state="unknown"), "unknown"),
            (dict(state="conflict"), "conflict"),
        ):
            with self.subTest(changes=changes):
                packet = example("lot")
                latest(packet, "buyer").update(changes)
                result = review(packet, ACTION)
                self.assertEqual(by_id(result, "buyer")["reason"], reason)
                self.assertEqual(result["handoff"], "human-review" if reason == "matched" else "seek-evidence")
        after = review(example("purpose"), "2026-12-22")
        self.assertEqual((after["historicalOnly"], after["handoff"], after["excludedLater"]), (True, "reassess", 0))

    def test_latest_batch_includes_mismatches_conflicts_and_withdrawals_regardless_of_order(self):
        for change, expected in (({"state": "no"}, "conflict"), ({"state": "withdrawn"}, "withdrawn"),
                                 ({"state": "unknown"}, "unknown"), ({"scope": None}, "wrong-scope")):
            packet = example("lot")
            row = latest(packet, "buyer")
            if "scope" in change:
                change = dict(scope=dict(row["scope"], site="FAB-1"))
            packet["records"].append(dict(row, ref="SIM-CORRECTION", **change))
            first = review(packet, RESTORED)
            packet["records"].reverse()
            second = review(packet, RESTORED)
            self.assertEqual(first["findings"], second["findings"])
            self.assertEqual(first["open"], ["buyer"])
            self.assertEqual(by_id(first, "buyer")["reason"], expected)

    def test_multiple_bank_or_balance_reports_require_agreement_on_the_values(self):
        for key, field, value, withheld in (
            ("balance", "gross", 12_000_000, ("gross", "net", "restricted", "shortfall")),
            ("balance", "restricted", 5_000_000, ("gross", "net", "restricted", "shortfall")),
            ("availability", "availableOn", "2026-12-20", ("availableOn",)),
        ):
            with self.subTest(key=key, field=field):
                packet = example("pool")
                row = dict(latest(packet, key), ref="SIM-SECOND-REPORT")
                packet["records"].append(row)
                self.assertEqual(review(packet, RESTORED)["status"], "human-review")
                row[field] = value
                result = review(packet, RESTORED)
                self.assertEqual(result["open"], [key])
                self.assertEqual(by_id(result, key)["reason"], "conflict")
                self.assertEqual(by_id(result, key)["evidence"], "conflicting")
                self.assertTrue(all(result["funds"][n] is None for n in withheld))

    def test_a_reviewed_rejection_holds_while_unrelated_evidence_remains_open(self):
        packet = example("purpose")
        packet["records"] = [dict(latest(packet, "processor"), state="no")]
        result = review(packet, FIRST)
        self.assertEqual((result["status"], result["blocking"]), ("hold", ["processor"]))
        self.assertEqual(result["open"], ["clause", "controller", "destination"])
        self.assertEqual(result["owner"], by_id(result, "processor")["owner"])
        packet["records"].clear()
        empty = review(packet, FIRST)
        self.assertEqual(empty["handoff"], "seek-evidence")
        self.assertTrue(all(r["reason"] == "missing" for r in empty["findings"]))

    def test_same_undefined_identifier_cannot_establish_a_lot_match(self):
        for marker in ("undefined", "UnDeFiNeD", "NaN", "NULL", "N.A."):
            with self.subTest(marker=marker):
                packet = example("lot")
                packet["subject"]["lot"] = marker
                for row in packet["records"]:
                    if "lot" in row["scope"]:
                        row["scope"]["lot"] = marker
                with self.assertRaisesRegex(ValueError, "Specify lot"):
                    review(packet, RESTORED)

    def test_malformed_inputs_cannot_supply_a_result_even_via_hidden_future_rows(self):
        packet = example("pool")
        bank = latest(packet, "availability")
        for target, edits in (
            (packet, [dict(schema="old"), dict(case="approve"), dict(status="human-review"),
                      dict(records=None), dict(records=[{}]), dict(records=[None]),
                      dict(permissions={"execute": True})]),
            (packet["context"], [dict(policy="other"), dict(preparedOn="2026-12-13"),
                                 dict(actionDate=ADVERSE), dict(proposalId="pending")]),
            (packet["subject"], [dict(entity=""), dict(account="N/A"), dict(pool="*"), dict(currency="USD"),
                                 dict(amount=True), dict(amount=1.0), dict(amount=0), dict(amount=10**16)]),
            (latest(packet, "balance"), [dict(restricted=11_000_001), dict(gross=-1), dict(restricted=False),
                                         dict(gross=11_000_000.0), dict(state="withdrawn")]),
            (bank, [dict(key="buyer"), dict(key=[]), dict(state="approve"), dict(recorded="2026-12-22"),
                    dict(validFrom="2026-12-22"), dict(availableOn="2026-02-30"), dict(availableOn=True),
                    dict(ref="sim-pool-report"), dict(reviewer="unknown"), dict(scope={"entity": "SIM-SUB"}),
                    dict(scope=dict(bank["scope"], note="extra")), dict(scope=dict(bank["scope"], amount=True))]),
        ):
            for edit in edits:
                with self.subTest(edit=edit):
                    before = dict(target)
                    target.update(edit)
                    with self.assertRaises(ValueError):
                        review(packet, FIRST)
                    target.clear()
                    target.update(before)
        for invalid in ("2026-12-13", "20261214", True, None, "2026-02-30"):
            with self.assertRaises(ValueError):
                review(packet, invalid)
        training = example("purpose")
        training["subject"]["purpose"] = "customer-support"
        with self.assertRaises(ValueError):
            review(training, FIRST)

    def test_detached_results_and_evaluator_outages(self):
        packet = example("lot")
        before = deepcopy(packet)
        first = review(packet, RESTORED)
        second = review(packet, RESTORED)
        self.assertEqual(first, second)
        first["policy"]["id"] = "other"
        first["owner"][0] = "other"
        first["subject"]["site"] = "other"
        first["findings"][0]["records"][0]["scope"]["site"] = "other"
        self.assertEqual(packet, before)
        self.assertEqual(review(packet, RESTORED), second)
        missing = EXAMPLES / "absent-executable"
        for failure in (patch("wse.board.BIN", missing), patch("wse.service._lean_path", return_value=missing)):
            with failure, self.assertRaises(EngineUnavailable):
                review(packet, RESTORED)

    def test_corrupt_or_incomplete_responses_cannot_silently_promote_a_proposal(self):
        def wrong_entity(*args):
            groups, receipt, permission = resolve_groups(*args)
            groups["balance"].update(state="yes", fit="matched")
            return groups, receipt, permission

        with patch("wse.scope_match.resolve_groups", side_effect=wrong_entity), self.assertRaises(ValueError):
            review(example("pool"), FIRST)

        def altered(wire):
            result, receipt = evaluate(wire)
            findings = result["alternatives"][0]["findings"]
            if fault == "omitted":
                findings.pop()
            elif fault == "grant":
                findings[0]["permissions"] = {"execute": True}
            else:
                balance = next(f for f in findings if f["ruleId"] == "balance")
                balance["evaluation"] = "satisfied"
            return result, receipt

        for fault in ("omitted", "grant", "false-positive"):
            with self.subTest(fault=fault), patch("wse.scope_match.evaluate", side_effect=altered):
                with self.assertRaises(ValueError):
                    review(example("pool"), ADVERSE)
