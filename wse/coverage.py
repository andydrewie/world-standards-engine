"""Generate the public coverage snapshot from registered runtime packages."""

import argparse
from collections import Counter
import json
import re

from engine.check_proofs import CAP_LOCK, CAP_TRUSTED, LOCK, TRUSTED, verify_lock

from .records import ROOT, digest, index_unique, load
from .service import list_scenarios
from .workbench_registry import (
    load_bundle,
    read_registry,
    validate_bundle,
    workbench_config,
    workbench_navigation,
    workflow_bundles,
)

OUTPUT = ROOT / "COVERAGE.md"
PROOF_MANIFEST = "runs/2026-12-11-taiwan-acquisition/manifest.json"
NETWORK_PATH = "cases/taiwan/network/network-v1.json"
DOMAIN_PATH = ROOT / "catalog/domains.json"
COST_DOMAIN = "financial-accounting"
REPORTING_CASE = "formosa-us-annual-reporting"
LEGACY_PACKAGE = {
    "id": "legacy-decisions",
    "files": {"rules": "catalog/rule-packs.json", "sources": "catalog/sources.json",
              "interpretations": "catalog/interpretations.json"},
}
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


def _proof_observation():
    manifest = load(ROOT / PROOF_MANIFEST)
    engine = manifest["mapAndEngine"]
    commit = manifest["verifiedImplementationCommit"]
    count = engine["proofDeclarationCount"]
    if not re.fullmatch(r"[0-9a-f]{40}", commit) or not re.fullmatch(r"[0-9a-f]{64}", engine["evaluatorSha256"]):
        raise ValueError("Malformed verified proof build identifier")
    if type(count) is not int or count < 1:
        raise ValueError("Expected observed proof declarations")
    if (ROOT / "lean-toolchain").read_text().strip() != engine["leanToolchain"]:
        raise ValueError("The observed proof toolchain differs from the repository pin")
    for lock, targets in ((LOCK, TRUSTED), (CAP_LOCK, CAP_TRUSTED)):
        path = lock.relative_to(ROOT).as_posix()
        if digest(lock.read_bytes()) != manifest["inputSha256"][path]:
            raise ValueError(f"The retained proof observation no longer matches {path}")
        verify_lock(lock, targets)
    checks = manifest["hostedChecks"]
    if not checks or any(check["headSha"] != commit or check["conclusion"] != "success" for check in checks):
        raise ValueError("Hosted proof verification does not match the recorded implementation")
    return {"count": count, "commit": commit, "manifest": PROOF_MANIFEST}


def _workbench_inventory(domains):
    registry = read_registry()
    config = workbench_config(registry)
    workbench_navigation(registry)
    network = load(ROOT / NETWORK_PATH)
    jurisdictions = index_unique(network["jurisdictions"], "network jurisdiction")
    sources = index_unique(network["sources"], "network source")
    edges = index_unique(network["regulatoryReferenceEdges"], "network reference edge")
    for entry in [*jurisdictions.values(), *edges.values()]:
        if not set(entry["sourceIds"]) <= set(sources):
            raise ValueError(f"Unresolved network source for {entry['id']}")

    package_specs = index_unique(registry["packages"], "workbench package")
    packages = {identifier: load_bundle(record) for identifier, record in package_specs.items()}
    workbench_rules = index_unique(
        (rule for bundle in packages.values() for rule in bundle["rules"]), "workbench rule"
    )
    for identifier, record in package_specs.items():
        declared = set(record["jurisdictions"])
        actual = {profile for rule in packages[identifier]["rules"] for profile in rule["profiles"]}
        if not declared or declared != actual or not declared <= set(jurisdictions):
            raise ValueError(f"Declared and executable jurisdictions differ for {identifier}")
        validate_bundle(packages[identifier], declared, domains)
    if not set(config["actions"]) <= set(workbench_rules):
        raise ValueError("Workbench action metadata cites an unregistered rule")

    by_workflow = {}
    used_packages = set()
    for workflow in registry["workflows"]:
        identifier = workflow["id"]
        ids = [binding["packageId"] for binding in workflow["packages"]]
        if len(ids) != len(set(ids)):
            raise ValueError(f"Repeated package for {identifier}")
        used_packages.update(ids)
        bundles = workflow_bundles(identifier, registry, packages)
        chosen = index_unique((r for bundle in bundles for r in bundle["rules"]), "bound workflow rule")
        for name in ("sources", "interpretations"):
            combined = {}
            for bundle in bundles:
                for record in bundle[name]:
                    old = combined.setdefault(record["id"], record)
                    if old != record:
                        raise ValueError(f"Conflicting {name} identity for {identifier}: {record['id']}")
        by_workflow[identifier] = chosen
    if used_packages != set(packages) or set().union(*by_workflow.values()) != set(workbench_rules):
        raise ValueError("Registered workbench packages contain executable rules with no workflow binding")
    operative = {profile for rule in workbench_rules.values() for profile in rule["profiles"]}
    for entry in jurisdictions.values():
        if entry["releaseCapability"] == "reference-only" and entry["id"] in operative:
            raise ValueError(f"Reference-only context {entry['id']} has bound rules")
        cited_ids = entry.get("ruleIds", [])
        if any(identifier not in workbench_rules or entry["id"] not in workbench_rules[identifier]["profiles"]
               for identifier in cited_ids):
            raise ValueError(f"Network rule attribution differs for {entry['id']}")
    return {"packages": packages, "packageSpecs": package_specs, "rules": workbench_rules,
            "byWorkflow": by_workflow, "workflows": config["workflows"], "jurisdictions": jurisdictions,
            "operative": operative}


