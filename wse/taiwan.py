"""The Taiwan workbench assembles explicit contexts for the authoritative Lean evaluator."""

from copy import deepcopy
from datetime import date, timedelta
from decimal import Decimal

from .evidence import mapped_claims, resolve_fact_claims
from .records import ROOT, canonical, digest, index_unique, load, validate
from .review import bind_rule_reviews, relevant_reviews
from .service import evaluate, question_rule_coverage
from .workbench_registry import read_registry, workbench_config, workbench_navigation, workflow_bundles

BASE = ROOT / "cases/taiwan"
COMPANIES = ("tsmc", "umc")
CURRENCY_NS = "http://www.xbrl.org/2003/iso4217"


def company_package(identifier):
    if identifier not in COMPANIES:
        raise ValueError("Unsupported company")
    record = load(BASE / "companies" / identifier / "company.json")
    japan = next(site for site in record["operations"] if site["facilityId"] == record["japanFacilityId"])
    filing = record["filing"]
    site_name = {"tsmc": {"en":"JASM · Kumamoto", "zh-Hant":"JASM · 熊本（Kumamoto）"},
                 "umc": {"en":"USJC · Mie", "zh-Hant":"USJC · 三重（Mie）"}}[identifier]
    return {
        **record, "version": record.get("version", record.get("schemaVersion", "1.0.0")),
        "display": {"en": record["label"]["en"], "zh-Hant": record["label"]["zh-TW"]},
        "taiwanIssuer": record["homeEntityId"],
        "japanFacility": {**japan, "operator": japan["entityId"], "facilityName": site_name},
        "reportingBoundary": record["consolidatedFinancialBoundaryId"],
        "filing": {
            **filing, "entity": {"scheme": filing["issuerCikScheme"], "identifier": filing["cik"]},
            "factIds": [fact["factId"] for fact in record["financialFacts"]],
        },
    }


def metadata():
    registry = read_registry()
    config = workbench_config(registry)
    return {
        **config,
        "navigation": workbench_navigation(registry),
        "relatedWorkflows": {binding["id"]: binding.get("related", []) for binding in registry["workflows"]},
        "network": load(BASE / "network/network-v1.json"),
        "companies": [
            {"id": identifier, **company_package(identifier)["display"]}
            for identifier in COMPANIES
        ],
    }


def _indexed_bundle(bundle):
    return (bundle["rules"], index_unique(bundle["sources"], "source"), index_unique(
        bundle["interpretations"], "interpretation"
    ))


def _parameters(config, workflow, overrides):
    if overrides is None:
        overrides = {}
    fields = index_unique(workflow.get("inputFields", []), "workflow input field")
    allowed = {"variant", "actionDate", "knowledgeDate"}
    if fields:
        allowed.add("inputs")
    if not isinstance(overrides, dict) or set(overrides) - allowed:
        raise ValueError("Unsupported Taiwan workbench input")
    action_default = config["nextCycleDate"] if overrides.get("variant") == "next-cycle" else config["baselineDate"]
    result = {"variant": "baseline", "actionDate": action_default, "knowledgeDate": config["baselineDate"], **overrides}
    if result["variant"] not in workflow["variants"]:
        raise ValueError("Unsupported workflow variant")
    for key in ("actionDate", "knowledgeDate"):
        validate("date", result[key])
    if fields:
        values = result.setdefault("inputs", {})
        if not isinstance(values, dict) or set(values) - fields.keys():
            raise ValueError("Unsupported Taiwan workflow input field")
        for identifier, value in values.items():
            if not isinstance(value, str) or value not in {item["value"] for item in fields[identifier]["options"]}:
                raise ValueError(f"Unsupported Taiwan workflow choice for {identifier}")
    return result


def _claims(source, facts, **reference):
    return mapped_claims(source, {"state": "available", "facts": facts}, **reference)


