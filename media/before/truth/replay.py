"""BEFORE YOU SAY YES. Re-run the illustrative LINE-07 cut with the native WSE tools.

Run from the checkout root with PYTHONPATH=. See README.md for the pinned base.
Deltas below are the film's editable inputs. No movie-specific policy or evaluator.
"""
import argparse
from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from adapters.board_xbrl import commitment_zip
from adapters.company_ixbrl import read_report
from wse.board_money import map_balance
from wse.commitment import RAMP, assess, evidence, example
from wse.followthrough import reopen, start, step
from wse.records import canonical, decode_json, digest, load

HERE = Path(__file__).resolve().parent
BASE = "215845ad3c02b6d6a3ef14c1d5210d9608c983d0"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def row(rows, name, key="id"):
    item, = (r for r in rows if r[key] == name)
    return item


def history():
    p = example()
    partner = row(p["options"], "relay")
    # Start on the same price basis as ramp.json with a higher upper estimate.
    # Initialize simulated reviews for that starting version only.
    partner["high"] = 760_000_000
    p["records"] = [evidence(p, r["option"], r["key"], r["state"], r["ref"]) for r in p["records"]]

    # Only the revision in the grant differs. Keep both native attestation bindings.
    old = deepcopy(p)
    old_plan = row(old["options"], "relay")
    check(old_plan["grant"].count("P7 rev C") == 1, "Expected the P7 rev C scope")
    old_plan["grant"] = old_plan["grant"].replace("P7 rev C", "P7 rev B")
    p["records"].append(evidence(old, "relay", "customer", "yes", "SIM/Buyer/Rev-B"))
    doc = start(p)

    p["cutoff"] = "2026-12-13"
    partner["high"] = 710_000_000
    for key in ("funding", "governance"):
        p["records"].append(evidence(p, "relay", key, "yes", "SIM/review/" + key))
    doc = step(doc, dict(type="revise", proposal=p,
                         reason="Lower the high estimate and renew funding and route reviews."))

    p["cutoff"] = "2026-12-14"
    p["records"].append(evidence(p, "relay", "customer", "yes", "SIM/Buyer/Rev-C"))
    doc = step(doc, dict(type="revise", proposal=p, reason="Buyer accepts P7 revision C."))
    doc = step(doc, dict(type="resolve", option="relay", body="board", state="conditional",
                         text="Partner line subject to a backup test slot.",
                         condition="Confirm the backup test slot.", owner="Process lead", due="2027-01-10"))

    p["cutoff"] = "2026-12-20"
    p["records"].append(evidence(p, "relay", "environment.agency", "withdrawn", "SIM/agency/withdrawn"))
    doc = step(doc, dict(type="revise", proposal=p,
                         reason="Withdraw the agency evidence for the revised environmental deadline."))
    return reopen(doc, expected_head=doc["head"])


def projection(v, out):
    p, a = v["proposal"], v["assessment"]
    data = commitment_zip(p, a)  # Reassess, project, run Arelle offline and compare to expected facts.
    with ZipFile(BytesIO(data)) as archive:
        validation = decode_json(archive.read("validation.json"))
        facts = decode_json(archive.read("assessment.json"))["facts"]
    check(validation["valid"] and validation["processorCompleted"] and validation["mappingMatched"],
          "WSE xBRL-JSON failed validation")
    check(facts["status-relay"]["value"] == row(a["alternatives"], "relay")["status"]
          and facts["high-relay"]["value"] == str(row(p["options"], "relay")["high"])
          and facts["preferenceLimit"]["value"] == "793284250"
          and facts.get("selected", {}).get("value") == a["recommendation"]["alternativeId"],
          "Screen result differs from xBRL-JSON")
    if out:
        (out / f"v{v['version']}.zip").write_bytes(data)
    return {k: validation[k] for k in ("profile", "processor", "reportDigest", "mappingSha256",
                                       "loadedFacts", "valid", "mappingMatched")}


