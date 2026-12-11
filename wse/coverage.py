"""Generate the public coverage snapshot from versioned project records."""

import argparse
import json

from .records import ROOT, index_unique, load, validate
from .service import list_domains, list_scenarios

OUTPUT = ROOT / "COVERAGE.md"
MANIFEST = ROOT / "runs/2026-12-11-reporting/manifest.json"
DOMAIN_PATH = ROOT / "catalog/domains.json"
COST_DOMAIN = "financial-accounting"
REPORTING_CASE = "formosa-us-annual-reporting"
SCENARIOS_BY_RULE = {
    "us.sec.regsx.3-01.audited-balance-sheets": [REPORTING_CASE],
    "us.epa.ghgrp.ry2025.stationary-combustion-report": [REPORTING_CASE],
    "internal.formosa.annual-reporting.facility-lineage": [REPORTING_CASE],
    "eu.cra.article13.4.risk-assessment": ["formosa-inspection-release"],
    "us.fcc.15.101.class-a-authorization": ["formosa-inspection-release"],
    "contract.customer.release-evidence": ["formosa-inspection-release"],
    "eu.gdpr.article28.3.processor-instrument": ["formosa-remote-support"],
    "tw.pdpa.article8.collection-notice": ["formosa-taiwan-collection"],
    **{f"eu.gpsr.article19.{kind}": ["formosa-consumer-online-offer"]
       for kind in ("manufacturer-contact", "responsible-person-contact", "product-identification", "warnings")},
}



def load_validated():
    pack = load(ROOT / "catalog/rule-packs.json")
    domains = index_unique(list_domains(), "domain")
    profiles = index_unique(pack["profiles"], "profile")
    scenarios = index_unique(list_scenarios(), "scenario")
    rules = index_unique(pack["rules"], "rule")
    sources = index_unique(load(ROOT / "catalog/sources.json")["records"], "source")
    interpretations = index_unique(load(ROOT / "catalog/interpretations.json")["records"], "interpretation")
    for record_type, records in (
        ("source", sources), ("interpretation", interpretations), ("rule", rules), ("scenario", scenarios)
    ):
        for record in records.values():
            validate(record_type, record)
    for interpretation in interpretations.values():
        for ref in interpretation["sourceRefs"]:
            if sources[ref["sourceId"]]["version"] != ref["sourceVersion"]:
                raise ValueError(f"Unresolved pinned source {ref['sourceId']}")
    for rule in rules.values():
        interpretations[rule["interpretationId"]]
        for id_ in rule["profiles"]:
            profiles[id_]
        for id_ in rule["domains"]:
            domains[id_]
        for id_ in SCENARIOS_BY_RULE.get(rule["id"], []):
            scenarios[id_]
    return domains, profiles, rules, scenarios, sources, interpretations


def desired_domains():
    domains, _, rules, _, _, _ = load_validated()
    for domain in domains.values():
        domain_rules = sorted(rule["id"] for rule in rules.values() if domain["id"] in rule["domains"])
        domain["executableRuleIds"] = domain_rules
        domain["scenarioIds"] = sorted({
            id_ for rule_id in domain_rules for id_ in SCENARIOS_BY_RULE.get(rule_id, [])
        })
        domain["proofIds"] = []
        if domain_rules:
            domain["implementationStatus"] = "scoped-implementation"
        elif domain["id"] == COST_DOMAIN:
            domain["implementationStatus"] = "structured-evidence-mapping"
            domain["scenarioIds"] = ["formosa-inspection-release"]
        else:
            domain["implementationStatus"] = "not-implemented"
    return list(domains.values())