def _scope_claims(company, knowledge):
    filing = company["filing"]
    visible = []
    listings = load(BASE / "law/issuer-listings.json")
    listing = next(entry for entry in listings["records"] if entry["companyId"] == company["id"])
    if listing["knownBy"] <= knowledge and listing["entityId"] == company["homeEntityId"]:
        visible.extend(
            _claims(listing["factKinds"][key], {key: state}, sourceId=listing["sourceId"],
                    sourceVersion=listing["sourceVersion"], knownBy=listing["knownBy"], entityId=listing["entityId"])
            for key, state in listing["facts"].items()
        )
    for record in company.get("issuerFacts", []):
        if record["knownBy"] <= knowledge:
            visible.append(_claims("public-disclosure", record["facts"], **{
                key: record[key] for key in ("sourceId", "sourceVersion", "knownBy", "periodEnd") if key in record
            }))
    capital = company["paidInCapital"]
    candidate = next(source for source in company["sources"] if source["id"] == capital["source"]["sourceId"])
    if (candidate["knownBy"] <= knowledge and capital["unit"] == "TWD"
            and capital["date"] == filing["fiscalPeriod"]["end"]):
        value = Decimal(capital["value"])
        radius = Decimal(capital["precisionTwd"]) / 2
        threshold = Decimal(10_000_000_000)
        state = "yes" if value - radius >= threshold else "no" if value + radius < threshold else "unknown"
        visible.append(_claims("public-disclosure", {"tw.sustainability.largeIssuerScope12Tier": state},
            sourceId=candidate["id"], knownBy=candidate["knownBy"], periodEnd=capital["date"],
            value=capital["value"], currency=capital["unit"], locator=capital["source"]["locator"]))
    return visible


def _issued_report(company_id, company, knowledge):
    filing = company["filing"]
    if filing["filedAt"] > knowledge:
        return {"state": "outside-knowledge-window", "assertions": []}
    from adapters.company_ixbrl import read_snapshot
    try:
        report = read_snapshot(company_id)
    except (ValueError, OSError) as exc:
        return {
            "state": "unavailable", "assertions": [], "detail": str(exc),
            "validation": getattr(exc, "validation", {}),
        }
    source = next(row for row in company["sources"] if row["id"] == filing["sourceId"])
    if report.get("reportDigest") != source["content"]["sha256"]:
        return {"state": "unavailable", "assertions": [], "detail": "Issuer filing digest does not match the company package."}
    if not report["validation"].get("valid", False):
        return {**report, "state": "unavailable"}
    return {**report, "state": "accepted"}


def _report_target(company, parameters):
    filing = company["filing"]
    end = date.fromisoformat(filing["fiscalPeriod"]["end"]) + timedelta(days=1)
    target = {"entity": filing["entity"], "period": f"{end}T00:00:00",
              "currency": filing["presentationCurrency"], "boundary": "consolidated"}
    changes = {
        "wrong-entity": {"entity": {"scheme": filing["entity"]["scheme"], "identifier": "0000000000"}},
        "wrong-period": {"period": "2027-01-01T00:00:00"},
        "wrong-currency": {"currency": "USD"},
        "changed-boundary": {"boundary": "Taiwan-parent-only"},
    }
    return {**target, **changes.get(parameters["variant"], {})}


def _comparability(company, report, parameters):
    target = _report_target(company, parameters)
    filing = company["filing"]
    selected = []
    selected_ids = set(filing["factIds"])
    assets_concept = {"namespace": filing["ifrsTaxonomyNamespace"], "localName": "Assets"}
    reporting_instant = date.fromisoformat(filing["fiscalPeriod"]["end"]) + timedelta(days=1)
    for candidate in report.get("assertions", []):
        if candidate.get("factId") in selected_ids or (
            candidate["concept"] == assets_concept
            and candidate["entity"] == filing["entity"]
            and candidate["period"] == f"{reporting_instant}T00:00:00"
            and not candidate["dimensions"]
            and candidate["unit"] == {"namespace": CURRENCY_NS, "localName": filing["presentationCurrency"]}
        ):
            selected.append(candidate)
    assets = [fact for fact in selected if fact["concept"] == assets_concept]
    matched_fact_ids = []
    verified = "unknown"
    if report["state"] == "accepted" and assets:
        matched_fact_ids = [
            fact["factId"] for fact in assets
            if fact["entity"] == target["entity"]
            and fact["period"] == target["period"]
            and target["currency"] == filing["presentationCurrency"]
            and fact["unit"] == {"namespace": CURRENCY_NS, "localName": target["currency"]}
            and not fact["dimensions"]
            and target["boundary"] == "consolidated"
        ]
        verified = "yes" if matched_fact_ids else "no"
    comparison = company["comparability"]
    observations = [fact for fact in company["sustainabilityFacts"]
                    if fact["id"] in {comparison["leftFactId"], comparison["rightFactId"]}]
    sustainability_known = len(observations) == 2 and all(
        fact["knownBy"] <= parameters["knowledgeDate"] for fact in observations
    )
    sustainability = {**comparison, "observations": observations} if sustainability_known else None
    financial_claims = _claims("processor-fact", {"tw.reuse.financial-scope": verified},
        reportDigest=report.get("reportDigest"), comparedFactIds=[fact["factId"] for fact in assets],
        matchedFactIds=matched_fact_ids,
        entity=target["entity"], period=target["period"], currency=target["currency"], boundary=target["boundary"],
    )
    sustainability_claims = _claims("public-disclosure", {
        "tw.reuse.sustainability-series": "no" if sustainability_known and comparison["observedResult"] == "bridge-required" else "unknown"
    }, sourceId=comparison["source"]["sourceId"])
    extra = []
    if parameters["variant"] == "conflict":
        extra.append(_claims("hypothetical", {"tw.reuse.financial-scope": "no"},
            reason="A conflicting simulated attestation about the same financial context"))
    return {
        "target": target,
        "reportedFacts": selected,
        "sustainabilityComparison": sustainability if sustainability_known else None,
    }, [financial_claims, sustainability_claims, *extra]


