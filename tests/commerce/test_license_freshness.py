"""A license assertion alone cannot settle EAR recipient notice or reporting."""

import hashlib
import itertools
import json
from pathlib import Path
import unittest

from wse.commerce.regulation import example, screen

DAY = "2026-12-15"
RESEARCH = Path(__file__).resolve().parents[2] / "research" / "commerce" / "regimes"
NOTE_ONE = dict(userHQ="US", consigneeHQ="US", reportPlan=True)


def review(facts, action=DAY, knowledge=DAY):
    result = screen(action, knowledge, facts)
    return result, {f["id"]: f for f in result["findings"]}


class LicenseFreshness(unittest.TestCase):
    def test_recorded_comparisons(self):
        raw = (RESEARCH / "notice-review.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "6cc399642b3125ff5cf6eb68f54a8168ba8b5d157b79e03be58481c181836eca")
        frozen = json.loads(raw)
        for test in frozen["cases"]:
            with self.subTest(test=test["name"]):
                facts = example() | test["patch"]
                encoded = json.dumps(facts, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
                self.assertEqual(hashlib.sha256(encoded).hexdigest(), test["inputSHA256"])
                result, rows = review(facts, frozen["action"], frozen["knowledge"])
                self.assertEqual(rows["ear.notice"]["status"], test["expect"])
                self.assertEqual(result["status"], test["expectOverall"])
                self.assertFalse(result["authorized"] or result["executed"])

    def test_claimed_coverage_requires_each_premise(self):
        windows = [
            (DAY, DAY, True),
            ("2026-11-18", "2026-12-14", False),
            ("2026-12-16", "2026-12-31", False),
            (None, DAY, False), (DAY, None, False), (None, None, False),
        ]
        states = (True, False, None)
        for destination, leg in itertools.product(("SG", "JP", "TW"), ("export", "reexport", "in-country")):
            origin = {"export": "US", "reexport": "JP" if destination == "TW" else "TW",
                      "in-country": destination}[leg]
            base = example() | dict(destination=destination, origin=origin, leg=leg)
            if destination == "SG":
                base.update(NOTE_ONE)
            for interval, conditions, denied, informed in itertools.product(windows, states, states, states):
                start, end, current = interval
                facts = base | dict(licenseFrom=start, licenseThrough=end, licenseConditions=conditions,
                                    licenseDenied=denied, noticeGiven=informed)
                with self.subTest(destination=destination, leg=leg, interval=interval,
                                  conditions=conditions, denied=denied, notice=informed):
                    result, rows = review(facts)
                    excluded = current and conditions is True and denied is False
                    adverse = denied is True or conditions is False
                    self.assertEqual(rows["ear.notice"]["status"], "outside" if excluded else "open")
                    self.assertEqual(result["status"], "block" if adverse else "supported" if excluded else "open")
                    self.assertEqual(rows["ear.permission"]["status"], "block" if adverse else "outside")
                    self.assertEqual(rows["ear.rs"]["status"], "outside")
                    self.assertIs(rows["ear.rs"].get("reliesOnLicenseFile", False), destination == "SG")
                    self.assertIs(rows["ear.notice"].get("reliesOnLicenseFile", False), excluded)
                    self.assertFalse(result["authorized"] or result["executed"])

    def test_reporting_and_notice_are_different(self):
        facts = example() | NOTE_ONE | dict(licenseMatches=False, licenseFrom=None, licenseThrough=None,
                                             licenseConditions=None)
        for notice, state in ((True, "supported"), (False, "block"), (None, "open")):
            with self.subTest(notice=notice):
                result, rows = review(facts | dict(noticeGiven=notice))
                self.assertEqual(rows["ear.rs"]["status"], "outside")
                self.assertEqual(rows["ear.notice"]["status"], state)
                self.assertEqual(result["status"], state)
                self.assertTrue({"ear74310", "ear74424", "ear7622"} <= set(rows["ear.notice"]["sources"]))
        for patch in (dict(exceptionClaimed=True), dict(savingsClaimed=None), dict(licenseMatches=None),
                      dict(reportPlan=None), dict(consigneeHQ="SG"), dict(listedRestriction=None)):
            with self.subTest(patch=patch):
                result, rows = review(facts | dict(noticeGiven=False) | patch)
                self.assertEqual(rows["ear.notice"]["status"], "open")
                self.assertEqual(result["status"], "open")
        result, rows = review(facts | dict(reportPlan=False, noticeGiven=True))
        self.assertEqual(rows["ear.rs"]["status"], "block")
        self.assertEqual(rows["ear.notice"]["status"], "outside")
        self.assertFalse(rows["ear.notice"].get("reliesOnLicenseFile"))
        self.assertEqual(result["status"], "block")

    def test_separate_trigger_and_adverse_information(self):
        base = example() | dict(destination="JP", licenseThrough="2026-12-14", noticeGiven=False)
        for trigger, patch in (
            ("ear.rs", dict(destination="SG")),
            ("ear.hq", dict(userHQ="CN")),
            ("ear.list", dict(listedRestriction=True)),
            ("ear.cloud", dict(dataCenter=True, groupAccess=True, aggregateTPP=12000001)),
        ):
            with self.subTest(trigger=trigger):
                result, rows = review(base | patch)
                self.assertEqual(rows[trigger]["status"], "open")
                self.assertEqual(rows["ear.notice"]["status"], "outside")
                self.assertFalse(rows["ear.notice"].get("reliesOnLicenseFile"))
                self.assertEqual(result["status"], "open")
        result, rows = review(base | dict(knownViolation=True))
        self.assertEqual(rows["ear.notice"]["status"], "open")
        self.assertEqual(rows["ear.gp10"]["status"], "block")
        self.assertEqual(result["status"], "block")

    def test_edition_license_and_source_dates(self):
        start, previous = "2026-11-19", "2026-11-18"
        base = example() | dict(destination="JP", noticeGiven=False, licenseThrough=start)
        for action, knowledge, expected, relies in (
            (previous, DAY, "outside", False), (start, previous, "open", False),
            (start, start, "outside", True), (start, DAY, "outside", True),
            ("2026-11-20", DAY, "open", False), (DAY, start, "open", False),
            (DAY, DAY, "open", False),
        ):
            with self.subTest(action=action, knowledge=knowledge):
                _, rows = review(base, action, knowledge)
                record = rows["ear.notice"]
                self.assertEqual(record["status"], expected)
                self.assertIs(record.get("reliesOnLicenseFile", False), relies)
                self.assertEqual("bisRemoteFAQ" in record["sources"], min(action, knowledge) >= "2026-12-01")
                if min(action, knowledge) >= start:
                    self.assertTrue({"ear74424", "ear7507", "ear7508"} <= set(record["sources"]))
        for field in ("licenseFrom", "licenseThrough", "licenseDenied", "licenseConditions", "licenseMatches"):
            incomplete = example() | dict(destination="JP")
            del incomplete[field]
            with self.subTest(missing=field):
                result, rows = review(incomplete)
                self.assertIn(field, rows["ear.notice"]["dependencies"])
                self.assertEqual(result["status"], "open")

    def test_technical_limits(self):
        for patch in (dict(licenseFrom=DAY, licenseThrough="2026-12-14"), dict(licenseThrough="2026-11-31"),
                      dict(licenseDenied=0), dict(licenseConditions=1), dict(aggregateTPP=2**53)):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                review(example() | patch)
        _, rows = review(example("cloud") | dict(aggregateTPP=2**53 - 1))
        self.assertEqual(rows["ear.cloud"]["status"], "block")

    def test_only_file_dependent_exclusions_reopen_on_withheld_evidence(self):
        from wse.commerce import engine, examples

        for destination, reporting, expected in (
            ("JP", False, ("outside", "open")),
            ("SG", True, ("open", "open")),
            ("SG", False, ("open", "outside")),
        ):
            with self.subTest(destination=destination, reporting=reporting):
                packet = examples.base("export")
                packet["proposal"]["route"]["destination"] = destination
                packet["regulatory"].update(destination=destination)
                if reporting:
                    packet["regulatory"].update(NOTE_ONE)
                examples.document(packet, issue=packet["asOf"])
                packet["evidence"] = [r for r in packet["evidence"] if r["link"] != "license"]
                decision = engine.evaluate(packet)
                checks = {r["id"]: r for r in decision["checks"]}
                for key, state in zip(("ear.rs", "ear.notice"), expected, strict=True):
                    self.assertEqual(checks[key]["state"], state)
                    self.assertEqual(checks[key]["unresolvedPremises"], ["license"] if state == "open" else [])
                self.assertEqual(decision["handoff"], "seek-evidence")
                self.assertFalse(any(decision["permissions"].values()))
