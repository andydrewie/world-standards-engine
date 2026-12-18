"""Collect compact raw projections and whole-result hashes. No scoring or correction."""
from cases import digest
from seal import checked
from snapshot import HERE, hash_bytes, load


def role_record(report):
    order = report["merchant"]
    slim = {k: v for k, v in report.items() if k not in {"slots", "merchant", "digest"}}
    # The full-file receipt and whole-response digest include unadmitted later rows.
    sanitized = dict(report)
    sanitized.pop("digest")
    sanitized["reproducibility"] = {k: v for k, v in report["reproducibility"].items()
                                    if k != "requestSha256"}
    slim["asKnownComparison"] = digest(sanitized)
    slim["digest"] = report["digest"]
    slim["slots"] = {
        key: {**{k: v for k, v in row.items() if k != "active"},
              "active": [item["record"]["id"] for item in row["active"]]}
        for key, row in report["slots"].items()}
    slim["merchant"] = {k: v for k, v in order.items() if k in (
        "handoff", "retrospective", "permissions", "disclosure", "digest", "blocking", "open",
        "historical", "regulation", "limits", "reproducibility")}
    slim["merchant"]["checks"] = [row for row in order["checks"] if row["id"] in (
        "license", "classification", "ownership", "screening", "filing-scope", "ofac.ownership",
        "ear.permission", "ear.hq", "ear.rs", "ear.cloud", "ear.notice")]
    return slim


def attempt(fn, data, shrink=None):
    incoming = digest(data)
    try:
        answer = fn(data)
    except Exception as exc:
        return {"error": type(exc).__name__, "message": str(exc), "mutated": incoming != digest(data)}
    if incoming != digest(data):
        raise AssertionError("input mutated")
    if answer["digest"] != digest({k: v for k, v in answer.items() if k != "digest"}):
        raise AssertionError("self-digest")
    return shrink(answer) if shrink else answer


def replay(revision, extra=()):
    packets, rows = checked()
    result = {"design": hash_bytes((HERE / "lock.json").read_bytes()), "revision": revision,
              "observations": []}
    with load(revision, extra):
        from wse.commerce import parties, principal
        for packet, row in zip(packets, rows, strict=True):
            role = attempt(parties.assess, packet["roles"], role_record)
            outer = attempt(principal.review, packet)
            result["observations"].append(dict(name=row["name"], role=role, principal=outer))
    return result
