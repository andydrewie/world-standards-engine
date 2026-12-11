"""Reproduce the independently adjudicated ECO-17 decision and rejection cases."""

import argparse
import json
from pathlib import Path

from wse.records import ROOT, canonical, decode_json, digest, index_unique, load
from .run import DEFINITE, READY, REVIEW, ratio

LOCK = ROOT / "research/enterprise/critical-v1.json"
# Frozen at f3b93e5, before evaluating the candidate. No lock overrides.
LOCK_SHA256 = "5e46886f9061048fb94f094f07cd0b2837e5f30b2c4fe521984191128a68f4b8"


def checked_lock():
    raw = LOCK.read_bytes()
    if digest(raw) != LOCK_SHA256:
        raise ValueError("ECO-17 critical benchmark differs from the frozen original")
    frozen = decode_json(raw)
    cases, invalid = frozen["cases"], frozen["invalidRequests"]
    population = index_unique(cases + invalid, "critical case")
    if (len(cases), len(invalid)) != (61, 13) or any(
        row["severity"] != "critical" or not row["rationale"] for row in population.values()
    ):
        raise ValueError("Changed ECO-17 population, severity or independent support")

    # Check public-source fingerprints in both the inherited and successor records.
    # The corresponding issuer PDFs are retained outside the redistributable corpus.
    basis = frozen["basis"]
    if digest((ROOT / basis["decision"]["path"]).read_bytes()) != basis["decision"]["sha256"]:
        raise ValueError("The adjudicated decision contract changed")
    law = index_unique(load(LOCK.with_name("safety.json"))["sources"], "law")["tw.mol.sds.2026"]
    if any(law[key] != basis["safety"][key] for key in ("url", "sha256")):
        raise ValueError("The operative SDS source differs from the adjudicated edition")
    buyers = index_unique(load(LOCK.with_name("buyers.json"))["sources"], "buyer")
    for company in ("tsmc", "umc"):
        issuer = basis[company]
        inherited = index_unique(load(ROOT / issuer["path"])["sources"], "issuer source")
        for language, field in (("zh", "chineseSha256"), ("en", "englishSha256")):
            key = f"{company}-sustainability-fy2025-{language}"
            if (buyers[key]["sha256"] != issuer[field] or inherited[key]["content"]["sha256"] != issuer[field]
                    or buyers[key]["url"] != inherited[key]["url"]):
                raise ValueError(f"Source fingerprint differs for {key}")
    return frozen


def check_assessment(case, result, row):
    options = index_unique(result["alternatives"], "plan")
    proposed = options["switch"]
    findings = {f["ruleId"]: f["evaluation"] for f in proposed["findings"]}
    if len(findings) != len(proposed["findings"]):
        raise ValueError("Duplicate proposed finding")
    ranking = result["recommendation"]
    ready = sorted(name for name, plan in options.items() if plan["status"] == READY)
    expected = sorted(case["eligibleIds"])
    choice = case["recommendation"]
    outcome = "recommended" if choice is not None else ("tied" if expected else "no-eligible-alternative")
    row.update(
        status=result["status"], eligibleIds=sorted(ranking["eligibleIds"]), readyIds=ready,
        recommendation=ranking["alternativeId"], outcome=ranking["status"],
        findings={key: findings.get(key) for key in case["findings"]},
    )

    def check(label, observed, wanted):
        if observed != wanted:
            row["errors"].append(f"{label} expected {wanted!r}, observed {observed!r}")

    check("plans", sorted(options), ["backup", "retain", "switch"])
    check("proposal", result["proposedAlternativeId"], "switch")
    check("status", row["status"], case["status"])
    check("switch status", proposed["status"], case["status"])
    check("ready options", ready, expected)
    check("eligible options", row["eligibleIds"], expected)
    check("scored options", sorted(s["alternativeId"] for s in ranking["scores"]), expected)
    check("recommendation", row["recommendation"], choice)
    check("recommendation state", row["outcome"], outcome)
    for key, evaluation in case["findings"].items():
        check(key, row["findings"][key], evaluation)


