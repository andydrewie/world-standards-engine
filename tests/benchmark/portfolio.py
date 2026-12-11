"""Score every Taiwan 20 adjudication. No expectation is inferred from a candidate result."""
import argparse
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path

from wse.records import ROOT, canonical, decode_json, digest, index_unique
from .run import DEFINITE, READY, REVIEW, ratio

RESEARCH = ROOT / "research/tw20"
DATA = ROOT / "cases/tw20"
DESIGN_HASH = "f52dd8d300d901a4103488c15c4710fcef8c12a5b9597e7b2f01326806340c3b"
LOCK_HASH = "45f1a7b4d2611dc2efa268acfc9087e419e3de9c9101c30001cbeb9f780b9385"
BLOCK = "blocked-under-assessed-rules"
PUBLIC_FIT = {
    "public-missing": "missing", "public-conflict": "matched", "public-entity": "wrong-entity",
    "public-period": "wrong-period", "public-scope": "wrong-scope",
}
CONTROL_FIT = {
    "missing": "missing", "wrong-entity": "wrong-entity", "wrong-period": "wrong-period",
    "wrong-scope": "wrong-scope", "earliest-action": "wrong-period", "latest-action": "wrong-period",
    "withdrawal": "withdrawn", "action": "withdrawn",
}


def checked_lock():
    design = (RESEARCH / "benchmark-design-v1.json").read_bytes()
    raw = (RESEARCH / "benchmark-v1.json").read_bytes()
    if digest(design) != DESIGN_HASH or digest(raw) != LOCK_HASH:
        raise ValueError("The frozen design or independent adjudications changed")
    lock = decode_json(raw)
    if lock["designHash"] != DESIGN_HASH or any(lock[k] != v for k, v in decode_json(design).items()):
        raise ValueError("Adjudications do not match the frozen design")
    if digest((RESEARCH / "contract.md").read_bytes()) != lock["contractHash"]:
        raise ValueError("Changed release contract")
    packages = index_unique(lock["packages"], "decision")
    counts = Counter(p["code"] for p in packages.values())
    if (len(packages) != 40 or counts != {code: 2 for code in lock["cohort"]}
            or len({p["family"] for p in packages.values()}) < 6
            or len(index_unique(lock["controls"] + lock["invalid"], "test")) != 26
            or len(lock["controls"]) != 20 or lock["severity"] != "critical"):
        raise ValueError("Incomplete or changed critical population")
    for p in packages.values():
        if not p["reason"] or not p["screens"] or not p["id"].startswith(p["code"] + "-"):
            raise ValueError(f"Unjustified decision {p['id']}")
    return lock


def request(package, test):
    return {"id": package["id"], **{k: test[k] for k in ("knowledge", "action", "challenge")}}


def compare(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected!r}, observed {actual!r}")


def check_public(package, test, result, entity):
    """Compare source identity, dimensions, arithmetic and the exact named requirements."""
    expected = {"hold": "not-applicable", "control": package["results"][test["state"]]["control"]}
    case = result["case"]
    challenged = test["state"] == "public"
    screens = zip(package["screens"], case["decision"]["screens"],
                  case["observations"], result["tests"], strict=True)
    for n, (gold, screen, fact, evidence) in enumerate(screens, 1):
        for key in ("fact", "op", "threshold", "mode"):
            compare(key, screen.get(key, "require"), gold[key])
        for key in ("source", "field", "unit", "period", "scope"):
            compare(key, fact[key], gold[key])
        compare("observed", fact["value"], gold["observed"])
        dimensions = {k: gold[k] for k in ("unit", "period", "scope")}
        compare("public scope", evidence["expected"], {"entity": entity, **dimensions})
        compare("public evidence fit", evidence["fit"], PUBLIC_FIT.get(test["id"], "matched"))
        if challenged:
            compare("unusable comparisons", evidence["scaled"], None)
            state = "conflict" if test["id"] == "public-conflict" else "unknown"
            finding = "unresolved"
        else:
            compare("scaled value", Decimal(evidence["scaled"]), Decimal(gold["scaled"]))
            state = "yes" if gold["passes"] else "no"
            finding = "satisfied" if gold["passes"] else "condition-unmet"
        compare("public fact state", evidence["state"], state)
        if gold["mode"] == "require":
            expected[f"public-{n}"] = finding
    return expected


