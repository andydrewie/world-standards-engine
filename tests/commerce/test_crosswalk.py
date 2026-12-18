"""The dated joint opinion sees an authorized file. Each desk still reviews the original."""
from copy import deepcopy
from unittest import TestCase

from wse.commerce import compare, components, examples, facility, facility_examples, library, operations
from wse.commerce.wire import canonical, sha


def subject(bundle):
    return facility.common_basis(bundle["packets"], bundle["pool"], bundle["review"])


def issue(bundle):
    # Synthetic test fixtures only. Evaluation never reissues an opinion.
    bundle["review"]["subject"] = subject(bundle)
    return bundle


def assignment(bundle):
    return bundle["packets"]["inventory"]


def operating_file():
    x = facility_examples.fixture("balanced")
    for p in x["packets"].values():
        p.update(asOf=operations.DAY, actionDate=operations.DAY)
        if p["action"] == "credit":
            p["terms"].update(presentedOn="2026-12-12", expiry="2026-12-19", bankDeadline="2026-12-17")
        examples.document(p, issue=p["asOf"])
    x["review"].update(issued=operations.DAY, expires="2026-12-31")
    assignment(x)["operations"] = operations.example()
    return issue(x)


def hidden_account(p, separate=True):
    a = deepcopy(examples.observation(p, "account"))
    a.update(id="restricted", origin="withheld-origin", access="private")
    if separate:
        a["source"] = "withheld-source"
    p["evidence"].append(a)
    return a