def _validate_domain_references(domains, rules):
    benchmark_cases = {}
    for domain in domains.values():
        for relationship in domain["relationships"]:
            if relationship["domainId"] not in domains:
                raise ValueError(f"Unresolved related domain for {domain['id']}")
            evidence = relationship.get("evidence")
            if not evidence:
                continue
            path = evidence["benchmarkPath"]
            if path not in benchmark_cases:
                benchmark_cases[path] = index_unique(load(ROOT / path)["cases"], "adjudicated case")
            if evidence["ruleId"] not in rules or evidence["adjudicatedCaseId"] not in benchmark_cases[path]:
                raise ValueError(f"Unresolved rule or adjudicated case for {domain['id']} in {path}")


def load_validated():
    document = load(DOMAIN_PATH)
    domains = index_unique(document["domains"], "business domain")
    profiles = index_unique(load(ROOT / "catalog/rule-packs.json")["profiles"], "legacy profile")
    scenarios = index_unique(list_scenarios(), "legacy scenario")
    legacy = load_bundle(LEGACY_PACKAGE)
    legacy_rules = validate_bundle(legacy, profiles, domains)["rules"]
    for rule_id, scenario_ids in SCENARIOS_BY_RULE.items():
        rule = legacy_rules[rule_id]
        for scenario_id in scenario_ids:
            if not set(rule["profiles"]) & set(scenarios[scenario_id]["supportedProfiles"]):
                raise ValueError(f"Legacy scenario {scenario_id} has no profile for {rule_id}")
    workbench = _workbench_inventory(domains)
    from .change import bundle as change_bundle
    change = change_bundle()
    records = [legacy, *workbench["packages"].values(), change]
    rules = index_unique((row for bundle in records for row in bundle["rules"]), "executable rule")
    _validate_domain_references(domains, rules)
    catalog_records = {}
    for name in ("sources", "interpretations"):
        versions = {}
        for bundle in records:
            for record in bundle[name]:
                key = (record["id"], record["version"])
                old = versions.setdefault(key, record)
                if old != record:
                    raise ValueError(f"Conflicting versioned {name} identity {key}")
        catalog_records[name] = versions
    return {"document": document, "domains": domains, "rules": rules, "legacyRules": legacy_rules,
            "legacyProfiles": profiles, "scenarios": scenarios, "workbench": workbench, "change": change,
            "proofs": _proof_observation(), **catalog_records}


