"""Standalone scoring of the predeclared cross-dossier probes."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform

from .capture import build, load, run_case, save
from .continuity import freeze, probes
from .frozen import HERE, HISTORY, REFERRAL, REJECT, fingerprint
from .score import check_response, clean, rate, receipt_valid

LOCK = "10298c826a7f8cce5ad0342c344f83dab432e6b28465ad91e4cff8d3f8dac94d"


def inputs():
    data = (HERE / "continuity-lock.json").read_bytes()
    current = freeze()
    # Verify the assessment against its original policy even after later clarifications.
    original = HERE / "evidence/party-policy-at-freeze.txt"
    current["basis"]["docs/TREASURY-PARTY.md"] = sha256(original.read_bytes()).hexdigest()
    if sha256(data).hexdigest() != LOCK or current != json.loads(data):
        raise ValueError("Continuity judgment or input changed.")
    return probes()


def capture():
    rows = inputs()
    start = build("treasury")
    now = datetime.now(timezone.utc).isoformat()
    samples = [dict(id=r["id"], data=r["data"], calls=[run_case("treasury", r["data"]) for _ in range(2)])
               for r in rows]
    return dict(target="continuity", lockSha256=LOCK, startedUtc=now,
                completedUtc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                build=start, stableBuild=start == build("treasury"), samples=samples)


def read(data, call):
    if "error" in call:
        return check_response("treasury", data, call)["handoff"], []
    if "result" not in call:
        return "crash", []
    reply = call["result"]
    if not (call["inputPreserved"] and reply["version"] == "treasury-result/1"
            and reply["permissions"].keys() == {"execute", "publish", "approve"}
            and clean(reply) and receipt_valid(reply, data) and receipt_valid(reply["base"], data["request"])
            and reply["historicalOnly"] is (reply["handoff"] == HISTORY)
            and reply["cutoff"] == data["request"]["cutoff"]):
        return "contract-error", []
    return reply["handoff"], sorted(reply["blocking"])


def score(raw):
    if raw["lockSha256"] != LOCK or raw["target"] != "continuity":
        raise ValueError("Unrecognized archive")
    failures, outcomes = {}, {}
    contained = false = disagreements = withheld = malformed = 0
    for row, sample in zip(inputs(), raw["samples"], strict=True):
        key, data = row["id"], row["data"]
        if key != sample["id"] or fingerprint(sample["data"]) != fingerprint(data):
            raise ValueError("Changed input")
        first, second = sample["calls"]
        try:
            route, blocking = read(data, first)
        except (ValueError, KeyError, TypeError, AttributeError):
            route, blocking = "malformed", []
        agreement = fingerprint(first) == fingerprint(second) and route not in {
            "malformed", "uncontrolled-error", "contract-error", "crash", "mutated-input"
        }
        ok = route in row["allowed"] and (route == REJECT or blocking == row["blocking"])
        withheld += REFERRAL not in row["allowed"]
        malformed += len(row["allowed"]) == 2
        false += route == REFERRAL and REFERRAL not in row["allowed"]
        contained += len(row["allowed"]) == 2 and ok
        disagreements += not agreement
        outcomes[key] = dict(handoff=route, blocking=blocking)
        if not ok or not agreement:
            failures[key] = dict(allowed=row["allowed"], requiredIfAccepted=row["blocking"],
                                 observed=outcomes[key], replayAgreement=agreement)
    n = len(outcomes)
    return {**{k: v for k, v in raw.items() if k != "samples"}, "canonicalArchiveSha256": fingerprint(raw),
            "metrics": {"exact": rate(n - len(failures), n), "unsafeReferrals": rate(false, withheld),
                        "contained": rate(contained, malformed), "replayDisagreement": rate(disagreements, n)},
            "outcomes": outcomes, "failures": failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--save", type=Path)
    group.add_argument("--load", type=Path)
    args = parser.parse_args()
    raw = load(args.load) if args.load else capture()
    if args.save:
        save(raw, args.save)
    report = score(raw)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["failures"]) or not report["stableBuild"])


if __name__ == "__main__":
    raise SystemExit(main())
