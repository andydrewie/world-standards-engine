"""Controlled mismatches applied to copies of the two new issuer mappings."""

from copy import deepcopy
from unittest import TestCase

from wse.records import load
from .__main__ import CATALOG, HERE, check_mapping, register


class FilingMappingTests(TestCase):
    @classmethod
    def setUpClass(cls):
        from .__main__ import profile

        cls.records = load(CATALOG)
        register(cls.records)
        cls.addClassCleanup(cls.restore, profile, cls.records)

    @staticmethod
    def restore(profile, records):
        for code in records["companies"]:
            profile.COMPANY_ENTRIES.pop(code)
        for item in records["artifacts"]:
            profile.ARTIFACTS.pop(item["url"])

    def test_issuer_scope_and_quantity(self):
        for code in self.records["companies"]:
            report = load(HERE / f"{code}.json")
            issuer = load(HERE.parent / "issuers" / f"{code}.json")
            check_mapping(code, report, issuer)
            for field, replacement in (
                ("period", "2024"), ("scope", "parent"), ("unit", "USD"),
                ("value", "236114"), ("sha256", "f" * 64), ("locator", "unrelated"),
            ):
                with self.subTest(code=code, field=field):
                    wrong = deepcopy(issuer)
                    wrong["extra"]["issuedRevenue"][field] = replacement
                    with self.assertRaises(ValueError):
                        check_mapping(code, report, wrong)

    def test_segment_and_identity_cannot_replace_group_total(self):
        for code in self.records["companies"]:
            report = load(HERE / f"{code}.json")
            issuer = load(HERE.parent / "issuers" / f"{code}.json")
            for field, replacement in (
                ("dimensions", [{"axis": "Segment"}]),
                ("entity", {"scheme": "http://www.sec.gov/CIK", "identifier": "0000000000"}),
                ("valueState", "nil"),
            ):
                with self.subTest(code=code, field=field):
                    wrong = deepcopy(report)
                    target = next(a for a in wrong["assertions"] if a["factId"] == issuer["extra"]["issuedRevenue"]["locator"])
                    target[field] = replacement
                    with self.assertRaises(ValueError):
                        check_mapping(code, wrong, issuer)