FINANCIAL_CONTROLS = {
    "tw.annualFinancial.signedPackage": "yes",
    "tw.annualFinancial.cpaAuditCoversPackage": "yes",
    "tw.annualFinancial.boardApprovedPackage": "yes",
    "tw.annualFinancial.announcedAndFiledWithinThreeMonths": "yes",
    "tw.annualFinancial.supervisorRecognizedPackage": "yes",
    "tw.annualFinancial.auditCommitteeMajorityApproved": "yes",
    "tw.annualFinancial.justifiedMeetingImpossible": "no",
    "tw.issuer.auditCommitteeEstablished": "yes",
    "tw.annualFinancial.ordinaryTwoPeriodPresentationApplies": "yes",
    "tw.annualFinancial.fscEndorsedFrameworkForPackage": "yes",
    "tw.annualFinancial.twoPeriodStatementsAndNotesInDomesticPackage": "yes",
}
SUSTAINABILITY_CONTROLS = {
    "tw.sustainability.priorYearChineseReport": "yes",
    "tw.sustainability.griIndexAndAssuranceStatusDisclosed": "yes",
    "tw.sustainability.websiteAndTwseFilingByAugust31": "yes",
    "tw.sustainability.internalControlProcedures": "yes",
    "tw.sustainability.issbAnnualChapterExemptionApplies": "no",
    "tw.sustainability.consolidatedScope12Inventory": "yes",
    "tw.sustainability.climateChapterAndReductionPlan": "yes",
    "tw.sustainability.parentScope12Assurance": "yes",
    "tw.sustainability.consolidatedScope12Assurance": "yes",
}


def _activity_claims(workflow, alternative, parameters):
    variant = parameters["variant"]
    if workflow == "fact-reuse":
        return {
            "tw.reuse.financialRequested": "yes",
            "tw.reuse.sustainabilityRequested": "yes" if alternative == "compare-both" else "no",
        }
    operating = workflow == "cross-border-operation"
    defer = alternative == "defer-and-prepare"
    facts = {
        "tw.reporting.annualFinancialReportPlan": "no" if defer else "yes",
        "tw.reporting.annualSustainabilityReportPlan": "no" if operating else "yes",
        "tw.sea.article36.exceptionApplies": "unknown",
        "tw.issuer.ordinaryAnnualFinancialAuthorityRoute": "yes",
        "tw.annualFinancial.ordinaryTwoPeriodPresentationApplies": "yes",
        "tw.reporting.fiscalYear2026OrLater": "yes" if variant == "next-cycle" else "no",
        "tw.reporting.annualReportSustainabilityChapterPlan": "yes" if variant == "next-cycle" else "no",
        "tw.sustainability.fscIssbApplicationApplies": "yes" if variant == "next-cycle" else "unknown",
    }
    if operating:
        facts.update({
            "jp.wpca.japanInstallation": "no" if defer else "yes",
            "jp.wpca.applicableSpecifiedFacility": "yes",
            "jp.wpca.publicWaterEffluentPlant": "yes",
            "jp.wpca.article23ExcludedRoute": "no",
        })
    if variant == "ready-controls" or (alternative == "collect-and-verify" and variant != "next-cycle"):
        facts.update({**FINANCIAL_CONTROLS, **SUSTAINABILITY_CONTROLS,
                      "tw.sea.article36.exceptionApplies": "no"})
        if operating and not defer:
            accepted_at = date(2026, 9, 15)
            if date.fromisoformat(parameters["knowledgeDate"]) >= accepted_at:
                elapsed = (date.fromisoformat(parameters["actionDate"]) - accepted_at).days
                facts.update({"jp.wpca.notificationSubmitted": "yes", "jp.wpca.noticeAccepted": "yes",
                              "jp.wpca.sixtyDaysElapsed": "yes" if elapsed >= 60 else "no",
                              "jp.wpca.authorityShorteningCoversDate": "no"})
    if variant == "uncertain-exemption":
        if operating and not defer:
            facts.update({"jp.wpca.notificationSubmitted": "yes", "jp.wpca.noticeAccepted": "yes",
                          "jp.wpca.sixtyDaysElapsed": "no", "jp.wpca.authorityShorteningCoversDate": "yes"})
        elif not operating:
            facts["tw.sea.article36.exceptionApplies"] = "yes"
    return facts


