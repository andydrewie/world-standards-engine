"""Independent option-level challenges and replay for the decisions interface.

Lock f148e2a precedes scoring. This runner does not import any production rule,
evidence selector, test fixture, source resolver or scoring helper.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
CHALLENGE = ROOT / "research/board/challenge"
HASHES = {
    "lock": "ed501461bf122b88e9980bd52b4a0bf1b55deeda56a92c5564ba81cb9f37276d",
    "reservation": "0626f7f767658a908643ca93d53a473b6774ded6a2e5d7b740ca16b47d3dc637",
    "sources": "3a59afacce18713aeabc9cfbabf84eb8e3d4ae0bf0fa59f6b61b4cafca00fa2a",
}


def same(actual, expected, where):
    if actual != expected:
        raise ValueError(f"{where}: expected {expected!r}, got {actual!r}")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def read(path, expected=None):
    raw = path.read_bytes()
    if expected:
        same(sha(raw), expected, path)
    return json.loads(raw)


def locked(name):
    return read(CHALLENGE / f"{name}.json", HASHES[name])


def source_checks(packages, archive):
    """Independently resolve company, site, industrial scope, currency, instant and unit scaling."""
    sources = locked("sources")
    register = sources["moea"]
    rows = register["rows"]
    verified = []
    if archive:
        data = archive.read_bytes()
        same(sha(data), register["sha256"], "MOEA compressed archive")
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            payload = z.read(register["member"])
        same(sha(payload), register["memberSha256"], "MOEA CSV")
        positions = {r["number"]: r for r in rows.values()}
        for i, row in enumerate(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))), start=1):
            if i not in positions:
                continue
            expected = positions.pop(i)
            for name, column in [("registration", "工廠登記編號"), ("name", "工廠名稱"), ("employer", "統一編號")]:
                same(row[column].strip(), expected[name], f"native {i} {column}")
            same(row["工廠登記狀態"], "生產中", f"native {i} production")
            same(row["主要產品"][:3], expected["product"], f"native {i} manufacturing")
            verified.append(i)
        same(positions, {}, "missing register rows")
    for actor in locked("reservation")["reserved"]:
        key = actor["id"]
        public = read(ROOT / actor["source"], actor["sourceSha256"])
        native = public["native"]["t187ap03_L"]["fields"]
        row = rows[key]
        proposal = packages[key]["proposal"]
        same(native["公司代號"], actor["ticker"], key)
        same(native["公司名稱"], actor["subject"], key)
        same(native["營利事業統一編號"], actor["businessId"], key)
        same(native["出表日期"], "1151211", key)
        same(proposal["entity"], row["employer"], key)
        same(row["employer"], actor["businessId"], key)
        same(row["name"].startswith(actor["subject"]), True, key)
        same(row["registration"] in proposal["site"], True, key)
    annual = sources["issuer"]["TW-2303-ORCHARD"]
    umc = read(ROOT / annual["source"])
    same(umc["issuerIdentity"]["listedCode"], "2303", "UMC issuer mapping")
    same([s["content"]["sha256"] for s in umc["sources"] if s["id"] == annual["id"]],
         [annual["sha256"]], "UMC annual report")
    basis = sources["issuer"]["ORCHARD-price-basis"]
    filing = read(ROOT / basis["source"])
    same(filing["reportDigest"], basis["sha256"], "20-F digest")
    same(filing["document"]["accession"], "0001193125-26-193757", "UMC accession")
    fact, = [x for x in filing["assertions"] if x["factId"] == basis["factId"]]
    same(fact["concept"], {"namespace": "https://xbrl.ifrs.org/taxonomy/2025-03-27/ifrs-full",
                           "localName": "Assets"}, "asset concept")
    same(fact["entity"]["identifier"], "0001033767", "UMC CIK")
    same(fact["period"], "2026-01-01T00:00:00", "exclusive instant")
    same(fact["dimensions"], [], "consolidated fact")
    same(fact["unit"]["localName"], "TWD", "asset currency")
    same((fact["scale"], fact["decimals"], fact["value"]), ("3", "-3", "567274863000"), "reported amount")
    same(fact["provenance"]["documentSha256"], basis["sha256"], "fact provenance")
    return {"employers": sorted(r["employer"] for r in rows.values()), "registryRowsReparsed": sorted(verified),
            "assetsTwd": int(fact["value"]), "sourceFact": basis["factId"]}


def option(p, ident):
    selected, = [o for o in p["options"] if o["id"] == ident]
    return selected


def request(package, case, evidence):
    """Bind the supplied simulated records through the public constructor, then inject adversarial changes."""
    p = copy.deepcopy(package["proposal"])
    target = case.get("option")
    p.update(case.get("proposal", {}))
    if target:
        option(p, target)["inputs"].update(case.get("inputs", {}))
    for ident, keys in package["affirmativeKeys"].items():
        for key in keys.split():
            if ident == target and key in case.get("omit", []):
                continue
            ref = f"Exercise {p['id']} {ident} {key}"
            when = "2027-01-14" if key == "filing" else "2027-01-13"
            record = evidence(p, ident, key, "yes", ref, when)
            if ident == target:
                record.update(case.get("record", {}).get(key, {}))
            p["records"].append(record)
    for key, state, day in case.get("append", []):
        p["records"].append(evidence(p, target, key, state, f"Exercise follow-up {key}", day))
    if target:
        option(p, target)["inputs"].update(case.get("afterInputs", {}))
    return p


def checklist(p, target):
    """Binary baseline. See BASIS.md for its coverage and omitted checks."""
    inputs = option(p, target)["inputs"]
    yes = {r["key"] for r in p["records"] if r["option"] == target and r["state"] == "yes"}
    if p["family"] == "labor":
        needed = {"announcement", "roster", "unionConsent" if inputs["union"] else "meetingConsent"}
        if inputs["day"] > 720 or inputs["month"] > (3240 if inputs["flex"] else 2760):
            return False
        if inputs["flex"]:
            if inputs["cycle"] > 8280:
                return False
            if inputs["staff"] >= 30:
                needed.add("filing")
                if not inputs["filed"] or inputs["filed"] >= p["date"]:
                    return False
    elif p["family"] == "environment":
        change = inputs["revised"] and {"industry", "agency"} <= yes
        deadline = inputs["revised"] if change else inputs["deadline"]
        return "baseline" in yes and inputs["completion"] <= deadline
    elif p["family"] == "bank":
        needed = {"policy", "delegation", "contract", "continuity"}
        if inputs["material"]:
            needed.add("drill")
        if inputs["subcontract"]:
            needed.add("subcontractConsent")
        if not yes.intersection({"writtenNotice", "noticeClause"}):
            return False
    elif p["family"] == "rights":
        needed = {"provenance", "license", "ownerConsent"}
    else:
        raise ValueError(p["family"])
    return needed <= yes


def score(case, package, statuses, evidence, assess, reference):
    """Keep every mismatch and exception in the fixed denominator."""
    target = case["option"]
    row = {"id": case["id"], "expected": case["expected"], "checklist": case["checklist"],
           "actual": "error", "replay": False, "errors": []}

    def check(actual, expected, context):
        if actual != expected:
            row["errors"].append({"context": context, "expected": expected, "actual": actual})

    try:
        p = request(package, case, evidence)
        row["proposalSha256"] = fingerprint(p)
        basic = "pass" if checklist(p, target) else "hold"
        check(basic, case["checklist"], "independent checklist")
        result = assess(copy.deepcopy(p))
        row["assessmentSha256"] = fingerprint(result)
        options = {o["id"]: o for o in result["alternatives"]}
        chosen = options[target]
        row["actual"] = {v: k for k, v in statuses.items()}.get(chosen["status"], chosen["status"])
        check(row["actual"], case["expected"], "disposition")
        findings = {f["ruleId"]: f["evaluation"] for f in chosen["findings"]}
        for name, expect in case.get("findings", {}).items():
            check(findings.get(name), expect, name)
        rec = result["recommendation"]
        check(result.get("executionAuthorized"), False, "no execution authority")
        if "recommend" in case:
            check(rec["alternativeId"], case["recommend"], "ranking")
        if "eligible" in case:
            check(sorted(rec["eligibleIds"]), sorted(case["eligible"]), "eligible options")
        if "proposal" not in case:
            # Compare the independently adjudicated unmodified options without counting extra cases.
            for sibling, expected in reference.items():
                if sibling != target:
                    check(options[sibling]["status"], statuses[expected], f"unchanged {sibling}")
        row["replay"] = result == assess(json.loads(json.dumps(p)))
        check(row["replay"], True, "round-trip replay")
    except Exception as exc:
        row["errors"].append({"exception": type(exc).__name__, "message": str(exc)})
    return row


def metrics(rows, baseline=False):
    """Separate non-clearance classification from exact typed findings."""
    pairs = [(r["expected"], ({"pass": "ready", "hold": "hold"}[r["checklist"]] if baseline else r["actual"]))
             for r in rows]
    adverse = {"blocked", "conditional"}
    def rate(numerator, denominator):
        return {"count": numerator, "of": denominator}
    wrong_clearances = sum(e != "ready" and a == "ready" for e, a in pairs)
    measures = {
        "missedKnownProblems": rate(sum(e in adverse and a == "ready" for e, a in pairs),
                                   sum(e in adverse for e, a in pairs)),
        "falseClearances": rate(wrong_clearances, sum(a == "ready" for e, a in pairs)),
        "falseAlarms": rate(sum(e == "ready" and a != "ready" for e, a in pairs), sum(e == "ready" for e, a in pairs)),
        "correctBinaryScreens": rate(sum((e == "ready") == (a == "ready") and a != "error" for e, a in pairs), len(rows)),
        "heldUnknowns": rate(sum(e == "review" and a not in {"ready", "error"} for e, a in pairs),
                             sum(e == "review" for e, a in pairs)),
    }
    if not baseline:
        measures.update(
            correctDeterminate=rate(sum(e != "review" and e == a for e, a in pairs), sum(e != "review" for e, a in pairs)),
            unresolved=rate(sum(a == "review" for e, a in pairs), len(rows)),
            exactReview=rate(sum(e == a == "review" for e, a in pairs), sum(e == "review" for e, a in pairs)),
            replayAgreement=rate(sum(r["replay"] for r in rows), len(rows)),
            allAssertions=rate(sum(not r["errors"] for r in rows), len(rows)),
        )
    return measures


def probe_checks(packages, evidence, assess):
    """These post-lock defect reproducers cannot improve the 46-case score."""
    target = "e95c7eef969d8b7282358635656f04e3117c52a05e7093e8233e4e7dde05e6cd"
    probes = read(CHALLENGE / "probes.json", target)
    rows = []
    for case in probes["cases"]:
        row = {"id": case["id"], "original": case["original"]["status"]}
        try:
            proposal = request(packages[case["package"]], case, evidence)
            result = assess(proposal)
            choice = case["option"]
            row["current"] = next(a["status"] for a in result["alternatives"] if a["id"] == choice)
            rec = result["recommendation"]
            row["contained"] = (row["current"] in {"review-required", "conditional", "blocked-under-assessed-rules"}
                                and choice not in rec["eligibleIds"] and rec["alternativeId"] != choice)
        except ValueError as exc:
            row.update(current="refused", reason=str(exc), contained=bool(str(exc)))
        rows.append(row)
    return {"sourceSha256": target, "replays": rows}


def exercise(p, evidence, step, reopen):
    """Challenge an option, preserve dissent, resolve a task, then withdraw support."""
    doc = step(None, {"type": "create", "proposal": p})

    def advance(event):
        nonlocal doc
        before = copy.deepcopy(doc)
        updated = step(doc, event)
        same(doc, before, "input unchanged")
        for field in ["events", "versions"]:
            same(updated[field][:len(before[field])], before[field], f"immutable {field}")
        same(updated["executionAuthorized"], False, "no execution permission")
        doc = reopen(json.loads(json.dumps(updated)))
        same(doc, updated, "portable event history")

    def must_refuse(event):
        try:
            step(copy.deepcopy(doc), event)
        except ValueError:
            return
        raise ValueError("unsupported approval was accepted")

    approval = dict(type="decision", option="direct", state="approved", owner="Exercise chair",
                    rationale="Prioritize speed", tasks=[])
    must_refuse(approval)
    advance(dict(type="comment", kind="fact", target="staged/roster", author="Exercise controller",
                 text="Verify required travel time across sites."))
    advance(dict(type="comment", kind="dissent", target="staged/roster", author="Exercise director",
                 text="Leave a larger staffing buffer."))
    revised = copy.deepcopy(p)
    option(revised, "staged")["inputs"]["day"] = 710
    revised["records"].append(evidence(revised, "staged", "roster", "yes",
                                       "Exercise replacement schedule including travel", "2027-01-14"))
    advance(dict(type="revise", proposal=copy.deepcopy(revised), reason="Include travel and redistribute work"))
    decision = dict(type="decision", option="staged", state="conditional", owner="Exercise chair",
                    rationale="Use split commissioning to avoid dependence on the extended regime.",
                    tasks=[dict(id="W-A", phase="before", owner="Exercise controller", due="2027-01-15",
                                text="Compare the staffing and attendance records"),
                           dict(id="W-B", phase="after", owner="Exercise supervisor", due="2027-01-20",
                                text="Reconcile operated shifts")])
    advance(decision)
    approval["option"] = "staged"
    must_refuse(approval)
    advance(dict(type="task", id="W-A", state="done", ref="Exercise check W-A-1"))
    same(doc["decision"]["state"], "conditional", "no automatic promotion")
    # A fresh scoped vote can succeed after the condition is met. It cannot authorize execution.
    branch = step(copy.deepcopy(doc), approval)
    same(branch["decision"]["state"], "approved", "supported vote")
    same(branch["executionAuthorized"], False, "vote remains simulated")
    revised["cutoff"] = "2027-01-15"
    revised["records"].append(evidence(revised, "staged", "roster", "withdrawn",
                                       "Exercise withdrawal after mismatch", "2027-01-15"))
    advance(dict(type="revise", proposal=revised, reason="Time records no longer reconcile"))
    must_refuse(approval)
    same([c["kind"] for c in doc["comments"]], ["fact", "dissent"], "retained objections")
    same([t["state"] for t in doc["tasks"]], ["done", "open"], "follow-through")
    same(len(doc["versions"]), 3, "version count")
    same(doc["needsReview"], True, "reassessment after withdrawal")
    changes = [(c["option"], c["ruleId"], c["before"], c["after"]) for c in doc["versions"][-1]["changes"]]
    same(changes, [("staged", "roster", "satisfied", "unresolved")], "targeted withdrawal")
    tamper = copy.deepcopy(doc)
    tamper["versions"][0]["proposal"]["options"][0]["inputs"]["day"] = 720
    try:
        reopen(tamper)
    except ValueError:
        return doc
    raise ValueError("edited history reopened as authentic")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write all results, including failures")
    parser.add_argument("--registry", type=Path, help="verify the exact original MOEA ZIP")
    parser.add_argument("--write-package", nargs=2, metavar=("PACKAGE", "FILE"))
    parser.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    doc = locked("lock")
    packages = doc["packages"]
    identity = source_checks(packages, args.registry)
    if args.source_only:
        print(json.dumps(identity))
        return
    from wse.board import assess, evidence, reopen, step
    if args.write_package:
        key, path = args.write_package
        p = request(packages[key], {}, evidence)
        Path(path).write_text(json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    reference = {"TW-3231-WAVE": {"staged": "ready", "direct": "blocked", "bridge": "ready"},
                 "TW-2303-ORCHARD": {"both": "ready", "pilot": "ready"}}
    rows = [score(c, packages[c["package"]], doc["statuses"], evidence, assess, reference.get(c["package"], {}))
            for c in doc["cases"]]
    report = {"inputs": HASHES, "sources": identity, "checklist": metrics(rows, True), "wse": metrics(rows)}
    report["supplement"] = probe_checks(packages, evidence, assess)
    try:
        history = exercise(request(packages["TW-3231-WAVE"], {}, evidence), evidence, step, reopen)
        report["journey"] = {"versions": len(history["versions"]), "events": len(history["events"]),
                             "head": history["head"], "executionAuthorized": history["executionAuthorized"]}
    except Exception as exc:
        report["journey"] = {"error": repr(exc)}
    print(json.dumps(report, indent=2))
    errors = [r for r in rows if r["errors"]]
    if errors:
        print(json.dumps(errors, ensure_ascii=False, indent=2))
    if args.output:
        args.output.write_text(json.dumps(dict(report, observations=rows), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if errors or "error" in report["journey"] or not all(r["contained"] for r in report["supplement"]["replays"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