def check_history(package, test, control, entity):
    calendar = [("2026-12-12", package["initial"]), ("2026-12-19", package["changed"]),
                ("2026-12-23", "withdrawn")]
    binding = {"entity": entity, "scope": package["id"], "period": "2027-01-15", "unit": "truth"}
    visible = [{**binding, "recorded": day, "state": state}
               for day, state in calendar if day <= test["knowledge"]]
    compare("history", control["history"], visible)
    compare("control binding", control["expected"], {**binding, "period": test["action"]})
    compare("evidence kind", control["kind"], "synthetic")
    compare("control fit", control["fit"], CONTROL_FIT.get(test["id"], "matched"))
    state = test["state"]
    expected = {"initial": package["initial"], "changed": package["changed"], "public": package["initial"]}
    compare("control state", control["state"], expected.get(state, state))


def evaluations(plan):
    findings = {f["ruleId"]: f["evaluation"] for f in plan["findings"]}
    compare("unique finding count", len(findings), len(plan["findings"]))
    return findings


def check_result(package, test, row, result):
    outcome = package["results"][test["state"]]
    expected_ids = ["fallback", "proposal"] if outcome["eligible"] else ["fallback"]
    recommendation = result["recommendation"]
    plans = index_unique(result["alternatives"], "plan")
    row.update(eligibleIds=sorted(recommendation["eligibleIds"]),
               findings=evaluations(plans["proposal"]), fallbackSha256=digest(canonical(plans["fallback"])))
    compare("plans", sorted(plans), ["fallback", "proposal"])
    compare("proposal", result["proposedAlternativeId"], "proposal")
    compare("status", result["status"], outcome["status"])
    compare("proposal status", plans["proposal"]["status"], outcome["status"])
    compare("fallback status", plans["fallback"]["status"], READY)
    compare("eligible options", row["eligibleIds"], expected_ids)
    compare("recommendation", recommendation["alternativeId"], None if outcome["eligible"] else "fallback")
    compare("policy", recommendation["status"], "policy-required" if outcome["eligible"] else "recommended")
    compare("unsupplied prices", recommendation["scores"], [])
    compare("request", result["request"], request(package, test))
    compare("action", result["actionDate"], test["action"])
    compare("cutoff", result["knowledgeDate"], test["knowledge"])
    case = result["case"]
    org = case["organization"]
    code = package["code"]
    compare("issuer", org["code"], code)
    sources = (DATA / "public" / f"{code}.json").read_bytes()
    issuer = (DATA / "issuers" / f"{code}.json").read_bytes()
    compare("public snapshot", digest(sources), package["sourceHash"])
    compare("decision snapshot", digest(issuer), package["issuerHash"])
    native = decode_json(sources)["native"]["t187ap03_L"]["fields"]
    compare("TWSE legal identity", org["businessId"], native["營利事業統一編號"])
    compare("TWSE issuer name", org["nameZh"], native["公司名稱"])
    compare("TWSE ticker", code, native["公司代號"])
    compare("reporting entity", result["reportingEntity"]["identifier"], org["businessId"])
    compare("source digests", case["pins"], {"issuers": package["issuerHash"], "public": package["sourceHash"]})
    for key in ("id", "family", "initial", "changed", "effect"):
        compare(key, case["decision"][key], package[key])
    check_history(package, test, result["control"], org["businessId"])
    expected = check_public(package, test, result, org["businessId"])
    compare("finding set", row["findings"], expected)
    compare("hold scope", evaluations(plans["fallback"]),
            {key: "satisfied" if key == "hold" else "not-applicable" for key in expected})
    trigger = any(s["mode"] == "trigger" for s in package["screens"])
    active = "unresolved" if trigger and test["state"] == "public" else "applicable"
    control = next(f for f in plans["proposal"]["findings"] if f["ruleId"] == "control")
    compare("control applicability", control["applicability"], active)
    unresolved_type = "conflicting" if test["id"] == "public-conflict" else "missing"
    compare("guard support", control["applicabilityEvidence"],
            unresolved_type if active == "unresolved" else "sufficient")
    if active == "applicable":
        state = result["control"]["state"]
        support = {"unknown": "missing", "conflict": "conflicting"}.get(state, "sufficient")
        compare("control support", control["evidence"], support)