def render():
    domains, profiles, rules, scenarios, sources, interpretations = load_validated()
    manifest = load(MANIFEST)
    source_acquired = sum(
        any(artifact.get("sha256") for artifact in record.get("acquisition", {}).get("artifacts", []))
        for record in sources.values()
    )
    machine_reviewed = sum(
        bool(record.get("review", {}).get("machineReviewer"))
        for record in interpretations.values()
    )
    profiles_used = {profile for rule in rules.values() for profile in rule["profiles"] if not rule["id"].startswith(("contract.", "internal."))}
    proof_observation = next((x for x in manifest["observations"] if x.get("proofCount")), {})
    proof_count = proof_observation.get("proofCount", "Awaiting integrated verification")
    lines = [
        "# Coverage and current capability",
        "",
        "Taiwan is the center of the current enterprise workbench. TSMC and UMC use the same four research workflows and authoritative Lean evaluator. Review omissions alongside each assessment.",
        "",
        "## Taiwan enterprise release",
        "",
        "| Scope | Executable coverage and evidence |",
        "| --- | --- |",
        "| Taiwan | Selected domestic financial filing, audit committee and board approval, comparative presentation, sustainability report and assurance, and phased annual report chapter rules. |",
        "| Taiwan related-party acquisition | Hypothetical direct real-property and operating-equipment purchases. Uses separate issuer financial-report assets and selected approval, appraisal, cost review and disclosure routes under the 24 July 2025 FSC edition. |",
        "| Japan | Selected hypothetical Water Pollution Control Act Articles 5 and 9 installation cases for evidenced group locations. |",
        "| South Korea, China, Vietnam, Australia, Singapore, United States, European Union | Company presence, legal relationship or documentary context as evidenced. The Taiwan workbench introduces no requirements for these comparison jurisdictions. |",
        "| Actual public reports | Both FY2025 SEC Form 20-F filings validated with Arelle in scoped research. The workbench replays pinned selected facts. Taiwan domestic requirements have separate evidence. |",
        "| Open boundaries | Practitioner review, matching internal authorizations and receipts, exact designated Chinese ISSB edition download, GRI and broader taxonomy use rights, and national or local requirements outside assessed scope. |",
        "",
        "See the [Taiwan contract](research/releases/taiwan-v1.json), [company sources](cases/taiwan/companies/README.md), [operative Taiwan sources](cases/taiwan/law/README.md) and [network](cases/taiwan/network/network-v1.json).",
        "",
        "[Acquisition scope, sources and reproduction](cases/investigations/corporate-governance-tw-related-party/README.md) · [Frozen WSE-024 contract](research/releases/taiwan-wse-024-v1.json) · [Partial T4 evidence requirements](cases/taiwan/law/edition-verification-requirements.json)",
        "",
        "## Existing scoped profiles",
        "",
        "| Unit | Observed coverage |",
        "| --- | --- |",
        f"| Business domains | {len(domains)} registered. {sum(bool(d['executableRuleIds']) for d in domains.values())} have at least one scoped rule. |",
        f"| Source records | {len(sources)} recorded. {source_acquired} identify an acquired artifact by its SHA-256. |",
        f"| Versioned interpretations | {len(interpretations)} recorded. {machine_reviewed} identify a machine reviewer. |",
        f"| Executable rules | {len(rules)} rule declarations in the [active package](catalog/rule-packs.json). |",
        f"| Jurisdiction profiles | {len(profiles)} selectable profiles. {len(profiles_used)} contain at least one scoped statutory or regulatory rule. |",
        f"| Named scenarios | {len(scenarios)} user-facing questions with alternatives and typed evidence. |",
        f"| Checked declarations | {proof_count} in the current [verification manifest](runs/2026-12-11-reporting/manifest.json). General properties apply to the modeled evaluator. |",
        "| XBRL | WSE xBRL-JSON input and output, plus SEC DEI 2025 and FASB US GAAP 2025 issued-taxonomy inputs validated offline after provisioning. |",
        "| Native evidence | CycloneDX 1.6 input with revision, firmware digest and knowledge-date matching. |",
        "| Practitioner review | 0 recorded. |",
        "",
        "## Executable scope by domain",
        "",
        "| Domain | Active rule IDs or capability |",
        "| --- | --- |",
    ]
    for domain in domains.values():
        references = ", ".join(f"`{id_}`" for id_ in domain["executableRuleIds"])
        if not references:
            references = "Scoped XBRL cost mapping" if domain["id"] == COST_DOMAIN else "Source discovery"
        lines.append(f"| {domain['name']} | {references} |")
    lines.extend([
        "",
        "## Verification and scope",
        "",
        "Counts refer to records in this repository. A machine review supports research use. Practitioner review, management authorization, evidence authentication, and complete applicable-law coverage each require their own records.",
        "",
        "See the [status index](STATUS.md), [benchmark](research/benchmark/README.md), [source packages](cases/investigations/README.md), [XBRL profile](adapters/xbrl/README.md), and [native profile](adapters/native/README.md).",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    expected_domains = desired_domains()
    if args.check:
        if expected_domains != list_domains() or OUTPUT.read_text() != render():
            parser.error("Coverage records differ from the validated registry. Run python -m wse.coverage.")
    else:
        document = load(DOMAIN_PATH)
        document["status"] = "scoped-research-coverage"
        document["domains"] = expected_domains
        DOMAIN_PATH.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n")
        OUTPUT.write_text(render())


if __name__ == "__main__":
    main()
