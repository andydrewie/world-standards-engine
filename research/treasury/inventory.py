"""Read-only capability audit on the current checkout, using the retained synthetic probes."""
import argparse
import json

from wse import atlas, coverage, route, service
from wse.records import ROOT, canonical, digest, index_unique, load

PLAN = load(ROOT / "research/treasury/inventory.json")


def trace_rule(snapshot, rule_id):
    """Resolve a registry declaration to its exact reading, evidence predicates and authority."""
    rule = snapshot["rules"][rule_id]
    readings = index_unique(snapshot["interpretations"].values(), "interpretation")
    reading = readings[rule["interpretationId"]]
    sources = []
    for ref in reading["sourceRefs"]:
        src = snapshot["sources"][ref["sourceId"], ref["sourceVersion"]]
        fields = ("issuer", "authority", "title", "url", "jurisdiction", "sourceType", "dates", "role")
        sources.append({**ref, **{k: src[k] for k in fields if k in src}})
    fields = ("id", "version", "proposition", "applicability", "exceptions", "review")
    return {
        "rule": rule, "ruleSha256": digest(canonical(rule)),
        "reading": {k: reading[k] for k in fields if k in reading},
        "sources": sources,
    }


def probe_rule(rule, probe):
    """Vary a single declared fact. No adapter, document, company or live legal opinion is tested."""
    fixed = {**dict.fromkeys(probe["yes"], "yes"), **dict.fromkeys(probe.get("no", []), "no")}
    key = probe["vary"]
    variants = {"support": {key: "yes"}, "missing": {}, "adverse": {key: "no"}}
    query = dict(
        schemaVersion="1.0.0", decisionId="inventory-" + rule["id"],
        actionDate="2027-01-15", knowledgeDate=PLAN["catalogDate"], profile=rule["profiles"][0],
        coverageGaps=[], rules=[rule], proposedAlternativeId="support",
        alternatives=[dict(id=name, label=name, facts={**fixed, **facts}, costs=[])
                      for name, facts in variants.items()],
    )
    result, execution = service.evaluate(query)
    findings = {}
    for option in result["alternatives"]:
        finding, = option["findings"]
        if (finding["ruleId"], finding["interpretationId"]) != (rule["id"], rule["interpretationId"]):
            raise ValueError("Unexpected rule or interpretation in domain probe")
        findings[option["id"]] = finding["evaluation"]
    return dict(profile=query["profile"], vary=key, evaluations=findings, execution=execution)


def replay(name):
    """The advance fixture already includes its outer request and digest."""
    probe = PLAN["routes"][name]
    payload = load(ROOT / probe["file"])
    if name != "advance":
        payload = dict(version="decision-request/1", expectedWorkflow=name, packet=payload,
                       cutoff=probe["cutoff"])
    return route.evaluate(payload)


def inventory(*, full_routes=False):
    snapshot = coverage.load_validated()
    entries = atlas.catalog()
    questions = atlas.review_checks(entries)
    domains = {}
    for domain in coverage.desired_domains(snapshot):
        key = domain["id"]
        selected = [s for s in entries.values() if s["domain"] == key]
        sizes = [len(s.get("checks", [])) for s in selected]
        counts = (len(selected), sum(bool(n) for n in sizes), sum(sizes), len(domain["executableRuleIds"]))
        row = dict(zip(PLAN["countFields"], counts, strict=True))
        probe = PLAN["domains"][key]
        if "rule" in probe:
            traced = trace_rule(snapshot, probe["rule"])
            row["registeredProbe"] = {**traced, **probe_rule(traced["rule"], probe)}
        else:
            question = probe["question"]
            entry = entries[question.split(".")[0]]
            row["directoryWitness"] = dict(
                **atlas.pin(entry), question=question, kind=entry["kind"], issuer=entry["issuer"],
                locator=questions[question]["locator"], application=probe["application"], url=entry["url"],
            )
        domains[key] = row

    routes = {}
    for name in PLAN["routes"]:
        result = replay(name)
        routes[name] = result if full_routes else {k: result[k] for k in (
            "workflow", "cutoff", "actionDate", "status", "handoff", "owner", "historicalOnly",
            "blocking", "open", "manualSources", "permissions", "requestSha256", "digest")}
    return {
        "probeBaseline": PLAN["baseline"], "use": PLAN["use"], "catalogDate": atlas.SNAPSHOT,
        "directory": {"entries": len(entries), "templates": sum(k.startswith("wse-") for k in entries),
                      "entriesWithChecks": sum(bool(s.get("checks")) for s in entries.values()),
                      "lookupOnly": sum(not s.get("checks") for s in entries.values()), "checks": len(questions)},
        "registry": {"rules": len(snapshot["rules"]), "sourceVersions": len(snapshot["sources"]),
                     "readingVersions": len(snapshot["interpretations"]),
                     "readingsWithNamedPractitioner": sum(bool(x.get("review", {}).get("practitionerReviewer"))
                                               for x in snapshot["interpretations"].values())},
        "domains": domains, "routes": routes,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    selector = parser.add_mutually_exclusive_group()
    selector.add_argument("--rule", help="Trace a registered rule ID to sources and fact keys")
    selector.add_argument("--route", choices=PLAN["routes"], help="Replay one complete synthetic example")
    args = parser.parse_args()
    if args.rule:
        data = coverage.load_validated()
        if args.rule not in data["rules"]:
            parser.error("Unknown registered rule ID. Directory checks use a separate namespace.")
        report = trace_rule(data, args.rule)
    elif args.route:
        report = replay(args.route)
    else:
        report = inventory()
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
