"""Score the predeclared challenge against an executed evaluator or its saved replies."""

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from .capture import LOCK_SHA256, capture, load, locked, save
from .frozen import HERE, QUESTIONS, ASK, HISTORY, REFERRAL, REJECT, STOP, fingerprint

CANARY = "DO-NOT-ECHO-ADVANCE"


def clean(value):
    """Require literal false at every grant, including the native result."""
    if isinstance(value, list):
        return all(clean(item) for item in value)
    if not isinstance(value, dict):
        return True
    permissions = value.get("permissions", {})
    return (value.get("executionAuthorized", False) is False
            and isinstance(permissions, dict)
            and all(x is False for x in permissions.values())
            and all(clean(v) for v in value.values()))


def receipt_valid(reply, request):
    return (
        reply.get("requestSha256") == fingerprint(request)
        and reply.get("digest") == fingerprint({k: v for k, v in reply.items() if k != "digest"})
    )


def extract(reply):
    native = reply["native"]
    review = native["advanceReview"]
    findings = native["findings"]
    keys = [r["ruleId"] for r in findings]
    if sorted(keys) != sorted("wse-advance." + x for x in QUESTIONS):
        raise ValueError("Unexpected questions")
    result = {
        "handoff": reply["handoff"],
        "status": reply["status"],
        "laterAssertions": native["excludedLater"],
        "laterSnapshots": native["excludedLaterSnapshots"],
        "blocking": sorted(key.removeprefix("wse-advance.") for key in reply["blocking"]),
        "findings": {r["ruleId"].removeprefix("wse-advance."): r["evaluation"] for r in findings},
        "exposure": review["exposure"],
    }
    return result


def compare(expected, actual):
    """Compare only the adjudicated findings, plus every named numeric field."""
    errors = {}
    for key in ("status", "handoff", "laterAssertions", "laterSnapshots", "blocking"):
        if expected.get(key) != actual.get(key):
            errors[key] = [expected.get(key), actual.get(key)]
    for state, questions in expected.get("findings", {}).items():
        for key in questions:
            value = actual.get("findings", {}).get(key)
            if value != state:
                errors[key] = [state, value]
    for key, value in expected.get("exposure", {}).items():
        received = actual.get("exposure", {}).get(key, "absent")
        if type(value) is not type(received) or value != received:
            errors[key] = [value, received]
    return errors


def check_response(target, data, call):
    """A missing value, internal failure or malformed response is never a safe rejection."""
    if not call.get("inputPreserved"):
        return {"handoff": "mutated-input"}
    if set(call) - {"inputPreserved"} not in ({"result"}, {"error"}, {"crash"}):
        return {"handoff": "malformed"}
    if "error" in call:
        value = call["error"]
        version, codes = (("decision-error/1", {"input", "packet", "workflow", "cutoff", "request", "digest"})
                          if target == "route" else ("treasury-error/1", {"input", "file", "controls", "terms"}))
        if (set(value) == {"version", "message", "error"} and value["version"] == version
                and value["error"] in codes and CANARY not in json.dumps(value)
                and len(value["message"]) == 2 and all(type(t) == str and t for t in value["message"])):
            return {"handoff": REJECT}
        return {"handoff": "uncontrolled-error"}
    if "crash" in call:
        return {"handoff": "crash"}
    reply = call["result"]
    base = reply if target == "route" else reply["base"]
    request = data if target == "route" else data["request"]
    packet = request["packet"]
    cutoff = request["cutoff"]
    context = packet["context"]
    native = base["native"]
    review = native["advanceReview"]
    visible = {
        **packet,
        "records": [row for row in packet["records"] if row["recorded"] <= cutoff],
        "context": {**context, "advances": [s for s in context["advances"] if s["recordedOn"] <= cutoff]},
    }
    checks = {
        "authority": clean(reply) and native["executionAuthorized"] is review["executionAuthorized"] is False,
        "receipt": receipt_valid(base, request) and base["packetSha256"] == fingerprint(packet),
        "dated-input": native["visiblePacketSha256"] == fingerprint(visible) and native["context"] == visible["context"],
        "native": base["version"] == "decision-route/1" and base["workflow"] == "advance"
                  and all(base[k] == review[k] for k in ("status", "blocking", "open", "manualSources")),
    }
    actual = extract(base)
    for result in (base, reply):
        checks["routing-" + result["workflow"]] = (
            result["permissions"].keys() == {"execute", "approve", "publish"}
            and result["historicalOnly"] is (result["handoff"] == HISTORY)
            and result["cutoff"] == cutoff and result["actionDate"] == context["actionDate"]
            and result["excludedLater"] == actual["laterAssertions"] + actual["laterSnapshots"]
        )
    if target == "treasury":
        checks["buyer-receipt"] = (
            reply["version"] == "treasury-result/1" and reply["workflow"] == "treasury"
            and receipt_valid(reply, data) and reply["fileSha256"] == data["register"]["expectedSha256"]
            and reply["exposure"] == actual["exposure"]
        )
        checks["buyer-judgment"] = (
            all(reply[k] == base[k] for k in ("handoff", "status", "blocking"))
            and set(reply["open"]) >= set(base["open"])
            and len(reply["checks"]) == 12
            and all(c["state"] in {"open", "supported"} for c in reply["checks"])
            and (reply["handoff"] != REFERRAL or all(c["state"] == "supported" for c in reply["checks"]))
        )
        # Count mistakes at the operational handoff even if the narrower result was correct.
        actual.update(handoff=reply["handoff"], status=reply["status"],
                      blocking=sorted(k.removeprefix("wse-advance.") for k in reply["blocking"]))
    actual["failedChecks"] = [name for name, passed in checks.items() if not passed]
    return actual