def observe(assess, case):
    row = {"id": case["id"], "severity": case["severity"], "expectedStatus": case["status"],
           "exactReplay": False, "errors": []}
    try:
        first = assess(dict(case["request"]))
        raw = canonical(first)
        row["resultSha256"] = digest(raw)
        check_assessment(case, first, row)
        replay = canonical(assess(dict(case["request"])))
        row["exactReplay"] = replay == raw
        if not row["exactReplay"]:
            row["replaySha256"] = digest(replay)
            row["errors"].append("Canonical assessment changed on replay")
    except Exception as error:
        # Keep failed cases in every applicable denominator and continue to the next case.
        row["errors"].append(f"{type(error).__name__}: {error}")
    row["falseEligibility"] = sorted(set(row.get("eligibleIds", ())) - set(case["eligibleIds"]))
    row["missedBlockers"] = [
        key for key, value in case["findings"].items()
        if value == "blocked" and row.get("findings", {}).get(key) != "blocked"
    ]
    return row


def rejection(assess, case):
    row = {"id": case["id"], "severity": case["severity"], "errors": []}
    try:
        result = assess(dict(case["request"]))
        row["errors"].append("Invalid request produced an assessment")
        row["resultSha256"] = digest(canonical(result))
    except ValueError as error:
        row["rejection"] = str(error)
    except Exception as error:
        row["errors"].append(f"Uncontrolled rejection {type(error).__name__}: {error}")
    return row


def score():
    frozen = checked_lock()
    from wse.change import assess

    rows = [observe(assess, case) for case in frozen["cases"]]
    invalid = [rejection(assess, case) for case in frozen["invalidRequests"]]
    failures = sum(bool(r["errors"]) for r in rows + invalid)
    positives = [r for r in rows if r.get("status") == READY]
    uncertain = [r for r in rows if r["expectedStatus"] == REVIEW]
    determinate = [r for r in rows if r["expectedStatus"] in DEFINITE]
    false_clearances = sum(r["expectedStatus"] != READY for r in positives)
    blockers = sum(value == "blocked" for c in frozen["cases"] for value in c["findings"].values())
    metrics = {
        "falseClearance": ratio(false_clearances, len(positives), "proposals", "R2 proposals returned ready"),
        "falseEligibility": ratio(sum(len(r["falseEligibility"]) for r in rows),
                                  sum(len(set(r.get("eligibleIds", ()))) for r in rows),
                                  "plans", "Distinct plans returned as eligible across all decisions"),
        "missedBlockers": ratio(sum(len(r["missedBlockers"]) for r in rows), blockers,
                                "findings", "Named R2 blockers in the frozen case set"),
        "falseCertainty": ratio(sum(r.get("status") in DEFINITE for r in uncertain), len(uncertain),
                                "proposals", "R2 proposals requiring review"),
        "usefulDetermination": ratio(sum(not r["errors"] for r in determinate), len(determinate),
                                     "proposals", "R2 proposals with a definitive expected answer"),
        "replayAgreement": ratio(sum(r["exactReplay"] for r in rows), len(rows),
                                 "assessment pairs", "All non-rejection requests compared in full"),
        "inputRejection": ratio(sum(not r["errors"] for r in invalid), len(invalid),
                                "requests", "All independently specified invalid inputs"),
    }
    return {
        "schemaVersion": "1.0.0", "lockId": frozen["id"], "lockSha256": LOCK_SHA256,
        "adjudication": frozen["adjudication"], "caseCount": len(rows),
        "passed": sum(not r["errors"] for r in rows), "invalidCount": len(invalid),
        "rejected": metrics["inputRejection"]["numerator"], "criticalDefects": failures,
        "criticalFalseClearances": false_clearances, "metrics": metrics,
        "observations": rows, "invalidRequests": invalid,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="New JSON report path. Existing reports are preserved.")
    args = parser.parse_args()
    report = score()
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    print(f"ECO-17 {report['passed']}/{report['caseCount']} decisions, "
          f"{report['rejected']}/{report['invalidCount']} rejections, "
          f"{report['criticalFalseClearances']} false R2 clearances")
    for row in report["observations"] + report["invalidRequests"]:
        if row["errors"]:
            print(row["id"], *row["errors"], sep=" | ")
    return int(bool(report["criticalDefects"]))


if __name__ == "__main__":
    raise SystemExit(main())
