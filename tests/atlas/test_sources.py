"""Offline provenance checks. A publisher response hash describes bytes at acquisition only."""
from collections import Counter
from datetime import date
from hashlib import sha256
import re
import unittest
from urllib.parse import urldefrag, urlsplit

from wse.records import ROOT, index_unique, load


CATALOG = ROOT / "catalog/atlas"
RESEARCH = ROOT / "research/atlas"
# These public rights notices govern reuse. They cannot stand in for a source.
TERMS = {
    "https://ghgprotocol.org/terms-use",
    "https://www.globalreporting.org/copyright/",
    "https://www.globalreporting.org/media/mgspa4n4/gri-global-website-term-of-use-mpgc-05222025_25-august.pdf",
}


def observations(receipts):
    """Preserve the CELEX acquisition URL separately from the resolved English text."""
    if receipts["version"] == "eu-acquisition/1":
        return receipts["documents"]
    if receipts["version"] == "institutional-receipts/1":
        return receipts["receipts"]
    if receipts["version"] == "wse-source-receipts/1":
        return receipts["observations"]
    raise ValueError("Unknown receipt format")


def source_url(row):
    if row["url"] in TERMS:
        return None
    return row["resolved"] if "celex" in row else row["url"]


class AtlasSourceReceipts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {path.stem: index_unique(load(path)["sources"], path.stem)
                       for path in CATALOG.glob("*.json")}
        cls.receipts = {path.name.removesuffix("-receipts.json"): load(path)
                        for path in RESEARCH.glob("*-receipts.json")}

    def test_inventory_and_check_locators(self):
        self.assertEqual(self.sources.keys(), self.receipts.keys())
        self.assertTrue({"enterprise", "industry", "gri", "ifrs", "digital",
                         "institutional", "eu", "hardware", "purpose", "sourcing",
                         "sector", "counterparty", "payments", "borders", "partners",
                         "exposure", "integrity-risk", "advance"} <= self.sources.keys())
        seen = set()
        for group, sources in self.sources.items():
            self.assertTrue(sources, group)
            self.assertFalse(seen.intersection(sources), group)
            seen.update(sources)
            for source in sources.values():
                with self.subTest(source=source["id"]):
                    self.assertTrue(source["locator"].strip())
                    self.assertTrue(source["edition"].strip())
                    for check in source.get("checks", []):
                        self.assertTrue(check["locator"].strip(), check["id"])
                        self.assertNotIn(check["locator"].strip().lower(),
                                         {"tbd", "n/a", "unknown", "-", "pending"})

    def assert_response(self, row, observed):
        self.assertRegex(row["sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(urlsplit(row["url"]).scheme, "https")
        if "bytes" in row:
            self.assertGreater(row["bytes"], 0)
        if "status" in row:
            self.assertEqual(row["status"], 200)
        if "celex" in row:
            self.assertEqual(row["http"], 200)
            self.assertEqual(row["url"], "https://publications.europa.eu/resource/celex/" + row["celex"])
            self.assertTrue(row["resolved"].startswith("https://publications.europa.eu/resource/cellar/"))
        elif "basis" in row:
            self.assertTrue(row["basis"].strip())
        if "retrieved" in row or "celex" in row:
            self.assertEqual(date.fromisoformat(row["retrieved"][:10]), observed)
        if urlsplit(row["url"]).hostname == "www.evs.ee":
            self.assertIn("EVS", row["basis"])
            self.assertIn("metadata", row["basis"].lower())

    def test_receipt_binds_exact_source_and_url(self):
        for group, sources in self.sources.items():
            receipts = self.receipts[group]
            with self.subTest(group=group):
                observed = date.fromisoformat(receipts.get("observed") or receipts["asOf"])
                self.assertTrue(receipts["rights"])
                self.assertTrue(receipts.get("method") or receipts.get("acquisition"))
                direct = Counter()
                for row in observations(receipts):
                    self.assert_response(row, observed)
                    ids = row["sourceIds"]
                    self.assertEqual(len(ids), len(set(ids)))
                    self.assertFalse(set(ids) - sources.keys(), row["url"])
                    for key in ids:
                        # Supporting material, disclosures about terms and excluded
                        # records never substitute for the identified publication.
                        source = sources[key]
                        url = urldefrag(source["url"]).url if "path" in row else source["url"]
                        if url == source_url(row):
                            direct[key] += 1
                            for field in ("edition", "locator"):
                                if field in row:
                                    self.assertEqual(row[field], source[field], key)
                self.assertEqual(direct, Counter(sources.keys()))
                for row in receipts.get("failures", []):
                    self.assertNotEqual(row.get("status"), 200)
                    self.assertNotIn(row["url"], {s["url"] for s in sources.values()})

    def test_scope_rechecks_preserve_original_receipts(self):
        # Repeat visits can return different bytes. They never replace the
        # acquisition that binds the source in its own catalog group.
        expected = {
            ("counterparty", "institutional"): {"fatf-legal-persons"},
            ("sourcing", "digital"): {
                "digital-nist-800-161", "digital-gs1-epcis",
                *("digital-isa-62443-" + part for part in ("2-1", "2-3", "2-4", "3-2", "3-3", "4-1", "4-2")),
            },
            ("sector", "industry"): {"iso-22000-2018"},
            ("purpose", "industry"): {"iso-31000-2018", "iso-37301-2021", "iso-22301-2019"},
        }
        for (group, original), required in expected.items():
            receipt = self.receipts[group]
            rows = receipt[original + "ScopeRechecks"]
            self.assertCountEqual([key for row in rows for key in row["sourceIds"]], required)
            for row in rows:
                with self.subTest(group=group, url=row["url"]):
                    self.assert_response(row, date.fromisoformat(receipt["observed"]))
                    self.assertTrue({"bytes", "status", "retrieved", "basis"} <= row.keys())
                    self.assertTrue(row["sourceIds"])
                    for key in row["sourceIds"]:
                        source = self.sources[original][key]
                        self.assertTrue(source["checks"])
                        self.assertEqual(row["url"], source["url"])

    def test_basel_principles_have_a_separate_publication_receipt(self):
        key = "bcbs-operational-resilience"
        source = self.sources["institutional"][key]
        urls = [row["url"] for row in observations(self.receipts["institutional"])
                if key in row["sourceIds"]]
        document = "https://www.bis.org/publications/202103-guidelines-principles-operational-resilience.pdf"
        self.assertNotEqual(source["url"], document)
        self.assertIn(document, urls)

    def test_terms_and_references_stay_distinct(self):
        gri = self.receipts["gri"]
        terms = {r["url"] for r in observations(gri) if r["url"] in TERMS}
        self.assertEqual(terms, TERMS)
        self.assertIn("automated", " ".join(gri["rights"]).lower())
        for group, sources in self.sources.items():
            for source in sources.values():
                self.assertNotIn(source["url"], TERMS)
                if source["id"] == "iso-37000":
                    self.assertEqual(source["url"], "https://committee.iso.org/ISO_37000_Governance")
                    self.assertEqual(source["edition"], "2021")
                    self.assertEqual(group, "purpose")
                elif urlsplit(source["url"]).hostname == "committee.iso.org":
                    self.assertIn("Journal", source["edition"])
                    self.assertFalse(source.get("checks"), source["id"])

    def test_advance_policy_receipt_and_bilingual_prompts(self):
        receipt, = observations(self.receipts["advance"])
        source = self.sources["advance"]["wse-advance"]
        self.assertEqual(receipt["path"], "docs/standards/advance-policy.md")
        doc = (ROOT / receipt["path"]).read_bytes()
        self.assertEqual(sha256(doc).hexdigest(), receipt["sha256"])
        self.assertEqual(len(doc), receipt["bytes"])
        for check in source["checks"]:
            for line in [check["locator"], *check["question"], *check["need"]]:
                self.assertIn(line, doc.decode())

    def test_illustrations_are_local_and_reproducible(self):
        group = "enterprise"
        for row in observations(self.receipts[group]):
            self.assertNotIn("status", row)
            self.assertEqual(row["path"], "docs/standards/templates.md")
            doc = (ROOT / row["path"]).read_bytes()
            self.assertEqual(sha256(doc).hexdigest(), row["sha256"])
            self.assertEqual(len(doc), row["bytes"])
            headings = re.findall(r"^## (.+)$", doc.decode("utf-8"), re.M)
            for key in row["sourceIds"]:
                source = self.sources[group][key]
                self.assertIn(source["kind"], {"policy", "consideration"})
                self.assertIn(source["title"], headings)
                self.assertEqual(urldefrag(source["url"]).fragment,
                                 source["title"].lower().replace(" ", "-"))