def _modify_review(workflow, interpretations, originals, knowledge):
    rule_id = "jp.wpca.art9.installation-wait" if workflow == "cross-border-operation" else "tw.sea.article36.annual-financial-filing"
    selected = next((rule for rule in originals if rule["id"] == rule_id), None)
    if not selected:
        return
    # A shorter waiting period is a way to satisfy the installation timing
    # requirement. The Taiwan filing exception can change applicability itself.
    scope = "requirement" if workflow == "cross-border-operation" else "exemption"
    interpretations[selected["interpretationId"]]["review"] = {
        "status": "unresolved", "scope": scope, "practitionerStatus": "pending",
        "reason": "Hypothetical disputed exception or shortened waiting-period evidence.",
        "recordedAt": knowledge,
    }


def assess(company_id, workflow_id, overrides=None):
    registry = read_registry()
    config = workbench_config(registry)
    binding = index_unique(registry["workflows"], "registered workflow")[workflow_id]
    company = company_package(company_id)
    workflow = index_unique(config["workflows"], "workflow")[workflow_id]
    parameters = _parameters(config, workflow, overrides)
    knowledge, action = parameters["knowledgeDate"], parameters["actionDate"]
    operating = workflow_id == "cross-border-operation"
    reuse = workflow_id == "fact-reuse"
    decision_data = None
    evidence_key = "workspace"
    activity = "internal reported-fact reuse" if reuse else "annual issuer reporting and related approval"
    if workflow_id == "related-party-acquisition":
        from .acquisition import prepare

        decision_data = prepare(company, parameters)
        evidence_key = "acquisition"
        activity = "hypothetical direct asset acquisition"
    elif workflow_id == "facility-change-of-use":
        from .facility_change import prepare

        decision_data = prepare(company, parameters)
        activity = "hypothetical change of building use"
    elif workflow_id == "assurance-evidence-fit":
        from .assurance_fit import prepare

        decision_data = prepare(company, parameters)
        activity = "scope comparison for a climate assurance assertion"
    context = [{"id": "tw-issuer", "jurisdiction": "TW", "actor": company["taiwanIssuer"],
                "activity": activity}]
    bundles = workflow_bundles(workflow_id, registry)
    if operating:
        context.append({"id": "jp-installer", "jurisdiction": "JP",
                        "actor": company["japanFacility"]["operator"], "facility": company["japanFacility"],
                        "activity": "hypothetical specified-facility installation"})
    originals, sources, interpretations = [], {}, {}
    for bundle in bundles:
        rules, registrations, readings = _indexed_bundle(bundle)
        originals.extend(rules)
        sources.update(registrations)
        interpretations.update(deepcopy(readings))
    if parameters["variant"] == "uncertain-exemption":
        _modify_review(workflow_id, interpretations, originals, knowledge)
    listing_sources = load(BASE / "law/issuer-listings.json")["sources"]
    for source in [*company["sources"], *listing_sources]:
        sources[source["id"]] = source
    if decision_data:
        sources.update({source["id"]: source for source in decision_data["sources"]})
    localized = {
        "jp.wpca.art5.new-installation-notice": "第5條　特定設施裝設申報",
        "jp.wpca.art9.installation-wait": "第9條　裝設等待期與縮短核准",
    }
    for rule in originals:
        record = interpretations[rule["interpretationId"]]
        title = record.get("titleZhHant") or localized.get(rule["id"])
        if title:
            record["titleZh"] = title
    intended = {
        entry["jurisdiction"]: question_rule_coverage(
            entry["jurisdiction"], knowledge, originals,
            [rule["id"] for rule in originals if entry["jurisdiction"] in rule["profiles"]],
        )
        for entry in context
    }
    gaps = list(dict.fromkeys(gap for coverage in intended.values() for gap in coverage["gaps"]))
    if decision_data:
        gaps.extend(decision_data["gaps"])
    if not decision_data and action < config["fiscalYearEnd"]:
        gaps.append("The selected action predates this FY2025 reporting scope.")
    if not decision_data and not reuse and action >= "2028-01-01":
        gaps.append("The Taiwan issuer rules are pinned to the FY2025 and FY2026 workflows. The 2028 edition or cycle is unassessed.")
    if workflow_id == "regulatory-change" and action < "2026-05-18":
        gaps.append("The earlier standalone Taiwan sustainability edition is outside this evaluation profile.")
    if operating and action < "2026-07-01":
        gaps.append("The selected Japan action predates the operative edition used by this workflow.")
    if parameters["variant"] == "next-cycle" and action < "2027-01-01":
        gaps.append("The chosen FY2026 preparation assessment precedes the modeled 2027 reporting cycle.")
    if operating and company["japanFacility"]["knownBy"] > knowledge:
        gaps.append("The selected Japan business relationship is outside the knowledge window.")
    profile = "+".join(row["jurisdiction"] for row in context)
    assembled = [
        {**rule, "profiles": [profile], "jurisdiction": rule["profiles"][0],
         "contextId": next(row["id"] for row in context if row["jurisdiction"] in rule["profiles"])}
        for rule in originals
    ]
    bound, reviews = bind_rule_reviews(assembled, interpretations, action_date=action, knowledge_date=knowledge)
    if reuse:
        report = _issued_report(company_id, company, knowledge)
        comparison, report_claims = _comparability(company, report, parameters)
    else:
        report, comparison, report_claims = None, None, []
    alternative_ids = binding["alternatives"]
    labels = config.get("workflowLabels", {}).get(workflow_id, config["labels"])
    alternatives, resolutions = [], {}
    declarations = [] if decision_data and evidence_key == "workspace" else _scope_claims(company, knowledge)
    if decision_data and evidence_key == "acquisition":
        public_issuer = "tw.issuer.publiclyIssuedSecurities"
        declarations = [{public_issuer: group[public_issuer]} for group in declarations
                        if public_issuer in group and action >= group[public_issuer][0].get("knownBy", "9999-12-31")]
    for identifier in alternative_ids:
        if decision_data:
            hypothetical = decision_data["claims"][identifier]
        else:
            assumptions = _activity_claims(workflow_id, identifier, parameters)
            hypothetical = []
            for active_context in context:
                prefix = active_context["jurisdiction"].lower() + "."
                addressed = {key: value for key, value in assumptions.items() if key.startswith(prefix)}
                hypothetical.append(_claims("hypothetical", addressed, companyId=company_id,
                    actionDate=action, recordedAt=knowledge, actor=active_context["actor"],
                    facilityId=active_context.get("facility", {}).get("facilityId"), configurationVersion=company["version"]))
        facts, resolution = resolve_fact_claims(*declarations, *report_claims, *hypothetical)
        alternatives.append({"id": identifier, "label": labels[identifier][0], "facts": facts, "costs": []})
        resolutions[identifier] = resolution
    query = {
        "schemaVersion": "1.0.0", "decisionId": f"{company_id}-{workflow_id}",
        "profile": profile, "actionDate": action, "knowledgeDate": knowledge, "coverageGaps": gaps,
        "rules": bound, "alternatives": alternatives,
        "proposedAlternativeId": "financial-only" if parameters["variant"] == "financial-only" else workflow["proposed"],
    }
    result, build = evaluate(query)
    by_rule = {rule["id"]: rule for rule in bound}
    for alternative in result["alternatives"]:
        for finding in alternative["findings"]:
            rule = by_rule[finding["ruleId"]]
            finding["jurisdiction"] = rule["jurisdiction"]
            finding["contextId"] = rule["contextId"]
    target = next(option for option in result["alternatives"] if option["id"] == result["proposedAlternativeId"])
    actions = [{"ruleId": outcome["ruleId"], "en": pair[0], "zh-Hant": pair[1]}
               for outcome in target["findings"]
               if outcome["evaluation"] not in ("satisfied", "not-applicable")
               and (pair := config["actions"].get(outcome["ruleId"]))]
    for option in result["alternatives"]:
        simulated = (decision_data.get("hypothetical", True) if decision_data else
                     (operating or option["id"] == "collect-and-verify" or parameters["variant"] != "baseline"))
        mode = "hypothetical" if simulated else "public-evidence"
        option["evidenceMode"] = decision_data.get("evidenceModes", {}).get(option["id"], mode) if decision_data else mode
    relevant = relevant_reviews(result, reviews, bound)
    deps = [
        {"kind": "interpretation-review", "id": identifier, "version": revision["version"]}
        for identifier, revision in relevant.items()
    ]
    relied_rule_ids = {
        item["ruleId"] for option in result["alternatives"] for item in option["findings"]
        if item["applicability"] != "not-applicable" or item["interpretationId"] in relevant
    }
    source_refs = {
        ref["sourceId"] for identifier in {by_rule[rid]["interpretationId"] for rid in relied_rule_ids}
        for ref in interpretations[identifier].get("sourceRefs", [])
    }
    source_refs.update(
        contributor["sourceId"] for resolution in resolutions.values() for entry in resolution.values()
        for contributor in entry["contributors"] if contributor.get("sourceId") and contributor["state"] != "unknown"
    )
    if decision_data:
        source_refs.update(decision_data.get("coverageSourceIds", []))
    if operating and company["japanFacility"]["knownBy"] <= knowledge:
        source_refs.add(company["japanFacility"]["source"]["sourceId"])
    if reuse and report["state"] == "accepted":
        source_refs.add(company["filing"]["sourceId"])
        deps.append({"kind":"issuer-filing","id":company["filing"]["accession"],"version":report["reportDigest"]})
    deps.extend({"kind":"source","id":identifier,"version":sources[identifier]["version"]}
                for identifier in source_refs if identifier in sources)
    deps.extend({"kind":"rule","id":row["id"],"version":digest(canonical(row))}
                for row in originals if row["id"] in relied_rule_ids)
    changes = _change_impacts(workflow_id, company, bound, parameters)
    return {
        **result, "companyId": company_id, "company": company["display"], "workflowId": workflow_id,
        "workflow": workflow, "parameters": parameters, "configurationVersion": company["version"],
        "scope": {"legalContexts": context, "reportingPeriodEnd": "2026-12-31" if parameters["variant"] == "next-cycle" else config["fiscalYearEnd"],
                  "ruleCoverage": intended, "boundary": company["reportingBoundary"]},
        "evidence": {
            "report": report, "comparison": comparison, "factResolution": resolutions,
            "missingInternal": company.get("missingInternalEvidence", []),
            **({evidence_key: decision_data["evidence"]} if decision_data else {}),
        },
        "provenance": {
            "sources": {
                identifier: {**source, "decisionUse": "bound-evidence" if identifier in source_refs else "registry-reference"}
                for identifier, source in sources.items()
                if source.get("assessmentVisibility") != "bound-only" or identifier in source_refs
            },
            "interpretations": interpretations, "review": reviews, "rules": by_rule,
        },
        "dependencies": sorted(deps, key=lambda row: (row["kind"], row["id"])),
        "evaluator": build, "forecasts": [], "actions": actions,
        "costAssessment": {
            "state": "unknown",
            "en": "Project or preparation costs need scoped estimates from the responsible parties.",
            "zh-Hant": "專案或申報準備成本須由各負責單位就適用範圍估算。",
        },
        "hypothetical": (decision_data.get("hypothetical", True) if decision_data else
                         (operating or parameters["variant"] not in {"baseline", "financial-only"})),
        "changeImpact": changes,
        "verification": {"proofScope": "One Lean evaluator and the retained scoped proof targets",
                         "evidenceQuality": "Public issuer statements alongside explicit hypothetical and missing evidence",
                         "practitionerReview": "pending"},
    }