def desired_domains(snapshot=None):
    if snapshot is None:
        snapshot = load_validated()
    entries = []
    for domain in snapshot["domains"].values():
        identifier = domain["id"]
        rule_ids = sorted(rule["id"] for rule in snapshot["rules"].values() if identifier in rule["domains"])
        scenario_ids = {case for rule_id in rule_ids for case in SCENARIOS_BY_RULE.get(rule_id, [])}
        workflow_ids = [workflow for workflow, rules in snapshot["workbench"]["byWorkflow"].items()
                        if set(rule_ids) & set(rules)]
        if any(r["id"] in rule_ids for r in snapshot["change"]["rules"]):
            workflow_ids.append("ECO-17")
        status = "scoped-implementation" if rule_ids else "not-implemented"
        if identifier == COST_DOMAIN:
            scenario_ids.add("formosa-inspection-release")
            if not rule_ids:
                status = "structured-evidence-mapping"
        entries.append({**domain, "implementationStatus": status, "executableRuleIds": rule_ids,
                        "scenarioIds": sorted(scenario_ids), "workflowIds": workflow_ids, "proofIds": []})
    return entries


def decision_lines():
    """Count source-backed configurations separately from the retained portfolio."""
    from .board import RESEARCH, actor, example, materials
    from .board_rules import ACTORS, NAMES, plan
    cases = [row for path in sorted((RESEARCH / "incidents").glob("*.json")) for row in load(path)]
    universe = load(RESEARCH / "entities.json")
    people = {row["businessId"] for issuer in universe for row in [issuer, *issuer["subsidiaries"]]}
    covered = {key for subset in ACTORS.values() for key in subset}
    if not covered <= people or len(universe) != 20 or len(covered) < 5 or len(NAMES) < 3:
        raise ValueError("Board research universe or executable boundaries changed")
    rows = []
    for key, (label, _) in NAMES.items():
        proposal = example(key)
        if proposal["entity"] not in ACTORS[key]:
            raise ValueError("Unknown exercise actor")
        lane = {"bank":"banks","treasury":"banks","environment":"env"}.get(key,key)
        orgs = ", ".join(actor(e)["name"][0] for e in ACTORS[key])
        sources = materials(key,plan(key))
        rows.append(f"| [{label}](research/board/{lane}.md) | {orgs} | "
                    f"[{proposal['id']}](cases/board/{key}.json) | "
                    f"[{', '.join(sources)}](research/board/authorities/{lane}.json) |")
    return [
        "## Decision room · prospective research", "",
        f"[{len(universe)} issuers and {len(people)-len(universe)} banks](research/board/entities.md) in the research ledger. "
        f"[{len(cases)} historical records](research/board/incidents/README.md), zero strict historical predictions. "
        f"{len(NAMES)} current screens for {len(covered)} supported legal actors. "
        "The authority keys below identify interpretations and points of access, not distinct laws.", "",
        "| Decision | Accepted actor configurations | Simulated proposal | Authority keys |",
        "| --- | --- | --- | --- |", *rows, "",
        "[Evaluate new inputs](docs/BOARD.md) · [Independent judgments](research/board/challenge/BASIS.md) · "
        "[Checked evidence properties](engine/Wse/BoardTargets.lean) · [WSE financial projection](adapters/board_xbrl/README.md)", "",
        "Eligibility applies only to the modeled question. Authority and activity use public records. "
        "The proposal, evidence assessments, costs, company roles and decisions are exercises. "
        "An accepted actor configuration is an intake boundary. It cannot establish a particular site, mandate, "
        "approval, ownership or employment relationship. Other jurisdictions and exceptions require review. "
        "The following older inventories retain their own definitions and denominators.", "",
    ]



def portfolio_lines():
    """Keep decision counts distinct from the inherited catalog's declaration count."""
    from .portfolio import BASE, DOMAINS, intake
    counts, observations = Counter(), Counter()
    registry = load(BASE / "pins.json")["records"]
    for code in registry:
        questions = load(BASE / "issuers" / (code + ".json"))["packages"]
        if len(questions) != 2 or len({q["family"] for q in questions}) != 2:
            raise ValueError(f"Two distinct decision families required for {code}")
        for q in questions:
            case = intake(q["id"])
            counts[q["family"]] += 1
            observations[q["family"]] += len(case["observations"])
    if len(registry) != 20 or set(counts) != set(DOMAINS):
        raise ValueError("Incomplete Taiwan 20 release population")
    return [
        "## Taiwan 20", "",
        f"{len(registry)} listed reference issuers, {sum(counts.values())} worked decisions, "
        f"{len(counts)} families and {sum(observations.values())} uses of published observations. "
        "A comparison is a use of evidence, not an additional source or law.", "",
        "[All decisions and replays](runs/tw20/README.md) · [Full matrix](runs/tw20/matrix.json) · "
        "[Exchange evidence](cases/tw20/public/README.md) · [Original filing coverage](cases/tw20/filings/README.md) · "
        "[Transfer test](research/tw20/transfer-author.md)", "",
        "| Family | Decisions | Public comparisons | Relevant domain IDs |",
        "| --- | ---: | ---: | --- |",
        *[f"| {k.title()} | {counts[k]} | {observations[k]} | {', '.join(DOMAINS[k])} |" for k in sorted(counts)],
        "", "This portfolio uses simulated decision policies and selected public facts. "
        "It does not establish the companies’ private requirements or general statutory compliance. "
        "Four SEC Inline XBRL originals were validated. The WSE decision reports are separate transformations. "
        "The sections below retain the previous workspaces and their own catalog counts.", "",
    ]


