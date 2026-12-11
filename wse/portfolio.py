"""Data-only intake for versioned Taiwan decision packages. All policy execution is in Wse.Wire."""
import argparse
from datetime import date
from decimal import Decimal, localcontext
import operator
from pathlib import Path
import re

from .records import ROOT, canonical, decode_json, digest, index_unique, load
from .service import evaluate

BASE = ROOT / "cases/tw20"
OPEN, CHANGE, WITHDRAW = "2026-12-12", "2026-12-19", "2026-12-23"
ACTION = "2027-01-15"
DOMAINS = {
    "reporting": ["financial-accounting", "assurance-ethics"],
    "supplier": ["software-hardware-supply-chain", "product-safety-quality"],
    "equipment": ["product-safety-quality", "software-hardware-supply-chain"],
    "investment": ["corporate-governance"],
    "cyber": ["cybersecurity-ot", "privacy-data"],
    "operations": ["facilities-local-operations", "sustainability-environment"],
}
CHALLENGES = ("none", "missing", "conflict", "wrong-entity", "wrong-period", "wrong-scope", "yes", "no",
              "public-missing", "public-conflict", "public-entity", "public-period", "public-scope")
OPS = {"gt": operator.gt, "ge": operator.ge, "eq": operator.eq, "le": operator.le, "lt": operator.lt}
STATES = {"yes", "no", "conflict", "unknown"}
TEXT = "title scope authority interpretation assumptions proposal fallback control owner next limit".split()
PROOFS = ["Wse.ChangeProofs." + name for name in (
    "eligibleRequiresCompleteAssessment", "unsettledRequirementExcludesOption", "rankingRequiresReadyId")]


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def day(s):
    require(isinstance(s, str) and date.fromisoformat(s).isoformat() == s, "Expected YYYY-MM-DD")
    return s


def number(s):
    require(isinstance(s, str) and len(s) <= 36 and re.fullmatch(r"-?[0-9]+(?:[.][0-9]+)?", s),
            f"Expected an exact decimal string, got {s!r}")
    return Decimal(s)


def bilingual(value):
    require(isinstance(value, list) and len(value) == 2 and
            all(isinstance(t, str) and t.strip() for t in value), "Missing bilingual text")


def request_fields(request):
    require(isinstance(request, dict) and set(request) <= {"id", "knowledge", "action", "challenge", "records"},
            "Unsupported decision field")
    req = {"action": ACTION, "knowledge": OPEN, "challenge": "none", **request}
    require(isinstance(req.get("id"), str) and re.fullmatch(r"[0-9]{4}-[a-z0-9-]+", req["id"]), "Bad package ID")
    require("2027-01-01" <= day(req["action"]) < "2027-02-01" and OPEN <= day(req["knowledge"]) <= req["action"],
            "Outside modeled action or evidence window")
    require(req["challenge"] in CHALLENGES, "Unsupported challenge")
    require("records" not in req or req["challenge"] == "none", "Supply evidence or a challenge, not both")
    return req


def files(code, base=BASE):
    require(re.fullmatch("[0-9]{4}", code), "Expected ticker")
    return [base / part / f"{code}.json" for part in ("issuers", "public")]


def fingerprints(code, base=BASE):
    return {p.parent.name: digest(p.read_bytes()) for p in files(code, base)}


def source_fact(public, company, key):
    if key in company.get("extra", {}):
        require(key not in public["facts"], "Overlapping fact keys")
        f = company["extra"][key]
        require(f.get("locator") and f.get("rights"), "Missing source locator or rights")
    else:
        f = public["facts"][key]
        src = public["sources"][f["source"]]
        f = {**f, **{k: src[k] for k in ("url", "sha256", "version")},
             "locator": public["code"] + " / " + f["field"], "rights": src["license"]}
    require(all(isinstance(f.get(k), str) and f[k].strip() for k in
                "unit period scope boundaryZh source field version sha256 url".split()), "Incomplete source mapping")
    require(f["url"].startswith("https://") and re.fullmatch("[0-9a-f]{64}", f["sha256"]), "Invalid source reference")
    day(f["asOf"])
    number(f["value"])
    return f