def _change_impacts(workflow, company, rules, parameters):
    if workflow != "regulatory-change":
        return []
    known = parameters["knowledgeDate"]
    ids = {rule["id"] for rule in rules}
    output = []
    for change in load(BASE / "law/changes.json")["records"]:
        reviewed = change["reviewedChange"]
        relevant = sorted(ids.intersection(change["affectedRuleIds"]))
        if known < reviewed["knownFrom"] or not relevant:
            continue
        output.append({
            **change, "actor": company["homeEntityId"], "affectedRuleIds": relevant,
            "summary": {"en": reviewed["en"], "zh-Hant": reviewed["zhHant"]},
            "rawPageChanged": change["priorPageSha256"] != change["newPageSha256"],
            "changedProvisions": [row["id"] for row in change["provisions"] if row["changed"]],
        })
    return output


_STATUS = {
    "ready-within-assessed-scope": ("Ready within assessed scope", "在評估範圍內已就緒"),
    "review-required": ("Review required", "待審查"),
    "conditional": ("Conditional", "須符合條件"),
    "blocked": ("Blocked", "目前不可執行"),
    "blocked-under-assessed-rules": ("Blocked under assessed rules", "依本次評估規則不可執行"),
    "satisfied": ("Satisfied", "已符合"),
    "condition-unmet": ("Prerequisite unmet", "前提未符合"),
    "unresolved": ("Unresolved", "待釐清"),
    "not-applicable": ("Does not apply", "不適用"),
}