class Crosswalk(TestCase):
    def review(self, x, state="usable", handoff="human-review", details=False):
        before = sha(x)
        r = facility.review(x, details=details)
        self.assertEqual((r["inputSha256"], sha(x)), (before, before))
        self.assertEqual((r["reviewState"], r["proposedFundingHandoff"]), (state, handoff))
        self.assertFalse(any(r["permissions"].values()))
        self.assertTrue(r["independentInstrument"]["preserveExamination"])
        self.assertIsNone(r["independentInstrument"]["honorDetermination"])
        self.assertEqual(r["independentInstrument"]["responseDeadline"],
                         x["packets"]["credit"]["terms"]["bankDeadline"])
        return r

    def test_ordinary_private_content_and_ambiguous_permission(self):
        x = facility_examples.fixture("balanced")
        p = assignment(x)
        record = hidden_account(p)
        issue(x)
        old = self.review(x, details=True)
        record["value"] = False
        record["limit"] = "withheld-only-payload"
        current = self.review(x, details=True)
        self.assertNotEqual(old["inputSha256"], current["inputSha256"])
        self.assertEqual(old["reports"]["inventory"]["checks"], current["reports"]["inventory"]["checks"])
        self.assertNotIn(b"withheld-only-payload", canonical(current))
        self.assertEqual(subject(x), x["review"]["subject"])
        # Shared permission metadata is enough to require clarification.
        record["source"] = examples.observation(p, "account")["source"]
        r = self.review(x, handoff="seek-evidence")
        self.assertIn("account", r["components"]["inventory"]["open"])
        record.update(access="review", source="visible-adverse")
        r = self.review(x, "different-terms", "hold-proposal")
        self.assertIn("account", r["components"]["inventory"]["blocking"])

    def test_component_withdrawals_have_a_knowledge_day(self):
        x = facility_examples.fixture("balanced")
        p = assignment(x)
        p["components"] = components.sample()
        issue(x)
        signature = subject(x)
        for role in components.ROLES:
            row = p["components"]["lots"][1][role]
            row["withdrawnOn"] = "2026-11-23"
            self.assertEqual(subject(x), signature)
        self.review(x)
        p["components"]["lots"][1]["count"]["withdrawnOn"] = p["asOf"]
        r = self.review(x, "different-terms", "seek-evidence")
        self.assertIn("component-stack", r["components"]["inventory"]["open"])

    def test_component_records_outside_access_or_time(self):
        x = facility_examples.fixture("balanced")
        p = assignment(x)
        p["components"] = components.sample()
        lot = p["components"]["lots"][0]
        cert = lot["certificate"]
        lot["certificate"] = None
        issue(x)
        lot["certificate"] = dict(cert, recordedOn="2026-11-21", qualified=False)
        self.assertEqual(subject(x), x["review"]["subject"])
        lot["certificate"] = dict(cert, access="private", qualified=False)
        self.review(x, handoff="seek-evidence")
        lot["certificate"]["access"] = "review"
        self.review(x, "different-terms", "hold-proposal")

    def test_cash_and_custody_comparison_use_the_same_cutoff_as_the_digest(self):
        x = facility_examples.fixture("balanced")
        p = assignment(x)
        events = p["custody"]["events"]
        late = dict(events[-1], id="late", recordedOn="2026-11-21", seal="unseen")
        events.append(late)
        cost = dict(id="out", recordedOn="2026-11-21", on="2026-11-22", amountMinor=1,
                    kind="outflow", basis="committed", source="treasury")
        p["finance"]["ladder"].append(cost)
        self.review(x)
        cost["recordedOn"] = p["asOf"]
        with self.assertRaisesRegex(ValueError, "two views of facility cash"):
            facility.review(x)
        x["packets"]["po"]["finance"]["ladder"].append(deepcopy(cost))
        self.review(x, "different-terms", "hold-proposal")
        late["recordedOn"] = p["asOf"]
        with self.assertRaisesRegex(ValueError, "different staged units"):
            facility.review(x)

    def test_restricted_custody_keeps_coverage_gap_and_bank_clock(self):
        x = facility_examples.fixture("balanced")
        p = assignment(x)
        events = p["custody"]["events"]
        events.append(dict(events[-1], id="private-extra", access="private", seal="SECRET-SEAL"))
        initial = self.review(x, handoff="seek-evidence", details=True)
        self.assertNotIn(b"SECRET-SEAL", canonical(initial))
        self.assertIn("custody-chain", initial["components"]["inventory"]["open"])
        events[-1]["quantity"] = 1
        changed = self.review(x, handoff="seek-evidence")
        self.assertEqual(changed["independentInstrument"], initial["independentInstrument"])
        self.assertEqual(subject(x), x["review"]["subject"])

    def test_visible_contradiction_keeps_the_physical_stop(self):
        x = facility_examples.fixture("balanced")
        for lane in ("export", *facility.LINES):
            x["packets"][lane]["custody"]["events"][-1]["seal"] = "CHANGED"
        r = self.review(x, "different-terms", "hold-proposal")
        self.assertIn("custody-chain", r["components"]["inventory"]["blocking"])

    def test_no_backdating_visible_withdrawals_by_recomputing_subject(self):
        x = facility_examples.fixture("balanced")
        for p in x["packets"].values():
            examples.document(p, issue="2026-11-18")
        x["review"]["issued"] = "2026-11-19"
        r = examples.observation(assignment(x), "account")
        r["withdrawnOn"] = "2026-11-21"
        self.review(issue(x))
        r["withdrawnOn"] = "2026-11-20"
        self.review(issue(x), "predates-file", "seek-evidence")

    def test_scheduled_mandate_withdrawal_remains_a_known_term(self):
        x = facility_examples.fixture("balanced")
        old = subject(x)
        x["review"]["withdrawn"] = "2026-11-21"
        self.assertNotEqual(subject(x), old)
        self.review(x, "different-terms", "seek-evidence")
        for p in x["packets"].values():
            p["actionDate"] = "2026-11-21"
            examples.document(p, issue=p["asOf"])
        self.review(issue(x), "out-of-date", "seek-evidence")

    def test_adverse_claim_on_a_visible_stale_opinion(self):
        x = facility_examples.fixture("balanced")
        p = x["packets"]["credit"]
        p["terms"]["claims"].append(dict(
            id="FILED", asset=x["review"]["warehouseRight"], creditor="other-bank", facility="OTHER",
            amountMinor=100, state="filed", source="record", recordedOn=p["asOf"],
            effective=p["actionDate"], verified=True))
        r = self.review(x, "different-terms", "hold-proposal")
        self.assertEqual(r["jointReview"]["assetState"], "conflict")
        self.assertIsNone(r["allocation"]["maximum"])
        self.assertFalse(r["reviewedExitRight"])
        for update in (dict(access="private"), dict(access="review", issued="2026-11-21")):
            x["review"].update(**update)
            r = self.review(x, "withheld", "seek-evidence")
            self.assertEqual(r["jointReview"]["assetFindings"], [])
            self.assertIsNone(r["allocation"]["maximum"])

    def test_withheld_opinion_cannot_introduce_a_pool_determination(self):
        x = facility_examples.fixture("late")
        a = self.review(x, "withheld", "seek-evidence")
        x["review"].update(relation="independent", exitRight=True, creditReserved=False)
        b = self.review(x, "withheld", "seek-evidence")
        self.assertEqual(a["tests"], b["tests"])
        self.assertEqual(a["numericalInputs"], b["numericalInputs"])
        self.assertFalse(b["reviewedExitRight"])
        x["review"]["issued"] = "2026-11-20"
        with self.assertRaisesRegex(ValueError, "inconsistent shared pool"):
            facility.review(x)

    def test_future_operating_withdrawals_and_active_reviewer_changes(self):
        x = operating_file()
        p = assignment(x)
        row = p["operations"]["records"][0]
        first = self.review(x, details=True)
        for entry in (row, row["review"]):
            entry["withdrawn"] = "2026-12-16"
            self.assertEqual(subject(x), x["review"]["subject"])
        later = self.review(x, details=True)
        self.assertEqual(first["reports"]["inventory"]["checks"], later["reports"]["inventory"]["checks"])
        row["review"]["by"] = "NEW-PRACTICE"
        self.review(x, "different-terms", "seek-evidence")
        row["review"]["by"] = "PRACTICE-B"
        row["review"]["withdrawn"] = p["asOf"]
        self.review(x, "different-terms", "seek-evidence")

    def test_denied_reading_and_future_opinion_contents_are_excluded(self):
        x = operating_file()
        payload = assignment(x)["operations"]
        a, b = payload["records"][:2]
        a["access"] = "denied"
        b["review"]["known"] = "2026-12-16"
        issue(x)
        before = self.review(x, details=True)
        a["issuer"] = "WITHHELD-ISSUER"
        a["values"]["ratedStarts"] = [1, 1]
        b["review"]["by"] = "FUTURE-REVIEWER"
        r = self.review(x, details=True)
        current = r["reports"]["inventory"]
        self.assertEqual(current["checks"], before["reports"]["inventory"]["checks"])
        self.assertIn("no-access", current["operations"]["signals"][a["family"]]["excluded"])
        self.assertNotIn(b"WITHHELD-ISSUER", canonical(r))
        self.assertNotIn(b"FUTURE-REVIEWER", canonical(r))
        b["review"]["known"] = operations.DAY
        self.review(x, "different-terms", "seek-evidence")

    def test_visible_operation_file_is_detached_and_uses_both_clocks(self):
        payload = operations.example()
        a, b, c = payload["records"][:3]
        a["known"] = "2026-12-16"
        b["review"]["known"] = "2026-12-16"
        c["review"]["withdrawn"] = "2026-12-16"
        before = deepcopy(payload)
        first = operations.visible_file(payload, operations.DAY)
        rows = {r["id"]: r for r in first["records"]}
        self.assertNotIn(a["id"], rows)
        self.assertIsNone(rows[b["id"]]["review"])
        self.assertIsNone(rows[c["id"]]["review"]["withdrawn"])
        later = {r["id"]: r for r in operations.visible_file(payload, "2026-12-16")["records"]}
        self.assertEqual(later[a["id"]], a)
        self.assertEqual(later[b["id"]], b)
        self.assertEqual(later[c["id"]], c)
        rows[c["id"]]["review"]["by"] = "OTHER"
        first["subject"]["quantity"] = 1
        self.assertEqual(before, payload)
        a["access"] = "denied"
        a["known"] = "bad-date"
        with self.assertRaises(ValueError):
            operations.visible_file(payload, operations.DAY)

    def test_resource_comparison_reopens_when_numeric_answer_stays_the_same(self):
        p = library.case("advance")
        p["operations"] = operations.example()
        for field, value in (("by", "NEW-PRACTICE"), ("known", "2026-12-11"),
                             ("issuer", "OTHER-SURVEY"), ("instrument", "OTHER-METER")):
            with self.subTest(field=field):
                q = deepcopy(p)
                row = q["operations"]["records"][0]
                target = row["review"] if field in ("by", "known") else row
                target[field] = value
                row["review"]["covers"] = operations.statement_id(row)
                delta = compare(p, q)
                self.assertEqual(delta["previous"]["operations"]["signals"], delta["current"]["operations"]["signals"])
                self.assertNotIn("resource-consistency", delta["retainedSupport"])
                self.assertIn("resource-consistency", {r["id"] for r in delta["reconsidered"]})

    def test_reviewer_must_see_the_operating_withdrawal(self):
        x = operating_file()
        for p in x["packets"].values():
            examples.document(p, issue="2026-12-13")
        x["review"]["issued"] = "2026-12-14"
        row = assignment(x)["operations"]["records"][0]
        row["review"]["withdrawn"] = "2026-12-16"
        self.review(issue(x))
        row["review"]["withdrawn"] = "2026-12-15"
        self.review(issue(x), "predates-file", "seek-evidence")