def intake(identifier, base=BASE, *, unsealed=False):
    """Match two independent records. Only authoring tools may load unreviewed packages."""
    code = identifier.split("-")[0]
    raw = [p.read_bytes() for p in files(code, base)]
    pins = dict(zip(("issuers", "public"), map(digest, raw)))
    if not unsealed:
        require(load(base / "pins.json")["records"].get(code) == pins,
                "Decision package suspended pending review of changed evidence or interpretation")
    company, public = map(decode_json, raw)
    require(company["code"] == public["code"] == code and public["version"] == company["version"] == "1.0",
            "Issuer or contract mismatch")
    require(re.fullmatch("[0-9]{8}", public["businessId"]), "Expected Taiwan business number")
    bilingual(company["sector"])
    packages = index_unique(company["packages"], "package")
    require(identifier in packages, "Unrecognized decision")
    d = packages[identifier]
    for field in TEXT:
        bilingual(d[field])
    require(d["family"] in DOMAINS and d["effect"] in ("block", "condition"), "Invalid family or effect")
    require(d["initial"] in STATES and d["changed"] in STATES and d["initial"] != d["changed"],
            "Two distinct dated evidence observations required")
    require(1 <= len(d["screens"]) <= 4, "Missing or unsupported public screen count")
    observations = []
    for screen in d["screens"]:
        require(not set(screen) - {"label", "reason", "op", "threshold", "fact", "mode", "scale"},
                "Unexpected comparison field")
        bilingual(screen["label"])
        bilingual(screen["reason"])
        require(screen["op"] in OPS and screen.get("mode", "require") in ("require", "trigger"), "Invalid comparison")
        number(screen["threshold"])
        require(number(screen.get("scale", "1")) > 0, "Scale must be positive")
        observations.append(source_fact(public, company, screen["fact"]))
    require(sum(s.get("mode") == "trigger" for s in d["screens"]) <= 1, "Ambiguous control trigger")
    org = {key: public[key] for key in ("code", "businessId", "nameZh", "shortZh", "industryZh", "listed")}
    org.update(name=company["name"], sector=company["sector"], identitySource=public["sources"]["t187ap03_L"])
    return {"version": "1.0", "organization": org, "decision": d, "observations": observations, "pins": pins}


def fit(expected, presented, cutoff):
    """Keep wrong scope, withdrawal and competing claims different even when all prevent reliance."""
    if not presented:
        return "missing"
    if presented["recorded"] > cutoff:
        return "not-yet-known"
    for field in ("entity", "period", "scope", "unit"):
        if presented[field] != expected[field]:
            return "wrong-" + field
    return "withdrawn" if presented["state"] == "withdrawn" else "matched"


def resolve(expected, record, cutoff):
    reason = fit(expected, record, cutoff)
    return {"expected": expected, "presented": record, "fit": reason,
            "state": record["state"] if reason == "matched" else "unknown"}


def substitute(record, test):
    if test == "missing":
        return None
    if test in ("yes", "no", "conflict"):
        return {**record, "state": test, "synthetic": True}
    if test in ("entity", "scope", "period"):
        return {**record, test: "different-" + test, "synthetic": True}
    return record


def public_test(screen, f, org, req):
    expected = {"entity": org["businessId"], "unit": f["unit"], "scope": f["scope"], "period": f["period"]}
    with localcontext() as ctx:
        ctx.prec = 80
        scaled = number(f["value"]) * number(screen.get("scale", "1"))
        passes = OPS[screen["op"]](scaled, number(screen["threshold"]))
    record = {**expected, "recorded": f["asOf"], "state": "yes" if passes else "no"}
    test = req["challenge"]
    if test.startswith("public-"):
        record = substitute(record, test.removeprefix("public-"))
    result = resolve(expected, record, req["knowledge"])
    return {**result, "scaled": format(scaled, "f") if result["state"] in ("yes", "no") else None}