def _sustainability_brief(comparison, language):
    zh = language == "zh-Hant"
    locale = "zh-TW" if zh else "en"
    evidenced = comparison.get("commonAssuranceScopeEvidenced") is True
    if zh:
        assurance = "共同確信範圍 · 已有證據" if evidenced else "共同確信範圍 · 待補證據"
        period_label, boundary_label, method_label, evidence_label = "報導期間", "報導邊界", "衡量方法", "證據類型"
        kinds = {"company-disclosed": "公司揭露", "analyst-derived-from-disclosed-components": "分析者依公司揭露數值計算"}
        bridge = {"boundary": "邊界變更，須補充可比基礎", "method": "方法變更，須補充可比基礎"}
    else:
        assurance = "Common assurance scope · Evidence on file" if evidenced else "Common assurance scope · Evidence required"
        period_label, boundary_label, method_label, evidence_label = "Reporting period", "Reporting boundary", "Measurement method", "Evidence type"
        kinds = {"company-disclosed": "Company disclosure",
                 "analyst-derived-from-disclosed-components": "Analyst calculation from disclosed values"}
        bridge = {"boundary": "Reporting boundary changed. A comparable bridge is required.",
                  "method": "Measurement method changed. A comparable bridge is required."}
    metric = comparison.get("metricLabel", {}).get(locale, comparison["metric"])
    lines = ["", f"### {metric}", "", bridge[comparison["changedDimension"]], "", assurance]
    if note := comparison.get("assuranceNote", {}).get(locale):
        lines.extend(("", note))
    lines.append("")
    for fact in comparison["observations"]:
        period = fact["period"]
        boundary_id, method_id = fact["boundaryId"], fact["methodId"]
        boundary = comparison.get("boundaryLabels", {}).get(boundary_id, {}).get(locale, boundary_id)
        method = comparison.get("methodLabels", {}).get(method_id, {}).get(locale, method_id)
        lines.extend((
            f'- {fact["value"]} {fact["unit"]}',
            f'  - {period_label} · {period["start"]} – {period["end"]}',
            f"  - {boundary_label} · {boundary}",
            f"  - {method_label} · {method}",
            f'  - {evidence_label} · {kinds.get(fact["kind"], fact["kind"])}',
        ))
    return lines


