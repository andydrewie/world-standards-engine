"""Check that the workbench, evaluator and generated coverage use the same inventory."""

import unittest

from wse.coverage import desired_domains, load_validated
from wse.records import ROOT, load
from wse.taiwan import assess, metadata
from wse.workbench_registry import load_bundle, read_registry, validate_bundle, workbench_ids, workflow_bundles


class WorkbenchRegistryTests(unittest.TestCase):
    def test_navigation_rules_and_provenance_for_both_companies(self):
        registry = read_registry()
        explorer = metadata()
        identifiers = workbench_ids()
        self.assertEqual(tuple(workflow["id"] for workflow in explorer["workflows"]), identifiers)
        self.assertCountEqual(
            (identifier for group in explorer["navigation"] for identifier in group["workflowIds"]),
            identifiers,
        )
        self.assertEqual(set(explorer["relatedWorkflows"]), set(identifiers))
        self.assertIn("assurance-evidence-fit", explorer["relatedWorkflows"]["fact-reuse"])
        self.assertIn("fact-reuse", explorer["relatedWorkflows"]["assurance-evidence-fit"])
        self.assertIn("facility-change-of-use", explorer["relatedWorkflows"]["related-party-acquisition"])
        self.assertIn("related-party-acquisition", explorer["relatedWorkflows"]["facility-change-of-use"])
        self.assertNotEqual(explorer["workflowLabels"]["assurance-evidence-fit"]["baseline"],
                            explorer["labels"]["baseline"])

        for workflow in registry["workflows"]:
            identifier = workflow["id"]
            packages = workflow_bundles(identifier, registry)
            rules = {rule["id"]: rule for package in packages for rule in package["rules"]}
            readings = {row["id"]: row for package in packages for row in package["interpretations"]}
            for company in ("tsmc", "umc"):
                with self.subTest(workflow=identifier, company=company):
                    result = assess(company, identifier)
                    actual = result["provenance"]
                    self.assertEqual(set(actual["rules"]), set(rules))
                    self.assertCountEqual((row["id"] for row in result["alternatives"]), workflow["alternatives"])
                    for rule in rules.values():
                        interpretation = readings[rule["interpretationId"]]
                        self.assertEqual(actual["rules"][rule["id"]]["jurisdiction"], rule["profiles"][0])
                        self.assertIn(interpretation["id"], actual["interpretations"])
                        for reference in interpretation["sourceRefs"]:
                            self.assertEqual(actual["sources"][reference["sourceId"]]["version"], reference["sourceVersion"])

    def test_domain_inventory_contains_workbench_and_standalone_rules(self):
        inventory = load_validated()
        published = load(ROOT / "catalog/domains.json")["domains"]
        self.assertEqual(published, desired_domains(inventory))
        reported = {rule for domain in published for rule in domain["executableRuleIds"]}
        self.assertEqual(reported, set(inventory["rules"]))
        for identifier in ("tw.acq.art15.ordinary-approval", "jp.wpca.art9.installation-wait",
                           "tw.reuse.financial-scope", "tw.sea.article36.annual-financial-filing",
                           "tw.assurance.criteria", "tw.fac.use.final-approval",
                           "eu.cra.article13.4.risk-assessment"):
            self.assertIn(identifier, reported)
        self.assertEqual(inventory["workbench"]["operative"], {"TW", "JP"})
        self.assertEqual(inventory["workbench"]["jurisdictions"]["US"]["releaseCapability"], "issued-xbrl-data-route")

    def test_bundle_rejects_unresolved_source_version(self):
        registry = read_registry()
        package = next(row for row in registry["packages"] if row["id"] == "taiwan-acquisition")
        bundle = load_bundle(package)
        reference = bundle["interpretations"][0]["sourceRefs"][0]
        reference["sourceVersion"] = "mismatched-edition"
        domains = {row["id"] for row in load(ROOT / "catalog/domains.json")["domains"]}
        with self.assertRaisesRegex(ValueError, "Unresolved pinned source"):
            validate_bundle(bundle, package["jurisdictions"], domains)

    def test_workflow_rejects_selector_that_would_hide_its_rules(self):
        registry = read_registry()
        workflow = next(row for row in registry["workflows"] if row["id"] == "cross-border-operation")
        workflow["packages"][0]["rulePrefixes"] = ["out.of.scope."]
        with self.assertRaisesRegex(ValueError, "Rule prefixes do not match"):
            workflow_bundles(workflow["id"], registry)
