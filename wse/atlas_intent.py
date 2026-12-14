"""Context supplied by the decision sponsor. Only the existing evaluators decide findings."""

from collections import defaultdict


def shared_dependencies(declarations):
    """Join only identical, qualified resource identifiers across distinct suppliers."""
    groups = defaultdict(list)
    for row in declarations:
        groups[row["kind"], row["resource"]].append(row)
    return [
        dict(kind=kind, resource=resource, suppliers=sorted({r["supplier"] for r in rows}),
             references=sorted({r["ref"] for r in rows}))
        for (kind, resource), rows in sorted(groups.items())
        if len({r["supplier"] for r in rows}) > 1
    ]


def brief(result):
    """Present the eight review questions without inventing scores or legal authority."""
    intent = result["context"]["intent"]
    findings = result["findings"]
    shared = shared_dependencies(intent["dependencies"])
    return {
        "intent": {k: intent[k] for k in ("purpose", "objective", "version", "declaredOn")},
        "authority": {"owner": intent["owner"], "declaredBasis": intent["authorityRef"],
                      "executionAuthorized": result["executionAuthorized"]},
        "compliance": {"selectedFindings": dict(result["counts"]), "manualSources": list(result["coverageGaps"]),
                       "followUp": [f["ruleId"] for f in findings if f["nextStep"]]},
        "integrity": {"packetSha256": result["visiblePacketSha256"],
                      "disputed": [f["ruleId"] for f in findings
                                   if "conflict" in (f["scopeReview"]["state"], f["evidenceReview"]["state"])]},
        "resilience": {"declaredLinks": len(intent["dependencies"]), "sharedDependencies": shared,
                       "independenceEstablished": False},
        "economics": {"preference": intent["preference"]},
        "stewardship": {"values": list(intent["values"]), "affected": intent["affected"]},
        "adaptability": {"reconsiderWhen": intent["reconsiderWhen"]},
    }