def decision_brief(result, language="en"):
    if language not in ("en", "zh-Hant"):
        raise ValueError("Unsupported brief language")
    zh = language == "zh-Hant"
    i = int(zh)
    def status(value):
        return _STATUS.get(value, (value, value))[i]
    sections = [
        f'# {result["company"][language]} — {result["workflow"][language]}',
        "",
        f'**{status(result["status"])}**',
        "",
        f'{"行動日期" if zh else "Action date"} {result["actionDate"]} · {"知悉日期" if zh else "Knowledge date"} {result["knowledgeDate"]}',
        "",
        result["workflow"]["gaps"][language],
        "",
        "## 法律範圍" if zh else "## Legal contexts",
    ]
    for scope in result["scope"]["legalContexts"]:
        sections.append(f'- {scope["jurisdiction"]} · {scope["actor"]} · {scope.get("facility", {}).get("facilityId", scope["id"])}')
    sections.extend(("", "## 要求與行動" if zh else "## Requirements and actions"))
    config = workbench_config()
    alternatives = config.get("workflowLabels", {}).get(result["workflowId"], config["labels"])
    interpretations = result["provenance"]["interpretations"]
    for option in result["alternatives"]:
        sections.append(f'\n### {alternatives[option["id"]][i]} · {status(option["status"])}')
        for finding in option["findings"]:
            reading = interpretations[finding["interpretationId"]]
            title = reading.get("titleZh", reading["title"]) if zh else reading["title"]
            sections.append(f'- {finding["jurisdiction"]} · {title} — {status(finding["evaluation"])}')
            if finding["evaluation"] in ("condition-unmet", "unresolved", "blocked"):
                action = (
                    "查核所需證據、適用範圍及尚未確認的判讀。" if zh else
                    "Verify the required evidence, the applicable scope, and any open interpretation."
                )
                sections.append(f'  - {action}')
            for reference in reading.get("sourceRefs", []):
                if isinstance(reference, dict):
                    sections.append(f'  - {reference["sourceId"]} · {", ".join(reference.get("provisions", []))}')
    comparison = result["evidence"]["comparison"]
    if comparison:
        sections.extend(("", "## 申報資料" if zh else "## Reporting evidence"))
        for fact in comparison["reportedFacts"]:
            sections.append(f'- {fact["factId"]} · {fact["concept"]["localName"]} · {fact["value"]} {fact["unit"]["localName"]} · {fact["period"]}')
        sustainability = comparison.get("sustainabilityComparison")
        if sustainability:
            sections.extend(_sustainability_brief(sustainability, language))
    acquisition = result["evidence"].get("acquisition")
    workspace = result["evidence"].get("workspace")
    kind_labels = {
        "public-evidence": ("Public issuer evidence", "公開發行人證據"),
        "hypothetical": ("Hypothetical", "假設"), "missing": ("Evidence needed", "待補證據"),
        "derived": ("Calculated from scoped inputs", "依範圍內資料計算"),
    }
    if acquisition:
        sections.extend(("", f'## {acquisition["title"][language]}', "",
                         f'{"交易條件版本" if zh else "Transaction terms"} · {acquisition["termsId"]}'))
        for key, heading in (("inputs", ("Transactional and public evidence", "交易與公開證據")),
                             ("thresholds", ("Statutory thresholds", "法定門檻")),
                             ("timing", ("Approval and disclosure timing", "核准及公告申報時點"))):
            sections.extend(("", f"### {heading[i]}", ""))
            for item in acquisition[key]:
                label, value = item["label"][language], item["value"][language]
                kind = kind_labels[item["kind"]][i]
                lines = [f"- {label} · {value} · {kind}"]
                if item.get("sourceId"):
                    lines.append(f'  - {item["sourceId"]}')
                sections.extend(lines)
    if workspace:
        sections.extend(("", f'## {workspace["title"][language]}', ""))
        for section in workspace["sections"]:
            sections.extend((f'### {section["title"][language]}', ""))
            for row in section["rows"]:
                kind = kind_labels.get(row["kind"], (row["kind"], row["kind"]))[i]
                reference = row.get("sourceId")
                source = result["provenance"]["sources"].get(reference)
                link = f' · [{reference}]({source["url"]})' if source else ""
                sections.append(f'- {row["label"][language]} · {row["value"][language]} · {kind}{link}')
            sections.append("")
    if result["changeImpact"]:
        sections.extend(("", "## 法規變動證據" if zh else "## Regulatory change evidence"))
        for change in result["changeImpact"]:
            sections.append(f'- {change["actor"]} · {change["instrument"]} · {change["summary"][language]}')
    for action_item in result["actions"]:
        sections.append(f'- {action_item[language]} · {action_item["ruleId"]}')
    sections.extend(("", "## 證據缺口" if zh else "## Evidence gaps"))
    sections.append("- 相關專業審查待完成。" if zh else "- Practitioner review remains pending.")
    sections.append(f'- {result["costAssessment"][language]}')
    for gap in result["coverageGaps"]:
        sections.append(f'- {"此日期的規則涵蓋範圍待確認。" if zh else gap}')
    sections.extend(("", "## 來源" if zh else "## Sources"))
    for source in result["provenance"]["sources"].values():
        label = source.get("titleZh", source["title"]) if zh else source["title"]
        use = source["decisionUse"]
        if zh:
            use = "已連結的證據" if use == "bound-evidence" else "登錄參考"
        sections.append(f'- {source["id"]} · {label} · {source["version"]} · {use} · {source["url"]}')
    sections.extend(("", f'Lean SHA-256 {result["evaluator"]["binarySha256"]}', ""))
    if acquisition or workspace:
        sections.extend((f'{"評估輸入 SHA-256" if zh else "Evaluator input SHA-256"} {result["evaluator"]["inputSha256"]}', ""))
    return "\n".join(sections)