def control(case, req):
    d = case["decision"]
    binding = {"entity": case["organization"]["businessId"], "scope": d["id"], "period": ACTION, "unit": "truth"}
    events = req.get("records", [
        {**binding, "recorded": day_, "state": state}
        for day_, state in ((OPEN, d["initial"]), (CHANGE, d["changed"]), (WITHDRAW, "withdrawn"))
    ])
    require(isinstance(events, list) and len(events) <= 60, "Invalid evidence stream")
    seen = set()
    for row in events:
        require(isinstance(row, dict) and set(row) == set(binding) | {"state", "recorded"}
                and all(isinstance(v, str) and v.strip() for v in row.values()), "Incomplete evidence record")
        require(row["state"] in STATES | {"withdrawn"} and day(row["recorded"]) not in seen,
                "Each revision must have a unique date. Use conflict for concurrent competing claims.")
        day(row["period"])
        seen.add(row["recorded"])
    history = sorted((r for r in events if r["recorded"] <= req["knowledge"]), key=lambda r: r["recorded"])
    selected = history[-1] if history else None
    if selected and not req["challenge"].startswith("public-"):
        selected = substitute(selected, req["challenge"].removeprefix("wrong-"))
    return {**resolve({**binding, "period": req["action"]}, selected, req["knowledge"]),
            "kind": "synthetic", "history": history}


def fact(key):
    return {"op": "fact", "key": key}


def wire(basis):
    req, d = basis["request"], basis["case"]["decision"]
    rules, facts, guards = [], {"commit": "yes", "control": basis["control"]["state"]}, [fact("commit")]
    def add(key, applies, requires, effect="condition"):
        rules.append({"id": key, "interpretationId": d["id"] + "." + key + ".v1",
                      "profiles": ["TW"], "domains": DOMAINS[d["family"]],
                      "from": "2027-01-01", "until": "2027-02-01", "knownFrom": OPEN,
                      "applies": applies, "requires": requires, "effect": effect})
    for i, (screen, obs) in enumerate(zip(d["screens"], basis["tests"], strict=True)):
        key = f"public-{i+1}"
        facts[key] = obs["state"]
        if screen.get("mode") == "trigger":
            guards.append(fact(key))
        else:
            add(key, fact("commit"), fact(key))
    add("control", {"op": "all", "args": guards}, fact("control"), d["effect"])
    add("hold", {"op": "not", "arg": fact("commit")}, fact("noCommitment"), "block")
    return {"schemaVersion": "1.0.0", "decisionId": "TW-" + digest(canonical(basis)), "profile": "TW",
            "actionDate": req["action"], "knowledgeDate": req["knowledge"], "coverageGaps": [],
            "proposedAlternativeId": "proposal", "rules": rules,
            "alternatives": [{"id": "proposal", "label": d["proposal"][0], "facts": facts, "costs": []},
                             {"id": "fallback", "label": d["fallback"][0], "costs": [],
                              "facts": {"commit": "no", "noCommitment": "yes"}}]}


def assess(request, base=BASE):
    req = request_fields(request)
    case = intake(req["id"], base)
    org = case["organization"]
    tests = [public_test(s, f, org, req) for s, f in zip(case["decision"]["screens"], case["observations"], strict=True)]
    evidence = control(case, req)
    # Do not serialize later control observations supplied by a caller into a historical record.
    if "records" in req:
        req["records"] = evidence["history"]
    basis = {"mapping": "tw-portfolio/1.0", "case": case, "request": req, "tests": tests, "control": evidence}
    payload = wire(basis)
    result, execution = evaluate(payload)
    return {**result, **basis, "execution": execution, "proofs": PROOFS,
            "reportingEntity": {"scheme": "https://github.com/andydrewie/world-standards-engine/entity/tw-business-number", "identifier": org["businessId"]},
            "authorization": "Research simulation only. No authenticated private evidence or operational clearance."}


def main():
    from .portfolio_brief import brief
    from adapters.xbrl import write_result
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--request", required=True, help="JSON object, including a package ID")
    p.add_argument("--cases", type=Path, default=BASE)
    p.add_argument("--brief", type=Path)
    p.add_argument("--language", choices=["en", "zh-Hant"], default="en")
    p.add_argument("--xbrl", type=Path)
    args = p.parse_args()
    result = assess(decode_json(args.request), args.cases)
    if args.brief:
        args.brief.write_text(brief(result, args.language), encoding="utf-8")
    if args.xbrl:
        write_result(result, args.xbrl)
    print(canonical(result).decode())


if __name__ == "__main__":
    main()
