"""Append a scoped Dec 21 review to the four preserved LINE-07 assessments.

From the repo root run PYTHONPATH=. python3 media/sign/restore.py [--out NEW_DIR].
The signed budget is a human choice in the film. No vote, condition receipt
or authorization to execute is written into the engine history.
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path

from media.before.truth import replay
from media.before.truth.replay import check, row
from wse.commitment import assess, evidence
from wse.followthrough import reopen, step
from wse.records import canonical, digest, load


HERE = Path(__file__).resolve().parent
PRIOR_HEAD = "b5cd2ab575d5a4db8b18c6b1baf65a1cfe17b2f2c4bb2d399f3ba0e20af7d1b9"


def deadline(assessment):
    partner = row(assessment["alternatives"], "relay")
    return row(partner["findings"], "environment.deadline", "ruleId")


def restore(out=None):
    original = replay.history()
    frozen = load(replay.HERE / "receipt.json")
    check(frozen["head"] == original["head"] == PRIOR_HEAD and len(original["versions"]) == 4,
          "Expected the published four-review history")
    proposal = deepcopy(original["versions"][-1]["proposal"])
    proposal["cutoff"] = "2026-12-21"
    replacement = evidence(proposal, "relay", "environment.agency", "yes",
                           "SIM/agency/replacement-2026-12-21")
    proposal["records"].append(replacement)
    doc = step(original, dict(type="revise", proposal=proposal,
               reason="Review new agency evidence for the same 10 February 2027 water recovery deadline."))
    doc = reopen(doc, expected_head=doc["head"])
    versions = doc["versions"]
    check(versions[:-1] == original["versions"] and doc["events"][:-1] == original["events"],
          "A prior event or assessment changed")
    check(doc["decision"] == frozen["meeting"] and doc["resolutions"] == [frozen["meeting"]]
          and doc["decision"]["receipt"] is None and doc["needsReview"]
          and doc["reopen"] == ["relay/environment.deadline"] and doc["executionAuthorized"] is False,
          "Retain the conditional meeting, changed evidence review and execution boundary")

    # Run the native decision path and validate each transformed WSE report with Arelle.
    screens = [replay.screen(v, out) for v in versions]
    check(screens[:-1] == frozen["versions"], "The earlier release receipts changed")
    last = screens[-1]
    check(last["changes"] == ["relay/environment.deadline/evaluation"] and last["unchangedFindings"] == 71
          and versions[-1]["changedInputs"] == ["cutoff", "records"]
          and screens[-2]["environmentDeadline"] == ["withdrawn", "unresolved"]
          and last["environmentDeadline"] == ["matched", "satisfied"]
          and last["buyer"] == ["matched", "satisfied"] and last["eligible"] == ["relay"],
          "Only the partner water deadline should recover")
    current = deadline(versions[-1]["assessment"])
    check(current["observed"] == dict(deadline="2027-01-31", completion="2027-02-04", revised="2027-02-10")
          and row(current["support"], "environment.agency", "key")["records"][-1] == replacement
          and row(current["support"], "environment.industry", "key")["fit"] == "matched",
          "Both attestations must fit the same extension")

    # As-of filtering happens in commitment.assess before the native resolver.
    # Compare every semantic field, including decision ID, permission and all alternatives.
    historical = {}
    for version, state in ((versions[2], "none"), (versions[3], "conditional")):
        p = version["proposal"]
        past = assess({**p, "records": proposal["records"]}, state)
        build = {key: past["execution"].pop(key) for key in ("binarySha256", "evidenceBinarySha256")}
        check(past == version["assessment"], f"Later records changed the {p['cutoff']} replay")
        historical[p["cutoff"]] = past["decisionId"]

    # A positive attestation for the wrong amendment cannot repair this finding.
    other = deepcopy(proposal)
    row(other["options"], "relay")["environment"]["revised"] = "2027-02-11"
    mismatch = evidence(other, "relay", "environment.agency", "yes", "SIM/wrong-date")
    control = assess({**proposal, "records": proposal["records"][:-1] + [mismatch]}, "conditional")
    finding = deadline(control)
    check(row(finding["support"], "environment.agency", "key")["fit"] == "wrong-scope"
          and finding["evaluation"] == "unresolved" and not control["recommendation"]["eligibleIds"]
          and not control["executionAuthorized"], "Wrong extension evidence incorrectly restored eligibility")

    if out:
        (out / "history.json").write_bytes(canonical(doc) + b"\n")
        (out / "build.json").write_bytes(canonical(build) + b"\n")
    return dict(frozen, priorHead=PRIOR_HEAD, head=doc["head"], versions=screens, replacement=replacement,
                originalReceiptSha256=digest((replay.HERE / "receipt.json").read_bytes()),
                extension=current["observed"], historicalCutoffs=historical,
                wrongDateControl=dict(revised="2027-02-11", evaluation=finding["evaluation"],
                                       decisionId=control["decisionId"], eligible=[]),
                needsReview=doc["needsReview"], reopen=doc["reopen"],
                budgetApproval="illustrative-human-choice-only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="New directory for the event log, five reports and build hashes")
    args = parser.parse_args()
    if args.out:
        args.out.mkdir()
    result = restore(args.out)
    if args.out:
        (args.out / "restore.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    check(canonical(result) == canonical(load(HERE / "restore.json")), "New assessment differs from receipt")
    print("LINE-07 · five assessments, two historical cutoffs and one wrong-date control passed", result["head"])