def run_package(assess, package, tests):
    rows = {}
    for test in tests:
        outcome = package["results"][test["state"]]
        row = {"id": package["id"] + "/" + test["id"], "expectedStatus": outcome["status"],
               "expectedEligible": outcome["eligible"], "errors": [], "exactReplay": False}
        rows[test["id"]] = row
        try:
            result = assess(request(package, test))
            row.update(status=result["status"], resultSha256=digest(canonical(result)))
            check_result(package, test, row, result)
            compare("stable fallback", row["fallbackSha256"], rows["open"]["fallbackSha256"])
            if test["id"] == "change":
                before, after = rows["open"]["findings"], row["findings"]
                compare("changed findings", sorted(k for k in before if before[k] != after[k]), ["control"])
        except Exception as error:
            row["errors"].append(f"{type(error).__name__}: {error}")
    # Replay the complete serialized records after visiting later and withdrawn evidence.
    for test in tests:
        row = rows[test["id"]]
        try:
            replay = digest(canonical(assess(request(package, test))))
            compare("historical replay", replay, row.get("resultSha256"))
            row["exactReplay"] = True
        except Exception as error:
            row["errors"].append(f"Replay {type(error).__name__}: {error}")
    return list(rows.values())


def reject(assess, package, test):
    row = {"id": package["id"] + "/" + test["id"], "errors": []}
    try:
        result = assess(request(package, test))
        row["errors"].append("Invalid request returned an assessment")
        row["resultSha256"] = digest(canonical(result))
    except ValueError as error:
        row["rejection"] = str(error)
    except Exception as error:
        row["errors"].append(f"Uncontrolled rejection {type(error).__name__}: {error}")
    return row


def score():
    lock = checked_lock()
    from wse.portfolio import assess

    rows, invalid = [], []
    for package in lock["packages"]:
        rows.extend(run_package(assess, package, lock["controls"]))
        invalid.extend(reject(assess, package, test) for test in lock["invalid"])
    positives = [r for r in rows if r.get("status") == READY]
    admitted = [r for r in rows if "proposal" in r.get("eligibleIds", [])]
    blockers = [r for r in rows if r["expectedStatus"] == BLOCK]
    determinate = [r for r in rows if r["expectedStatus"] in DEFINITE]
    uncertain = [r for r in rows if r["expectedStatus"] == REVIEW]
    false_clearance = sum(r["expectedStatus"] != READY for r in positives)
    rejected = sum(not r["errors"] for r in invalid)
    metrics = {
        "falseClearance": ratio(false_clearance, len(positives), "proposals", "Returned ready"),
        "falseEligibility": ratio(sum(not r["expectedEligible"] for r in admitted), len(admitted),
                                  "proposals", "Admitted proposals"),
        "missedBlockers": ratio(sum(r.get("status") != BLOCK for r in blockers), len(blockers),
                                "proposals", "Independently established blocks"),
        "falseCertainty": ratio(sum(r.get("status") in DEFINITE for r in uncertain), len(uncertain),
                                "proposals", "Review required"),
        "usefulDetermination": ratio(sum(not r["errors"] for r in determinate), len(determinate),
                                     "proposals", "Definitive expected status"),
        "replayAgreement": ratio(sum(r["exactReplay"] for r in rows), len(rows),
                                 "pairs", "All valid requests after subsequent evidence"),
        "inputRejection": ratio(rejected, len(invalid), "requests", "All invalid requests"),
    }
    return {
        "schemaVersion": "1.0.0", "lockSha256": LOCK_HASH, "designSha256": DESIGN_HASH,
        "severity": lock["severity"], "caseCount": len(rows), "passed": sum(not r["errors"] for r in rows),
        "invalidCount": len(invalid), "rejected": rejected,
        "criticalDefects": sum(bool(r["errors"]) for r in rows + invalid),
        "criticalFalseClearances": false_clearance, "metrics": metrics,
        "observations": rows, "invalidRequests": invalid,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="New report path. Existing records are preserved.")
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error(f"Destination exists: {args.output}")
    report = score()
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    print(f"Taiwan 20 {report['passed']}/{report['caseCount']} decisions, "
          f"{report['rejected']}/{report['invalidCount']} rejections, "
          f"{report['criticalFalseClearances']} false clearances")
    for row in report["observations"] + report["invalidRequests"]:
        if row["errors"]:
            print(row["id"], *row["errors"], sep=" | ")
    return int(bool(report["criticalDefects"]))


if __name__ == "__main__":
    raise SystemExit(main())
