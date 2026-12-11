"""Check the two real annual-filing profiles and their scoped evidence."""

from pathlib import Path
from hashlib import sha256
import os
import tempfile
import unittest
from unittest.mock import patch

from adapters import company_ixbrl
from adapters.company_ixbrl import (
    CACHE_VARIABLE, ENTITY_SCHEME, IFRS_NAMESPACE, read_report, read_snapshot, validate_report,
)

USD = {"namespace": "http://www.xbrl.org/2003/iso4217", "localName": "USD"}
TWD = {"namespace": "http://www.xbrl.org/2003/iso4217", "localName": "TWD"}


def assertions(report):
    return {fact["factId"]: fact for fact in report["assertions"]}


class PublicFilingProfileTests(unittest.TestCase):
    def test_pinned_cover_identity_and_true_filing_date(self):
        expected = {
            "tsmc": ("0001046179", "2026-04-16", 39, 3565),
            "umc": ("0001033767", "2026-04-30", 38, 3440),
        }
        for key, (cik, date, graph_count, fact_count) in expected.items():
            with self.subTest(company=key):
                rep = read_snapshot(key)
                doc = rep["document"]
                self.assertEqual(doc["entity"], {"scheme": ENTITY_SCHEME, "identifier": cik})
                self.assertEqual((doc["form"], doc["fiscalYearEnd"], doc["filedOn"]), ("20-F", "2025-12-31", date))
                self.assertTrue(rep["validation"]["identityVerified"])
                self.assertEqual(rep["validation"]["evidenceMode"], "frozen-processor-run")
                self.assertEqual(rep["validation"]["diagnostics"], [])
                self.assertEqual(rep["validation"]["processedFactCount"], fact_count)
                self.assertEqual(len(rep["validation"]["taxonomy"]["sha256"]), graph_count)

    def test_currency_period_and_entity_stay_distinct(self):
        tsmc = assertions(read_snapshot("tsmc"))
        umc = assertions(read_snapshot("umc"))
        self.assertEqual(tsmc["f-132"]["value"], "7932842500000")
        self.assertEqual(umc["ixv-56975"]["value"], "567274863000")
        self.assertNotEqual(tsmc["f-132"]["entity"], umc["ixv-56975"]["entity"])
        self.assertEqual(tsmc["f-132"]["unit"], TWD)
        self.assertEqual(tsmc["f-133"]["unit"], USD)
        self.assertEqual(tsmc["f-132"]["period"], "2026-01-01T00:00:00")
        self.assertEqual(tsmc["f-131"]["period"], "2025-01-01T00:00:00")
        for row, amount in ((tsmc["f-232"], "3809054300000"), (umc["ixv-59004"], "237553199000")):
            self.assertEqual(row["concept"], {"namespace": IFRS_NAMESPACE, "localName": "RevenueFromContractsWithCustomers"})
            self.assertEqual(row["value"], amount)
            self.assertEqual(row["period"], "2025-01-01T00:00:00/2026-01-01T00:00:00")
            self.assertEqual(row["unit"], TWD)
            self.assertEqual(row["dimensions"], [])

    def test_expanded_dimensional_members_and_issuer_extensions_are_preserved(self):
        tsmc = assertions(read_snapshot("tsmc"))
        umc = assertions(read_snapshot("umc"))
        self.assertEqual(tsmc["f-3556"]["dimensions"][0]["axis"]["localName"], "MajorCustomersAxis")
        self.assertEqual(tsmc["f-3556"]["dimensions"][0]["member"]["localName"], "CustomerAMember")
        self.assertNotEqual(tsmc["f-3556"]["dimensions"][0]["member"]["namespace"], IFRS_NAMESPACE)
        self.assertEqual(len(umc["ixv-60188"]["dimensions"]), 3)
        self.assertEqual(tsmc["f-150"]["concept"]["localName"], "AccruedProfitSharingBonusToEmployeesAndCompensationToDirectors")
        self.assertEqual(umc["ixv-57029"]["concept"]["localName"], "NoncurrentGuaranteeDeposits")
        self.assertNotEqual(tsmc["f-150"]["concept"]["namespace"], umc["ixv-57029"]["concept"]["namespace"])

    def test_mutated_extract_and_unavailable_original_fail_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)
            (path / "snapshots").mkdir()
            (path / "snapshots" / "tsmc.json").write_text("{}")
            with patch.object(company_ixbrl, "DIRECTORY", path):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    read_snapshot("tsmc")
            validation = validate_report("umc", cache_dir=path)
        self.assertFalse(validation["valid"])
        self.assertFalse(validation["processorCompleted"])
        self.assertEqual(validation["diagnostics"][0]["code"], "wse:companyArtifactUnavailable")

    def test_pinned_peer_bytes_cannot_substitute_for_the_requested_issuer(self):
        peer = (company_ixbrl.DIRECTORY / "snapshots" / "umc.json").read_bytes()
        pins = {
            "tsmc": {**company_ixbrl.COMPANY_ENTRIES["tsmc"], "snapshot": {"sha256": sha256(peer).hexdigest()}},
        }
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)
            target = path / "snapshots" / "tsmc.json"
            target.parent.mkdir()
            target.write_bytes(peer)
            with (
                patch.object(company_ixbrl, "DIRECTORY", path),
                patch.object(company_ixbrl, "COMPANY_ENTRIES", pins),
                self.assertRaisesRegex(ValueError, "does not match the pinned report"),
            ):
                read_snapshot("tsmc")

    @unittest.skipUnless(os.getenv(CACHE_VARIABLE), "Set the local publisher cache path to revalidate originals")
    def test_original_filings_reproduce_frozen_processor_results(self):
        for key in ("tsmc", "umc"):
            with self.subTest(company=key):
                offline = read_report(key)
                frozen = read_snapshot(key)
                self.assertEqual(offline["validation"]["evidenceMode"], "local-processor-run")
                self.assertEqual(offline["assertions"], frozen["assertions"])
                self.assertEqual(offline["document"], frozen["document"])
                self.assertEqual(offline["validation"]["taxonomy"], frozen["validation"]["taxonomy"])
                self.assertEqual(offline["validation"]["diagnostics"], [])