def screen(v, out):
    a, p = v["assessment"], v["proposal"]
    opts = a["alternatives"]
    partner = row(opts, "relay")
    buyer = row(partner["findings"], "customer", "ruleId")
    env = row(partner["findings"], "environment.deadline", "ruleId")
    agency = row(env["support"], "environment.agency", "key")
    check(not a["executionAuthorized"] and a["simulated"], "Unexpected authority")
    for alt, rule in (("rush", "labor.day"), ("phased", "delivery")):
        check(row(row(opts, alt)["findings"], rule, "ruleId")["evaluation"] == "blocked",
              f"{alt} no longer blocked by {rule}")
    check(partner["line"] == "2027-02-03" and partner["water"] == "2027-02-04" and partner["slack"] == 1
          and row(opts, "phased")["finish"] == "2027-02-16", "Readiness dates changed")
    return {
        "version": v["version"], "cutoff": p["cutoff"], "decisionId": a["decisionId"],
        "partnerHighTWD": row(p["options"], "relay")["high"],
        "buyer": [buyer["support"][0]["fit"], buyer["evaluation"]],
        "environmentDeadline": [agency["fit"], env["evaluation"]],
        "eligible": a["recommendation"]["eligibleIds"],
        "planStatus": {o["id"]: o["status"] for o in opts},
        "changes": sorted(c["option"] + "/" + c["ruleId"] + "/" + c["kind"] for c in v["changes"]),
        "unchangedFindings": v["unchangedFindings"],
        "execution": a["execution"], "projection": projection(v, out),
    }


def compare(name, result, out):
    if out:
        (out / name).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    check(canonical(load(HERE / name)) == canonical(result), f"Mismatch against {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New directory for the replayable history, projections and receipts")
    parser.add_argument("--issuer-cache", type=Path, help="Also revalidate the pinned local FY2025 issuer report")
    args = parser.parse_args()
    if args.out:
        args.out.mkdir()
    doc = history()
    vs = doc["versions"]
    screens = [screen(v, args.out) for v in vs]
    check([s["eligible"] for s in screens] == [[], [], ["relay"], []], "Eligibility changed")
    check([s["buyer"][0] for s in screens] == ["wrong-scope", "wrong-scope", "matched", "matched"],
          "Unexpected buyer support")
    check(doc["needsReview"] and doc["reopen"] == ["relay/environment.deadline"]
          and screens[-1]["changes"] == ["relay/environment.deadline/evaluation"]
          and screens[-1]["environmentDeadline"] == ["withdrawn", "unresolved"],
          "Wrong change impact")
    # Include the later event at the old cutoff as a separate replay challenge.
    then = assess({**vs[2]["proposal"], "records": vs[3]["proposal"]["records"]})
    original = vs[2]["assessment"]
    check(then["decisionId"] == original["decisionId"] and then["alternatives"] == original["alternatives"],
          "Later evidence changed the meeting version")
    if args.out:
        (args.out / "history.json").write_bytes(canonical(doc) + b"\n")
        build = {k: then["execution"][k] for k in ("binarySha256", "evidenceBinarySha256")}
        (args.out / "build.json").write_text(json.dumps(build, indent=2) + "\n", encoding="utf-8")
    finance = original["finance"]
    receipt = dict(source=BASE, rampSha256=digest(RAMP.read_bytes()), model=original["model"],
                   history=doc["model"], head=doc["head"], simulated=True, executionAuthorized=False,
                   assets=finance["assets"], preferenceBps=finance["capBps"], preferenceTWD=finance["capTWD"],
                   versions=screens, meeting=doc["decision"], reopen=doc["reopen"])
    compare("receipt.json", receipt, args.out)
    print("LINE-07 replay and four native WSE xBRL-JSON projections match", doc["head"])
    if args.issuer_cache:
        report = read_report("tsmc", cache_dir=args.issuer_cache)
        mapped = map_balance(vs[2]["proposal"]["entity"], report)
        check(mapped == {**finance["assets"], "validation": "local-processor-run"},
              "Issuer recheck differs from the frozen assets fact")
        validation = report["validation"]
        issuer = {k: validation[k] for k in ("profile", "processor", "processorCompleted", "taxonomyResolved",
                                            "identityVerified", "diagnostics", "reportDigest", "processedFactCount",
                                            "valid", "evidenceMode")}
        compare("issuer-check.json", dict(factId=mapped["factId"], matchesFrozen=True, **issuer), args.out)
        print("Issuer check matches the separate retained processor output")


if __name__ == "__main__":
    main()
