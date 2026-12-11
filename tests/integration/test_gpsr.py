"""Check the source-reviewed online-offer investigation through the application route."""

import unittest

from wse.service import run_scenario


SCENARIO = "formosa-consumer-online-offer"
RESPONSIBLE_PERSON = "eu.gpsr.article19.responsible-person-contact"


class OfferAssessmentTests(unittest.TestCase):
    def test_scoped_offer_identifies_and_remediates_missing_contact(self):
        result = run_scenario(SCENARIO, {"includeCoverageGaps": False})
        options = {option["id"]: option for option in result["alternatives"]}
        findings = {item["ruleId"]: item for item in options["publish"]["findings"]}
        self.assertEqual(result["status"], "conditional")
        self.assertEqual(findings[RESPONSIBLE_PERSON]["evaluation"], "condition-unmet")
        source_ref = result["provenance"]["interpretations"][
            findings[RESPONSIBLE_PERSON]["interpretationId"]
        ]["sourceRefs"][0]
        self.assertIn("Article 19(b)", source_ref["provisions"])
        self.assertIn(source_ref["sourceId"], result["provenance"]["sources"])
        self.assertEqual(options["correct"]["status"], "ready-within-assessed-scope")
        self.assertEqual(result["recommendation"]["alternativeId"], "correct")
        in_store = {item["ruleId"]: item for item in options["in-store"]["findings"]}
        self.assertEqual(in_store[RESPONSIBLE_PERSON]["evaluation"], "not-applicable")

    def test_broader_offer_preserves_unassessed_requirements(self):
        result = run_scenario(SCENARIO)
        self.assertEqual(result["status"], "review-required")
        self.assertTrue(result["questionCoverage"]["materialOmissions"])
        self.assertEqual(result["recommendation"]["eligibleIds"], [])
        with self.assertRaisesRegex(ValueError, "Jurisdiction profile is unavailable for this scenario"):
            run_scenario(SCENARIO, {"profile": "TW"})