def render(snapshot=None):
    if snapshot is None:
        snapshot = load_validated()
    domains = desired_domains(snapshot)
    workbench = snapshot["workbench"]
    sources, readings = snapshot["sources"], snapshot["interpretations"]
    source_acquired = 0
    for record in sources.values():
        artifacts = [record.get("content", {}), *record.get("acquisition", {}).get("artifacts", [])]
        source_acquired += any(re.fullmatch(r"[0-9a-f]{64}", artifact.get("sha256") or "")
                               for artifact in artifacts)
    machine_reviewed = sum(bool(record.get("review", {}).get("machineReviewer")) for record in readings.values())
    practitioner_reviewed = sum(bool(record.get("review", {}).get("practitionerReviewer")) for record in readings.values())
    proofs = snapshot["proofs"]
    lines = [
        "# Coverage and current capability",
        "",
        "## Verifiable global commerce · Phase II research",
        "",
        "Read the [coverage and acceptance findings](research/commerce/ASSESSMENT.md) before using a narrower report. The base order file, ten operational roles, principal review and [earlier service promises](research/commerce/record/service.md) answer different questions. Only the outermost applicable review can summarize its dependencies. Parallel files require [separate reconciliation](research/commerce/record/reconciliation.md).",
        "",
        "The [commerce application](docs/COMMERCE.md) evaluates a dated order or financing request. "
        "A second review can link inventory, production, shipment and credit files. "
        "The [application rules](research/commerce/regimes/README.md) rely on supplied professional judgments. "
        "They have a [separate register](wse/commerce/requirements.py). There is no live party screening, "
        "license adjudication or authority to transact. The [test record](research/commerce/VERIFY.md) "
        "includes missed referrals and contested judgments. The registration counts below still describe "
        "the original WSE registry. Source listings alone supply no decision.",
        "",
        "## Before committing resources",
        "",
        "[The local decision API](docs/ROUTE.md) accepts eight workflows through one versioned "
        "request. It replays saved supply and decision histories, selected sources, supplier "
        "advances, acquisition and bond assumptions, a capacity reservation and a [scope review]"
        "(docs/MATCH.md). That review tests an exact lot, a permitted data use or available subsidiary "
        "cash against a fictional policy. Reviewers still verify the records. The [reserve "
        "case](docs/CAPACITY.md) evaluates a fictional liquidity floor, minimum order, mandate, "
        "restrictions and pilot cap. Preferences compare eligible plans only. These are applications "
        "of the existing evaluator. The source directory and registered-rule counts below are "
        "unchanged.",
        "",
        "The [advance](docs/standards/advance.md) checks assertions about identity, payment and "
        "exposure. It cannot verify an account or clear a transfer. Later assertions and changed "
        "transaction snapshots separately trigger a new review. [Coverage limits and test "
        "evidence](runs/route/README.md) include the distinction between historical findings and "
        "current work.",
        "",
        "The [treasury workspace](docs/TREASURY.md) adds a fictional buyer policy and a dated "
        "handoff to the advance. This local application has a [separate evidence record]"
        "(research/treasury/publication.md). The [Visual Atlas](docs/atlas/README.md) "
        "distinguishes working reviews, experiments and research hypotheses.",
        "",
        "## Choose sources for a decision",
        "",
        "The [standards directory](docs/standards/README.md) covers the 17 domains below. "
        "Use [the local browser, CSV worksheet and CLI](docs/standards/usage.md) to choose entries and review "
        "specific questions. Entries include editions, guides, regulatory texts and WSE templates. Each has "
        "its own scope limit. An index entry alone cannot answer a question about an organization.",
        "",
        "The new review uses the evidence resolver and the generic condition evaluator. "
        "A person supplies each judgment of applicability and evidence. These prompts and the existing "
        "registered rules overlap in subject matter. Their counts must stay separate.",
        "",
        "An [optional mandate](docs/standards/intent.md) records purpose, values, preferences and delegated "
        "authority as sponsor input. Python groups identical declared resource IDs across suppliers. The "
        "eight sections of the local source brief summarize those declarations and the existing findings. "
        "WSE cannot discover hidden suppliers, establish physical authenticity, verify firmware or grant "
        "authority through this review.", "",
        "The optional [supplier advance policy](docs/standards/advance.md) binds a dated history to 12 "
        "questions. Python projects the declared dependencies, treats expired support as unknown and "
        "compares gross exposure with a single-currency limit. Lean evaluates the supplied assertions. "
        "The buyer policy can hold a disputed payment even when a condition is unresolved. It cannot "
        "verify a bank account, predict default or establish enforceability.", "",
        "The local [treasury review](docs/TREASURY.md) keeps these twelve findings and the gross limit "
        "separate from five counterparty checks and seven capital checks under a fictional buyer policy. "
        "Python checks structured records. A separate Lean function selects the handoff from three "
        "supplied flags. The [inventory](docs/TREASURY-AUDIT.md) shows what the reviewer still needs "
        "to establish. The new checks add no statutory interpretations or approval powers.", "",
        "## Capital deployment and due diligence", "",
        "The [capital decision map](docs/CAPITAL.md) distinguishes eight uses of capital. "
        "Two [executable examples](docs/DILIGENCE.md) check one buyer’s acquisition revenue assumption "
        "and one investor’s 12-month bond funding screen. The existing Lean programs resolve dated "
        "claims and evaluate conditions. Python calculates exposure, compares cutoffs and routes the result. "
        "The 14 acquisition and 12 credit checklist questions are separate from these narrow screens. "
        "WSE does not price securities, verify source authenticity, predict default, clear a deal or trade.", "",
        "## Review a proposed commitment",
        "",
        "[Local decisions](docs/DECISION.md) check equipment, third-party design inputs, trial extensions and "
        "[a manufacturing supplier’s clean electricity claim](research/decision/apple/README.md). "
        "Thirteen questions use reviewed assertions. One additional comparison tests the reported electricity balance. "
        "Python maps records, compares quantities and computes bid and prevention sensitivities. "
        "Lean resolves the evidence and evaluates the selected gates. No award, publication permission or price premium follows.",
        "",
        "The [buyer network](research/decision/network/README.md) distinguishes public relationships and commitments "
        "from contract applicability. The [NIST source check](docs/DECISION.md#has-the-equipment-standard-changed) "
        "compares three selected statements in two OSCAL catalogs. These research profiles are separate from "
        "the retained registry counts below. No additional jurisdiction is claimed.",
        "",
        "The [task index](https://andydrewie.github.io/world-standards-engine/reviews/) separates prepared "
        "examples from new records on loopback. [Decision histories](docs/DECISION_HISTORY.md) distinguish "
        "linked revisions from unlinked legacy files. Both are unsigned.", "",
        "## Executive decision brief",
        "",
        "The [brief](docs/EXECUTIVE.md) presents the evaluated supply order, buyer claim, equipment, "
        "design and trial date profiles. A handoff is for human review only. Counts measure support "
        "across selected questions. They cannot establish decision quality. [More detail](runs/chain/brief.json) "
        "is available for local integrations. This view adds no rule, jurisdiction or proof claim.",
        "",
        "## Follow a phone through the supply chain",
        "",
        "The [map and review](research/chain/README.md) separate documented and planned relationships "
        "from illustrative handoffs. Seven selected commitments use 17 human checks and one numerical "
        "completeness check. Python binds scope, compares freight and selects dependencies. Lean resolves "
        "the dated records and tests each selected conjunction. Selection follows declared terms and changes. "
        "A missing lot, consent or contract remains open. No automatic duty moves between buyers.",
        "",
        "The [MP Materials filing](research/chain/upstream.md) has a separate original Inline XBRL check. "
        "Routine verification replays its retained receipt. This research adds no jurisdiction, permission, "
        "normative certification or claim of product-level traceability.",
        "",
        "## Review a reported Scope 1 claim",
        "",
        "[Local intake](docs/SCOPE.md) accepts a declared Scope 1 quantity or one validated WSE xBRL-JSON "
        "assertion and separately reviewed text/PDF candidates. [Policy scope1-fit/1](research/scope/interface.md) "
        "uses the seven existing WSE-027 research rules over eleven comparisons per candidate. "
        "It tests exact evidence fit. Reliance remains unresolved or restricted. "
        "Entity and site mappings require judgment. No added jurisdiction, certification or permission.",
        "",
        "[Acceptance](research/scope/acceptance.md) · [Independent machine transfer](research/scope/transfer/README.md) "
        "· [Paired comparison](research/scope/effort/README.md) · [Release evidence](runs/scope/README.md)",
        "",
        "## Public decision reconstructions",
        "",
        "[Six review windows](docs/REPLAY.md) use 37 mapped observations across 38 dated views. "
        "The 20 listed companies have [25 distribution records](research/replay/distributions/README.md), "
        "with nine additional share-class rows. These are current-snapshot reconciliations. "
        "The [17 enforcement records](research/board/incidents/README.md) overlap some of the investigations. "
        "An eight-fact [parent electricity export](research/replay/xbrl/README.md) is WSE-transformed. "
        "These counts add no new legal coverage or demonstrated savings. [Checks and limits](runs/replay/README.md)",
        "",
        "## Joint production decision · simulated workflow",
        "",
        "[One installation envelope](docs/PREPARE.md) combines the working-time, EIA and domestic sublicense screens below. "
        "Eight areas include planning assumptions and human review prompts. No additional legal coverage is counted. "
        "One company configuration exercises the full combination. Two continuations preserve the same meeting. "
        "[Verification and limits](runs/commitment/README.md) · [Governance research](research/commitment/governance/README.md) · [Trial protocol](research/commitment/pilot/README.md)",
        "",
        *decision_lines(),
        *portfolio_lines(),
        "## Earlier enterprise change review",
        "",
        f"[ECO-17](cases/change/README.md) runs {len(snapshot['change']['rules'])} shared declarations for one proposed pilot and two fallbacks. The two issuer profiles use different public screens. [Source checks](docs/research/customer-change.md) · [Taiwan safety](docs/research/chemical-safety.md) · [Decision benchmark](research/enterprise/critical-v1.json)",
        "",
        "The dedicated change explorer and the retained workspaces use the same compiled evaluator. A declared rule can be out of scope for a particular option.",
        "",
        "## Taiwan company workbench",
        "",
        "The runtime registry binds each workflow to its executable rule packages. They include modeled legal requirements and scoped evidence policies. A rule declared once can be exercised by more than one workflow. [Runtime registry](catalog/workbench-packages.json)",
        "",
        "| Package | Legal context | Rule declarations |",
        "| --- | --- | ---: |",
    ]
    for identifier, package in workbench["packageSpecs"].items():
        lines.append(f"| {package['title']} | {', '.join(package['jurisdictions'])} | {len(workbench['packages'][identifier]['rules'])} |")
    lines.extend(["", "| Workflow family | Registered presets | Bound rule declarations |", "| --- | ---: | ---: |"])
    for workflow in workbench["workflows"]:
        identifier = workflow["id"]
        lines.append(f"| {workflow['en']} | {len(workflow['variants'])} | {len(workbench['byWorkflow'][identifier])} |")
    lines.extend(["", "### Network context", "", "| Role in the Taiwan workbench | Jurisdictions |", "| --- | --- |"])
    network = workbench["jurisdictions"]
    operative = [row["label"]["en"] for identifier, row in network.items() if identifier in workbench["operative"]]
    evidence_only = [row["label"]["en"] for row in network.values() if row["releaseCapability"] == "issued-xbrl-data-route"]
    references = [row["label"]["en"] for row in network.values() if row["releaseCapability"] == "reference-only"]
    for names, role in ((operative, "Scoped executable legal context"), (evidence_only, "Issuer filing evidence route"),
                        (references, "Reference-only context")):
        if names:
            lines.append(f"| {role} | {', '.join(names)} |")
    lines.extend([
        "",
        "The older standalone scenarios have their own profiles. Review the [company sources](cases/taiwan/companies/README.md), [operative Taiwan sources](cases/taiwan/law/README.md), and [network records](cases/taiwan/network/network-v1.json).",
        "",
        "[Prior Taiwan campaign](research/releases/taiwan-enterprise-campaign-v1.json) · [Retained Taiwan release](research/releases/taiwan-v1.json) · [Retained acquisition contract](research/releases/taiwan-wse-024-v1.json)",
        "",
        "## Retained research capabilities",
        "",
        "| Unit | Observed scope |",
        "| --- | --- |",
        f"| Business domains | {len(domains)} registered. {sum(bool(d['executableRuleIds']) for d in domains)} have at least one scoped rule. |",
        f"| Executable rule declarations | {len(snapshot['rules'])} unique declarations. {len(workbench['rules'])} in the company workbench and {len(snapshot['legacyRules'])} in the [standalone package](catalog/rule-packs.json), plus {len(snapshot['change']['rules'])} for ECO-17. |",
        f"| Workflow families | {len(workbench['workflows'])} retained company workflows with {sum(len(w['variants']) for w in workbench['workflows'])} workflow-specific presets. ECO-17 has its own dated inputs. |",
        f"| Standalone scenarios | {len(snapshot['scenarios'])} named questions across {len(snapshot['legacyProfiles'])} selectable profiles. |",
        f"| Rule source records | {len(sources)} unique source versions across the executable packages. {source_acquired} identify acquired bytes by SHA-256. |",
        f"| Versioned rule interpretations | {len(readings)} unique records. {machine_reviewed} name a machine reviewer and {practitioner_reviewed} name a practitioner reviewer. |",
        f"| Checked proof declarations | {proofs['count']} general evaluator and statutory-cap properties recorded at `{proofs['commit'][:7]}`. [Retained verification manifest]({proofs['manifest']}) |",
        "| Additional Lean targets | Three [scoped eligibility properties](engine/Wse/ChangeTargets.lean) against the executed definitions. [Kernel replay and limits](engine/README.md#which-changes-can-enter-the-cost-comparison) |",
        "| XBRL | WSE xBRL-JSON input and output. The workbench replays pinned TSMC and UMC FY2025 Inline XBRL extracts. The issued profiles support provisioned offline Arelle validation. |",
        "| Native evidence | CycloneDX 1.6 input with revision, firmware digest and knowledge-date matching. |",
        "",
        "## Retained executable scope by domain",
        "",
        "| Domain | Active rule IDs or capability |",
        "| --- | --- |",
    ])
    for domain in domains:
        reasons = ", ".join(f"`{identifier}`" for identifier in domain["executableRuleIds"])
        if not reasons:
            reasons = "Scoped XBRL cost mapping" if domain["id"] == COST_DOMAIN else "Source discovery"
        lines.append(f"| {domain['name']} | {reasons} |")
    lines.extend([
        "",
        "## Verification and open boundaries",
        "",
        "Taiwan release gate T4 remains partial. Completion requires an authorized, date-matched official designation of the FY2025 and FY2026 domestic financial reporting inventories and the local IFRS S1 and S2 editions applicable to the first FY2026 reporting cohort. Practitioner review, private evidence, GRI and other taxonomy rights, and requirements outside the assessed scope also remain open. [T4 evidence requirements](cases/taiwan/law/edition-verification-requirements.json)",
        "",
        "See the [status index](STATUS.md), [benchmark](research/benchmark/README.md), [source packages](cases/investigations/README.md), [issuer Inline XBRL profile](adapters/company_ixbrl/README.md), and [native profile](adapters/native/README.md).",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    snapshot = load_validated()
    serialized_domains = json.dumps({**snapshot["document"], "status": "scoped-research-coverage",
                                     "domains": desired_domains(snapshot)}, ensure_ascii=False, indent=2) + "\n"
    coverage = render(snapshot)
    if args.check:
        if DOMAIN_PATH.read_text() != serialized_domains or OUTPUT.read_text() != coverage:
            parser.error("Coverage records differ from the validated registry. Run python -m wse.coverage.")
    else:
        DOMAIN_PATH.write_text(serialized_domains)
        OUTPUT.write_text(coverage)


if __name__ == "__main__":
    main()