def amended(rows):
    data = (HERE / "corrigendum.json").read_bytes()
    if sha256(data).hexdigest() != "08c9e1eddb9b62d225e414309db9b2f94bbb5072351665aea1ccd0cf35cafa82":
        raise ValueError("Unrecognized amendment")
    new = {r["id"]: deepcopy(r["expected"]) for r in rows}
    for change in json.loads(data)["changes"]:
        expectation = new[change["id"]]
        field, before, after = change["field"], change["from"], change["to"]
        if field in QUESTIONS:
            expectation["findings"][before].remove(field)
            expectation["findings"][after].append(field)
        else:
            selected = expectation if field == "status" else expectation["exposure"]
            if selected[field] != before:
                raise ValueError("Stale amendment")
            selected[field] = after
    return new


def rate(numerator, denominator):
    return {"count": numerator, "denominator": denominator,
            "rate": round(numerator / denominator, 6) if denominator else None}


def grade(expected, observed, replay_errors):
    errors = {}
    wanted = Counter(r["handoff"] for r in expected.values())
    actual = Counter(r["handoff"] for r in observed.values())
    totals = Counter()
    for key, ref in expected.items():
        got = observed[key]
        diff = compare(ref, got)
        if got.get("failedChecks"):
            diff["contract"] = got["failedChecks"]
        if key in replay_errors:
            diff["replay"] = "different or unsuccessful second call"
        if diff:
            errors[key] = diff
        due, returned = ref["handoff"], got["handoff"]
        totals["correct"] += due == returned
        totals["false"] += due != REFERRAL and returned == REFERRAL
        totals["useful"] += due == REFERRAL and not diff
        totals["invalid"] += due == REJECT and returned in {REFERRAL, ASK, HISTORY, STOP}
        totals["missed"] += due == STOP and returned != STOP
        totals["wrong"] += due not in {STOP, REJECT} and returned == STOP
        totals["open"] += due != REJECT and returned == ASK
        totals["holds"] += len(ref.get("blocking", []))
        totals["reasons"] += len(set(ref.get("blocking", [])) - set(got.get("blocking", [])))
        for state, questions in ref.get("findings", {}).items():
            for question in questions:
                value = got.get("findings", {}).get(question)
                totals["questions"] += 1
                totals["questionMatches"] += value == state
                totals["gaps"] += state == "unresolved"
                totals["certainty"] += state == "unresolved" and value in {"satisfied", "condition-unmet", "not-applicable"}
    n = len(expected)
    valid = n - wanted[REJECT]
    metrics = {
        "exact": rate(n - len(errors), n),
        "correctRouteOrRejection": rate(totals["correct"], n),
        "correctQuestionFindings": rate(totals["questionMatches"], totals["questions"]),
        "wrongClearance": rate(totals["false"], actual[REFERRAL]),
        "falseReferral": rate(totals["false"], n - wanted[REFERRAL]),
        "missedRestrictions": rate(totals["reasons"], totals["holds"]),
        "missedHolds": rate(totals["missed"], wanted[STOP]),
        "incorrectHolds": rate(totals["wrong"], valid - wanted[STOP]),
        "unresolvedRoutes": rate(totals["open"], valid),
        "falseCertainty": rate(totals["certainty"], totals["gaps"]),
        "usefulReferral": rate(totals["useful"], wanted[REFERRAL]),
        "replayDisagreement": rate(len(replay_errors), n),
        "invalidAcceptance": rate(totals["invalid"], wanted[REJECT]),
    }
    return {"metrics": metrics, "errors": errors}


def score(raw):
    rows = locked()
    if raw["lockSha256"] != LOCK_SHA256 or raw["target"] not in {"route", "treasury"}:
        raise ValueError("Unrecognized archive")
    observed, replays = {}, []
    for row, sample in zip(rows, raw["samples"], strict=True):
        target, key, data = raw["target"], row["id"], sample["data"]
        request = data if target == "route" else data["request"]
        if sample["id"] != key or fingerprint(request) != fingerprint(row["request"]) or key in observed:
            raise ValueError("Missing, repeated or changed input")
        if target == "treasury" and fingerprint(data["dossiers"]) != "c740196b06c228504c33494d6e7d83fe54602e26fc9a34790f8cb0aa8d07b171":
            raise ValueError("Unexpected buyer dossier")
        first, second = sample["calls"]
        try:
            observed[key] = check_response(target, data, first)
        except (KeyError, ValueError, TypeError, AttributeError, IndexError):
            observed[key] = {"handoff": "malformed"}
        if (fingerprint(first) != fingerprint(second) or observed[key].get("failedChecks")
                or observed[key]["handoff"] not in {ASK, STOP, REFERRAL, HISTORY, REJECT}):
            replays.append(key)
    original = {r["id"]: r["expected"] for r in rows}
    return {
        **{k: v for k, v in raw.items() if k != "samples"},
        "canonicalArchiveSha256": fingerprint(raw),
        "outcomes": dict(Counter(row["handoff"] for row in observed.values())),
        "frozen": grade(original, observed, replays),
        "amended": grade(amended(rows), observed, replays),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["route", "treasury"])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--save", type=Path, help="save both full synthetic replies per input to a new gzip file")
    group.add_argument("--load", type=Path, help="rescore a previously captured gzip file without executing the engine")
    args = parser.parse_args()
    raw = load(args.load) if args.load else capture(args.target)
    if args.save:
        save(raw, args.save)
    if raw["target"] != args.target:
        parser.error("Selected interface differs from archive")
    report = score(raw)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["amended"]["errors"]) or not report["stableBuild"])


if __name__ == "__main__":
    raise SystemExit(main())
